"""Prepare held-object versions. No live skin morph or secondary vertex buffer."""
from handcraft import generate
from pathlib import Path
import json
ROOT=Path(__file__).resolve().parents[1]
folk=json.loads((ROOT/'Content/River/Data/Riverfolk.json').read_text())['residents']
batches={
    'PaperGrip':sorted(set(r['skin'] for r in folk if r.get('canopy'))),
    'ToolGrip':['Woodworker','SilkDyer','Matron','Embroiderer','Runner','InkMaster','Hauler','Fisher','Traveller','Musician','Baker']
}
if __name__=='__main__':
    for rev,names in batches.items():
        for name in names:generate(name,rev,True,'l' if rev=='PaperGrip' else 'lr')
    (ROOT/'Design/grip_variants.json').write_text(json.dumps(batches,indent=1))
