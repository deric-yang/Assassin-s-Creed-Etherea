"""Replay Unreal camera CSV through Blender. Measure static nearby occluders in a 5x3 patch.
Excludes skeletal meshes, FX displacement, collision-only brushes, opacity and backface tests.
Probe distances are along the lens axis. Exact frames use world transforms in metres.
"""
import sys,math,json,csv,bpy,argparse,itertools
from pathlib import Path
from mathutils import Euler,Vector as V,Matrix
from mathutils.bvhtree import BVHTree
import numpy as np
root=Path(__file__).resolve().parents[1]
lib=root/'SourceAssets'/'Architecture'
cli=argparse.ArgumentParser()
cli.add_argument('run')
cli.add_argument('--step',type=int,default=2)
cli.add_argument('--offset',type=int,default=54)
cli.add_argument('--fps',type=float,default=30)
cli.add_argument('--far',type=float,default=2.35)
cli.add_argument('--alias')
cli.add_argument('--layout',action='store_true')
cli.add_argument('--rebuild',nargs='+',default=[])
args=cli.parse_args(sys.argv[sys.argv.index('--')+1:])
dest=root/'QA/Lens'/(args.alias or args.run)
dest.mkdir(parents=True,exist_ok=True)
kit=json.loads((lib/'kit.json').read_text())
objects=json.loads((root/'Design/city.json').read_text())['objects']
if args.layout:
    sys.path.insert(0,str(root/'Tools'))
    from placement import Layout,Scheme
    objects=Scheme(Layout()).things
def transform(o):
    x,y,z=o['p']
    m=Euler(tuple(map(math.radians,(o['roll'],-o['pitch'],-o['yaw']))),'XYZ').to_matrix() @ Matrix.Diagonal(V(o['scale']))
    return V((x,-y,z)),m
def bounds(o):
    k=kit[o['mesh']]
    p,m=transform(o)
    corners=np.array([p+m @ V(corner) for corner in itertools.product(*zip(k['min'],k['max']))])
    return corners.min(0),corners.max(0)
mins,maxs=np.array([bounds(o) for o in objects]).transpose(1,0,2)
with (root/'Saved'/'Checks'/args.run/'Picture.csv').open(encoding='utf-8-sig') as f:
    tape=list(csv.DictReader(f))[::args.step]
def setup(r):
    p=V((float(r['x']),-float(r['y']),float(r['z'])))
    yaw,pitch=map(math.radians,(float(r['yaw']),float(r['pitch'])))
    orient=Euler((0,-pitch,-yaw),'XYZ').to_matrix()
    d=math.tan(math.radians(float(r['fov'])/2))
    rays=[orient @ V((1,-2*d*i,2*d*j*9/16)) for i in (-.132,-.066,0,.066,.132) for j in (-.18,0,.18)]
    c=np.array([p]+[p+args.far*ray for ray in rays])
    near=np.nonzero(((mins<c.max(0))&(maxs>c.min(0))).all(1))[0]
    return p,rays,near
allframes=[setup(r) for r in tape]
needed={objects[j]['mesh'] for _,_,cand in allframes for j in cand}
with bpy.data.libraries.load(str(lib/'Joinery.blend'),link=False) as (src,dst):
    dst.objects=[name for name in src.objects if name[3:] in needed]
catalog={o.name[3:]:o.data for o in dst.objects}
if args.rebuild:
    sys.path.insert(0,str(root/'Tools'))
    for group in args.rebuild:
        for kitpart in __import__('bian_'+group).author():
            if kitpart.name in needed:catalog[kitpart.name]=kitpart.build().data
missing=needed-set(catalog)
assert not missing,missing
trees={}
def structure(name):
    if name not in trees:
        data=catalog[name]
        trees[name]=BVHTree.FromPolygons([v.co for v in data.vertices],[p.vertices[:] for p in data.polygons])
    return trees[name]
hits={}
events=[]
with (dest/'Trace.csv').open('w',encoding='utf-8',newline='') as f:
    writer=csv.writer(f)
    writer.writerow(['frame','time','mark','index','mesh','n','central','distance','slots','x','y','z'])
    for frame,(r,(p,rays,cand)) in enumerate(zip(tape,allframes)):
        for j in cand:
            j=int(j)
            o=objects[j]
            name=o['mesh']
            tree=structure(name)
            t,m=transform(o)
            inv=m.inverted()
            origin=inv@(p-t)
            blocked={}
            for idx,ray in enumerate(rays):
                v=inv@ray
                _,_,pol,dist=tree.ray_cast(origin,v,v.length*args.far)
                if pol is not None:
                    material=catalog[name].materials[catalog[name].polygons[pol].material_index].name
                    blocked[idx]=(dist/v.length,material)
            if not blocked:continue
            n=len(blocked)
            center=7 in blocked
            closest=min(b[0] for b in blocked.values())
            slots=sorted({b[1] for b in blocked.values()})
            fr=int(r['frame'])
            sec=round((fr-args.offset)/args.fps,3)
            writer.writerow([fr,sec,r['mark'],j,name,n,int(center),round(closest,3),' '.join(slots),r['x'],r['y'],r['z']])
            if n<3 and not center and closest>.45:continue
            if j not in hits or fr>hits[j]['through']+args.step*3:
                hits[j]=dict(start=sec,through=fr,index=j,mesh=name,folder=o['folder'],focus=0,near=0,peak=0,closest=999.,worst=sec,slots=[],at=[float(r[k]) for k in ('x','y','z')],mark=r['mark'])
                events.append(hits[j])
            h=hits[j]
            h.update(through=fr,end=sec,focus=h['focus']+args.step*center,near=h['near']+args.step*(closest<.6),closest=round(min(h['closest'],closest),3),slots=sorted(set(h['slots']+slots)))
            if h['peak']<n:h.update(peak=n,worst=sec,at=[float(r[k]) for k in ('x','y','z')])
(dest/'Events.json').write_text(json.dumps(events,ensure_ascii=False,indent=1))
print('LENS',len(tape),'frames',len(needed),'meshes',len(events),'events',sum(e['focus'] for e in events),'central probes')
