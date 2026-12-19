"""Reopen the portable workfile with no outside texture paths and render selected poses."""
from pathlib import Path
import bpy,sys,json
root=Path(__file__).resolve().parents[1]
file=root/'Distribution/Workshop/NightPost.blend'
info=json.loads(file.with_suffix('.json').read_text())
bpy.ops.wm.open_mainfile(filepath=str(file))
sc=bpy.context.scene
for idx,cmd in enumerate(sys.argv[sys.argv.index('--')+1:]):
    name,clip,t,scale,spp=cmd.split(',')
    lo,hi=info['frames'][clip]
    sc.frame_set(round(lo+float(t)*(hi-lo)))
    sc.camera=bpy.data.objects[name]
    sc.cycles.samples=int(spp)
    sc.render.resolution_percentage=int(scale)
    sc.render.filepath=str(root/f'QA/Coat_{name}_{clip}.png')
    bpy.ops.render.render(write_still=True)
    print('LENS',name,clip,sc.frame_current,flush=True)
