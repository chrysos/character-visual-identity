VISTAS = ["perfil esquerdo", "três quartos esquerdo", "frente",
          "três quartos direito", "perfil direito"]

def validar(d):
    tipo = d.get("escopo")
    if tipo in ("cena","detalhe"):
        nomes=d.get("vistas")
        if not isinstance(nomes,list) or not nomes or not all(
                isinstance(v,str) and v.strip() and v!="referencia" for v in nomes
        ) or len(set(nomes))!=len(nomes):
            return ["Declare enquadramentos distintos da cena ou detalhe"]
        return []
    if tipo not in ("rosto", "corpo", "figurino completo"):
        return ["Declare escopo da prancha"]
    alvo = VISTAS + (["costas"] if tipo == "figurino completo" else [])
    return [] if d.get("vistas") == alvo else ["Vistas esperadas em ordem: " + ", ".join(alvo)]


def limites(tamanho,vistas,vista):
    w,h=tamanho
    i=vistas.index(vista)
    return round(i*w/len(vistas)),round((i+1)*w/len(vistas)),h

def recorte(box,tamanho,vistas,vista):
    l,r,h=limites(tamanho,vistas,vista)
    if not isinstance(box,list) or len(box)!=4 or any(type(n)!=int for n in box):
        raise ValueError("Recorte inválido · "+vista)
    x,y,w,a=box
    if not (l<=x<x+w<=r and 0<=y<y+a<=h):
        raise ValueError("Recorte fora da vista · "+vista)

    minimo=max(8,min(32,round(min(r-l,h)*0.04)))
    if min(w,a)<minimo:
        raise ValueError(f"Recorte insuficiente · {vista} · mínimo {minimo} px por lado")

def registrar(anteriores,chave,regra,box):
    x,y,w,h=box
    grupo=anteriores.setdefault(chave,[])
    for outra,(a,b,u,v) in grupo:
        inter=max(0,min(x+w,a+u)-max(x,a))*max(0,min(y+h,b+v)-max(y,b))
        if inter>=0.9*(w*h+u*v-inter):
            raise ValueError(f"Recorte reutilizado · {chave} · {outra} / {regra}")
    grupo.append((regra,box))

def ocultacao(s,plano,tipo,chave,vista,nota):
    from dispensas import exigir
    from parecer import justificativa
    codigo=f"oculta_{tipo}/{chave}/{vista}"
    if not justificativa(nota):
        raise ValueError("Justificativa insuficiente · "+codigo)
    exigir(s,plano,codigo)
