"""Render selected frames from the portable project with its own animation and cameras."""
from pathlib import Path
import bpy,sys
ROOT=Path(__file__).resolve().parents[1]
bpy.ops.wm.open_mainfile(filepath=str(ROOT/'Distribution/Workshop/WingsOverTheBian.blend'),load_ui=False)
scene=bpy.data.scenes['Wings over the Bian']
bpy.context.window.scene=scene
scene.render.resolution_percentage=50
scene.cycles.samples=5
scene.cycles.max_bounces=3
scene.cycles.use_adaptive_sampling=True
scene.render.use_persistent_data=True
scene.cycles.device='CPU'
target=ROOT/'QA/BlenderWings'
target.mkdir(exist_ok=True)
for f in map(int,sys.argv[sys.argv.index('--')+1:]):
    scene.frame_set(f)
    print('FLIGHT',f,scene.camera.name,flush=True)
    scene.render.filepath=str(target/f'Flight_{f:04}.png')
    bpy.ops.render.render(write_still=True,scene=scene.name)
