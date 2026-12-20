"""Comparação regional de PNGs alinhados, sem modificar as imagens."""
import json
import math
import statistics
import sys
from pathlib import Path
from preservacao import ler, png, FALHAS

LIMIARES = dict(luz=2, cor=2, saturacao=2, contraste=15, textura=20)


from dispensas import base_local,exigir,distinta,destino,motivo

def cobertura(im,d):
    from PIL import ImageStat
    from vistas import validar
    f=d["fotografia"]
    mapa=f.get("materiais",{})
    if not isinstance(mapa,dict) or set(mapa)!=set(f["regioes"]):
        raise ValueError("Identifique o material de cada região, inclusive fundo")
    if validar(d):
        raise ValueError("Vistas incompatíveis com o escopo")
    prancha=d["escopo"] in ("rosto","corpo","figurino completo")
    vistas=d["vistas"] if prancha else ["enquadramento"]
    amostras=[{} for _ in vistas]
    for nome,box in f["regioes"].items():
        classe=mapa[nome]
        if classe=="fundo":
            continue
        if classe not in ("pele","cabelo","tecido","olhos","acessório","pelos","outro"):
            raise ValueError("Material desconhecido: "+nome)
        x,y,r,b=box
        col=next((i for i in range(len(vistas)) if
            round(i*im.width/len(vistas))<=x<r<=round((i+1)*im.width/len(vistas))),None)
        if col is None:
            raise ValueError("Amostra cruza vistas: "+nome)
        rec=srgb(im.crop(tuple(box)))
        if prancha and ImageStat.Stat(rec.convert("L")).stddev[0]<2:
            raise ValueError("Amostra uniforme demais para ancorar o sujeito: "+nome)
        for l,t,u,v in amostras[col].values():
            if x<u and y<v and r>l and b>t:
                raise ValueError("Amostras sobrepostas: "+nome)
        amostras[col][nome]=box
    for vista,grupo in zip(vistas,amostras):
        if not grupo or (prancha and len({mapa[k] for k in grupo})<2):
            raise ValueError("Cobertura insuficiente do sujeito: "+vista)


def preparar(p,d):
    f=d["fotografia"]
    if not isinstance(f,dict):
        raise ValueError("Declare fotografia")
    if set(f)=={"sem_par"} and isinstance(f["sem_par"],str) and f["sem_par"].strip():
        if d["operacao"]!="nova":
            raise ValueError("Correção local exige comparação fotográfica")
        if not motivo(f["sem_par"]):
            raise ValueError("Justifique a falta de referência fotográfica")
        exigir(p,d,"sem_par")
        return None
    im=png(ler(p.parent/f["referencia"],f["sha256"]))
    if im.getexif().get(274,1)!=1:
        raise ValueError("Use orientação normal")
    if f["alinhada"] is not True:
        raise ValueError("Confirme pose, escala e regiões correspondentes")
    if not isinstance(f["regioes"],dict) or not f["regioes"]:
        raise ValueError("Regiões ausentes")
    for nome,box in f["regioes"].items():
        if not nome.strip() or not isinstance(box,list) or len(box)!=4 or any(type(i)!=int for i in box):
            raise ValueError("Região inválida")
        x,y,r,b=box
        if x<0 or y<0 or r>im.width or b>im.height or min(r-x,b-y)<8:
            raise ValueError("Região fora da imagem ou menor que 8 px")
        if d["operacao"]=="local":
            l,t,u,v=d["correcao"]["area"]
            if x<u and y<v and r>l and b>t:
                raise ValueError("Amostra invade a correção autorizada")
    cobertura(im,d)
    return im


def srgb(im):
    from PIL import ImageCms
    from io import BytesIO
    if im.convert("RGBA").getchannel("A").getextrema()!=(255,255):
        raise ValueError("Região com transparência")
    icc=im.info.get("icc_profile")
    if icc:
        try:
            return ImageCms.profileToProfile(im.convert("RGB"),ImageCms.ImageCmsProfile(BytesIO(icc)),ImageCms.createProfile("sRGB"),outputMode="RGB")
        except ImageCms.PyCMSError as e:
            raise ValueError("Perfil ICC inválido") from e
    if abs(im.info.get("gamma",0.45455)-0.45455)>0.001:
        raise ValueError("Gama incompatível com sRGB")
    return im.convert("RGB")


