"""Preservação estrita de PNG RGB/RGBA 8 bits. Coordenadas em pixels."""
from parecer import justificativa
import hashlib
import json
from pathlib import Path
import sys


def ler(path, sha):
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != sha:
        raise ValueError(f"Hash divergente em {path.name}")
    return raw


def png(raw):
    from PIL import Image
    from io import BytesIO
    im = Image.open(BytesIO(raw))
    if im.format != "PNG" or raw[24] != 8 or im.mode not in ("RGB","RGBA") or im.n_frames != 1:
        raise ValueError("Use PNG estático RGB ou RGBA de 8 bits")
    im.load()
    return im


def preparar(p, d):
    if d.get("operacao") == "nova" and not d.get("correcao"):
        return None
    if d.get("operacao") != "local":
        raise ValueError("Declare operacao nova ou local")
    c = d["correcao"]
    if not c["alvo"].strip():
        raise ValueError("Descreva a alteração autorizada")
    base = png(ler(p.parent / c["base"], c["shaBase"]))
    box = c["area"]
    if not isinstance(box,list) or len(box)!=4 or any(type(x)!=int for x in box):
        raise ValueError("Área inválida")
    x,y,r,b = box
    if not (0 <= x < r <= base.width and 0 <= y < b <= base.height) or box == [0,0,*base.size]:
        raise ValueError("Área vazia, externa ou integral")
    if (r-x)*(b-y)>base.width*base.height/2:
        raise ValueError("Correção local ocupa mais de metade da imagem")
    if d.get("escopo") in ("rosto","corpo","figurino completo"):
        n=len(d["vistas"])
        if not any(round(i*base.width/n)<=x<r<=round((i+1)*base.width/n) for i in range(n)):
            raise ValueError("Correção local abrange múltiplas vistas")
    return base, box


def atributos(s,plano):
    fixos=plano.get("preservar")
    if not isinstance(fixos,dict) or any(
        not isinstance(v,str) or not v.strip() or not k.strip() for k,v in fixos.items()
    ):
        raise ValueError("Atributos fixados ausentes ou inválidos")
    if not fixos:
        from dispensas import exigir
        from identidade import caminho_matriz
        if (plano.get("operacao")!="nova" or plano.get("geometria")!="primeira prancha"
                or plano.get("escopo") not in ("rosto","corpo","figurino completo")
                or plano.get("recorrencias") or plano.get("correcao")
                or caminho_matriz(s,plano) is not None):
            raise ValueError("Atributos vazios somente na primeira prancha sem matriz")
        exigir(s,plano,"primeira_prancha")
    return fixos

def conferir(p,d):
    s = p.parent / d["selecao"]
    plano = json.loads(ler(s,d["shaSelecao"]))
    fixos=atributos(s,plano)
    if not fixos and (d.get("preservados")!={} or d.get("tipo")!="bruta"):
        raise ValueError("Primeira prancha sem atributos exige preservados vazio e imagem bruta")
    erros = []
    if any(plano.get(k) != d.get(k) for k in ("escopo","vistas")):
        erros.append("Escopo ou vistas divergentes da seleção")
    for k,v in fixos.items():
        item = d.get("preservados",{}).get(k)
        if not (isinstance(item,list) and len(item)==3 and item[:2]==[v,"conforme"] and justificativa(item[2])):
            erros.append("Atributo pendente ou divergente: "+k)
    local = preparar(s,plano)
    if local is None:
        if d["tipo"] == "retocada":
            erros.append("Retoque exige plano local")
        return erros, {}
    from PIL import ImageChops
    base, box = local
    atual = png(ler(p.parent/d["imagem"],d["sha256"]))
    if d["tipo"] != "retocada" or d["shaOriginal"] != plano["correcao"]["shaBase"]:
        erros.append("Proveniência incompatível com a base fixada")
    if base.size != atual.size or base.mode != atual.mode:
        raise ValueError("Dimensões ou canais divergentes")
    for campo in ("icc_profile","gamma","srgb","chromaticity","transparency"):
        if base.info.get(campo) != atual.info.get(campo):
            erros.append("Metadado de cor alterado: "+campo)
    if base.getexif().get(274,1) != atual.getexif().get(274,1):
        erros.append("Orientação alterada")
    canais = ImageChops.difference(base,atual).split()
    delta = canais[0]
    for canal in canais[1:]:
        delta = ImageChops.lighter(delta,canal)
    total = delta.histogram()
    dentro = delta.crop(tuple(box)).histogram()
    fora = [a-b for a,b in zip(total,dentro)]
    n = base.width*base.height-(box[2]-box[0])*(box[3]-box[1])
    stats = dict(area=box,internos_alterados=sum(dentro[1:]),externos=n,
                 externos_alterados=sum(fora[1:]),externos_acima_de_10=sum(fora[11:]),
                 maior_diferenca_externa=max(i for i,q in enumerate(fora) if q))
    if stats["externos_alterados"]:
        erros.append("Alteração fora da área autorizada")
        if stats["externos_alterados"]>n/2:
            from duplicatas import amostra,semelhantes
            if semelhantes(amostra(base),amostra(atual)):
                erros.append("Autocomparação: provável cópia redimensionada ou reamostrada")
    if not stats["internos_alterados"]:
        erros.append("Nenhuma alteração no alvo")
    return erros,stats


FALHAS = (OSError,ValueError,KeyError,AttributeError,TypeError,ImportError)

def avaliar(p,d):
    try:
        return conferir(p,d)
    except FALHAS as exc:
        return ["Conferência incompleta: "+str(exc)],{}


if __name__=="__main__":
    p=Path(sys.argv[1])
    erros,stats=avaliar(p,json.loads(p.read_text()))
    print(json.dumps(dict(erros=erros,medidas=stats),ensure_ascii=False,indent=2))
    sys.exit(2 if erros else 0)
