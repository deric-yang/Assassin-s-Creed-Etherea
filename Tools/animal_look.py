"""Check quadruped topology and silhouette before preparing locomotion."""
from check_motion import *
from render_motion import sample
from weave_motion import parents
for name in sys.argv[1:]:
    home=ROOT/'SourceAssets/Characters'/name
    g=GLB(home/('rig.glb' if (home/'rig.glb').is_file() else 'model.glb'))
    s=scene_at(g,{},0)
    at=s.bounds.mean(axis=0); extent=np.ptp(s.bounds,axis=0)
    print(name,s.bounds,flush=True)
    panels=[view(s,a,at,max(extent)*1.03,600,600) for a in (0,85)]
    out=Image.new('RGB',(1200,600))
    for j,p in enumerate(panels):out.paste(p,(600*j,0))
    folder=ROOT/'QA'/name;folder.mkdir(parents=True,exist_ok=True)
    out.save(folder/'rest.jpg',quality=91)
    fs=sample(g,{},0)
    nt=g.doc['nodes']
    par=parents(nt)
    (folder/'joints.txt').write_text('\n'.join('%3d %3d %-30s %6.4f %6.4f %6.4f'%(i,par.get(i,-1),n.get('name'),*fs[i][:3,3]) for i,n in enumerate(nt)))