def medir(im):
    from PIL import ImageCms,ImageStat
    im=srgb(im)
    lab=ImageCms.profileToProfile(im,ImageCms.createProfile("sRGB"),ImageCms.createProfile("LAB"),outputMode="LAB")
    l=lab.getchannel("L")
    # Pillow guarda os canais a e b com sinal no buffer de LAB.
    raw=lab.tobytes()
    w=im.width
    y=im.convert('L').tobytes()
    alta=statistics.fmean(abs(4*y[i]-y[i-1]-y[i+1]-y[i-w]-y[i+w])/4
        for i in range(w+1,len(y)-w-1) if 0<i%w<w-1)
    return dict(luz=ImageStat.Stat(l).mean[0]*100/255,
        a=eixo_bytes(raw[1::3]), b=eixo_bytes(raw[2::3]),
        saturacao=ImageStat.Stat(im.convert('HSV')).mean[1]*100/255,
        contraste=ImageStat.Stat(l).stddev[0]*100/255,textura=alta)


def eixo_bytes(raw):
    return statistics.fmean(i if i<128 else i-256 for i in raw)


def comparar(ref,atual,regioes):
    if ref.size!=atual.size or atual.getexif().get(274,1)!=1:
        raise ValueError("Geometria incompatível")
    linhas={}
    for nome,box in regioes.items():
        a,b=[medir(im.crop(tuple(box))) for im in (ref,atual)]
        delta={k:b[k]-a[k] for k in ("luz","saturacao")}
        delta["cor"]=math.hypot(b["a"]-a["a"],b["b"]-a["b"])
        for k in ("contraste","textura"):
            delta[k]=100*(b[k]-a[k])/max(1,a[k])
        alertas=[k for k,v in delta.items() if abs(v)>=LIMIARES[k]]
        linhas[nome]=dict(base=a,atual=b,delta=delta,alertas=alertas)
    return linhas


def avaliar(p,d):
    try:
        s=p.parent/d["selecao"]
        plano=json.loads(ler(s,d["shaSelecao"]))
        destino(s,plano,p,d)
        ref=preparar(s,plano)
        from parecer import conforme
        if d.get("parecerFotografico") is not None and not conforme(d["parecerFotografico"]):
            raise ValueError("Parecer fotográfico não conforme ou inválido")
        if plano["operacao"]!="local" and d.get("parecerArea") is not None and not conforme(d["parecerArea"]):
            raise ValueError("Parecer de área inválido ou negativo")
        if ref is None:
            if d.get("tipo")!="bruta" or not conforme(d.get("parecerFotografico")):
                raise ValueError("Falta parecer fotográfico manual para nova captura")
            return [],{"sem_par":plano["fotografia"]["sem_par"]}
        im=png(ler(p.parent/d["imagem"],d["sha256"]))
        distinta(ref,im,local=base_local(s,plano,d,s.parent/plano["fotografia"]["referencia"]))
        linhas=comparar(ref,im,plano["fotografia"]["regioes"])
        erros=[]
        for nome,linha in linhas.items():
            fundo=plano["fotografia"]["materiais"][nome]=="fundo"
            linha["informativo"]=fundo and not any(
                chave.casefold().strip()=="fundo" for chave in plano.get("preservar",{}))
            if linha["alertas"] and not linha["informativo"]:
                erros.append(nome+" · "+", ".join(linha["alertas"]))
        try:
            cobertura(im,plano)
        except ValueError as exc:
            erros.append(str(exc))
        if plano["operacao"]=="local" and not conforme(d.get("parecerArea")):
            erros.append("Falta inspeção conforme da área corrigida")
        return erros,linhas
    except FALHAS as e:
        return ["Controle fotográfico incompleto: "+str(e)],{}


if __name__=="__main__":
    p=Path(sys.argv[1])
    erros,medidas=avaliar(p,json.loads(p.read_text()))
    print(json.dumps(dict(alertas=erros,medidas=medidas),ensure_ascii=False,indent=2))
    sys.exit(2 if erros else 0)
