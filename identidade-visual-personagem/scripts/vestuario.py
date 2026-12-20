"""Audita fontes declaradas. Não interpreta imagens nem acessa a rede."""
import hashlib
import json
import sys
from pathlib import Path
from urllib.parse import urlsplit,parse_qsl,urlencode
from vistas import VISTAS
from dispensas import exigir,motivo


def texto(valor):
    return isinstance(valor,str) and any(c.isalnum() for c in valor)


def origem(fonte,base):
    nome=fonte["origem"].strip()
    url=urlsplit(nome)
    if url.scheme:
        if url.scheme.lower() not in ("https","http") or not url.hostname:
            raise ValueError("URL inválida")
        params=sorted((k,v) for k,v in parse_qsl(url.query,keep_blank_values=True)
                      if not k.lower().startswith("utm_") and k.lower() not in ("fbclid","gclid"))
        port=url.port
        if port=={"https":443,"http":80}[url.scheme]:
            port=None
        return ("web",url.hostname,port,url.path or "/",urlencode(params))
    path=(base/nome).resolve(strict=True)
    if not path.is_file():
        raise ValueError("Não é arquivo")
    return ("local",hashlib.sha256(path.read_bytes()).hexdigest())


def conferir(dados,base=Path("."),exigidas=(),relatorio=None):
    if not isinstance(dados,dict) or not texto(dados.get("fase")):
        return ["Informe fase e variante do figurino"]
    fontes,pecas=dados.get("fontes"),dados.get("pecas")
    if not isinstance(fontes,dict) or not isinstance(pecas,list) or not pecas:
        return ["Informe fontes e peças do figurino"]
    erros,grupos,origens=[],{},{}
    locais=[]
    for chave,fonte in fontes.items():
        if not texto(chave) or not isinstance(fonte,dict) or not all(
            texto(fonte.get(k)) for k in ("grupo","origem","localizador","limite")
        ) or fonte.get("inspecionada") is not True:
            erros.append(f"Fonte incompleta ou não inspecionada: {chave}")
            continue
        grupo=fonte["grupo"].strip().casefold()
        try:
            identidade=origem(fonte,base)
        except (OSError,ValueError,RuntimeError) as exc:
            erros.append(f"Fonte {chave} indisponível: {exc}")
            continue
        if origens.setdefault(identidade,grupo)!=grupo:
            erros.append(f"Mesma origem declarada em grupos distintos: {chave}")
            continue
        if identidade[0]=="local" and identidade[1]!=fonte.get("sha256"):
            erros.append(f"Fonte {chave}: SHA-256 ausente ou divergente")
            continue
        if identidade[0]=="local":
            from duplicatas import amostra,semelhantes
            from PIL import Image,UnidentifiedImageError
            try:
                with Image.open(base/fonte["origem"].strip()) as im:
                    atual=amostra(im)
            except UnidentifiedImageError:
                if Path(fonte["origem"]).suffix.lower() in (".png",".jpg",".jpeg",".webp"):
                    erros.append(f"Fonte visual ilegível: {chave}")
                    continue
            else:
                if any(g!=grupo and semelhantes(a,atual) for g,a in locais):
                    erros.append(f"Mesma origem visual em grupos distintos: {chave}")
                    continue
                locais.append((grupo,atual))
        grupos[chave]=grupo
    for p in pecas:
        if not isinstance(p,dict) or not texto(p.get("nome")) or not texto(p.get("decisoes")):
            erros.append("Peça sem nome ou decisões")
            continue
        nome=p["nome"]
        vistas,itens=p.get("vistas"),p.get("observacoes")
        if not isinstance(vistas,list) or not vistas or not all(map(texto,vistas)) or not isinstance(itens,list):
            erros.append(f"{nome}: faltam vistas ou observações")
            continue
        assim=p.get("assimetrica")
        if type(assim) is not bool:
            erros.append(f"{nome}: classifique assimetrica")
        if assim and (not texto(p.get("variante")) or set(vistas)-set(VISTAS+["costas"])):
            erros.append(f"{nome}: especifique variante e lado anatômico")
        ocultas=p.get("ocultas",{})
        if not isinstance(ocultas,dict) or any(not texto(n) or not motivo(m) for n,m in ocultas.items()) or set(ocultas)&set(vistas):
            erros.append(f"{nome}: oclusões inconsistentes")
            ocultas={}
        faltam=set(exigidas)-set(vistas)-set(ocultas)
        for v in sorted(faltam):
            erros.append(f"{nome}: vista da seleção omitida · {v}")
        cobertura={v:set() for v in vistas}
        for item in itens:
            if not isinstance(item,dict) or not all(texto(item.get(k)) for k in ("fonte","vista","detalhe")) or item["fonte"] not in grupos:
                erros.append(f"{nome}: evidência inválida")
                continue
            if item.get("direta") is not True or item["vista"] not in cobertura:
                continue
            if (assim or p.get("variante")) and item.get("variante")!=p.get("variante"):
                continue
            cobertura[item["vista"]].add(grupos[item["fonte"]])
        alvo=set(exigidas) if exigidas else set(vistas)
        usadas=set().union(*(cobertura.get(v,set()) for v in alvo))
        if len(usadas)<2:
            erros.append(f"{nome}: menos de duas origens independentes")
        for vista,lista in cobertura.items():
            if not lista:
                erros.append(f"{nome}: falta vista {vista}")
        if relatorio is not None:
            relatorio.append(dict(peca=nome,grupos={v:sorted(g) for v,g in cobertura.items()},
                                   fonte_unica=[v for v,g in cobertura.items() if len(g)==1],
                                   omitidas=sorted(faltam),ocultas=ocultas))
    return erros


