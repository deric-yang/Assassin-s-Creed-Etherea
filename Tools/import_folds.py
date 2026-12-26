"""Register the two small plans in the same colour space as the city."""
from pathlib import Path
import json
import hashlib
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from handscroll import root,load

record=json.loads((root/'Design/Survey/TwoLeaves.json').read_text(encoding='utf8'))
art=root/'SourceAssets/Handscroll/TwoLeaves.png'
assert hashlib.sha256(art.read_bytes()).hexdigest()==record['painting']
assert load('T_TwoLeaves',art)==tuple(record['size'])
