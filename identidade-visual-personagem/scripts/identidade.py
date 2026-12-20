"""Vínculo por fase e comparação de marcos anotados, sem reconhecimento automático."""
from pathlib import Path
from math import isfinite
import json,hashlib

from PIL import Image
from vistas import limites,ocultacao

def conferir_pontos(grupos,tamanho,vistas):
    for vista,grupo in grupos.items():
        l,r,h=limites(tamanho,vistas,vista)
        for nome,xy in grupo.items():
            if xy is None:
                continue
            if not (isinstance(xy,list) and len(xy)==2 and
                    all(type(n) in (int,float) and (type(n) is int or isfinite(n)) for n in xy) and
                    l<=xy[0]<r and 0<=xy[1]<h):
                raise ValueError("Marco fora da vista · "+vista+" · "+nome)

def caminho_matriz(p,d):
    root=p.parent
    local=root/"matriz-facial.json"
    if not d.get("matriz"):
        if local.is_file() or d.get("shaMatriz") or d.get("shaFichaMatriz") or any(
                a.get("tipo")=="matriz" for a in d.get("anexos",[])):
            raise ValueError("Matriz omitida · declare o caminho da ficha da fase")
        return None
    path=(root/d["matriz"]).resolve()
    if local.is_file() and local.resolve()!=path:
        raise ValueError("Matrizes conflitantes na fase")
    if not path.is_file():
        raise ValueError("Matriz ausente")
    return path

def matriz(p,d):
    path=caminho_matriz(p,d)
    if path is None:
        if d.get('shaFichaMatriz'):
            raise ValueError('Falta a ficha da matriz')
        return None
    raw=path.read_bytes()
    if hashlib.sha256(raw).hexdigest()!=d.get('shaFichaMatriz'):
        raise ValueError('Hash da ficha da matriz ausente ou divergente')
    m=json.loads(raw)
    src=path.parent/m['arquivo']
    if not src.is_file() or hashlib.sha256(src.read_bytes()).hexdigest()!=m['sha256']:
        raise ValueError('Matriz ausente ou alterada')
    if not m['grupos'] or not m['vistas']: raise ValueError('Matriz incompleta')
    from parecer import ANATOMIA
    grupos=m["grupos"]
    if not isinstance(grupos,list) or not all(isinstance(g,str) and g.strip() for g in grupos) or len(set(grupos))!=len(grupos):
        raise ValueError("Grupos da matriz inválidos ou duplicados")
    faltam=sorted(set(ANATOMIA)-set(grupos))
    if faltam:
        raise ValueError("Cobertura anatômica incompleta na matriz · "+", ".join(faltam))
    if set(m["pontos"])!=set(m["vistas"]) or len(set(m["vistas"]))!=len(m["vistas"]):
        raise ValueError("Vistas da matriz inconsistentes")
    with Image.open(src) as im:
        # Usar a menor coluna, inclusive quando a divisão deixa resto.
        teto=min(im.width//len(m["vistas"]), im.height)/20
        alerta=m.get("alertaPx")
        if type(alerta) not in (int,float) or not (0 < alerta <= teto):
            raise ValueError(f"alertaPx inválido · use número finito positivo até {teto:g} px")
        from duplicatas import conferir_vistas
        conferir_pontos(m["pontos"],im.size,m["vistas"])
        conferir_vistas(im,m["vistas"])
    return m

def selecionar(p,d,m):
    matches=[a for a in d['anexos'] if a.get('tipo')=='matriz']
    if len(matches)!=1 or matches[0]['arquivo']!=d['identidade'] or matches[0]['sha256']!=m['sha256'] or matches[0]['regioes']:
        raise ValueError('Anexar a matriz integral aprovada como identidade, sem atribuir textura')
    if any(a['tipo'] in ('sintetica','geometria') for a in d['anexos']):
        raise ValueError('Não misturar versões faciais com a matriz aprovada')

def revisar_cena(d,m):
    """Parecer visual por enquadramento. faciais valida notas e dispensas."""
    erros=[]
    if d.get("shaMatriz")!=m["sha256"]:
        erros.append("Hash da matriz divergente")
    if d.get("mapaMatriz") or d.get("marcosOcultos"):
        erros.append("Cena ou detalhe sem alinhamento não usa mapaMatriz ou marcosOcultos")
    for vista in d["vistas"]:
        itens=d.get("parecerFacial",{}).get(vista,{})
        faltam=[g for g in m["grupos"] if g not in itens]
        if faltam:
            erros.append("Identidade pendente · "+vista+" · "+", ".join(faltam))
    return erros


def revisar(d,m,s,plano):
    if plano.get("escopo")==d.get("escopo") in ("cena","detalhe"):
        return revisar_cena(d,m)
    errors=[]
    mapa = d.get('mapaMatriz', {})
    pares = [(orig, mapa.get(orig, orig)) for orig in m['vistas']]
    nomes = [v for _,v in pares]
    if d.get('shaMatriz')!=m['sha256'] or len(set(nomes)) != len(nomes) or not set(nomes).issubset(d['vistas']):
        errors.append('Conferir hash da matriz e vistas')
    if not set(d.get("marcosOcultos",{})).issubset(nomes):
        raise ValueError("Vista de marco oculto sem correspondência")
    for orig,v in pares:
        for g in m['grupos']:
            status,note=d.get('parecerFacial',{}).get(v,{}).get(g,['pendente',''])
            if status=="oculta":
                ocultacao(s,plano,"grupo",g,v,note)
                continue
            if status!='conforme' or not note.strip(): errors.append(v+' · '+g+' · '+status)
        ref=m['pontos'][orig]
        got=d.get('pontos',{}).get(v,{})
        keys=[k for k in ref if ref[k] is not None]
        for k,nota in d.get("marcosOcultos",{}).get(v,{}).items():
            if k not in keys or got.get(k) is not None:
                raise ValueError("Marco oculto incompatível · "+v+" · "+k)
            ocultacao(s,plano,"marco",k,v,nota)
            keys.remove(k)
        def ok(x):
            return isinstance(x,list) and len(x)==2 and all(type(t) in (int,float) and isfinite(t) and t>=0 for t in x)
        if len(keys)<3 or not all(ok(got.get(k)) for k in keys):
            errors.append(v+' · marcação incompleta')
            continue
        if any(len({tuple(grupo[k]) for k in keys})<3 for grupo in (got,ref)):
            errors.append(v+" · marcos distintos insuficientes")
            continue
        # Ajuste de semelhança sem espelhar ou deformar o rosto.
        def centro(a): return sum(complex(*a[k]) for k in keys)/len(keys)
        x,y=centro(got),centro(ref)
        a=[complex(*got[k])-x for k in keys]
        b=[complex(*ref[k])-y for k in keys]
        den=sum(abs(t)**2 for t in a)
        if not den: errors.append(v+' · pontos coincidentes'); continue
        scale=sum(t.conjugate()*u for t,u in zip(a,b))/den
        for k,t,u in zip(keys,a,b):
            diff=abs(scale*t-u)
            if not isfinite(diff) or diff>m['alertaPx']:
                errors.append(f'{v} · {k} · desvio {diff:.1f} px')
    return errors
