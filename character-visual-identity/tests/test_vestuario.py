from PIL import Image
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class Vestuario(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name)
        self.ficha = json.loads((ROOT / "references/vestuario-modelo.json").read_text())
        self.ficha["fase"] = "Aventura"
        for key, fonte in self.ficha["fontes"].items():
            path=self.path/(key+".jpg")
            Image.new("RGB",(50,50),"navy" if key=="A" else "green").save(path)
            fonte.update(sha256=hashlib.sha256(path.read_bytes()).hexdigest(),grupo=key, origem=key+".jpg", localizador="prancha", limite="sem cor", inspecionada=True)
        self.peca = self.ficha["pecas"][0]
        self.peca["assimetrica"] = False
        self.peca.update(nome="casaco", decisoes="manter gola")
        for item in self.peca["observacoes"]:
            item["direta"]=True
            item["detalhe"] = "gola alta"
        self.sel = json.loads((ROOT / "references/selecao-modelo.json").read_text())
        self.peca['ocultas']={v:"Fora do enquadramento de teste" for v in self.sel["vistas"] if v not in self.peca["vistas"]}
        self.sel.update(fotografia={"sem_par":"Primeira captura"},identidade="face.jpg", preservar={"fase":"Aventura"})
        for name, a in zip(["face.jpg","pele.jpg"], self.sel["anexos"]+self.sel["consulta"]):
            Image.new("RGB",(50,50),"gray" if name=="face.jpg" else "red").save(self.path/name)
            a.update(arquivo=name,sha256=hashlib.sha256((self.path/name).read_bytes()).hexdigest(),inspecao="limpa",compativel=True,fonte="teste")

    def check_gate(self, status, msg):
        (self.path/"vestuario.json").write_text(json.dumps(self.ficha))
        self.sel["shaVestuario"]=hashlib.sha256((self.path/"vestuario.json").read_bytes()).hexdigest()
        from apoio_integridade import aprovar
        codigos=["primeira_prancha","sem_par","sem_referencia"]
        for peca in self.ficha["pecas"]:
            codigos.extend("oculta/"+peca["nome"]+"/"+v for v in peca.get("ocultas",{}))
        aprovar(self.path,self.sel,"saida.png",codigos)
        path = self.path/"selecao.json"
        path.write_text(json.dumps(self.sel))
        r = subprocess.run([sys.executable,"-B",str(ROOT/"scripts/prevenir.py"),str(path)],capture_output=True,text=True)
        self.assertEqual(r.returncode,status,r.stderr+r.stdout)
        self.assertIn(msg,r.stdout)

    def test_lateralidade(self):
        self.peca.update(assimetrica=True, variante="Folha baixa", vistas=["frente","perfil esquerdo"])
        a,b = self.peca["observacoes"]
        for item in (a,b):
            item.update(direta=True, variante="Folha baixa")
        for override in [dict(vista="perfil direito"),dict(vista="três quartos esquerdo"),
                         dict(direta=False),dict(variante="Aliança alta"),dict(vista="frente")]:
            b.update(dict(dict(vista="perfil esquerdo",direta=True,variante="Folha baixa"),**override))
            self.check_gate(2,"falta vista perfil esquerdo")
        b["vista"]="perfil esquerdo"
        self.check_gate(0,"completa")
        self.peca["vistas"]=["frente","perfil"]
        self.check_gate(2,"lado anatômico")

    def test_completa(self):
        self.check_gate(0,"completa")

    def test_so_uma_origem(self):
        self.peca["observacoes"][1]["fonte"]="A"
        self.check_gate(2,"duas origens")

    def test_recorte(self):
        self.ficha["fontes"]["B"]["grupo"]="A"
        self.check_gate(2,"duas origens")

    def test_costas(self):
        self.peca["vistas"].append("costas")
        self.check_gate(2,"falta vista costas")

    def test_fonte_sem_inspecao(self):
        self.ficha["fontes"]["A"]["inspecionada"]=False
        self.check_gate(2,"não inspecionada")

    def test_peca_incompleta(self):
        self.ficha["pecas"].append(dict(self.peca,nome="faixa",observacoes=self.peca["observacoes"][:1]))
        self.check_gate(2,"faixa: menos")

    def test_legado(self):
        self.sel.pop("vestuario")
        self.check_gate(2,"Declare vestuario")

    def test_retrato_sem_traje(self):
        self.sel["vestuario"]={"sem_referencia":"Somente rosto, fundo neutro"}
        self.check_gate(0,"completa")

    def test_cinco_vistas(self):
        self.sel["vistas"].pop()
        self.check_gate(2,"perfil direito")

    def test_figurino_completo(self):
        self.sel["escopo"]="figurino completo"
        self.check_gate(2,"costas")
        self.sel["vistas"].append("costas")
        self.check_gate(2,"omitida · costas")
        self.peca["ocultas"]["costas"]="Detalhe apenas frontal"
        self.check_gate(0,"completa")

    def test_omitir_tres_vistas(self):
        self.peca.pop("ocultas")
        self.check_gate(2,"omitida · perfil direito")

    def test_copia_redimensionada(self):
        with Image.open(self.path/"A.jpg") as im:
            im.resize((100,100)).save(self.path/"B.jpg")
        self.ficha["fontes"]["B"]["sha256"]=hashlib.sha256((self.path/"B.jpg").read_bytes()).hexdigest()
        self.check_gate(2,"Mesma origem visual")

    def test_copia_renomeada(self):
        (self.path/"B.jpg").write_bytes((self.path/"A.jpg").read_bytes())
        self.ficha["fontes"]["B"]["sha256"]=hashlib.sha256((self.path/"A.jpg").read_bytes()).hexdigest()
        self.check_gate(2,"Mesma origem")

    def test_caminho(self):
        self.ficha["fontes"]["B"].update(origem="./A.jpg",localizador="Outro detalhe")
        self.check_gate(2,"Mesma origem")

    def test_web(self):
        self.ficha["fontes"]["A"]["origem"]="https://EXAMPLE.org/a?id=4&utm_source=site"
        self.ficha["fontes"]["B"]["origem"]="https://example.org/a?id=4#b"
        self.check_gate(2,"Mesma origem")
        self.ficha["fontes"]["B"]["origem"]="https://example.org/a?id=5"
        self.check_gate(0,"completa")

    def test_arquivo_alterado(self):
        (self.path/"B.jpg").write_bytes(b"mudou")
        self.check_gate(2,"SHA-256")

    def test_fonte_indireta(self):
        self.peca["observacoes"][0]["direta"]=False
        self.check_gate(2,"falta vista frente")

    def test_fonte_ausente(self):
        self.ficha["fontes"]["B"]["origem"]="ausente.jpg"
        self.check_gate(2,"indisponível")

    def test_dispensa_figurino(self):
        self.sel.update(escopo="figurino completo",vestuario={"sem_referencia":"não encontrei"})
        self.check_gate(2,"exige ficha")

    def test_ficha_alterada_na_revisao(self):
        self.check_gate(0,"completa")
        import sys
        sys.path.insert(0,str(ROOT/"scripts"))
        import vestuario
        d=dict(selecao="selecao.json",shaSelecao=hashlib.sha256((self.path/"selecao.json").read_bytes()).hexdigest())
        revisar=lambda:vestuario.revisar(self.path/"r.json",d)
        erros,rel=revisar()
        self.assertFalse(erros)
        self.assertCountEqual(rel[0]["fonte_unica"],["frente","perfil esquerdo"])
        with (self.path/"vestuario.json").open("a") as f:
            f.write(" ")
        self.assertIn("SHA-256 da ficha de vestuário divergente",revisar()[0])

    def test_cinco_reais(self):
        self.peca["ocultas"]={}
        self.peca["vistas"]=self.sel["vistas"].copy()
        for v in self.sel["vistas"]:
            if v not in ["frente","perfil esquerdo"]:
                self.peca["observacoes"].append(dict(fonte="B",vista=v,direta=True,detalhe="gola"))
        self.check_gate(0,"completa")

    def test_oclusao_sem_evidencia(self):
        import sys
        sys.path.insert(0,str(ROOT/"scripts"))
        import vestuario
        self.check_gate(0,"completa")
        self.sel.pop("dispensas")
        self.assertTrue(any("sem registro" in e for e in vestuario.selecao(self.path,self.sel)))
