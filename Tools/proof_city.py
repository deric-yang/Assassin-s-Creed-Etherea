"""Render one of the Blender composition cameras without changing the source file."""
import sys, bpy, json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
bpy.ops.wm.open_mainfile(filepath=str(ROOT/'SourceAssets/Architecture/RainOnTheBian.blend'),load_ui=False)
args=sys.argv[sys.argv.index('--')+1:]
sc=bpy.context.scene
assert sc.name=='Rain on the Bian'
assert len(sc.objects)==json.loads((ROOT/'QA/blender_city.json').read_text())['objects']
sc.render.resolution_percentage=int(args[1]) if len(args)>1 else 77
sc.cycles.samples=int(args[2]) if len(args)>2 else 7
sc.render.threads_mode='FIXED';sc.render.threads=3
sc.render.use_persistent_data=False
for a in args[0].split(','):
    sc.frame_set(1+48*int(a))
    print('BIAN CITY CAMERA',sc.camera.name,len(sc.objects),flush=True)
    sc.render.filepath=str(ROOT/'QA'/('CityStudy_'+a+'.png'))
    bpy.ops.render.render(write_still=True)
