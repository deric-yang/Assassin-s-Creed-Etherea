"""Replace one existing pavement finish in an already surveyed map.

The usual level build from dress.py makes the same assignment. This
editor command keeps the rest of an existing, signed-off level intact.
No placement, mesh or procedural parameters are editable here.
"""
import hashlib
import json
from pathlib import Path
import unreal as u

root = Path(__file__).resolve().parents[1]
folder = root/'Design/Survey'
record = json.loads((folder/'Registration.json').read_text(encoding='utf8'))
path = 'Content/River/Maps/L_Bian.umap'
asset = '/Game/River/Maps/L_Bian'
material = '/Game/River/Surfaces/M_PilgrimStone'
mesh = '/Game/River/Kit/SM_PuntWalk'
out = root/'QA/Paving.json'
def digest():
    return hashlib.sha256((root/path).read_bytes()).hexdigest()

before = digest()
assert before == record['plate']['basis'][path]
assert not out.exists(), 'Archive the previous editor report'
world = u.EditorLoadingAndSavingUtils.load_map(asset)
assert world and world.get_name() == 'L_Bian'
target = u.load_asset(mesh)
finish = u.load_asset(material)
assert target and finish
actors = u.get_editor_subsystem(u.EditorActorSubsystem)
pieces = [actor.static_mesh_component for actor in actors.get_all_level_actors()
          if isinstance(actor,u.StaticMeshActor) and actor.static_mesh_component.static_mesh == target]
assert len(pieces) == 1
paving = pieces[0]
def slots():
    return [paving.get_material(i).get_name() for i in range(paving.get_num_materials())]
old = slots()
assert old.count('M_Grey') == 1, old
fixed = ['M_PilgrimStone' if x == 'M_Grey' else x for x in old]
assert '-RetonePaving' in u.SystemLibrary.get_command_line()
paving.modify()
paving.set_material(old.index('M_Grey'), finish)
assert slots() == fixed
assert u.EditorLoadingAndSavingUtils.save_map(world,asset)
assert before != digest()
report = dict(probe=record['plate']['probe'], level=path, before=before, after=digest(),
              piece=mesh, old=old, new=slots(), actors=len(actors.get_all_level_actors()))
out.write_text(json.dumps(report,indent=2)+'\n',encoding='utf8')
u.log('BIAN applied wet stone to the inset flags at the ferry')
