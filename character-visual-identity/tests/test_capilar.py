from pathlib import Path
import sys, tempfile, unittest, hashlib
from PIL import Image
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from capilar import validar,ITENS

class Cabelo(unittest.TestCase):
    def setUp(self):
        t=tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.base=Path(t.name)
        self.p=dict(modo='loiro natural',fotos=[])
        for n in [20,30]:
            f=str(n)+'.png'
            self.p['fotos'].append(dict(arquivo=f,sha256=self.make(f,n),origem=f,caixa=[0,0,10,10]))
        self.d=dict(imagem='c.png',sha256=self.make('c.png',35),vistas=['frente'],capilar={'frente':dict(limite='Amostra sintética sem textura para teste de cor',caixa=[0,0,10,10],**{k:['conforme','Inspeção de teste'] for k in ITENS})})
    def make(self,f,n):
        path=self.base/f
        Image.new('RGB',(10,10),(200,200-n,90)).save(path)
        return hashlib.sha256(path.read_bytes()).hexdigest()
    def check(self):
        return validar(self.base,self.p,self.d)
    def test_cor(self):
        self.assertFalse(self.check())
        self.d['sha256']=self.make('c.png',55)
        self.assertTrue(self.check())
        self.p['modo']='visual'
        self.assertFalse(self.check())
        self.d['capilar']['frente']['pontas'][0]='rever'
        self.assertTrue(self.check())
    def test_fontes(self):
        self.make('20.png',40)
        self.assertTrue(self.check())
    def test_omissao(self):
        self.d['capilar'].clear()
        self.assertTrue(self.check())
    def test_sem_detalhe(self):
        del self.d['capilar']['frente']['limite']
        self.assertTrue(self.check())

    def test_textura(self):
        from trama import diagnostico
        import random
        rng=random.Random(53)
        patch=[rng.randrange(255) for _ in range(64)]
        im=Image.new('L',(64,32))
        im.putdata([patch[x%8+8*(y%8)] for y in range(32) for x in range(64)])
        d=diagnostico(im,[0,0,64,32])
        self.assertGreater(d['repeticao'],0.99)
        self.assertIsNone(diagnostico(im,[0,0,32,16]))
        im.putdata([rng.randrange(255) for _ in range(2048)])
        self.assertLess(diagnostico(im,[0,0,64,32])['repeticao'],0.9)

    def test_orientacao(self):
        from trama import diagnostico
        for eixo in (0,1):
            im=Image.new('L',(64,32))
            im.putdata([200*((x,y)[eixo]%6<3) for y in range(32) for x in range(64)])
            d=diagnostico(im,[0,0,64,32])
            self.assertAlmostEqual(d['alinhamento'],1)
            self.assertAlmostEqual(d['direcao'],90*(1-eixo))

    def test_uniformidade(self):
        from capilar import comparar
        refs=[dict(contraste=t) for t in (0.24,0.27)]
        samples={v:dict(contraste=t,repeticao=.36) for v,t in enumerate((.18,.19,.23))}
        self.assertTrue(comparar(refs,samples,True))
        self.assertFalse(comparar(refs,samples,False))
        samples[0]['repeticao']=1
        self.assertTrue(comparar(refs,samples,False))

    def test_copia_de_parecer(self):
        import copy
        self.d['vistas'].append('perfil')
        for nome,x in [('frente',0),('perfil',5)]:
            obs=copy.deepcopy(self.d['capilar']['frente'])
            obs['caixa']=[x,0,5,10]
            self.d['capilar'][nome]=obs
        self.assertTrue(any('repetido' in e for e in self.check()))
        self.d['capilar']['perfil']['orientacao'][1]='Inclinação posterior distinta'
        self.assertFalse(self.check())
