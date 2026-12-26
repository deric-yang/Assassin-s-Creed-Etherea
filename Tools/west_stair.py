"""Apply just the foundation edit to a dressed L_Bian.

A fresh level.py build uses the same four recorded slabs through town.
The retained actor keeps material, lighting channels and collision settings.
The second pass is a read-only check, including after reopening the map.
"""
import unreal as u
from pathlib import Path
import json
ROOT=Path(__file__).resolve().parents[1]
src=json.loads((ROOT/'Design/layout.json').read_bytes())['boxes']
rows=[r for r in src if r['name'].startswith('Quay_Stair')]
assert len(rows)==4
asset='/Game/River/Maps/L_Bian'
world=u.get_editor_subsystem(u.EditorActorSubsystem)
level=u.EditorLoadingAndSavingUtils.load_map(asset)
assert level and level.get_name()=='L_Bian'
u.log('BIAN west level loaded')
actors=world.get_all_level_actors()
xyz=lambda v:[v.x,v.y,v.z]
def near(v,ref):return max(abs(a-b) for a,b in zip(xyz(v),ref))<.001
def find(n):return [a for a in actors if a.get_actor_label()==n]
def fit(a,r):
    a.set_actor_label(r['name'])
    assert a.set_actor_location(u.Vector(*(100.*v for v in r['p'])),False,True)
    a.set_actor_scale3d(u.Vector(*r['size']))
def check(a,r):
    assert a.get_actor_label()==r['name']
    assert near(a.get_actor_location(),[v*100. for v in r['p']])
    assert near(a.get_actor_scale3d(),r['size'])
    c=a.static_mesh_component
    assert c.static_mesh.get_name()=='Cube'
    assert c.get_collision_enabled()!=u.CollisionEnabled.NO_COLLISION
    p=c.get_material(0).get_path_name()
    u.log('BIAN west opening '+repr((r['name'],p,xyz(a.get_actor_location()),xyz(a.get_actor_scale3d()))))
    return p
old=[a for a in actors if a.get_actor_label().startswith('Quay_Foundation') and near(a.get_actor_location(),[-12156,0,-275])]
if old:
    assert len(old)==1 and not any(find(r['name']) for r in rows)
    a=old[0]
    assert near(a.get_actor_scale3d(),[126.88,500.,5.5])
    assert '-VerifyOnly' not in u.SystemLibrary.get_command_line()
    inventory=[a]
    a.modify()
    for r in rows[1:]:
        other=world.spawn_actor_from_class(u.StaticMeshActor,u.Vector(*(v*100. for v in r['p'])))
        other.set_folder_path(a.get_folder_path())
        other.static_mesh_component.set_static_mesh(a.static_mesh_component.static_mesh)
        other.static_mesh_component.set_material(0,a.static_mesh_component.get_material(0))
        inventory.append(other)
    for a,r in zip(inventory,rows):fit(a,r)
    assert len(set(check(a,r) for a,r in zip(inventory,rows)))==1
    assert len(world.get_all_level_actors())==len(actors)+3
    assert u.EditorLoadingAndSavingUtils.save_map(level,asset)
else:
    assert all(len(find(r['name']))==1 for r in rows)
    assert len(set(check(find(r['name'])[0],r) for r in rows))==1
u.log('BIAN four foundation slabs. West stair mouth open.')
