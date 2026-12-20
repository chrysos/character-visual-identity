"""Exceções editoriais vinculadas ao plano. Não autentica o revisor."""
import json,hashlib
from pathlib import Path
from preservacao import ler

from parecer import justificativa as motivo

def chave(plano):
    conteudo={k:v for k,v in plano.items() if k!="dispensas"}
    return hashlib.sha256(json.dumps(conteudo,sort_keys=True,ensure_ascii=False,
                                     separators=(",",":"),allow_nan=False).encode()).hexdigest()

def exigir(p,plano,codigo):
    link=plano.get("dispensas")
    if not isinstance(link,dict) or not link.get("arquivo") or not link.get("sha256"):
        raise ValueError("Dispensa sem registro: "+codigo)
    registro=json.loads(ler(p.parent/link["arquivo"],link["sha256"]))
    if not all(isinstance(plano.get(k),str) and plano[k].strip() for k in ("fase","destino")):
        raise ValueError("Dispensa exige fase e destino")
    if registro.get("plano")!=chave(plano):
        raise ValueError("Dispensa de outro plano")
    item=registro.get("decisoes",{}).get(codigo)
    if not isinstance(item,dict) or item.get("estado")!="aprovada" or not motivo(item.get("motivo")):
        raise ValueError("Dispensa sem aprovação específica: "+codigo)
    if not isinstance(item.get("evidencia"),str) or not item["evidencia"].strip():
        raise ValueError("Dispensa sem evidência: "+codigo)
    origem=(p.parent/link["arquivo"]).parent/item["evidencia"]
    if not origem.is_file() or not ler(origem,item["shaEvidencia"]).strip():
        raise ValueError("Evidência indisponível: "+codigo)

def destino(s,plano,p,d):
    if plano.get("dispensas") or plano.get("destino"):
        if not plano.get("destino") or (s.parent/plano["destino"]).resolve()!=(p.parent/d["imagem"]).resolve():
            raise ValueError("Candidata diferente do destino registrado")

def base_local(s,plano,d,fonte,bases=None):
    from historico import anteriores
    c=plano.get("correcao") or {}
    if (plano.get("operacao")!="local" or d.get("tipo")!="retocada"
            or d.get("shaOriginal")!=c.get("shaBase") or not c.get("base")):
        return False
    if bases is None:
        bases=anteriores(s,plano)
    return fonte.resolve() in bases or (s.parent/c["base"]).resolve()==fonte.resolve()


def distinta(ref,atual,*,local=False):
    from PIL import ImageChops
    from duplicatas import amostra,semelhantes,copia_tonal
    if ref.size==atual.size:
        a,b=ref.convert("RGBA"),atual.convert("RGBA")
        delta=ImageChops.difference(a,b)
        canais=delta.split()
        if not any(c.getbbox() for c in canais):
            raise ValueError("Autocomparação: pixels idênticos à referência")
        if local:
            # A preservação exige mudança no alvo e zero alteração externa.
            return
        if copia_tonal(a,b):
            raise ValueError("Autocomparação: cópia com transformação global de luminosidade")
        if all(c.histogram()[0]>=0.999*c.width*c.height for c in canais):
            raise ValueError("Autocomparação: referência quase intacta")
    if semelhantes(amostra(ref),amostra(atual)):
        raise ValueError("Autocomparação: provável cópia redimensionada ou reamostrada")

def comparar_arquivos(ref,atual,*,local=False):
    from PIL import Image,UnidentifiedImageError
    try:
        with Image.open(ref) as a, Image.open(atual) as b:
            distinta(a,b,local=local)
    except UnidentifiedImageError as exc:
        raise ValueError("Referência visual ilegível: "+str(ref)) from exc

if __name__=="__main__":
    import sys
    print(chave(json.loads(Path(sys.argv[1]).read_text())))
