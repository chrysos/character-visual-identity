"""Correspondência 2D entre vistas homólogas de pranchas alinhadas."""
from pathlib import Path
import sys,json,math,statistics
from PIL import ImageChops,ImageStat
from preservacao import ler,png,FALHAS
from vistas import VISTAS

RAIO=16
JANELA=14

from dispensas import base_local,exigir,distinta,destino,motivo

def preparar(p,d):
    if d['escopo'] not in ('rosto','corpo','figurino completo'):
        exigir(p,d,"escopo_livre")
        return None
    g=d['geometria']
    if g == 'primeira prancha' and d["operacao"]=="nova":
        exigir(p,d,"primeira_prancha")
        return None
    ref=png(ler(p.parent/g['referencia'],g['sha256']))
    if d['vistas'][:5]!=VISTAS or len(g['marcos'])!=5:
        raise ValueError("Exigidas cinco vistas anatômicas em ordem")
    n=len(d['vistas'])
    for i,grupo in enumerate(g['marcos']):
        if not {"topo","base","projecao"} <= set(grupo) or set(grupo)!=set(g['marcos'][0]):
            raise ValueError("Marcos incompletos")
        for x,y in grupo.values():
            if not (type(x)==type(y)==int and i*ref.width/n+JANELA<=x<=(i+1)*ref.width/n-JANELA and JANELA<=y<=ref.height-JANELA):
                raise ValueError("Marco fora da vista")
        if math.dist(grupo['topo'],grupo['base'])<40:
            raise ValueError("Escala de referência insuficiente")
    cinza=ref.convert('L')
    for grupo in g['marcos']:
        if len(set(map(tuple,grupo.values())))!=len(grupo):
            raise ValueError("Marcos coincidentes")
        for x,y in grupo.values():
            rec=cinza.crop((x-JANELA,y-JANELA,x+JANELA,y+JANELA))
            if ImageStat.Stat(rec).stddev[0]<6:
                raise ValueError("Marco sem contraste na referência")
    if not isinstance(g['continuidade'],list) or (not g['continuidade'] and not g.get('justificativa','').strip()):
        raise ValueError("Declare continuidade ou justifique ausência")
    if not g['continuidade']:
        if not motivo(g['justificativa']):
            raise ValueError("Justificativa insuficiente para dispensar continuidade")
        exigir(p,d,"sem_continuidade")
    for teste in g['continuidade']:
        lado=teste.get("lado")
        if lado not in ("esquerdo","direito","bilateral"):
            raise ValueError("Indique o lado anatômico do teste")
        exigidas=VISTAS[:3] if lado=="esquerdo" else VISTAS[2:] if lado=="direito" else VISTAS
        if set(teste["amostras"])-set(exigidas):
            raise ValueError("Vista incompatível com o lado do teste")
        for vista in set(exigidas)-set(teste["amostras"]):
            exigir(p,d,"oclusao_geometrica/"+teste["nome"]+"/"+vista)
        if not teste['nome'].strip() or teste['esperado'] not in ('exposto','coberto'):
            raise ValueError("Defina o atributo e estado esperado")
        if len(teste['amostras'])<2 or teste['ancora'] not in g['marcos'][0]:
            raise ValueError("Faltam vistas ou âncora de continuidade")
        for vista,(x,y,r,b) in teste['amostras'].items():
            i=VISTAS.index(vista)
            if not (all(type(z)==int for z in (x,y,r,b)) and i*ref.width/n<=x<r<=(i+1)*ref.width/n and 0<=y<b<=ref.height and min(r-x,b-y)>=8):
                raise ValueError("Amostra fora da vista")
        for cor in (teste['exposto'],teste['coberto']):
            if len(cor)!=3 or not all(type(c)==int and 0<=c<=255 for c in cor):
                raise ValueError("Cores de controle inválidas")
        if math.dist(teste['exposto'],teste['coberto'])<60:
            raise ValueError("Separação de cores insuficiente")
    if g['continuidade']:
        cobertas={v for t in g['continuidade'] for v in t['amostras']}
        for v in set(VISTAS)-cobertas:
            exigir(p,d,'sem_amostra_geometrica/'+v)
    return ref

