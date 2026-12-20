"""Ensaio CLI autocontido. Nenhum arquivo do usuário ou serviço externo."""
import copy
import json
from pathlib import Path
import random
import subprocess
import sys
import tempfile
import unittest

from PIL import Image
from apoio_integridade import anexar, aprovar, confirmar, sha

S = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(S))
from parecer import ANATOMIA
from vistas import VISTAS

ALVO = (410, 136, 424, 152)
COBERTO = (30, 30, 40)
EXPOSTO = (210, 150, 140)


def gravar(path, obj):
    path.write_text(json.dumps(obj, ensure_ascii=False), encoding="utf-8")


def prancha():
    # Textura de baixa frequência e cinco projeções conhecidas. As colunas
    # têm 160 ou 161 px para exercitar o arredondamento de limites.
    rng = random.Random(43)
    im = Image.frombytes("RGB", (200, 60), rng.randbytes(36000)).resize((802, 240))
    grupos, caixas, regioes, materiais = [], {}, {}, {}
    for i, (vista, x) in enumerate(zip(VISTAS, (25, 50, 80, 110, 135))):
        l = 160*i
        grupos.append(dict(topo=[l+80, 35], base=[l+80, 205],
                           projecao=[l+x, 110], placa=[l+45, 70]))
        caixas[vista] = [l+90, 136, l+104, 152]
        im.paste(EXPOSTO if vista == "frente" else COBERTO, caixas[vista])
        for material, y in (("cabelo", 12), ("tecido", 165)):
            nome = material+" "+vista
            regioes[nome] = [l+15, y, l+47, y+24]
            materiais[nome] = material
    faixa = dict(nome="faixa", lado="bilateral", esperado="coberto",
                 ancora="topo", exposto=EXPOSTO, coberto=COBERTO, amostras=caixas)
    return im, dict(marcos=grupos, continuidade=[faixa]), dict(
        alinhada=True, regioes=regioes, materiais=materiais)


def pontos(im, geo):
    cinza = im.convert("L")

    def medir(x, y):
        janela = ((i, j) for i in range(x-6, x+7) for j in range(y-6, y+7))
        return list(max(janela, key=lambda p: abs(
            cinza.getpixel(p)-cinza.getpixel((p[0]+1, p[1])))))

    return {v: {k: medir(*g[k]) for k in ("topo","base","placa")}
            for v, g in zip(VISTAS, geo["marcos"])}


def traje(t):
    fontes, obs = {}, []
    for nome, cor in (("A","red"), ("B","navy")):
        arq = t/(nome+".png")
        Image.new("RGB", (48, 48), cor).save(arq)
        fontes[nome] = dict(grupo=nome, origem=arq.name, sha256=sha(arq),
                            localizador="Controle "+nome, limite="Sintético", inspecionada=True)
        obs.extend(dict(fonte=nome, direta=True, vista=v, detalhe="Faixa contínua")
                   for v in VISTAS)
    peca = dict(nome="faixa", vistas=VISTAS, observacoes=obs, assimetrica=False,
                decisoes="Cobrir a amostra")
    gravar(t/"traje.json", dict(fase="Laboratório", fontes=fontes, pecas=[peca]))


