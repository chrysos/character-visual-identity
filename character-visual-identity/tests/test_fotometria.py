import sys,unittest,tempfile,hashlib,json
from pathlib import Path
from PIL import Image
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
import fotometria as f

class Foto(unittest.TestCase):
    def setUp(self):
        self.a=Image.new("RGB",(20,20),"gray")
        self.r={"teste":[0,0,20,20]}
    def alertas(self,b):
        return f.comparar(self.a,b,self.r)["teste"]["alertas"]
    def test_controle(self):
        self.assertEqual(self.alertas(self.a),[])
        self.assertAlmostEqual(f.medir(self.a)["a"],0)
    def test_luz(self):
        self.assertEqual(self.alertas(Image.new("RGB",self.a.size,"white")),["luz"])
    def test_cor(self):
        a=self.alertas(Image.new("RGB",self.a.size,"orange"))
        self.assertIn("cor",a)
        self.assertIn("saturacao",a)
    def test_textura(self):
        b=self.a.copy()
        b.putdata([(v,v,v) for i in range(400) for v in [128+(-1)**(i+i//20)*12]])
        self.assertIn("textura",self.alertas(b))
        self.assertIn("contraste",self.alertas(b))
    def test_escala(self):
        with self.assertRaises(ValueError): self.alertas(Image.new("RGB",(30,30)))
    def test_sem_par_local(self):
        with self.assertRaises(ValueError): f.preparar(Path("x"),dict(operacao="local",fotografia={"sem_par":"teste"}))
    def test_amostra_sobre_alvo(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/"a.png"
            self.a.save(p)
            config=dict(referencia=p.name,sha256=hashlib.sha256(p.read_bytes()).hexdigest(),alinhada=True,materiais={"teste":"pele"},regioes=self.r)
            with self.assertRaisesRegex(ValueError,"invade"):
                f.preparar(p,dict(operacao="local",correcao={"area":[2,2,3,3]},fotografia=config))
    def test_fundo(self):
        from unittest.mock import patch
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)
            self.a.save(p/"ref.png")
            foto=self.a.copy()
            foto.paste("white",(10,0,20,20))
            foto.save(p/"foto.png")
            def sha(n):return hashlib.sha256((p/n).read_bytes()).hexdigest()
            plano=dict(operacao="nova",escopo="detalhe",vistas=["frente"],preservar={"pose":"frente"},
                fotografia=dict(referencia="ref.png",sha256=sha("ref.png"),alinhada=True,
                    materiais={"pele":"pele","parede":"fundo"},regioes={"pele":[0,0,10,20],"parede":[10,0,20,20]}))
            for fixo in (False,True):
                if fixo: plano["preservar"]["fundo"]="parede"
                (p/"s.json").write_text(json.dumps(plano))
                d=dict(selecao="s.json",shaSelecao=sha("s.json"),imagem="foto.png",sha256=sha("foto.png"),tipo="bruta")
                with patch.object(f,"destino"):
                    erros,medidas=f.avaliar(p/"r.json",d)
                self.assertIn("parede",medidas,erros)
                self.assertIn("luz",medidas["parede"]["alertas"])
                self.assertEqual(bool(erros),fixo)

    def test_regressao_fotografica_isolada(self):
        import subprocess
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)
            def sha(n):return hashlib.sha256((p/n).read_bytes()).hexdigest()
            self.a.save(p/"ref.png")
            Image.new("RGB",self.a.size,"white").save(p/"foto.png")
            plano=dict(vestuario={"sem_referencia":"Amostra sintética sem traje"},operacao="nova",escopo="detalhe",vistas=["frente"],preservar={"pose":"frente"},
                fotografia=dict(referencia="ref.png",sha256=sha("ref.png"),alinhada=True,materiais={"teste":"pele"},regioes=self.r))
            from apoio_integridade import anexar
            anexar(p,plano,"ref.png")
            from apoio_integridade import aprovar
            aprovar(p,plano,"foto.png",["escopo_livre","sem_referencia"])
            (p/"s.json").write_text(json.dumps(plano))
            scripts=Path(f.__file__).parent
            rev=dict(escopo="detalhe",vistas=["frente"],selecao="s.json",shaSelecao=sha("s.json"),
                tipo="bruta",imagem="foto.png",original="foto.png",shaOriginal=sha("foto.png"),sha256=sha("foto.png"),
                titulo="teste",contexto="ensaio",preservados={"pose":["frente","conforme","teste"]},casos={})
            for k in json.loads((scripts/"regras.json").read_text()):
                rev["casos"][k]={"referencia":["ref.png",[0,0,8,8],"ref"],"frente":[[0,0,8,8],"conforme","teste"]}
            (p/"r.json").write_text(json.dumps(rev))
            r=subprocess.run([sys.executable,"-B",str(scripts/"regressao.py"),str(p/"r.json")],capture_output=True,text=True)
            self.assertEqual(r.returncode,2,r.stderr)
            self.assertIn("teste · luz",r.stdout)

class Cobertura(unittest.TestCase):
    def setUp(self):
        from vistas import VISTAS
        self.im=Image.new("RGB",(500,60))
        self.im.putdata([(i%255,50,0) for i in range(30000)])
        self.reg={}
        self.mat={}
        self.d=dict(escopo="rosto",vistas=VISTAS,fotografia=dict(regioes=self.reg,materiais=self.mat))
        for i in range(5):
            for x,k in [(10,"pele"),(50,"tecido")]:
                self.reg[k+str(i)]=[100*i+x,8,100*i+x+32,44]
                self.mat[k+str(i)]=k
    def test_valido(self):
        f.cobertura(self.im,self.d)
    def test_fundo(self):
        for k in self.mat:self.mat[k]="fundo"
        with self.assertRaisesRegex(ValueError,"insuficiente"): f.cobertura(self.im,self.d)
    def test_fundo_renomeado(self):
        with self.assertRaisesRegex(ValueError,"uniforme"): f.cobertura(Image.new('RGB',self.im.size,'gray'),self.d)
    def test_material_unico(self):
        self.mat['tecido1']='pele'
        with self.assertRaisesRegex(ValueError,"três quartos esquerdo"): f.cobertura(self.im,self.d)
    def test_duplicacao(self):
        self.reg["pele1"]=self.reg["tecido1"]
        with self.assertRaisesRegex(ValueError,"sobrepostas"): f.cobertura(self.im,self.d)
    def test_coluna(self):
        self.reg["pele1"]=[90,10,110,20]
        with self.assertRaisesRegex(ValueError,"cruza"): f.cobertura(self.im,self.d)
    def test_sexta(self):
        self.d.update(escopo="figurino completo",vistas=self.d['vistas']+['costas'])
        im=Image.new("RGB",(600,60))
        im.paste(self.im,(0,0))
        with self.assertRaisesRegex(ValueError,"costas"): f.cobertura(im,self.d)