def arquivo(path,exigidas=(),sha=None,relatorio=None):
    try:
        raw=path.read_bytes()
        erros=conferir(json.loads(raw),path.parent,exigidas,relatorio)
        if sha=="":
            erros.append("SHA-256 da ficha de vestuário ausente")
        elif sha is not None and hashlib.sha256(raw).hexdigest()!=sha:
            erros.append("SHA-256 da ficha de vestuário divergente")
        return erros
    except (OSError,ValueError) as exc:
        return [f"Falha na ficha de vestuário: {exc}"]


def selecao(base,d,relatorio=None):
    if not d.get("escopo"):
        return ["Declare escopo antes de validar a cobertura"]
    valor=d.get("vestuario")
    if texto(valor):
        exigidas=d.get("vistas",[]) if d.get("escopo") in ("rosto","corpo","figurino completo") else []
        if not isinstance(exigidas,list) or not all(map(texto,exigidas)):
            return ["Vistas inválidas"]
        from vistas import validar
        rel=[] if relatorio is None else relatorio
        erros=validar(d)+arquivo(base/valor,exigidas,d.get("shaVestuario") or "",rel)
        for peca in rel:
            for vista in peca["ocultas"]:
                try:
                    exigir(base/"selecao.json",d,"oculta/"+peca["peca"]+"/"+vista)
                except (OSError,ValueError,KeyError,TypeError,AttributeError) as exc:
                    erros.append(str(exc))
        return erros
    if isinstance(valor,dict) and set(valor)=={"sem_referencia"} and texto(valor["sem_referencia"]):
        if d.get("escopo")=="figurino completo":
            return ["Figurino completo exige ficha de vestuário"]
        if not motivo(valor["sem_referencia"]):
            return ["Justificativa insuficiente para dispensar traje"]
        try:
            exigir(base/"selecao.json",d,"sem_referencia")
        except (OSError,ValueError,KeyError,TypeError,AttributeError) as exc:
            return [str(exc)]
        return []
    return ["Declare vestuario na seleção ou justifique a ausência de traje de referência"]


def revisar(p,d):
    from preservacao import ler,FALHAS
    rel=[]
    try:
        s=p.parent/d["selecao"]
        return selecao(s.parent,json.loads(ler(s,d["shaSelecao"])),rel),rel
    except FALHAS as exc:
        return ["Curadoria incompleta: "+str(exc)],rel


if __name__=="__main__":
    rel=[]
    if len(sys.argv)==3 and sys.argv[1]=="--selecao":
        p=Path(sys.argv[2])
        erros=selecao(p.parent,json.loads(p.read_text()),rel)
    else:
        erros=arquivo(Path(sys.argv[1]),relatorio=rel) if len(sys.argv)==2 else ["Informe o arquivo de vestuário"]
    print(json.dumps(dict(erros=erros,cobertura=rel),ensure_ascii=False,indent=2))
    sys.exit(2 if erros else 0)
