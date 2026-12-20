import hashlib,json,sys,unittest,tempfile,subprocess
from pathlib import Path
from PIL import Image
S=Path(__file__).resolve().parents[1]/"scripts"
sys.path.insert(0,str(S))
from preservacao import avaliar
def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
class Controle(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir=Path(tmp.name)
        self.p=self.dir/'rev.json'
        self.s=self.dir/'sel.json'
        self.b=self.dir/'base.png'
        self.c=self.dir/'c.png'
        self.img=Image.new("RGBA",(16,16),(50,50,50,255))
        self.img.save(self.b)
        self.plan=dict(vestuario={"sem_referencia":"Amostra sintética sem traje"},operacao="local",preservar={"luz":"A"},escopo="detalhe",vistas=["frente"],
            correcao=dict(alvo="faixa",base="base.png",shaBase=sha(self.b),area=[2,2,5,5]))
        self.d=dict(tipo="retocada",selecao="sel.json",original="base.png",shaOriginal=sha(self.b),
            imagem="c.png",preservados={"luz":["A","conforme","Luz preservada"]},escopo="detalhe",vistas=["frente"])
        self.plan["fotografia"]=dict(referencia="base.png",sha256=sha(self.b),alinhada=True,materiais={"pele":"pele"},regioes={"pele":[6,6,14,14]})
        self.salvar()
        self.img.putpixel((2,2),(51,50,50,255))
    def salvar(self):
        self.s.write_text(json.dumps(self.plan))
        self.d["shaSelecao"]=sha(self.s)
    def avaliar(self):
        self.img.save(self.c)
        self.d["sha256"]=sha(self.c)
        return avaliar(self.p,self.d)[0]
    def test_interna(self):
        self.assertEqual(self.avaliar(),[])
    def test_externa(self):
        self.img.putpixel((5,2),(51,50,50,255))
        self.assertIn("fora",self.avaliar()[0])
    def test_alpha(self):
        self.img.putpixel((0,1),(50,50,50,254))
        self.assertIn("fora",self.avaliar()[0])
    def test_omissao(self):
        self.d["preservados"]={}
        self.assertIn("luz",self.avaliar()[0])
    def test_troca(self):
        self.d["preservados"]["luz"][0]="B"
        self.assertIn("luz",self.avaliar()[0])
    def test_hash(self):
        self.s.write_text("{}")
        self.assertIn("Hash",self.avaliar()[0])
    def test_area_total(self):
        self.plan["correcao"]["area"]=[0,0,16,16]
        self.salvar()
        self.assertIn("integral",self.avaliar()[0])
    def test_intacta(self):
        self.img=Image.new("RGBA",(16,16),(50,50,50,255))
        self.assertIn("Nenhuma",self.avaliar()[0])
    def test_regressao(self):
        from apoio_integridade import anexar
        anexar(self.dir,self.plan,"base.png")
        self.salvar()
        from apoio_integridade import aprovar
        aprovar(self.dir,self.plan,"c.png",["escopo_livre","sem_referencia"])
        self.salvar()
        from parecer import ANATOMIA
        self.d["parecerFacial"]={"frente":{g:["conforme","Controle sintético de "+g] for g in ANATOMIA}}
        self.d.update(parecerArea=["conforme","Alvo conferido"],titulo="teste",contexto="controle",casos={})
        for j,k in enumerate(json.loads((S/'regras.json').read_text())):
            box=[8*(j%2),8*(j//2),8,8]
            self.d["casos"][k]={"referencia":["base.png",box,"Região da base"],"frente":[box,"conforme","Textura mantida"]}
        for esperado in (0,2):
            self.avaliar()
            self.p.write_text(json.dumps(self.d))
            from apoio_integridade import confirmar
            r=confirmar(S,self.p) if esperado==0 else subprocess.run([sys.executable,"-B",str(S/'regressao.py'),str(self.p)],capture_output=True,text=True)
            self.assertEqual(r.returncode,esperado,r.stdout+r.stderr)
            self.img.putpixel((9,9),(50,51,50,255))

    def test_quase_integral(self):
        self.plan["correcao"]["area"]=[1,1,15,15]
        self.salvar()
        self.assertIn("metade",self.avaliar()[0])

    def test_duas_vistas(self):
        self.plan.update(escopo="rosto",vistas=["a","b","c","d","e"])
        self.salvar()
        self.assertIn("múltiplas",self.avaliar()[0])
