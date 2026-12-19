"""Bake all ready biped rigs once, and maintain a small explicit Unreal import list."""
import sys, json, traceback
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
import weave_motion as wm
from check_motion import document
parts=json.loads((ROOT/'Design/people.json').read_text())
todo={'FerryRunner':'r01'}
errors={}
for name,body in parts.items():
    path=ROOT/'SourceAssets/Characters'/name
    rev='r01'
    if not (path/'rig.glb').is_file() or name in ('Chestnut','Miller'):continue
    try:
        if not (path/'Prepared'/rev/'motion.json').is_file():
            if not getattr(wm,'LIBRARY',None):wm.LIBRARY=wm.load_motion()
            wm.bake(name,body['height'],False,rev)
        if not (ROOT/'QA'/name/rev/'poses.jpg').is_file():
            document(name,rev,['Rest,0,.2','Walk,58,.4','Talk,10,.26','Wave,35,.33'])
        todo[name]=rev
    except Exception:
        errors[name]=traceback.format_exc()
        print(name,errors[name],flush=True)
for name in ('Chestnut','Miller'):
    rev='r05'
    if (ROOT/'QA'/name/rev/'stance.json').is_file():todo[name]=rev
(ROOT/'Design/import_people.json').write_text(json.dumps(todo,indent=2))
(ROOT/'QA/skin_errors.json').write_text(json.dumps(errors,indent=2))
print('Checked',len(todo),'pending corrections',list(errors),flush=True)
if errors:sys.exit(1)