def localizar(ref,atual,xy,limites=None):
    x,y=xy
    w=JANELA
    def bloco(im,a,b):
        return im.crop((a-w,b-w,a+w,b+w))
    padrao=bloco(ref,x,y)
    if ImageStat.Stat(padrao).stddev[0]<6:
        raise ValueError("Marco sem contraste em "+str(xy))
    l,r=limites or (0,ref.width)
    candidatos=[]
    for dy in range(max(-RAIO,w-y),min(RAIO,ref.height-w-y)+1):
        for dx in range(max(-RAIO,l+w-x),min(RAIO,r-w-x)+1):
            dif=ImageChops.difference(padrao,bloco(atual,x+dx,y+dy))
            custo=sum(i*q for i,q in enumerate(dif.histogram()) if q)
            candidatos.append((custo,dx*dx+dy*dy,dx,dy))
    if not candidatos:
        raise ValueError("Janela de busca fora da vista")
    soma,_,dx,dy=min(candidatos)
    erro=soma/(4*w*w)
    destino=bloco(atual,x+dx,y+dy)
    sinal=ImageStat.Stat(destino).stddev[0]
    if sinal<4 or sinal<.45*ImageStat.Stat(padrao).stddev[0]:
        raise ValueError("Correspondência incerta: marco apagado em "+str(xy))
    corr=statistics.correlation(padrao.tobytes(),destino.tobytes())
    if corr<.65:
        raise ValueError("Correspondência incerta: padrão divergente em "+str(xy))
    outro=min((z for z in candidatos if (z[2]-dx)**2+(z[3]-dy)**2>=25),default=None)
    if outro and outro[0]<=soma*1.02:
        raise ValueError(f"Correspondência incerta: padrão ambíguo em {xy}, "
                         f"Δ({dx},{dy}) erro {erro:.3f} ou "
                         f"Δ({outro[2]},{outro[3]}) erro {outro[0]/(4*w*w):.3f}")
    return [dx,dy,round(erro,2)]

def estado(im,box,t):
    # Projeção sobre o eixo entre dois padrões RGB específicos da cena.
    p=t['coberto']
    v=[b-a for a,b in zip(p,t['exposto'])]
    den=sum(i*i for i in v)
    rec=im.crop(box)
    total=rec.width*rec.height
    votos=0
    for rgb in rec.convert("RGB").getcolors(total):
        n,c=rgb
        if sum((a-b)*d for a,b,d in zip(c,p,v))>den/2:
            votos+=n
    f=votos/total
    return ('exposto' if f>=.7 else 'coberto' if f<=.3 else 'incerto'),round(f,4)

