"""Add a hand closure to the family's face rigs. Keep the same skeleton."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from flow_import import ROOT,SOURCE,u,E,load,pull,json,changed,read
def add(n):
    src=SOURCE/n/'Prepared'/'Clasp'
    data=read(src/'curl.json')
    path='/Game/River/People/'+n
    prefix='SK_'+n
    folder=path+'/Clasp'
    key=prefix+'Clasp'
    body=folder+'/'+key
    out=ROOT/'QA'/n/'Clasp.json'
    glb=src/(n+'.glb')
    base=load(path+'/Small/'+prefix+'Small' if data['source'] in ('Small','Sapling') else path+'/'+prefix)
    if changed(out,data,glb,[body]):
        pull(glb,folder,key,base.skeleton)
    mesh=load(body)
    assert mesh.skeleton==base.skeleton,n
    targets=[m.get_name() for m in mesh.get_editor_property('morph_targets')]
    assert sorted(targets)==sorted(data['targets']),(targets,n)
    skin=load(path+'/'+data['source']+'/'+prefix+data['source'])
    assert skin.skeleton==base.skeleton,n
    mesh.set_editor_property('materials',skin.get_editor_property('materials'))
    assert E.save_loaded_asset(mesh,False)
    out.write_text(json.dumps(dict(sha256=data['sha256'],skeleton=mesh.skeleton.get_path_name(),
                              asset=body,targets=targets),indent=2))
    u.log('BIAN clasp '+n+' '+str(len(targets)))
for name in json.loads((ROOT/'Content/River/Data/Clasp.json').read_text()):add(name)