class Fluxo(unittest.TestCase):
    def cli(self, script, path, status):
        r = subprocess.run([sys.executable, "-B", S/(script+".py"), path],
                           cwd=self.t, text=True, capture_output=True)
        self.assertEqual(r.returncode, status, r.stdout+r.stderr)
        return r.stdout

    def setUp(self):
        tmp = tempfile.TemporaryDirectory(prefix="ensaio visual ")
        self.addCleanup(tmp.cleanup)
        t = self.t = Path(tmp.name)
        self.p, self.out = t/"revisao.json", t/"saida.png"
        self.base, geo, foto = prancha()
        self.base.save(t/"base.png")
        digest = sha(t/"base.png")
        for bloco in (geo, foto):
            bloco.update(referencia="base.png", sha256=digest)
        traje(t)
        matriz = dict(arquivo="base.png", sha256=digest, versao="Laboratório",
                      vistas=VISTAS, grupos=list(ANATOMIA), alertaPx=2,
                      pontos=pontos(self.base, geo))
        gravar(t/"matriz.json", matriz)
        plano = dict(escopo="rosto", vistas=VISTAS, operacao="local",
                     correcao=dict(base="base.png", shaBase=digest, alvo="Faixa", area=[406,132,430,156]),
                     preservar={"luz":"Base"}, matriz="matriz.json", shaFichaMatriz=sha(t/"matriz.json"),
                     vestuario="traje.json", shaVestuario=sha(t/"traje.json"),
                     geometria=geo, fotografia=foto)
        anexar(t, plano, "base.png")
        plano["anexos"][0].update(tipo="matriz", inspecao="identidade")
        aprovar(t, plano, self.out.name, ["oculta_grupo/boca/"+v for v in VISTAS])
        gravar(t/"plano.json", plano)
        self.cli("prevenir", t/"plano.json", 0)
        self.ok = self.base.copy()
        self.ok.paste(COBERTO, ALVO)
        self.ok.save(self.out)
        facial = {v: {g: ["conforme","Controle sintético de "+g] for g in ANATOMIA}
                  for v in VISTAS}
        for v in VISTAS:
            facial[v]["boca"] = ["oculta","Faixa sobre a boca"]
        casos = {}
        for j, k in enumerate(json.loads((S/"regras.json").read_text())):
            y = 30+j*38
            casos[k] = dict(referencia=["base.png",[330,y,40,20],"Referência de "+k])
            for i,v in enumerate(VISTAS):
                casos[k][v] = [[160*i+10,y,40,20],"conforme","Controle de "+k]
        self.rev = dict(titulo="Ensaio", contexto="Simulação sem aceite editorial",
                        escopo="rosto", vistas=VISTAS, tipo="retocada",
                        selecao="plano.json", shaSelecao=sha(t/"plano.json"),
                        original="base.png", shaOriginal=digest, imagem=self.out.name,
                        sha256=sha(self.out), matriz="matriz.json", shaMatriz=digest,
                        parecerArea=["conforme","Faixa contínua"], parecerFacial=facial,
                        preservados={"luz":["Base","conforme","Luz preservada"]},
                        pontos=pontos(self.ok,geo), casos=casos)
        gravar(self.p, self.rev)

    def rejeitar(self, motivo, imagem=None, alterar=None):
        rev = copy.deepcopy(self.rev)
        if imagem is not None:
            imagem.save(self.out)
            rev["sha256"] = sha(self.out)
        if alterar:
            alterar(rev)
        gravar(self.p, rev)
        saida = self.cli("regressao", self.p, 2)
        html = self.p.with_suffix(".html").read_text()
        self.assertIn(motivo, saida+html)
        self.assertIn("Bloqueada", html)
        self.assertNotIn("--confirmar ", html)
        self.assertNotIn("aguarda aprovação editorial", html)

    def test_nova_copia_tonal(self):
        sel=self.t/"plano.json"
        plano=json.loads(sel.read_text())
        plano.pop("correcao")
        plano["operacao"]="nova"
        aprovar(self.t,plano,self.out.name,["oculta_grupo/boca/"+v for v in VISTAS])
        gravar(sel,plano)
        self.cli("prevenir",sel,0)
        def bruta(d):
            d.pop("parecerArea")
            d.update(tipo="bruta",original=self.out.name,shaOriginal=d["sha256"],shaSelecao=sha(sel))
        for n in (-3,3):
            self.rejeitar("transformação global de luminosidade",
                          self.base.point(lambda x:max(0,min(255,x+n))),bruta)

    def test_controle(self):
        r = confirmar(S, self.p)
        self.assertEqual(r.returncode, 0, r.stdout+r.stderr)
        self.assertIn("aguarda aprovação", self.cli("regressao",self.p,0))
        self.rejeitar("Hash divergente", alterar=lambda d:d.update(shaSelecao="0"*64))
        gravar(self.p, self.rev)
        self.cli("regressao",self.p,0)

    def test_pixel_externo(self):
        img = self.ok.copy()
        r,g,b = img.getpixel((430,145))
        img.putpixel((430,145),(r^1,g,b))
        self.rejeitar("fora da área",img)
        self.assertIn("externos_alterados&quot;: 1,",self.p.with_suffix(".html").read_text())

    def test_luz(self):
        img = self.ok.copy()
        area = (335,165,367,189)
        img.paste(img.crop(area).point(lambda n:min(255,n+20)),area)
        self.rejeitar("tecido frente · luz",img)

    def test_descontinuidade(self):
        img = self.ok.copy()
        img.paste(EXPOSTO,(410,136,422,152))
        self.rejeitar("faixa · descontinuidade",img)

    def test_marco(self):
        def deslocar(d):
            d["pontos"]["frente"]["placa"][0] += 8
        self.rejeitar("frente · placa · desvio",alterar=deslocar)

    def test_coluna(self):
        self.rejeitar("Recorte fora da vista",alterar=lambda d:
                      d["casos"]["iris"]["frente"].__setitem__(0,[10,30,40,20]))

    def test_dispensa(self):
        self.rejeitar("oculta_regra",alterar=lambda d:
                      d["casos"]["naturalidade"].update(frente=[None,"oculta","Faixa sobre a boca"]))

    def test_parecer(self):
        self.rejeitar("Falta inspeção conforme",alterar=lambda d:
                      d.update(parecerArea=["falha","Correção rejeitada"]))

    def test_matriz(self):
        self.rejeitar("omitida",alterar=lambda d:d.pop("matriz"))

    def test_repetida(self):
        img = self.ok.copy()
        img.paste(img.crop((0,0,160,240)),(642,0))
        self.rejeitar("perfil esquerdo / perfil direito",img)

    def test_colunas_desiguais(self):
        img = self.ok.copy()
        img.paste(img.crop((0,0,160,240)).resize((161,240)),(160,0))
        self.rejeitar("perfil esquerdo / três quartos esquerdo",img)

    def test_reducao(self):
        self.rejeitar("Autocomparação",self.base.resize((401,120)))

    def test_ampliacao(self):
        self.rejeitar("Autocomparação",self.base.resize((1203,360)))

    def test_reamostragem(self):
        self.rejeitar("Autocomparação",self.base.resize((401,120)).resize(self.base.size))

    def test_grupo_adicional(self):
        self.rejeitar("Parecer facial inválido",alterar=lambda d:
                      d["parecerFacial"]["frente"].update(extra=["falha","Olho incorreto"]))

    def test_justificativa(self):
        self.rejeitar("Parecer inválido",alterar=lambda d:
                      d["casos"]["iris"]["frente"].__setitem__(2,"x"))

    def test_recorte_minimo(self):
        self.rejeitar("Recorte insuficiente",alterar=lambda d:
                      d["casos"]["iris"]["frente"].__setitem__(0,[330,60,1,1]))

    def test_reuso(self):
        self.rejeitar("Recorte reutilizado",alterar=lambda d:
                      d["casos"]["iris"]["frente"].__setitem__(0,d["casos"]["poros"]["frente"][0]))

    def test_anatomia(self):
        self.rejeitar("Anatomia pendente",alterar=lambda d:
                      d["parecerFacial"]["perfil esquerdo"].pop("orelhas"))

    def test_grupo_sem_dispensa(self):
        self.rejeitar("oculta_grupo/pálpebras/frente",alterar=lambda d:
                      d["parecerFacial"]["frente"].update({"pálpebras":["oculta","Faixa sobre pálpebras"]}))

    def test_retoques_sucessivos(self):
        self.assertEqual(confirmar(S,self.p).returncode,0)
        matriz = sha(self.t/"base.png")
        plano = json.loads((self.t/"plano.json").read_text())
        sel, saida, rev = self.t/"plano2.json", self.t/"c2.png", self.t/"r2.json"
        plano["correcao"].update(base=self.out.name, shaBase=sha(self.out),
            revisaoAnterior=self.p.name, shaRevisaoAnterior=sha(self.p),
            area=[440,136,450,146], alvo="Segundo ajuste")

        def fixar(d):
            aprovar(self.t,d,saida.name,["oculta_grupo/boca/"+v for v in VISTAS],registro="dispensas2.json")
            gravar(sel,d)

        fixar(plano)
        self.cli("prevenir",sel,0)
        import shutil
        copia=self.t/"scripts"
        shutil.copytree(S,copia)
        catalogo=copia/"regras.json"
        regras=json.loads(catalogo.read_text())
        regras["extra"]="Nova revisão de textura"
        gravar(catalogo,regras)
        def validar():
            return subprocess.run([sys.executable,"-B",copia/"prevenir.py",sel],capture_output=True,text=True)
        self.assertEqual(validar().returncode,0)
        regras["iris"]="Regra antiga adulterada"
        gravar(catalogo,regras)
        self.assertIn("Inspeção anterior",validar().stdout)
        img=self.ok.copy()
        img.paste((28,42,38),(440,136,450,146))
        img.save(saida)
        dados=dict(self.rev,selecao=sel.name,shaSelecao=sha(sel),original=self.out.name,
                   shaOriginal=sha(self.out),imagem=saida.name,sha256=sha(saida))
        gravar(rev,dados)
        r=confirmar(S,rev)
        self.assertEqual(r.returncode,0,r.stdout+r.stderr)
        self.cli("regressao",rev,0)
        self.assertEqual(matriz,sha(self.t/"base.png"))

        def falha(motivo,alterar):
            d=copy.deepcopy(plano)
            alterar(d)
            fixar(d)
            self.assertIn(motivo,self.cli("prevenir",sel,2))

        falha("incompleto",lambda d:d["correcao"].pop("shaRevisaoAnterior"))
        falha("Hash divergente",lambda d:d["correcao"].update(shaRevisaoAnterior="0"*64))
        falha("referências fixas",lambda d:d["fotografia"].update(
            referencia=self.out.name,sha256=sha(self.out)))
        falha("Atributo anterior",lambda d:d.update(preservar={"outro":"B"}))
        fixar(plano)
        self.assertEqual(sha(sel),dados["shaSelecao"])
        img.putpixel((0,0),(1,2,3))
        img.save(saida)
        gravar(rev,dict(dados,sha256=sha(saida)))
        self.assertIn("fora da área",self.cli("regressao",rev,2))
        img.paste(self.ok.crop((0,0,1,1)),(0,0))
        img.save(saida)
        gravar(rev,dados)
        sem=copy.deepcopy(plano)
        for k in ("revisaoAnterior","shaRevisaoAnterior"):
            sem["correcao"].pop(k)
        fixar(sem)
        gravar(rev,dict(dados,shaSelecao=sha(sel)))
        self.assertIn("Autocomparação",self.cli("regressao",rev,2))
        fixar(plano)
        gravar(rev,dados)
        self.cli("regressao",rev,0)
        anterior=self.t/"dispensas.json"
        raw=anterior.read_bytes()
        anterior.write_bytes(raw+b" ")
        self.assertIn("Hash divergente",self.cli("prevenir",sel,2))
        anterior.write_bytes(raw)
        self.p.with_suffix(".inspecao.json").unlink()
        self.assertIn("Inspeção anterior",self.cli("regressao",rev,2))
        self.assertNotIn("--confirmar ",rev.with_suffix(".html").read_text())
