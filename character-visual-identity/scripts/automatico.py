"""Retomada local da geração assistida de duas pranchas. Não aprova imagens."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys

S = Path(__file__).resolve().parent


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load(path):
    return json.loads(path.read_bytes())


def require(condition, message):
    if not condition:
        raise ValueError(message)


def check(script, *args):
    result = subprocess.run([sys.executable, "-B", S / script, *args],
                            capture_output=True, text=True)
    require(result.returncode == 0, result.stdout.strip() or result.stderr.strip())


def pin(path, data):
    if not path.exists():
        with path.open("x", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    require(load(path) == data, f"{path.name} diverge. Preserve a tentativa e crie outra.")


def stage(root, scope, previous):
    folder = root / scope
    plan = folder / "selecao.json"
    lock = folder / "plano.lock.json"
    out = folder / "candidata.png"
    review = folder / "revisao.json"
    if not plan.exists():
        require(not lock.exists() and not out.exists(), "Seleção removida")
        return {"acao":"preparar seleção"}
    d = load(plan)
    require(d["escopo"] == scope and d["destino"] == out.name, "Escopo ou destino incorreto")
    require(not out.is_symlink(), "Destino indireto")
    stamp = {"selecao":sha(plan), "regras":sha(S/"regras.json"), "anterior":previous}
    if previous:
        matrix = (folder/d["matriz"]).resolve()
        source = (matrix.parent/load(matrix)["arquivo"]).resolve()
        require(source == (root/"rosto/candidata.png").resolve() and
                sha(source) == previous["imagem"], "Matriz diferente da candidata conferida")
        require(d["fase"] == previous["fase"], "Fase divergente")
        require(all(d["preservar"].get(k)==v for k,v in previous["preservar"].items()),
                "Atributo facial alterado ou omitido")
    check("vestuario.py", "--selecao", plan)
    check("prevenir.py", plan)
    require(sha(plan)==stamp["selecao"], "Plano alterado durante conferência")
    require(lock.exists() or not (out.exists() or review.exists()), "Candidata sem pré-validação")
    pin(lock,stamp)
    if not out.exists():
        require(not review.exists() and not (folder/"imagem.lock.json").exists(),"Imagem removida")
        return {"acao":"gerar","destino":str(out),"anexos":[
            [str((folder/a["arquivo"]).resolve()),a["papel"]] for a in d["anexos"]]}
    from preservacao import png
    from duplicatas import conferir_vistas
    digest = sha(out)
    conferir_vistas(png(out.read_bytes()),d["vistas"])
    pin(folder/"imagem.lock.json",{"sha256":digest})
    if not review.exists():
        return {"acao":"inspecionar e preencher revisão","sha256":digest,"shaSelecao":stamp["selecao"]}
    r = load(review)
    require(r["selecao"]==plan.name and r["shaSelecao"]==stamp["selecao"] and
            r["imagem"]==out.name and r["sha256"]==digest, "Revisão de outra tentativa")
    reviewed = sha(review)
    check("regressao.py", review)
    require(sha(out)==digest and sha(review)==reviewed and sha(plan)==stamp["selecao"],
            "Arquivos alterados durante a revisão")
    return {"imagem":digest,"revisao":reviewed,"fase":d["fase"],"preservar":d["preservar"]}


def run(root):
    require(root.is_dir(),"Pasta da tentativa ausente")
    previous = None
    for scope in ("rosto","corpo"):
        state = stage(root,scope,previous)
        if "acao" in state:
            return {"escopo":scope,**state}
        previous = state
    return {"acao":"aguardar aprovação editorial","conferidas":["rosto","corpo"]}


if __name__=="__main__":
    try:
        print(json.dumps(run(Path(sys.argv[1]).resolve()),ensure_ascii=False,indent=2))
    except (OSError,ValueError,TypeError,KeyError,IndexError,AttributeError) as exc:
        print("Bloqueada ·",exc)
        sys.exit(2)
