from pathlib import Path
import json,subprocess,sys,tempfile,unittest
from PIL import Image
from apoio_integridade import sha,anexar

S=Path(__file__).resolve().parents[1]/"scripts"
sys.path.insert(0,str(S))
from vistas import VISTAS
from parecer import ANATOMIA

def gravar(path,obj):
    path.write_text(json.dumps(obj))

class Integridade(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.p=p=Path(tmp.name)
        self.s=p/"plano.json"
        self.r=p/"rev.json"
        for nome,cor in [("face","gray"),("saida","blue")]:
            im=Image.new("RGB",(120,40),cor)
            for i in range(5):
                im.paste((i*45,40,140),(24*i,0,24*i+12,20))
            im.save(p/(nome+".png"))
        self.plano=dict(operacao="nova",escopo="rosto",vistas=VISTAS,geometria="primeira prancha",
            fotografia={"sem_par":"Ensaio inicial"},vestuario={"sem_referencia":"Sem roupa identificadora"},
            preservar={"luz":"A"})
        anexar(p,self.plano,"face.png")
        self.rev=dict(titulo="Ensaio",contexto="Teste",escopo="rosto",vistas=VISTAS,selecao=self.s.name,
            imagem="saida.png",original="saida.png",sha256=sha(p/"saida.png"),shaOriginal=sha(p/"saida.png"),
            tipo="bruta",preservados={"luz":["A","conforme","Luz preservada"]},
            parecerFotografico=["conforme","luz conferida"],
            parecerGeometrico={v:["conforme","vista conferida"] for v in VISTAS},casos={})
        self.rev["parecerFacial"]={v:{g:["conforme",g+" em controle sintético"] for g in ANATOMIA} for v in VISTAS}
        for j,k in enumerate(json.loads((S/"regras.json").read_text())):
            self.rev["casos"][k]=dict(referencia=["pele.png",[8*(j%2),8*(j//2),8,8],"Referência sintética"],
                **{v:[[i*24,j*8,8,8],"conforme","Região conferida"] for i,v in enumerate(VISTAS)})
        self.fixar()

    def fixar(self):
        from apoio_integridade import aprovar
        aprovar(self.p,self.plano,"saida.png",["primeira_prancha","sem_par","sem_referencia"])
        gravar(self.s,self.plano)
        self.rev["shaSelecao"]=sha(self.s)

    def executar(self,etapa,status,motivo=""):
        gravar(self.r,self.rev)
        arq=self.s if etapa=="prevenir" else self.r
        r=subprocess.run([sys.executable,"-B",str(S/(etapa+".py")),str(arq)],capture_output=True,text=True)
        self.assertEqual(r.returncode,status,r.stdout+r.stderr)
        self.assertIn(motivo,r.stdout)
        if etapa=="regressao" and status==2:
            self.assertIn("Bloqueada",self.r.with_suffix(".html").read_text())

    def matriz(self):
        pts={"a":[0,1],"b":[3,1],"c":[2,3]}
        ficha=self.p/"modelo.json"
        gravar(ficha,dict(arquivo="face.png",sha256=sha(self.p/"face.png"),grupos=list(ANATOMIA),
            vistas=["frente"],versao="A",alertaPx=2,pontos={"frente":pts}))
        self.plano.update(matriz=ficha.name,shaFichaMatriz=sha(ficha))
        self.plano["anexos"][0].update(tipo="matriz",inspecao="identidade")
        self.rev.update(matriz=ficha.name,shaMatriz=sha(self.p/"face.png"),
            pontos={"frente":{k:[x+48,y] for k,(x,y) in pts.items()}},
            parecerFacial=self.rev["parecerFacial"])
        self.fixar()
        self.executar("prevenir",0)

    def test_positivo(self):
        self.executar("prevenir",0)
        self.confirmar()
        self.matriz()
        self.confirmar()

    def test_arquivos_alterados(self):
        for nome in ("face.png","pele.png"):
            arq=self.p/nome
            original=arq.read_bytes()
            self.executar("prevenir",0)
            Image.new("RGB",(16,16),"green").save(arq)
            for etapa in ("prevenir","regressao"):
                self.executar(etapa,2,"ausente ou alterado")
            arq.write_bytes(original)

    def test_sem_anexos(self):
        self.plano["anexos"]=[]
        self.fixar()
        self.executar("regressao",2,"Falta referência")

    def test_matriz_omitida(self):
        self.matriz()
        for k in ("matriz","shaMatriz","pontos","parecerFacial"):
            self.rev.pop(k)
        self.executar("regressao",2,"omitida")

    def test_matriz_trocada(self):
        self.matriz()
        (self.p/"outra.json").write_bytes((self.p/"modelo.json").read_bytes())
        self.rev["matriz"]="outra.json"
        self.executar("regressao",2,"substituída")

    def test_ficha_alterada(self):
        self.matriz()
        f=self.p/"modelo.json"
        m=json.loads(f.read_text())
        m["alertaPx"]=100
        gravar(f,m)
        self.executar("regressao",2,"Hash da ficha")

    def test_limites_matriz(self):
        self.matriz()
        f=self.p/"modelo.json"
        original=f.read_text()
        for token in ("1e999","-1e999","NaN","Infinity","0","-1","true","null",
                      '"2"', "2.001", "1e300", "9"*400, ""):
            with self.subTest(token=token):
                campo='"alertaPx": 2,'
                f.write_text(original.replace(campo, '"alertaPx": '+token+',' if token else ''))
                self.plano["shaFichaMatriz"]=sha(f)
                self.fixar()
                self.executar("prevenir",2,"alertaPx")
                self.executar("regressao",2,"alertaPx")
        f.write_text(original.replace('"alertaPx": 2,','"alertaPx": 0.5,'))
        self.plano["shaFichaMatriz"]=sha(f)
        self.fixar()
        self.executar("prevenir",0)

    def test_marcos_omitidos(self):
        self.matriz()
        self.rev.pop("pontos")
        self.executar("regressao",2)

    def test_foto_negativa(self):
        for item in ("reprovar",["reprovado","cor"],["pendente","avaliar"],["conforme",""],None):
            self.rev["parecerFotografico"]=item
            self.executar("regressao",2,"fotográfico")

    def test_geometria_negativa(self):
        for item in ("reprovar",["reprovado","orelha"],["pendente","avaliar"]):
            self.rev["parecerGeometrico"]["frente"]=item
            self.executar("regressao",2,"geométrico")

    def test_referencia_alheia(self):
        self.rev["casos"]["iris"]["referencia"][0]="saida.png"
        self.executar("regressao",2,"fora da seleção")

    def test_dispensa_ausente(self):
        self.plano.pop("dispensas")
        gravar(self.s,self.plano)
        self.rev["shaSelecao"]=sha(self.s)
        for etapa in ("prevenir","regressao"):
            self.executar(etapa,2,"Dispensa sem registro")

    def test_dispensa_reutilizada(self):
        self.plano["fase"]="Outra fase"
        gravar(self.s,self.plano)
        self.rev["shaSelecao"]=sha(self.s)
        self.executar("regressao",2,"outro plano")

    def test_destino_trocado(self):
        self.rev.update(imagem="nova.png",original="nova.png")
        (self.p/"nova.png").write_bytes((self.p/"saida.png").read_bytes())
        self.executar("regressao",2,"destino")

    def test_dispensa_negada(self):
        arq=self.p/"dispensas.json"
        reg=json.loads(arq.read_text())
        reg["decisoes"]["primeira_prancha"]["estado"]="negada"
        gravar(arq,reg)
        self.plano["dispensas"]["sha256"]=sha(arq)
        gravar(self.s,self.plano)
        self.rev["shaSelecao"]=sha(self.s)
        self.executar("regressao",2,"sem aprovação específica")

    def test_evidencia_trocada(self):
        (self.p/"decisao.txt").write_text("Mudou")
        self.executar("prevenir",2,"Hash divergente")
        self.executar("regressao",2,"Hash divergente")

    def test_autocomparacao_regravada(self):
        with Image.open(self.p/"face.png") as im:
            im.save(self.p/"saida.png",compress_level=0)
        digest=sha(self.p/"saida.png")
        self.assertNotEqual(digest,sha(self.p/"face.png"))
        self.rev.update(sha256=digest,shaOriginal=digest)
        self.executar("regressao",2,"Autocomparação")

    def confirmar(self):
        from apoio_integridade import confirmar
        gravar(self.r,self.rev)
        r=confirmar(S,self.r)
        self.assertEqual(r.returncode,0,r.stdout+r.stderr)
        self.executar("regressao",0)

    def test_pareceres_antigos(self):
        self.confirmar()
        img=self.p/"saida.png"
        with Image.open(img) as im:
            im.putpixel((13,0),(40,40,40))
            im.save(img)
        self.rev.update(sha256=sha(img),shaOriginal=sha(img))
        self.executar("regressao",2,"Inspeção pendente")

    def test_parecer_editado(self):
        self.confirmar()
        self.rev["casos"]["iris"]["frente"][2]="outra descrição"
        self.executar("regressao",2,"Inspeção pendente")

    def test_html_antigo(self):
        self.confirmar()
        self.rev["tipo"]="retocada"
        self.executar("regressao",2,"proveniência")
        self.assertNotIn("aguarda aprovação",self.r.with_suffix(".html").read_text())
        self.r.write_text("{")
        r=subprocess.run([sys.executable,"-B",S/"regressao.py",self.r],capture_output=True)
        self.assertEqual(r.returncode,2)
        self.assertIn("Bloqueada",self.r.with_suffix(".html").read_text())

    def test_recortes_repetidos(self):
        for v in VISTAS:
            self.rev["casos"]["iris"][v][0]=[0,24,8,8]
        self.executar("regressao",2,"Recorte fora da vista")

    def test_recorte_cruzado(self):
        self.rev["casos"]["iris"]["frente"][0]=[65,0,8,8]
        self.executar("regressao",2,"Recorte fora da vista")

    def test_marcos_deslocados(self):
        self.matriz()
        for dx in (24,100000):
            for xy in self.rev["pontos"]["frente"].values():
                xy[0]+=dx
            self.executar("regressao",2,"Marco fora da vista")

    def test_matriz_fora(self):
        self.matriz()
        f=self.p/"modelo.json"
        m=json.loads(f.read_text())
        m["pontos"]["frente"]["a"]=[120,0]
        gravar(f,m)
        self.plano["shaFichaMatriz"]=sha(f)
        self.fixar()
        self.executar("prevenir",2,"Marco fora da vista")

    def test_oculta_especifica(self):
        from apoio_integridade import aprovar
        self.rev["casos"]["naturalidade"]["frente"]=[None,"oculta","Máscara cobre a boca"]
        self.executar("regressao",2,"sem aprovação específica")
        aprovar(self.p,self.plano,"saida.png",["primeira_prancha","sem_par","sem_referencia",
            "oculta_regra/naturalidade/frente"])
        gravar(self.s,self.plano)
        self.rev["shaSelecao"]=sha(self.s)
        self.confirmar()
        self.rev["casos"]["iris"]["frente"]=[None,"oculta","Bandana cobre o olho"]
        self.executar("regressao",2,"sem aprovação específica")

    def test_marco_oculto_sem_base_suficiente(self):
        from apoio_integridade import aprovar
        self.matriz()
        self.rev["marcosOcultos"]={"frente":{"a":"Máscara cobre marco"}}
        self.rev["pontos"]["frente"]["a"]=None
        self.executar("regressao",2,"oculta_marco")
        aprovar(self.p,self.plano,"saida.png",["primeira_prancha","sem_par","sem_referencia",
            "oculta_marco/a/frente"])
        gravar(self.s,self.plano)
        self.rev["shaSelecao"]=sha(self.s)
        self.executar("regressao",2)
        self.assertIn("marcação incompleta",self.r.with_suffix(".html").read_text())

    def test_ocultacao_grupo_e_marco(self):
        from apoio_integridade import aprovar
        self.matriz()
        f=self.p/"modelo.json"
        m=json.loads(f.read_text())
        m["pontos"]["frente"]["boca"]=[5,5]
        gravar(f,m)
        self.plano["shaFichaMatriz"]=sha(f)
        self.fixar()
        self.rev["parecerFacial"]["frente"]["boca"]=["oculta","Máscara cobre boca"]
        self.rev["marcosOcultos"]={"frente":{"boca":"Máscara cobre boca"}}
        self.executar("regressao",2,"oculta_grupo")
        aprovar(self.p,self.plano,"saida.png",["primeira_prancha","sem_par","sem_referencia",
            "oculta_grupo/boca/frente","oculta_marco/boca/frente"])
        gravar(self.s,self.plano)
        self.rev["shaSelecao"]=sha(self.s)
        self.confirmar()
        self.assertIn("Marco oculto",self.r.with_suffix(".html").read_text())

    def test_coluna_repetida(self):
        path=self.p/"saida.png"
        with Image.open(path) as im:
            im.paste(im.crop((0,0,24,40)),(48,0))
            im.save(path)
        self.rev.update(sha256=sha(path),shaOriginal=sha(path))
        self.executar("regressao",2,"perfil esquerdo / frente")

    def test_candidata_redimensionada(self):
        path=self.p/"saida.png"
        with Image.open(self.p/"face.png") as im:
            im.resize((240,80)).save(path)
        self.rev.update(sha256=sha(path),shaOriginal=sha(path))
        self.executar("regressao",2,"Autocomparação")

    def test_consulta_redimensionada(self):
        with Image.open(self.p/"face.png") as im:
            im.resize((240,80)).save(self.p/"pele.png")
        self.plano["consulta"][0]["sha256"]=sha(self.p/"pele.png")
        self.fixar()
        self.executar("prevenir",2,"Referências duplicadas")

    def test_negativo_fora_da_matriz(self):
        self.matriz()
        self.rev["parecerFacial"]["perfil esquerdo"]={"olhos":["falha","olho incorreto"]}
        self.executar("regressao",2,"Parecer facial inválido")
        self.assertNotIn("--confirmar ",self.r.with_suffix(".html").read_text())

    def test_adicional_sem_matriz(self):
        self.rev["parecerFacial"]["frente"]["olhos"]=["conforme","x"]
        self.executar("regressao",2,"Parecer facial inválido")
        self.rev["parecerFacial"]["frente"]["olhos"]=["conforme","Íris cinza preservada"]
        self.confirmar()

    def test_recorte_minimo(self):
        self.rev["casos"]["iris"]["frente"][0]=[48,39,1,1]
        self.executar("regressao",2,"Recorte insuficiente")

    def test_reuso_na_coluna(self):
        self.rev["casos"]["iris"]["frente"][0]=self.rev["casos"]["poros"]["frente"][0]
        self.executar("regressao",2,"Recorte reutilizado")

    def test_reuso_referencia(self):
        self.rev["casos"]["iris"]["referencia"]=self.rev["casos"]["poros"]["referencia"]
        self.executar("regressao",2,"Recorte reutilizado")

    def test_notas_curtas(self):
        self.rev["casos"]["iris"]["frente"][2]="x"
        self.executar("regressao",2,"Parecer inválido")
        self.rev["preservados"]["luz"][2]="x"
        self.executar("regressao",2,"Atributo pendente")

    def test_area_negativa_nova(self):
        self.rev["parecerArea"]=["falha","cor alterada"]
        self.executar("regressao",2,"Parecer de área")

    def test_recortes_proporcionais(self):
        from vistas import recorte,registrar
        with self.assertRaisesRegex(ValueError,"insuficiente"):
            recorte([900,0,16,16],(2172,724),VISTAS,"frente")
        recorte([900,0,17,17],(2172,724),VISTAS,"frente")
        grupo={}
        registrar(grupo,"frente","iris",[100,100,100,100])
        with self.assertRaisesRegex(ValueError,"reutilizado"):
            registrar(grupo,"frente","poros",[101,100,100,100])

    def test_justificativa(self):
        from parecer import justificativa
        for nota in ("x","aa bbbb","ok ok ok ok ok","12345 67890",None):
            self.assertFalse(justificativa(nota))
        self.assertTrue(justificativa("Pálpebras simétricas"))

    def test_nova_um_bit(self):
        path=self.p/"saida.png"
        with Image.open(self.p/"face.png") as im:
            r,g,b=im.getpixel((0,0))
            im.putpixel((0,0),(r^1,g,b))
            im.save(path)
        self.rev.update(sha256=sha(path),shaOriginal=sha(path))
        self.executar("regressao",2,"Autocomparação")

    def test_primeira_sem_atributos(self):
        self.plano["preservar"]={}
        self.rev["preservados"]={}
        self.fixar()
        self.executar("prevenir",0)
        self.confirmar()
        self.rev.pop("preservados")
        self.executar("regressao",2,"preservados vazio")

    def test_primeira_sem_autorizacao(self):
        self.plano["preservar"]={}
        self.plano.pop("dispensas")
        gravar(self.s,self.plano)
        self.executar("prevenir",2,"primeira_prancha")

    def test_nao_esvaziar_com_matriz(self):
        self.matriz()
        self.plano["preservar"]={}
        self.fixar()
        self.executar("prevenir",2,"sem matriz")

    def test_nao_esvaziar_recorrencia(self):
        self.plano.update(preservar={},recorrencias=["testa"])
        self.fixar()
        self.executar("prevenir",2,"Atributos vazios")

    def test_ancestral_nao_vinculado(self):
        from identidade import caminho_matriz
        sub=self.p/"fase"
        sub.mkdir()
        gravar(self.p/"matriz-facial.json",{})
        self.assertIsNone(caminho_matriz(sub/"s.json",{"identidade":"../face.png"}))
        self.assertEqual(caminho_matriz(sub/"s.json",{"matriz":"../matriz-facial.json"}), (self.p/"matriz-facial.json").resolve())

    def test_matriz_local_obrigatoria(self):
        gravar(self.p/"matriz-facial.json",{})
        self.executar("prevenir",2,"omitida")
        self.plano["matriz"]="outra.json"
        gravar(self.s,self.plano)
        self.executar("prevenir",2,"conflitantes")

    def test_grupo_generico(self):
        self.matriz()
        f=self.p/"modelo.json"
        m=json.loads(f.read_text())
        m["grupos"]=["geral"]
        gravar(f,m)
        self.plano["shaFichaMatriz"]=sha(f)
        self.fixar()
        self.executar("prevenir",2,"Cobertura anatômica incompleta")

    def test_anatomia_fora_matriz(self):
        self.matriz()
        self.rev["parecerFacial"]["perfil esquerdo"].pop("pescoço")
        self.executar("regressao",2,"Anatomia pendente")

    def test_anatomia_primeira(self):
        self.rev.pop("parecerFacial")
        self.executar("regressao",2,"Anatomia pendente")

    def cena(self, dispensas=(), escopo="cena", com_matriz=True):
        from apoio_integridade import aprovar
        if com_matriz:
            self.matriz()
        self.plano.update(escopo=escopo, vistas=["enquadramento"], geometria=None)
        aprovar(self.p,self.plano,"saida.png",["escopo_livre","sem_par","sem_referencia",*dispensas])
        gravar(self.s,self.plano)
        self.rev.update(escopo=escopo, vistas=["enquadramento"], shaSelecao=sha(self.s),
                        pontos={}, parecerGeometrico={},
                        parecerFacial={"enquadramento":self.rev["parecerFacial"]["frente"]})
        for k,caso in self.rev["casos"].items():
            self.rev["casos"][k]=dict(referencia=caso["referencia"],enquadramento=caso["frente"])
        self.executar("prevenir",0)

    def test_detalhe_sem_matriz(self):
        self.cena(escopo="detalhe",com_matriz=False)
        self.confirmar()
        self.rev.pop("parecerFacial")
        self.executar("regressao",2,"Anatomia pendente")

    def test_cena_sem_matriz_oculta(self):
        self.cena(["oculta_grupo/"+g+"/enquadramento" for g in ANATOMIA],com_matriz=False)
        self.rev["parecerFacial"]["enquadramento"]={g:["oculta","Rosto totalmente coberto"] for g in ANATOMIA}
        self.executar("regressao",2,"Sem evidência anatômica")

    def test_detalhe_livre(self):
        self.cena(escopo="detalhe")
        self.confirmar()
        self.assertIn("Detalhe candidato",self.r.with_suffix(".html").read_text())
        self.rev["parecerFacial"]["enquadramento"].pop("olhos")
        self.executar("regressao",2,"Identidade pendente")

    def test_reuso_entre_enquadramentos(self):
        from apoio_integridade import aprovar
        self.cena()
        self.plano["vistas"].append("segunda")
        aprovar(self.p,self.plano,"saida.png",["escopo_livre","sem_par","sem_referencia"])
        gravar(self.s,self.plano)
        self.rev.update(vistas=self.plano["vistas"],shaSelecao=sha(self.s))
        self.rev["parecerFacial"]["segunda"]=self.rev["parecerFacial"]["enquadramento"]
        for caso in self.rev["casos"].values():
            caso["segunda"]=caso["enquadramento"]
        self.executar("regressao",2,"Recorte reutilizado")
        for caso in self.rev["casos"].values():
            box,status,nota=caso["enquadramento"]
            caso["segunda"]=[[box[0]+24,*box[1:]],status,nota]
        self.confirmar()

    def test_cena_pose_livre(self):
        self.cena()
        self.confirmar()
        h=self.r.with_suffix(".html").read_text()
        for texto in ("Matriz integral","Cena candidata","Sem alinhamento de marcos"):
            self.assertIn(texto,h)
        self.assertNotIn("Marcos e grupos da matriz conferidos",h)

    def test_cena_identidade_ausente(self):
        self.cena()
        self.rev["parecerFacial"]["enquadramento"].pop("nariz")
        self.executar("regressao",2,"Identidade pendente")

    def test_cena_negativa(self):
        self.cena()
        self.rev["parecerFacial"]["enquadramento"]["contorno"]=["falha","Contorno diferente"]
        self.executar("regressao",2,"Parecer facial inválido")

    def test_cena_oculta(self):
        self.cena(["oculta_grupo/boca/enquadramento"])
        self.rev["parecerFacial"]["enquadramento"]["boca"]=["oculta","Máscara cobre a boca"]
        self.confirmar()
        self.rev["parecerFacial"]["enquadramento"]["nariz"]=["oculta","Máscara cobre o nariz"]
        self.executar("regressao",2,"oculta_grupo/nariz")

    def test_cena_sem_evidencia(self):
        self.cena(["oculta_grupo/"+g+"/enquadramento" for g in ANATOMIA])
        self.rev["parecerFacial"]["enquadramento"]={g:["oculta","Rosto totalmente coberto"] for g in ANATOMIA}
        self.executar("regressao",2,"Sem evidência anatômica")

    def test_cena_matriz_divergente(self):
        self.cena()
        self.rev["shaMatriz"]="0"*64
        self.executar("regressao",2,"Hash da imagem")

    def test_cena_nao_reclassifica_prancha(self):
        self.matriz()
        self.rev.update(escopo="cena",pontos={})
        self.executar("regressao",2,"Escopo ou vistas divergentes")
