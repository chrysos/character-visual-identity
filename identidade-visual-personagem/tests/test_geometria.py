import tempfile
import unittest,sys,random
from pathlib import Path
from PIL import Image
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
import geometria as g

class Geometria(unittest.TestCase):
    def setUp(self):
        rng=random.Random(43)
        self.ref=Image.frombytes('RGB',(800,240),rng.randbytes(800*240*3))
        grupos=[dict(topo=[80+160*i,35],base=[80+160*i,205],projecao=[x+160*i,110]) for i,x in enumerate([25,50,80,110,135])]
        t=dict(nome='faixa',esperado='coberto',exposto=[210,150,140],coberto=[30,30,40],ancora='topo',
               amostras={g.VISTAS[i]:[160*i+90,136,160*i+104,152] for i in range(3)})
        self.cfg=dict(marcos=grupos,continuidade=[t])
        for box in t['amostras'].values():
            self.ref.paste(tuple(t['coberto']),box)
        self.im=self.ref.copy()
    def erros(self):
        return '|'.join(g.comparar(self.ref,self.im,self.cfg)[0])
    def test_controle(self):
        self.assertEqual(self.erros(),'')
    def test_orelha(self):
        self.im.paste((210,150,140),(410,136,424,152))
        self.assertIn('descontinuidade',self.erros())
        self.assertIn('frente · exposto',self.erros())
    def test_incerteza(self):
        self.im.paste((210,150,140),(410,136,417,152))
        self.assertIn('incerto',self.erros())
    def test_inversao(self):
        self.im.paste(self.ref.crop((640,0,800,240)),(0,0))
        self.assertIn('incerta',self.erros())
    def test_largura(self):
        self.cfg["marcos"][0]["projecao"]=[40,110]
        self.im.paste(self.ref.crop((26,96,54,124)),(24,96))
        self.assertIn("escala horizontal",self.erros())

    def test_escala(self):
        self.im.paste(self.ref.crop((66,191,94,219)),(66,199))
        self.assertIn('escala',self.erros())
    def test_projecao(self):
        self.cfg['marcos'][2]['projecao']=[440,110]
        self.assertIn('projeção',self.erros())
    def test_deslocamento(self):
        self.im.paste(self.ref.crop((66,21,94,49)),(74,21))
        self.assertIn('deslocamento relativo',self.erros())

    def test_sem_continuidade_nao_basta_texto(self):
        import hashlib
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/"base.png"
            self.ref.save(p)
            self.cfg.update(referencia=p.name,sha256=hashlib.sha256(p.read_bytes()).hexdigest(),
                            continuidade=[],justificativa="Texto sem registro")
            with self.assertRaisesRegex(ValueError,"sem registro"):
                g.preparar(p,dict(escopo="rosto",vistas=g.VISTAS,geometria=self.cfg))

    def test_marco_apagado(self):
        a=Image.new("L",(100,100),118)
        a.paste(138,(50,0,100,100))
        with self.assertRaisesRegex(ValueError,"apagado"):
            g.localizar(a,Image.new("L",a.size,128),[50,50])

    def test_periodico(self):
        im=Image.new("L",(100,100))
        im.putdata([255*(i%2) for i in range(10000)])
        with self.assertRaisesRegex(ValueError,"ambíguo"):
            g.localizar(im,im,[50,50])

    def test_deslocamento_fora_da_grade(self):
        a=self.ref.convert("L")
        b=a.copy()
        b.paste(a.crop((66,21,94,49)),(73,24))
        self.assertEqual(g.localizar(a,b,[80,35])[:2],[7,3])

    def test_cobertura_lateral(self):
        import hashlib
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/"ref.png"
            self.ref.save(p)
            self.cfg.update(referencia=p.name,sha256=hashlib.sha256(p.read_bytes()).hexdigest())
            self.cfg['continuidade'][0]['lado']='esquerdo'
            d=dict(escopo='rosto',vistas=g.VISTAS,geometria=self.cfg)
            with self.assertRaisesRegex(ValueError,'sem_amostra_geometrica'):
                g.preparar(p,d)
            self.cfg['continuidade'][0]['amostras'].pop('frente')
            with self.assertRaisesRegex(ValueError,'oclusao_geometrica'):
                g.preparar(p,d)
