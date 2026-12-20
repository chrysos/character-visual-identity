"""python3 mapa.py dados.json painel.html"""
import base64,json,sys
from pathlib import Path
def build(src,dst):
    data=json.loads(src.read_text())
    assert len(data['photos'])>=2
    for photo in data['photos']:
        path=src.parent/photo['file']
        mime={'.jpg':'jpeg','.jpeg':'jpeg','.png':'png','.webp':'webp'}[path.suffix.lower()]
        photo['uri']='data:image/'+mime+';base64,'+base64.b64encode(path.read_bytes()).decode()
        assert len(photo['p'])==len(data['labels'])
        assert all(len(p)==2 and all(isinstance(x,(int,float)) for x in p) for p in photo['p'])
    template=Path(__file__).with_name('mapa.html').read_text()
    dst.write_text(template.replace('/*DATA*/',json.dumps(data,allow_nan=False).replace('<',r'\u003c')))
if __name__=='__main__':
    build(*map(Path,sys.argv[1:]))
