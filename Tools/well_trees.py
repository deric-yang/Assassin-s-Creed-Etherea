"""Incremental edit of the existing level. New builds use placement.Scheme.
Ship hills, static actors and batched forest instances in agreement.
"""
from pathlib import Path
import sys,json
import unreal as u
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'Tools'))
from moon_well import regraft
import placement
from town import Layout
catalogue=json.loads((ROOT/'Design/city.json').read_bytes())['objects']
# Recover the prior placements through the same offline source.
import moon_well
moon_well.regraft=lambda objects:None
rows=placement.Scheme(Layout()).things
moves=regraft(rows)
assert len(moves)==11
assert json.loads(json.dumps(rows))==catalogue
path='/Game/River/Maps/L_Bian'
world=u.EditorLoadingAndSavingUtils.load_map(path)
assert world
actors=u.get_editor_subsystem(u.EditorActorSubsystem)
def point(v):return u.Vector(*[float(a)*100. for a in v])
def key(k,v):return k,*(round(x,1) for x in (v.x,v.y,v.z))
plan={key(k,point(p)):point(q) for k,p,q in moves}
after={key(k,point(q)) for k,p,q in moves}
def visit(write=False):
    count=0;done=0
    for actor in actors.get_all_level_actors():
        sm=actor.get_component_by_class(u.StaticMeshComponent)
        if not sm:continue
        m=sm.get_editor_property('static_mesh')
        if not m or m.get_name() not in ('SM_Cypress','SM_SpringGrove'):continue
        name=m.get_name()[3:]
        if isinstance(sm,u.InstancedStaticMeshComponent):
            for n in range(sm.get_instance_count()):
                t=sm.get_instance_transform(n,True)
                k=key(name,t.translation)
                if k in after:done+=1
                if k in plan:
                    if write:
                        actor.modify()
                        sm.modify()
                        t.translation=plan[k]
                        assert sm.update_instance_transform(n,t,True,True,True)
                    count+=1
        else:
            k=key(name,actor.get_actor_location())
            if k in after:done+=1
            if k in plan:
                if write:
                    actor.modify()
                    sm.modify()
                    t=sm.get_editor_property('relative_location')
                    assert key(name,t)==k
                    sm.set_editor_property('relative_location',plan[k])
                count+=1
    u.log('BIAN Tree transplant previous %d current %d'%(count,done))
    return count,done
pending,done=visit()
assert pending+done==len(moves)
if pending:
    visit(True)
    assert visit()==(0,len(moves))
    assert u.EditorLoadingAndSavingUtils.save_map(world,path)
    world=u.EditorLoadingAndSavingUtils.load_map(path)
    assert visit()==(0,len(moves))
