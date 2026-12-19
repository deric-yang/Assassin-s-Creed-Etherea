"""Exact triangle overlap in a set of samples. Relative transforms from post_clearance."""
import numpy as np
from pathlib import Path
import sys,json
from mathutils.bvhtree import BVHTree
root=Path(__file__).resolve().parents[1]
qa=root/'QA'
data=np.load(qa/'PostFrames.npz')
hat,faces,b,bi,labels,mats=[data[k] for k in ['h','hi','b','bi','names','mats']]
tree=BVHTree.FromPolygons(hat.tolist(),faces.tolist(),all_triangles=True)
lower=hat.min(axis=0)-.0001
upper=hat.max(axis=0)+.0001
def hits(f,off):
    p=np.einsum("kj,ij->ki",b,f[:3,:3])+f[:3,3]+off
    lo,hi=lower,upper
    if (p[:,2].max()<lo[2]):return 0
    # A separating plane for each of the six edges of the hat bounds.
    # If even one rejects all three corners, that triangle cannot hit.
    mask=np.max(p[bi,2],axis=1)>=lo[2]
    subset=bi[mask]
    if len(subset)==0:return 0
    triangles=p[subset]
    inside=(triangles.min(axis=1)<=hi).all(axis=1)&(triangles.max(axis=1)>=lo).all(axis=1)
    if not inside.any():return 0
    use,indices=np.unique(subset[inside].ravel(),return_inverse=True)
    obj=BVHTree.FromPolygons(p[use].tolist(),indices.reshape(-1,3).tolist(),all_triangles=True)
    return len(tree.overlap(obj))
def check(n,step):
    table={}
    for f,label in zip(mats[::step],labels[::step]):
        table[str(label)]=hits(f,0.)
    summary={}
    for label,count in table.items():
        key=label.split('_')[0]
        sample=summary.setdefault(key,dict(tested=0,colliding=0,max_pairs=0))
        sample['tested']+=1
        if count:
            sample['colliding']+=1
            if sample['max_pairs']<count:sample.update(max_pairs=count,peak=label)
    total=sum(i>0 for i in table.values())
    # At pick-up, the register is stowed 1.741 s after approach began,
    # i.e. 1.254 s into Gather. For conservatism retain another .18 s.
    carried=[k for k,v in table.items() if v and not(k.startswith('Gather_') and float(k.split('_')[1])>1.434)]
    print('Potentially visible intersections',len(carried))
    print('Overlap',n,total,'/',len(table),'poses in',len(summary),'moves')
    print([(k,v['colliding'],v['peak']) for k,v in summary.items() if v['colliding']])
    (qa/(n+'.json')).write_text(json.dumps(dict(collisions=total,visible_hits=carried,samples=len(table),summary=summary,counts=table),indent=2))
args=sys.argv[sys.argv.index('--')+1:]
check(args[0],int(args[1]) if len(args)>1 else 1)
