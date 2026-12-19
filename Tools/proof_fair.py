"""Check the portable collection after reopening. The editable file stays untouched."""
from pathlib import Path
import bpy,sys
root=Path(__file__).resolve().parents[1]
args=sys.argv[sys.argv.index('--')+1:]
bpy.ops.wm.open_mainfile(filepath=str(root/'Distribution/Workshop'/f'{args[0]}.blend'),load_ui=False)
s=bpy.data.scenes['Lantern Mountain']
bpy.context.window.scene=s
s.render.resolution_percentage=int(args[1])
s.cycles.samples=int(args[2])
s.render.threads_mode='FIXED';s.render.threads=3
s.render.use_persistent_data=False
for step in args[3:]:
    s.frame_set(int(step))
    s.render.filepath=str(root/'QA'/('WorkshopSpring'+step+'.png'))
    print('Fair check',step,s.camera.name,flush=True)
    bpy.ops.render.render(write_still=True)
