"""Check each escarpment for ungrounded pieces and reserve the crossing headroom."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from bian_mesh import Kit
from bian_buttress import author, RESERVE
import precincts as pl
from foothill import earth


def components(m):
    # The caps and belt of each rock are connected by shared vertex IDs.
    roots=list(range(len(m.v)))
    def find(n):
        while n!=roots[n]:
            roots[n]=roots[roots[n]]
            n=roots[n]
        return n
    for f in m.f:
        a,b=find(f[0]),f[1:]
        for j in b:roots[find(j)]=a
    parts={}
    for j,f in enumerate(m.f):
        parts.setdefault(find(f[0]),[]).append(j)
    return list(parts.values())


def contacts(m):
    v=[Vector((x,-y,z)) for x,y,z in m.v]
    tree=BVHTree.FromPolygons(v,m.f)
    hits=[]
    for a,b,c,d in RESERVE:
        r=Kit('box')
        r.box('Tile',((a+b)/2,-(c+d)/2,12.),(b-a,d-c,40.))
        pairs=tree.overlap(BVHTree.FromPolygons(r.v,r.f))
        if pairs:hits.append((len(pairs),a,b,c,d))
    shapes=components(m)
    ids=[0]*len(m.f)
    support=set()
    area=m.name.removeprefix('RidgeFoot')
    left,right,low,high,datum=pl.TERRACES[area]
    def on_land(p):
        x,y,z=p
        if left+.051<x<right-.051 and low+.051<y<high-.051 and z<datum:return True
        ground=pl.contour(x,y) if -182.2<x<-97.36 and -150.3<y<-21.56 else earth(x,y)
        return p.z<ground-.014
    for i,indices in enumerate(shapes):
        for j in indices:ids[j]=i
        if any(on_land(v[k]) for j in indices for k in m.f[j]):support.add(i)
    paths=set()
    for a,b in tree.overlap(tree):
        i,j=ids[a],ids[b]
        if i!=j:paths.add((min(i,j),max(i,j)))
    count=len(support)
    while True:
        before=len(support)
        for i,j in paths:
            if i in support or j in support:support.update((i,j))
        if len(support)==before:break
    loose=[]
    for i,indices in enumerate(shapes):
        if i in support:continue
        p=[v[k]for j in indices for k in m.f[j]]
        loose.append((i,len(indices),*[tuple(round(g(col),2) for col in zip(*p))for g in (min,max)]))
    print(area,'forms',len(shapes),'direct',count,'joined',len(support)-count,
          'isolated',len(loose),'hits',hits,loose[:8],flush=True)
    return len(loose)+len(hits)


if __name__=='__main__':
    issues=[contacts(m) for m in author() if m.name.startswith('RidgeFoot')]
    assert len(issues)==6 and sum(issues)==0,issues
