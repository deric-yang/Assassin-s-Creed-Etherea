"""Children need their own inverse binds, separate from adult coats."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent))
from flow_import import u,E,ROOT,SOURCE,ARGS,json,load,pull,read,changed
def child(name):
    folder='/Game/River/People/'+name
    adult=load(folder+'/SK_'+name)
    src=SOURCE/name/'Prepared'
    out=ROOT/'QA'/name/'Small'
    out.mkdir(exist_ok=True,parents=True)
    dest=folder+'/Small'
    key='SK_'+name+'Small'
    body=dest+'/'+key
    receipt=out/'body.json'
    fit=read(src/'Small/fit.json')
    glb=src/'Small'/(name+'.glb')
    if changed(receipt,fit,glb,[body]):
        pull(glb,dest,key,load(body).skeleton if E.does_asset_exist(body) else None)
    mesh=load(body)
    assert mesh.skeleton and adult.skeleton!=mesh.skeleton
    shapes=[m.get_name() for m in mesh.get_editor_property('morph_targets')]
    assert sorted(shapes)==sorted(fit['targets']),(shapes,fit['targets'])
    mesh.set_editor_property('materials',adult.get_editor_property('materials'))
    E.save_loaded_asset(mesh,False)
    receipt.write_text(json.dumps(dict(sha256=fit['sha256'],asset=body,skeleton=mesh.skeleton.get_path_name(),targets=shapes),indent=2))
    bank=read(src/'SmallFlow/motion.json')
    moves=src/'SmallFlow'/(name+'.glb')
    clips={k:dest+'/Moves/'+name+k for k in bank['animations']}
    record=out/'import.json'
    if changed(record,bank,moves,clips.values()):
        pull(moves,dest+'/Moves',None,mesh.skeleton,True)
    saved={}
    for k,path in clips.items():
        clip=load(path)
        assert mesh.skeleton==clip.get_editor_property('skeleton')
        seconds=clip.get_play_length()
        exp=bank['animations'][k]
        assert abs(seconds-exp['seconds'])<.0045
        saved[k]=dict(length=round(seconds,6))
        if hasattr(clip,'get_number_of_sampled_keys'):
            saved[k]['keys']=int(clip.get_number_of_sampled_keys())
            assert saved[k]['keys']==exp['frames']
    record.write_text(json.dumps(dict(sha256=bank['sha256'],skeleton=mesh.skeleton.get_path_name(),moves=saved),indent=2))
    u.log('BIAN_CHILD '+str((name,len(shapes),len(saved))))
    return mesh.skeleton.get_path_name()
all_names=json.loads((ROOT/'Content/River/Data/Children.json').read_text())
assert len(set(child(k) for k in all_names))==len(all_names)
