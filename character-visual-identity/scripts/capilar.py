"""Triagem de cor e registro de inspeção por vista. Não classifica perucas."""
import hashlib
import json
from pathlib import Path
from statistics import median
import sys
from PIL import Image
from vistas import limites
from trama import diagnostico

ITENS = ('raiz', 'mechas', 'pontas', 'volume', 'cor', 'repeticao', 'orientacao', 'intervalos')


def medir(im, caixa, loiro, limites_x):
    if not isinstance(caixa, list) or len(caixa) != 4 or any(type(x) != int for x in caixa):
        raise ValueError("Caixa capilar inválida")
    x, y, w, h = caixa
    if not (limites_x[0] <= x < x+w <= limites_x[1] and 0 <= y < y+h <= im.height):
        raise ValueError("Amostra capilar fora da vista")
    if not loiro:
        return None
    rgb = im.crop((x,y,x+w,y+h)).convert("RGB")
    pixels = rgb.load()
    valores = []
    for i in range(w):
        for j in range(h):
            r,g,b = pixels[i,j]
            if 105 < r < 249 and r > g > b and r-b > 18:
                valores.append(r-g)
    if len(valores) < 30:
        raise ValueError("Amostra insuficiente para triagem de loiro")
    return median(valores)


def comparar(referencias, amostras, loiro):
    erros = []
    for vista, valores in amostras.items():
        if valores and valores["repeticao"] >= 0.90:
            erros.append(f"{vista}: repetição quase exata entre blocos distantes")
    cores = [r["contraste"] for r in referencias if r]
    medidas = [a["contraste"] for a in amostras.values() if a]
    if loiro and len(cores)>=2 and len(medidas)>=3 and median(medidas)<min(cores):
        erros.append(f"Rever uniformidade do contraste entre mechas: mediana {median(medidas):.3f}, fotos {cores}")
    return erros


def conferir(base, plano, dados, relatorio=None):
    if not isinstance(plano, dict) or not isinstance(dados, dict):
        raise ValueError("Falta plano ou parecer capilar")
    loiro = plano["modo"] == "loiro natural"
    if not loiro and plano["modo"] != "visual":
        raise ValueError("Modo capilar inválido")
    refs, amostras, observacoes = [], {}, set()
    hashes, fontes, cores = set(), set(), []
    for ref in plano["fotos"]:
        path = base / ref["arquivo"]
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        if digest != ref["sha256"] or digest == dados["sha256"]:
            raise ValueError("Referência alterada ou autocomparação capilar")
        hashes.add(digest)
        fontes.add(ref["origem"].strip())
        with Image.open(path) as im:
            cores.append(medir(im, ref["caixa"], loiro, (0,im.width)))
            refs.append(diagnostico(im, ref["caixa"]))
    if min(len(hashes), len(fontes)) < 2 or "" in fontes:
        raise ValueError("Exige duas fotos de origens distintas")
    erros = []
    vistas = dados["vistas"]
    notas = dados["capilar"]
    if not vistas or set(notas) != set(vistas):
        raise ValueError("Cobertura de cabelo incompleta")
    path = base / dados["imagem"]
    if hashlib.sha256(path.read_bytes()).hexdigest() != dados["sha256"]:
        raise ValueError("Imagem capilar alterada")
    with Image.open(path) as im:
        for v in vistas:
            obs = notas[v]
            valor = medir(im, obs["caixa"], loiro, limites(im.size,vistas,v))
            if loiro and valor > max(cores)+10:
                erros.append(f"{v}: excesso de vermelho relativo ao verde ({valor}, referências {cores})")
            amostras[v] = diagnostico(im, obs["caixa"])
            if amostras[v] is None or None in amostras[v].values():
                motivo = obs.get("limite")
                if not isinstance(motivo,str) or len(motivo.strip()) < 20:
                    erros.append(f"{v}: sem textura mensurável, documente limite e comparação visual")
            for k in ITENS:
                status, nota = obs[k]
                if status != "conforme" or not isinstance(nota,str) or len(nota.strip()) < 10:
                    erros.append(f"{v}: rever {k}")
            assinatura = tuple(" ".join(obs[k][1].casefold().split()) for k in ITENS[-3:])
            if assinatura in observacoes:
                erros.append(f"{v}: parecer de textura repetido entre vistas")
            observacoes.add(assinatura)
    erros.extend(comparar(refs, amostras, loiro))
    if relatorio is not None:
        relatorio.update(fotos=refs,vistas=amostras)
    return erros


def validar(base, plano, dados, relatorio=None):
    try:
        return conferir(base, plano, dados, relatorio)
    except (OSError, KeyError, ValueError, TypeError, AttributeError, IndexError) as exc:
        return ["Revisão capilar inválida: " + str(exc)]


if __name__ == "__main__":
    p = Path(sys.argv[1])
    d = json.loads(p.read_text())
    relatorio = {}
    erros = validar(p.parent, d.get('planoCapilar'), d, relatorio)
    print(json.dumps(relatorio,ensure_ascii=False,indent=2))
    print(erros or "Inspeção capilar registrada")
    sys.exit(2 if erros else 0)
