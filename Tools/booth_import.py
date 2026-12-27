"""Additional market performances. Reuse current UE skeletons, including
the shorter children's binds, and keep the source bank receipts separate."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent))
from flow_import import u,E,ROOT,SOURCE,ARGS,json,load,pull,read,changed

def bring(name,stock,small):
    k='/Game/River/People/'+name
    path='' if stock=='Halt' else '/Small' if small else '/Flow'
    sk=('/Small/SK_'+name+'Small') if small else ('/Flow/SK_Wanderer' if name=='FerryRunner' else '/SK_'+name)
    source=SOURCE/name/'Prepared'/stock
    out=ROOT/'QA'/name/stock
    out.mkdir(exist_ok=True,parents=True)
    record=out/'import.json'
    d=read(source/'motion.json')
    mesh=load(k+sk)
    dest=k+path+'/Moves'
    f=source/(name+'.glb')
    paths={key:dest+'/'+name+key for key in d['animations']}
    if changed(record,d,f,paths.values()):
        # Interchange defaults to the file stem when a bank contains
        # a single take. Keep one stable path per named movement.
        override=name+next(iter(paths)) if len(paths)==1 else None
        pull(f,dest,override,mesh.skeleton,True)
    clips={}
    for key,asset in paths.items():
        a=load(asset)
        assert a.get_editor_property('skeleton')==mesh.skeleton
        duration=a.get_play_length()
        spec=d['animations'][key]
        assert abs(spec['seconds']-duration)<.0045
        n=None
        if hasattr(a,'get_number_of_sampled_keys'):
            n=int(a.get_number_of_sampled_keys())
            assert n==spec['frames'],(asset,n,spec['frames'])
        clips[key]=dict(asset=asset,seconds=round(duration,5),keys=n)
    record.write_text(json.dumps(dict(sha256=d['sha256'],source=f.relative_to(ROOT).as_posix(),skeleton=mesh.skeleton.get_path_name(),clips=clips),indent=2))
    u.log('BIAN_PERFORMANCE '+name+' '+stock+' '+str(list(clips)))
if __name__=='__main__':
    for path in sorted(SOURCE.glob('*/Prepared/*/motion.json')):
        stock=path.parent.name
        if '-Bank=' in ARGS and stock!=ARGS.split('-Bank=')[-1].split()[0]:continue
        if stock in ('Booth','Acclaim','Courtyard','Clatter','PondWalk','Risers','Woodcuts','Oarside','Quay','CartFall','Riding','Halt','FiveHouses','PearlWindow','SilkChamber','AshWatches','UpperHouses'):
            bring(path.parents[2].name,stock,stock=='Courtyard')
