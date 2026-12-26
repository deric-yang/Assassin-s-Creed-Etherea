"""Update just the non-colliding strip of the outer apron in an existing
dressed level. New maps receive the same split from cornlands.blockout.
"""
import unreal as u
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from town import Layout
rows=[r for r in Layout().boxes if r['name']=='Farm_Heel' and r['p'][0]<0]
assert len(rows)==2 and not any(r['block'] for r in rows)
path='/Game/River/Maps/L_Bian'
actors=u.get_editor_subsystem(u.EditorActorSubsystem)
def loc(p):return u.Vector(*[100.*a for a in p])
def close(p,q):return (p-q).length()<.005
def audit():
    result=[]
    for a in actors.get_all_level_actors():
        if not isinstance(a,u.StaticMeshActor):continue
        p=a.get_actor_location()
        if abs(p.x+20100.)>.005 or abs(p.z+283.)>.005:continue
        c=a.static_mesh_component
        if not c.static_mesh or c.static_mesh.get_name()!='Cube':continue
        assert c.get_collision_enabled()==u.CollisionEnabled.NO_COLLISION
        assert c.get_material(0).get_name()=='M_Street'
        result.append(a)
    result.sort(key=lambda a:a.get_actor_location().y)
    u.log('BIAN apron '+str([(a.get_actor_location().y,a.get_actor_scale3d().y) for a in result]))
    if len(result)==1:
        a=result[0]
        assert close(a.get_actor_location(),loc((-201,0,-2.83)))
        assert close(a.get_actor_scale3d(),u.Vector(32.,688.,5.5))
        return a
    assert len(result)==2
    for r,a in zip(rows,result):
        assert close(a.get_actor_location(),loc(r['p']))
        assert close(a.get_actor_scale3d(),u.Vector(*r['size']))
world=u.EditorLoadingAndSavingUtils.load_map(path)
assert world
a=audit()
if a:
    # Commandlets have no viewport for the editor paste/duplicate path.
    old=a.static_mesh_component
    b=actors.spawn_actor_from_class(u.StaticMeshActor,loc(rows[1]['p']),u.Rotator())
    assert b and b!=a
    b.set_actor_label(rows[1]['name'])
    b.set_folder_path('Footprint/Farm')
    new=b.static_mesh_component
    new.set_static_mesh(old.static_mesh)
    new.set_material(0,old.get_material(0))
    new.set_collision_profile_name('NoCollision')
    new.set_collision_enabled(u.CollisionEnabled.NO_COLLISION)
    for r,instance in zip(rows,[a,b]):
        instance.modify()
        sm=instance.static_mesh_component
        sm.modify()
        sm.set_editor_property('relative_location',loc(r['p']))
        sm.set_editor_property('relative_scale3d',u.Vector(*r['size']))
    assert not audit()
    assert u.EditorLoadingAndSavingUtils.save_map(world,path)
    assert u.EditorLoadingAndSavingUtils.load_map(path)
    assert not audit()
