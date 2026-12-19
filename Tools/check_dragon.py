"""Reopen the portable study, inspect keyed transforms and render selected stills."""
from pathlib import Path
import bpy,sys,json
here=Path(__file__).resolve().parent
root=here.parent
sys.path.insert(0,str(here))
from dragon_rig import verify,NAME
path=root/'Distribution/Workshop/DragonGate.blend'
bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False)
proof=verify()
print('EVALUATED',proof,flush=True)
sc=bpy.data.scenes[NAME]
bpy.context.window.scene=sc
sc.render.resolution_percentage=50
sc.cycles.samples=9
sc.render.image_settings.file_format='PNG'
if '--' in sys.argv:
    for k in map(int,sys.argv[sys.argv.index('--')+1:]):
        assert 1<=k<=900
        sc.frame_set(k)
        sc.render.filepath=str(root/('QA/DragonKey%03d.png'%k))
        bpy.ops.render.render(write_still=True,scene=sc.name)
(root/'QA/dragon_checks.json').write_text(json.dumps(proof,indent=2))
