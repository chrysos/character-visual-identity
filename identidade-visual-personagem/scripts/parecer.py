"""Validação formal dos pareceres. A avaliação visual é humana."""
import re

def justificativa(texto):
    if not isinstance(texto,str):
        return False
    palavras=re.findall(r"[^\W\d_]+",texto.casefold())
    letras="".join(palavras)
    return len(set(palavras))>=2 and len(letras)>=10 and len(set(letras))>=4

def conforme(item):
    return (isinstance(item,list) and len(item)==2 and item[0]=="conforme"
            and justificativa(item[1]))

ANATOMIA=("olhos","pálpebras","nariz","boca","contorno","assimetrias",
          "implantação","orelhas","pescoço")

def faciais(d,s,plano):
    from vistas import ocultacao
    erros=[]
    from vistas import VISTAS
    livre=d.get("escopo") in ("cena","detalhe")
    for vista in (d["vistas"] if livre else VISTAS):
        itens=d.get("parecerFacial",{}).get(vista,{})
        faltam=[g for g in ANATOMIA if g not in itens]
        if faltam:
            erros.append("Anatomia pendente · "+vista+" · "+", ".join(faltam))
        if livre and not any(conforme(itens.get(g)) for g in ANATOMIA):
            erros.append("Sem evidência anatômica visível · "+vista)
    for vista,grupo in d.get("parecerFacial",{}).items():
        if vista not in d["vistas"]:
            raise ValueError("Vista facial desconhecida · "+vista)
        for nome,item in grupo.items():
            if isinstance(item,list) and len(item)==2 and item[0]=="oculta":
                ocultacao(s,plano,"grupo",nome,vista,item[1])
            elif not conforme(item):
                erros.append("Parecer facial inválido ou negativo · "+vista+" · "+nome)
    return erros
