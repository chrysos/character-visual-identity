"""Pré-validação comum à seleção e à revisão final."""
import hashlib,json,sys
from pathlib import Path
from identidade import matriz,selecionar,caminho_matriz
from preservacao import ler,FALHAS

def conferir(p,d):
    m=matriz(p,d)
    if m: selecionar(p,d,m)
    from vestuario import selecao
    errors=selecao(p.parent,d)
    from vistas import validar
    errors.extend(validar(d))
    from preservacao import preparar,FALHAS,atributos
    try:
        atributos(p,d)
        preparar(p,d)
        from historico import anteriores
        anteriores(p,d)
        import fotometria
        fotometria.preparar(p,d)
        import geometria
        geometria.preparar(p,d)
    except FALHAS as exc:
        errors.append("Plano de preservação inválido: "+str(exc))
    regions={'testa','bochecha','boca'} | set(d.get('recorrencias',[]))
    seen=set()
    hashes=set()
    if not 0<len(d['anexos'])<=d['limite']: errors.append('Quantidade de anexos inválida')
    consultas=d.get('consulta',[])
    if d['recorrencias'] and any(a.get('regioes') for a in d['anexos']):
        errors.append('Em recorrência, manter amostras regionais em consulta, fora dos anexos')
    if any(a.get('tipo')!='foto_real' or not a.get('regioes') for a in consultas):
        errors.append('Consulta exige foto real e regiões identificadas')
    for a in d['anexos']+consultas:
        name=a['arquivo']
        f=p.parent/name
        if not f.is_file() or hashlib.sha256(f.read_bytes()).hexdigest()!=a['sha256']:
            errors.append(name+' · ausente ou alterado')
            continue
        if a['sha256'] in hashes: errors.append(name+' · duplicado')
        hashes.add(a['sha256'])
        if a.get('tipo')=='matriz' and m and a in d['anexos'] and a['inspecao']=='identidade' and a['papel'].strip():
            continue
        if a['inspecao']!='limpa' or not a['papel'].strip():
            errors.append(name+' · amostra com defeito ou sem inspeção e função confirmadas')
            continue
        if a['tipo'] not in ('historica','geometria','foto_real','detalhe','sintetica'):
            errors.append(name+' · origem desconhecida')
        if d['recorrencias'] and a['tipo']=='sintetica':
            errors.append(name+' · substituir retrato sintético integral por guia de forma ou detalhe isolado')
        if a['regioes']:
            if a['tipo']!='foto_real' or not a.get('fonte','').strip() or a.get('compativel') is not True:
                errors.append(name+' · falta foto real com fonte e compatibilidade verificadas')
            else: seen.update(a['regioes'])
    for r in sorted(regions-seen): errors.append('Sem amostra real validada · '+r)
    if not d.get('identidade') or d['identidade'] not in [a['arquivo'] for a in d['anexos']]:
        errors.append('Falta referência de identidade')
    if not errors:
        from duplicatas import conferir_fontes,conferir_vistas
        from PIL import Image
        conferir_fontes([p.parent/a["arquivo"] for a in d["anexos"]+consultas])
        if d["escopo"] in ("rosto","corpo","figurino completo"):
            fontes=set()
            for bloco,k in (("fotografia","referencia"),("geometria","referencia"),("correcao","base")):
                item=d.get(bloco)
                if isinstance(item,dict) and item.get(k):
                    fontes.add((p.parent/item[k]).resolve())
            for fonte in fontes:
                with Image.open(fonte) as im:
                    conferir_vistas(im,d["vistas"])
    return errors,m

def vincular(p,d):
    s=(p.parent/d["selecao"]).resolve()
    plano=json.loads(ler(s,d["shaSelecao"]))
    from dispensas import destino,comparar_arquivos,base_local
    destino(s,plano,p,d)
    erros,m=conferir(s,plano)
    for a in plano["anexos"]+plano.get("consulta",[]):
        if a["sha256"]==d["sha256"]:
            erros.append("Autocomparação com anexo ou consulta: "+a["arquivo"])
    if erros:
        return erros,m
    caminho=caminho_matriz(s,plano)
    if caminho is not None:
        if not d.get("matriz") or caminho_matriz(p,d)!=caminho:
            erros.append("Matriz da seleção omitida ou substituída na revisão")
        if d.get("shaMatriz")!=m["sha256"]:
            erros.append("Hash da imagem da matriz ausente ou divergente")
    elif caminho_matriz(p,d) is not None or d.get("shaFichaMatriz"):
        erros.append("Matriz não vinculada à seleção")
    permitidos={(s.parent/a["arquivo"]).resolve()
                for a in plano["anexos"]+plano.get("consulta",[])}
    for bloco,chave in (("fotografia","referencia"),("geometria","referencia"),("correcao","base")):
        obj=plano.get(bloco)
        if isinstance(obj,dict) and obj.get(chave):
            permitidos.add((s.parent/obj[chave]).resolve())
    from historico import anteriores
    bases=anteriores(s,plano)
    if (p.parent/d["imagem"]).resolve() in bases:
        raise ValueError("Destino sobrescreve uma versão anterior")
    for fonte in permitidos | bases:
        comparar_arquivos(fonte,p.parent/d["imagem"],local=base_local(s,plano,d,fonte,bases))
    if plano["escopo"] in ("rosto","corpo","figurino completo"):
        from duplicatas import conferir_vistas
        from PIL import Image
        with Image.open(p.parent/d["imagem"]) as im:
            conferir_vistas(im,plano["vistas"])
    for nome,caso in d.get("casos",{}).items():
        if caso and (p.parent/caso["referencia"][0]).resolve() not in permitidos:
            erros.append("Referência de revisão fora da seleção: "+nome)
    return erros,m

if __name__=="__main__":
    try:
        p=Path(sys.argv[1]).resolve()
        errors,_=conferir(p,json.loads(p.read_text()))
    except FALHAS+(IndexError,) as exc:
        errors=["Seleção inválida: "+str(exc)]
    print("\n".join(errors) if errors else "Seleção documental completa. Conferir anexos efetivos.")
    sys.exit(2 if errors else 0)
