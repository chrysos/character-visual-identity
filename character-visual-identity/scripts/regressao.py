"""Uso: python3 regressao.py revisao.json. Pareceres são humanos."""
import sys, json, base64, subprocess, hashlib
from pathlib import Path
from html import escape as esc

p = Path(sys.argv[1]).resolve()

from tempfile import NamedTemporaryFile

def gravar(path,texto):
    with NamedTemporaryFile(dir=path.parent,delete=False,mode="w",encoding="utf-8") as f:
        f.write(texto)
    Path(f.name).replace(path)

def publicar(texto):
    gravar(p.with_suffix(".html"),texto)

def executar():
    if len(sys.argv)!=2 and not (len(sys.argv)==4 and sys.argv[2]=="--confirmar"):
        raise ValueError("Uso: regressao.py revisao.json [--confirmar CODIGO]")
    from prevenir import vincular
    from preservacao import FALHAS
    def bloquear(erros):
        resumo="\n".join(erros)
        publicar('<!doctype html><meta charset="utf-8"><h1>Bloqueada</h1><pre>'+esc(resumo)+'</pre>')
        print(resumo)
        print("Bloqueada")
        sys.exit(2)

    try:
        raw=p.read_bytes()
        data=json.loads(raw)
        falhas_selecao,m=vincular(p,data)
    except FALHAS+(IndexError,) as exc:
        bloquear(["Vínculo inválido: "+str(exc)])
    if falhas_selecao:
        bloquear(falhas_selecao)
    rules = json.loads(Path(__file__).with_name('regras.json').read_text())
    def file(name):
        return p.parent / name
    def digest(name):
        return hashlib.sha256(file(name).read_bytes()).hexdigest()
    def crop(name, box):
        x,y,w,h = box
        if min(x,y)<0 or min(w,h)<=0:
            raise ValueError(box)
        raw = subprocess.check_output(['magick',str(file(name)),'-crop',
            f'{w}x{h}+{x}+{y}','+repage','png:-'])
        if raw[16:24] != w.to_bytes(4,'big') + h.to_bytes(4,'big'):
            raise ValueError(box)
        return '<img width="'+str(w)+'" src="data:image/png;base64,'+base64.b64encode(raw).decode()+'">'
    sha = digest(data['imagem'])
    if sha != data['sha256'] or digest(data['original']) != data['shaOriginal']:
        bloquear(['Arquivo mudou. Refazer a inspeção e os hashes.'])
    plano = json.loads(file(data["selecao"]).read_bytes())
    trama = {}
    if "capilar" in plano or any(k.lower() in ("cabelo","hair") for k in plano["preservar"]):
        from capilar import validar as validar_cabelo
        erros = validar_cabelo(p.parent, plano.get("capilar"), data, trama)
        if erros:
            bloquear(erros+[json.dumps(trama,ensure_ascii=False)])
    kind = data['tipo']
    if kind not in ('bruta','retocada') or (kind=='bruta') != (sha==data['shaOriginal']):
        bloquear(['Conferir proveniência'])
    from vistas import validar
    if validar(data): bloquear(validar(data))
    angles = data['vistas']
    if not angles or len(set(angles))!=len(angles):
        bloquear(['Conferir vistas'])
    from preservacao import avaliar
    falhas,medidas=avaliar(p,data)
    blocked=bool(falhas)
    parts=["<h2>Preservação</h2>",esc(json.dumps(medidas,ensure_ascii=False))]
    for erro in falhas:
        print(erro)
        parts.append("<p>"+esc(erro)+"</p>")
    import vestuario
    lacunas,cobertura=vestuario.revisar(p,data)
    blocked=blocked or bool(lacunas)
    parts.append("<h2>Curadoria das referências</h2>")
    for lacuna in lacunas:
        print(lacuna)
        parts.append("<p>"+esc(lacuna)+"</p>")
    parts.append("<details><summary>Origens por vista</summary><pre>"+esc(json.dumps(cobertura,ensure_ascii=False,indent=2))+"</pre></details>")
    import fotometria
    if trama:
        parts.append("<h2>Textura capilar</h2><pre>"+esc(json.dumps(trama,ensure_ascii=False,indent=2))+"</pre>")
    alertas,foto=fotometria.avaliar(p,data)
    blocked=blocked or bool(alertas)
    parts.append("<h2>Controle fotográfico</h2>")
    for alerta in alertas:
        print(alerta)
        parts.append("<p>"+esc(alerta)+"</p>")
    parts.append("<details><summary>Medições regionais</summary><pre>"+esc(json.dumps(foto,ensure_ascii=False,indent=2))+"</pre></details>")
    import geometria
    desvios,geo=geometria.avaliar(p,data)
    blocked=blocked or bool(desvios)
    parts.append("<h2>Geometria entre vistas</h2>")
    for desvio in desvios:
        print(desvio)
        parts.append("<p>"+esc(desvio)+"</p>")
    parts.append("<details><summary>Correspondências</summary><pre>"+esc(json.dumps(geo,ensure_ascii=False,indent=2))+"</pre></details>")
    from identidade import revisar,conferir_pontos
    from vistas import recorte,ocultacao,registrar
    from parecer import conforme,faciais,justificativa
    from PIL import Image
    s=file(data["selecao"]).resolve()
    from preservacao import ler
    plano=json.loads(ler(s,data["shaSelecao"]))
    with Image.open(file(data["imagem"])) as im:
        tamanho=im.size
    alinhada=data["escopo"] in ("rosto","corpo","figurino completo")
    for vista,grupo in data.get("pontos",{}).items():
        if vista not in angles:
            raise ValueError("Vista desconhecida · "+vista)
        conferir_pontos({vista:grupo},tamanho,angles if alinhada else [vista])
    for falha in faciais(data,s,plano):
        print(falha)
        parts.append("<p>"+esc(falha)+"</p>")
        blocked=True
    if m:
        issues=revisar(data,m,s,plano)
        blocked=blocked or bool(issues)
        parts.append('<h2>Identidade · '+esc(m['versao'])+'</h2>')
        if plano.get("escopo")==data["escopo"] in ("cena","detalhe"):
            for item in issues:
                print(item)
            parts.append("<p>Revisão visual por enquadramento. Sem alinhamento de marcos entre poses.</p>")
            matriz=file(data["matriz"]).resolve().parent/m["arquivo"]
            parts.append('<section style="display:flex;flex-wrap:wrap;gap:1rem">')
            for titulo,fonte in (("Matriz integral",matriz),("Cena candidata" if data["escopo"]=="cena" else "Detalhe candidato",file(data["imagem"]))):
                with Image.open(fonte) as im:
                    imagem=crop(fonte,[0,0,*im.size])
                parts.append('<div style="flex:1;min-width:260px">'+titulo+
                             imagem.replace('<img ', '<img style="max-width:100%;height:auto;zoom:1" ')+'</div>')
            parts.append("</section>")
            resumo="Conferir os pareceres visuais abaixo"
        else:
            resumo="Marcos e grupos da matriz conferidos"
        parts.extend('<p>'+esc(item)+'</p>' for item in issues or [resumo])
        for vista,grupo in data.get("marcosOcultos",{}).items():
            for nome,nota in grupo.items():
                parts.append("<p>Marco oculto · "+esc(" · ".join([vista,nome,nota]))+"</p>")
    if data.get("parecerFacial"):
        parts.append("<h2>Pareceres faciais</h2>")
        for vista,grupo in data["parecerFacial"].items():
            for nome,item in grupo.items():
                parts.append("<p>"+esc(vista+" · "+nome+" · "+json.dumps(item,ensure_ascii=False))+"</p>")
    parts.append('<h2>Atributos preservados</h2>')
    for attr,(ref,status,note) in (data.get('preservados') or {}).items():
        if not ref.strip() or not conforme([status,note]):
            blocked=True
            parts.append("<p>Parecer inválido ou negativo · "+esc(attr)+"</p>")
        parts.append('<p>'+esc(' · '.join([attr,ref,status,note]))+'</p>')
    fontes,amostras={},{}
    if set(data["casos"])-set(rules):
        bloquear(["Regra desconhecida na revisão"])
    for key,rule in rules.items():
        parts.append('<h2>'+esc(rule)+'</h2><section>')
        case = data['casos'].get(key)
        if not case:
            blocked=True
            parts.append('Sem avaliação</section>')
            continue
        ref,box,label = case['referencia']
        if set(case)-set(angles)-{"referencia"}:
            bloquear(["Vista desconhecida na regra · "+key])
        if not justificativa(label):
            raise ValueError("Descrição da referência insuficiente · "+key)
        with Image.open(file(ref)) as im:
            recorte(box,im.size,["referência"],"referência")
        registrar(fontes,file(ref).resolve(),key,box)
        parts.append('<article>Referência'  +crop(ref,box)+esc(label)+'</article>')
        for angle in angles:
            item = case.get(angle)
            if not item:
                blocked=True
                parts.append('<article>'+esc(angle)+' · pendente</article>')
                continue
            box,status,note = item
            if status=="oculta":
                if box is not None:
                    raise ValueError("Região oculta exige recorte nulo")
                ocultacao(s,plano,"regra",key,angle,note)
                parts.append("<article>"+esc(angle)+" · oculta · "+esc(note)+"</article>")
                continue
            recorte(box,tamanho,angles if alinhada else [angle],angle)
            registrar(amostras,angle if alinhada else "imagem",angle+" · "+key,box)
            if not conforme([status,note]):
                print("Parecer inválido ou negativo ·",key,angle)
                parts.append("<p>Parecer inválido ou negativo · "+esc(angle)+"</p>")
                blocked=True
            parts.append('<article>'+esc(angle)+crop(data['imagem'],box)+'<b>'+esc(status)+'</b> '+esc(note)+'</article>')
        parts.append('</section>')

    if p.read_bytes()!=raw or digest(data['imagem'])!=sha or digest(data['original'])!=data['shaOriginal']:
        bloquear(["Arquivos alterados durante a inspeção"])
    erros,_=vincular(p,data)
    if erros:
        bloquear(erros)
    registro=p.with_suffix(".inspecao.json")
    vinculo=dict(imagem=sha, original=data["shaOriginal"], selecao=data["shaSelecao"],
                 revisao=hashlib.sha256(raw).hexdigest(), regras=rules)
    codigo=hashlib.sha256(json.dumps(vinculo,sort_keys=True).encode()).hexdigest()
    if not blocked:
        if len(sys.argv)==4:
            if sys.argv[3]!=codigo:
                bloquear(["Código de inspeção divergente"])
            gravar(registro,json.dumps(vinculo,ensure_ascii=False,indent=2))
        if not registro.is_file() or json.loads(registro.read_text())!=vinculo:
            blocked=True
            print("Inspeção pendente ou divergente")
            parts.insert(0,"<p>Inspeção pendente ou divergente. Confira os recortes e os pareceres antes de confirmar.</p><code>--confirmar "+codigo+"</code>")
    result = 'Bloqueada' if blocked else 'Conferências concluídas · aguarda aprovação editorial'
    page = """<!doctype html><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1">
    <title>Inspeção visual</title><style>body{font:16px/1.5 system-ui;background:#faf8f2;color:#232e32;margin:4vw}section{display:flex;gap:24px;overflow:auto}article{flex:1;min-width:225px}h2{font-size:18px;margin-top:44px}img{display:block;margin:15px 0;zoom:var(--z,3)}button{padding:10px}small{overflow-wrap:anywhere}</style>
    <button onclick="document.body.style.setProperty('--z',1)">100%</button>
    <button onclick="document.body.style.setProperty('--z',3)">300%</button>"""
    page += '<h1>'+esc(data['titulo'])+' · '+kind+' · '+result+'</h1><p>Inspeção humana. '+esc(data['contexto'])+'</p><small>SHA-256 '+sha+'</small>'+''.join(parts)
    publicar(page)
    print(result)
    sys.exit(2 if blocked else 0)

if p.suffix.lower()!=".json":
    sys.exit("Informe uma revisão JSON")
publicar('<!doctype html><meta charset=utf-8><h1>Bloqueada</h1>Execução incompleta')
try:
    executar()
except Exception as exc:
    publicar('<!doctype html><meta charset=utf-8><h1>Bloqueada</h1><pre>'+esc(str(exc))+'</pre>')
    print("Bloqueada",exc)
    sys.exit(2)
