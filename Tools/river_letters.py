"""Bring the four original album leaves into the illustrated atlas."""
from pathlib import Path
import hashlib, sys, json
sys.path.insert(0,str(Path(__file__).resolve().parent))
from handscroll import root,load
folder=root/'SourceAssets'/'Wishes'
sheets=json.loads((folder/'Commission.json').read_text(encoding='utf-8'))['sheets']
assert [s['path'] for s in sheets]==['Turn.png','Eighth.png','Grass.png','Knot.png']
for page in sheets:
    file=folder/page['path']
    assert hashlib.sha256(file.read_bytes()).hexdigest()==page['sha256']
    assert load('T_Wish'+file.stem,file)==tuple(page['dimensions'])==(1536,1024)