def comparar(ref,atual,g,colunas=5):
    if ref.size!=atual.size or atual.getexif().get(274,1)!=1 or ref.getexif().get(274,1)!=1:
        raise ValueError("Geometria incompatível")
    erros=[]
    vistas={}
    a,b=ref.convert('L'),atual.convert('L')
    for nome,grupo in zip(VISTAS,g['marcos']):
        i=len(vistas)
        limites=(round(i*ref.width/colunas),round((i+1)*ref.width/colunas))
        mov={}
        for k,xy in grupo.items():
            try:
                mov[k]=localizar(a,b,xy,limites)
            except ValueError as exc:
                erros.append(nome+" · "+k+" · "+str(exc))
                mov[k]=None
        if None in mov.values():
            vistas[nome]=dict(marcos=mov,escala=None,projecao=None)
            continue
        def pos(k):
            return [s+t for s,t in zip(grupo[k],mov[k])]
        escala=math.dist(pos('topo'),pos('base'))/math.dist(grupo['topo'],grupo['base'])
        esquerda=min(grupo,key=lambda k:grupo[k][0])
        direita=max(grupo,key=lambda k:grupo[k][0])
        largura=grupo[direita][0]-grupo[esquerda][0]
        horizontal=None
        if largura>=40:
            horizontal=(pos(direita)[0]-pos(esquerda)[0])/largura
            if abs(horizontal-1)>.030000001:
                erros.append(nome+" · escala horizontal")
        centro=[statistics.median(m[j] for m in mov.values()) for j in (0,1)]
        if abs(escala-1)>.03:
            erros.append(nome+" · escala aparente")
        for k,(x,y,e) in mov.items():
            if e>18 or max(abs(x),abs(y))>=RAIO:
                erros.append(nome+" · correspondência incerta em "+k)
            if math.dist((x,y),centro)>5:
                erros.append(nome+" · deslocamento relativo em "+k)
        if math.hypot(*centro)>6:
            erros.append(nome+" · enquadramento")
        px=(pos('projecao')[0]*colunas/ref.width)-len(vistas)-0.5
        vistas[nome]=dict(escala=round(escala,4),escalaHorizontal=horizontal,marcos=mov,projecao=round(px,4))
    xs=[v['projecao'] for v in vistas.values()]
    if None not in xs and (abs(xs[2])>.08 or any(v-u<.04 for u,v in zip(xs,xs[1:]))):
        erros.append("Rever ordem e projeção das cinco vistas")
    escalas=[v['escala'] for v in vistas.values()]
    if None not in escalas and max(escalas)-min(escalas)>.04:
        erros.append("Escalas divergentes entre vistas")
    rel=[]
    for t in g['continuidade']:
        dados={}
        for nome,box in t['amostras'].items():
            ancora=vistas[nome]['marcos'][t['ancora']]
            if ancora is None:
                erros.append(t["nome"]+" · âncora indisponível em "+nome)
                continue
            dx,dy,_=ancora
            reg=[x+d for x,d in zip(box,[dx,dy]*2)]
            i=VISTAS.index(nome)
            if reg[0]<round(i*atual.width/colunas) or reg[2]>round((i+1)*atual.width/colunas) or reg[1]<0 or reg[3]>atual.height:
                raise ValueError("Amostra deslocada para fora do quadro")
            s,f=estado(atual,reg,t)
            dados[nome]=dict(estado=s,fracao=f,area=reg)
            if s!=t['esperado']:
                erros.append(t['nome']+" · "+nome+" · "+s)
        if len({v['estado'] for v in dados.values()})>1:
            erros.append(t['nome']+" · descontinuidade")
        rel.append(dict(nome=t['nome'],vistas=dados))
    return erros,dict(vistas=vistas,continuidade=rel)

def avaliar(p,d):
    try:
        s=p.parent/d['selecao']
        plano=json.loads(ler(s,d['shaSelecao']))
        destino(s,plano,p,d)
        ref=preparar(s,plano)
        from parecer import conforme
        pareceres=d.get("parecerGeometrico",{})
        if not isinstance(pareceres,dict) or any(not conforme(v) for v in pareceres.values()):
            raise ValueError("Parecer geométrico não conforme ou inválido")
        if ref is None:
            if plano.get('escopo') not in ('cena','detalhe') and plano.get('geometria')=='primeira prancha' and not all(
                conforme(pareceres.get(v)) for v in VISTAS):
                raise ValueError("Primeira prancha exige parecer por vista")
            return [],{}
        atual=png(ler(p.parent/d['imagem'],d['sha256']))
        distinta(ref,atual,local=base_local(s,plano,d,s.parent/plano["geometria"]["referencia"]))
        return comparar(ref,atual,plano['geometria'],len(plano['vistas']))
    except FALHAS+(IndexError,) as e:
        return ['Geometria incompleta: '+str(e)],{}

if __name__=='__main__':
    p=Path(sys.argv[1])
    erros,m=avaliar(p,json.loads(p.read_text()))
    print(json.dumps(dict(alertas=erros,medidas=m),ensure_ascii=False,indent=2))
    sys.exit(2 if erros else 0)
