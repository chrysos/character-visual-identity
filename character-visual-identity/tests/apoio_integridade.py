import hashlib
from PIL import Image

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def anexar(p,plano,arquivo):
    Image.new("RGB",(16,16),"orange").save(p/"pele.png")
    plano.update(identidade=arquivo,limite=2,recorrencias=[],
        anexos=[dict(arquivo=arquivo,sha256=sha(p/arquivo),tipo="historica",inspecao="limpa",papel="teste",regioes=[])],
        consulta=[dict(arquivo="pele.png",sha256=sha(p/"pele.png"),tipo="foto_real",inspecao="limpa",
                       papel="simulação",fonte="dados sintéticos",compativel=True,regioes=["testa","bochecha","boca"])])

def aprovar(p,plano,destino,codigos=(),*,registro="dispensas.json"):
    """Somente dados sintéticos em diretório temporário dos testes."""
    import sys,json
    from pathlib import Path
    sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
    from dispensas import chave
    plano.update(fase="Cenário sintético",destino=destino)
    ev=p/"decisao.txt"
    ev.write_text("Simulação de decisão editorial para teste")
    reg=p/registro
    item=dict(estado="aprovada",motivo="Cenário sintético para teste",evidencia=ev.name,shaEvidencia=sha(ev))
    reg.write_text(json.dumps(dict(plano=chave(plano),decisoes={c:item for c in codigos})))
    plano['dispensas']=dict(arquivo=reg.name,sha256=sha(reg))

def confirmar(s,p):
    """Simula o ato manual somente nas fichas sintéticas dos testes."""
    import subprocess,sys,re
    cmd=[sys.executable,"-B",str(s/"regressao.py"),str(p)]
    previa=subprocess.run(cmd,capture_output=True,text=True)
    html=p.with_suffix(".html").read_text()
    token=re.search(r'--confirmar ([a-f0-9]{64})</code>',html)
    if previa.returncode!=2 or not token:
        raise AssertionError(previa.stdout+previa.stderr)
    return subprocess.run(cmd+["--confirmar",token[1]],capture_output=True,text=True)
