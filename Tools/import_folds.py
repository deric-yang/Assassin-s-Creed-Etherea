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

plans=json.loads((root/'Design/Survey/FourHalls.json').read_text(encoding='utf8'))
ink=root/'SourceAssets/Handscroll/FourHalls.png'
assert hashlib.sha256(ink.read_bytes()).hexdigest()==plans['painting']
assert hashlib.sha256((root/plans['input']).read_bytes()).hexdigest()==plans['survey']
assert hashlib.sha256((root/plans['built']).read_bytes()).hexdigest()==plans['installed']
assert load('T_FourHalls',ink)==tuple(plans['size'])
