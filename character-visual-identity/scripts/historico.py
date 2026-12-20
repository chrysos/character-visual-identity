"""Confere a linhagem de retoques sem trocar a matriz pela última saída."""
import json
from pathlib import Path
from preservacao import ler, conferir


def referencias(s, plano):
    def caminho(nome):
        return (s.parent/nome).resolve() if nome else None
    fixas=[caminho(plano.get("matriz")), plano.get("shaFichaMatriz"),
           caminho(plano.get("identidade"))]
    for chave in ("fotografia","geometria"):
        item=plano.get(chave)
        if isinstance(item,dict):
            fixas.extend([caminho(item.get("referencia")),item.get("sha256")])
    return fixas


def anteriores(s, plano):
    """Retorna somente bases de retoques confirmados, nunca anexos arbitrários."""
    from dispensas import destino, exigir
    origem=s.resolve()
    vistos={origem}
    bases=set()
    atual=plano
    regras=None
    while True:
        c=atual.get("correcao") or {}
        if "revisaoAnterior" not in c and "shaRevisaoAnterior" not in c:
            break
        if atual.get("operacao")!="local" or not c.get("revisaoAnterior") or not c.get("shaRevisaoAnterior"):
            raise ValueError("Vínculo de retoque incompleto")
        if not str(atual.get("fase") or "").strip() or not atual.get("destino"):
            raise ValueError("Declare fase e destino do retoque sucessivo")
        p=(s.parent/c["revisaoAnterior"]).resolve()
        rev=json.loads(ler(p,c["shaRevisaoAnterior"]))
        base=(s.parent/c["base"]).resolve()
        if ((p.parent/rev["imagem"]).resolve()!=base or rev["sha256"]!=c["shaBase"]
                or rev["tipo"]!="retocada"):
            raise ValueError("A base não é a saída do retoque anterior")
        ant=(p.parent/rev["selecao"]).resolve()
        if ant in vistos or p in vistos or base in bases:
            raise ValueError("Ciclo no histórico de retoques")
        vistos.update((ant,p))
        bases.add(base)
        anterior=json.loads(ler(ant,rev["shaSelecao"]))
        destino(ant,anterior,p,rev)
        if anterior.get("operacao")!="local" or any(
                atual.get(k)!=anterior.get(k) for k in ("fase","escopo","vistas")):
            raise ValueError("Retoque anterior incompatível com a fase ou vistas")
        if referencias(s,atual)!=referencias(ant,anterior):
            raise ValueError("Matriz ou referências fixas alteradas entre retoques")
        if any(atual["preservar"].get(k)!=v for k,v in anterior["preservar"].items()):
            raise ValueError("Atributo anterior removido ou alterado")
        registro=p.with_suffix(".inspecao.json")
        if regras is None:
            regras=json.loads(Path(__file__).with_name("regras.json").read_text())
        link=anterior.get("dispensas")
        if link:
            registro_anterior=json.loads(ler(ant.parent/link["arquivo"],link["sha256"]))
            for codigo,item in registro_anterior["decisoes"].items():
                if item.get("estado")=="aprovada":
                    exigir(ant,anterior,codigo)
        # O catálogo pode crescer. A revisão anterior fixa as chaves avaliadas.
        casos=rev.get("casos")
        if not isinstance(casos,dict) or not casos or not casos.keys()<=regras.keys():
            raise ValueError("Catálogo anterior incompatível")
        historicas={k:regras[k] for k in casos}
        esperado=dict(imagem=rev["sha256"],original=rev["shaOriginal"],
                      selecao=rev["shaSelecao"],revisao=c["shaRevisaoAnterior"],regras=historicas)
        if not registro.is_file() or json.loads(registro.read_text())!=esperado:
            raise ValueError("Inspeção anterior ausente ou divergente")
        erros,_=conferir(p,rev)
        if erros:
            raise ValueError("Preservação anterior inválida: "+", ".join(erros))
        s,atual=ant,anterior
    if bases:
        raiz=(s.parent/atual["correcao"]["base"]).resolve()
        if raiz in bases:
            raise ValueError("Base original reutilizada como saída")
        bases.add(raiz)
        protegidos=bases | vistos | {x for x in referencias(origem,plano) if isinstance(x,Path)}
        if (origem.parent/plano["destino"]).resolve() in protegidos:
            raise ValueError("Destino sobrescreve uma versão anterior")
    return bases
