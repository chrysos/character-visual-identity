"""Triagem de cópias visuais. Não classifica pose nem identidade."""
from PIL import Image, ImageChops, ImageStat, ImageOps
from vistas import limites


def amostra(im):
    im=ImageOps.exif_transpose(im)
    if im.mode not in ("RGB","RGBA"):
        im=im.convert("RGBA")
    return (im.resize((96,96),Image.Resampling.LANCZOS).convert("RGBA"),
            im.resize((256,256),Image.Resampling.LANCZOS).convert("RGBA"))


def copia_tonal(a,b):
    """Mesma grade RGBA, com uma curva global de brilho comum aos canais RGB."""
    if a.size!=b.size or ImageChops.difference(a.getchannel("A"),b.getchannel("A")).getbbox():
        return False
    curva={}
    estrutura=False
    for canal in "RGB":
        origem,saida=a.getchannel(canal),b.getchannel(canal)
        # Uma função de 8 bits admite no máximo 256 pares (entrada, saída).
        pares=Image.merge("LA",(origem,saida)).getcolors(256)
        if not pares:
            return False
        # Tons planos, mesmo coloridos, não demonstram estrutura espacial.
        if len({y for _,(_,y) in pares})>1:
            estrutura=True
        for _,(x,y) in pares:
            if curva.setdefault(x,y)!=y:
                return False
    valores=[curva[x] for x in sorted(curva)]
    return estrutura and valores==sorted(valores)


def proximas(a,b):
    delta=ImageChops.difference(a,b)
    if max(ImageStat.Stat(delta).mean)>2.5:
        return False
    return all(sum(c.histogram()[15:])<=0.01*c.width*c.height for c in delta.split())


def detalhe(a,b):
    # Comparar variação espacial, sem confundir tom médio com origem.
    from PIL import ImageFilter
    def residual(im):
        return ImageChops.subtract(im,im.filter(ImageFilter.BoxBlur(2)),offset=128)
    x,y=residual(a),residual(b)
    energia=sum(ImageStat.Stat(x).var)+sum(ImageStat.Stat(y).var)
    if energia<0.01:
        return not any(c.getbbox() for c in ImageChops.difference(a,b).split())
    erro=ImageStat.Stat(ImageChops.difference(x,y))
    return sum(r*r for r in erro.rms)<=0.45*energia


def semelhantes(a,b):
    if proximas(a[0],b[0]):
        if detalhe(a[1],b[1]):
            return True
        if max(ImageStat.Stat(a[0]).var)>0.05 and detalhe(a[0],b[0]):
            return True
    if any(max(ImageStat.Stat(im[1]).var)<0.01 for im in (a,b)):
        return False
    # Procurar pequenos deslocamentos no miolo, sem usar bordas circulares.
    for alvo in (b,tuple(ImageOps.mirror(im) for im in b)):
        if max(ImageStat.Stat(ImageChops.difference(a[0],alvo[0])).mean)>12:
            continue
        x=a[1].crop((4,4,252,252))
        for dx,dy in DESLOCAMENTOS:
            y=alvo[1].crop((4+dx,4+dy,252+dx,252+dy))
            if proximas(x,y) and detalhe(x,y):
                return True
    return False


DESLOCAMENTOS=sorted(((i,j) for i in range(-3,4) for j in range(-3,4)),
                     key=lambda par:sum(abs(n) for n in par))


def conferir_vistas(im,vistas):
    anteriores=[]
    for vista in vistas:
        l,r,h=limites(im.size,vistas,vista)
        if l>=r:
            raise ValueError("Coluna vazia · "+vista)
        atual=amostra(im.crop((l,0,r,h)))
        if max(ImageStat.Stat(atual[1].convert("RGB")).var)<0.01:
            raise ValueError("Vista uniforme sem estrutura · "+vista)
        for nome,outro in anteriores:
            if semelhantes(atual,outro):
                raise ValueError(f"Vistas duplicadas ou quase idênticas · {nome} / {vista}")
        anteriores.append((vista,atual))


def conferir_fontes(arquivos):
    anteriores=[]
    for path in arquivos:
        with Image.open(path) as im:
            atual=amostra(im)
        for nome,outro in anteriores:
            if semelhantes(atual,outro):
                raise ValueError(f"Referências duplicadas ou redimensionadas · {nome} / {path.name}")
        anteriores.append((path.name,atual))
