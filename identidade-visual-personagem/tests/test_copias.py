import random,sys,unittest
from pathlib import Path
from PIL import Image,ImageOps
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from duplicatas import amostra,semelhantes
from dispensas import base_local,distinta

def ruido(seed):
    r=random.Random(seed)
    return Image.frombytes('L',(512,512),bytes(r.randrange(144,157) for _ in range(512**2)))

class Copias(unittest.TestCase):
    def test_textura_independente(self):
        self.assertFalse(semelhantes(amostra(ruido(1)),amostra(ruido(2))))

    def test_textura_redimensionada(self):
        a=ruido(1)
        for n in (128,256,768):
            self.assertTrue(semelhantes(amostra(a),amostra(a.resize((n,n)))))

    def test_coluna_plana(self):
        from duplicatas import conferir_vistas
        im=Image.new("RGB",(256,128),"gray")
        im.paste((129,129,129),(128,0,256,128))
        with self.assertRaisesRegex(ValueError,"uniforme"):
            conferir_vistas(im,["a","b"])

    def test_chapas(self):
        a,b=[amostra(Image.new("RGB",(256,256),(n,n,n))) for n in (128,129)]
        self.assertFalse(semelhantes(a,b))
        self.assertTrue(semelhantes(a,a))

    def test_deslocamento_e_espelho(self):
        im=ruido(1).resize((256,256))
        t=im.copy()
        t.paste(im,(2,1))
        for outro in (t,ImageOps.mirror(im)):
            self.assertTrue(semelhantes(amostra(im),amostra(outro)))

    def test_vinculo_local(self):
        p=Path("s.json")
        plano=dict(operacao="local",correcao=dict(base="base.png",shaBase="a"))
        d=dict(tipo="retocada",shaOriginal="a")
        self.assertTrue(base_local(p,plano,d,Path("base.png")))
        self.assertFalse(base_local(p,plano,d,Path("outra.png")))
        self.assertFalse(base_local(p,plano,dict(d,shaOriginal="b"),Path("base.png")))
        self.assertFalse(base_local(p,dict(plano,operacao="nova"),d,Path("base.png")))

    def test_brilho(self):
        a=Image.frombytes("L",(256,32),bytes(range(256))*32).convert("RGB")
        for fn in (lambda x:min(255,x+3),lambda x:max(0,x-8),
                   lambda x:min(255,int(x*1.12)),lambda x:int(x*.85)):
            with self.assertRaisesRegex(ValueError,"luminosidade"):
                distinta(a,a.point(fn))

    def test_textura_clareada_independente(self):
        distinta(ruido(1),ruido(2).point(lambda x:x+3))

    def test_local_identica(self):
        a=ruido(1)
        with self.assertRaisesRegex(ValueError,"Autocomparação"):
            distinta(a,a,local=True)
