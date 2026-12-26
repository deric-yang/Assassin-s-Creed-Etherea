"""Separate shoes and trouser legs accidentally joined by a scan.

Work on the rigged derivative. The original Tripo source, texture atlas and
23 joint reference transforms stay immutable. Cut along the medial plane
below the crotch. Cap both side openings, refine the inner cloth for the
knee bend and fold cross-leg weights onto the correct limb. Metric glTF.
"""
from collections import defaultdict
import numpy as np
from stride_rig import mag,smooth,unit
import shapely
import networkx as nx

# Normalised inseam heights. The outer split tunics remain closed at the waist.
PANELS={'Meadow':.383,'Sparrow':.383,'CourtHost':.356,'TeaScout':.349,'RedStitch':.298}
CUT=.000137

def islands(segments):
    # Texture breaks duplicate vertices on an otherwise closed surface.
    graph=nx.Graph()
    for a,b in segments:
        if a!=b:graph.add_edge(a,b)
    tips=sorted(z for z in graph if graph.degree(z)==1)
    assert len(tips)==2,'Check the crotch height'
    loops=[]
    for part in nx.connected_components(graph):
        ends=[key for key in part if graph.degree(key)==1]
        assert len(ends) in (0,2),('broken loop',len(ends))
        if len(ends)==2:graph.add_edge(*ends)
        contours=nx.cycle_basis(graph.subgraph(part),min(part))
        for arc in contours:
            poly=shapely.Polygon(arc)
            if poly.area>1.e-13:loops.append(poly)
    result=shapely.Polygon()
    for poly in loops:result=result.symmetric_difference(shapely.make_valid(poly))
    return result,tips

def divide(body,base,v,norm):
    H=body.h;cut=PANELS[body.name]*H
    joints=body.g.doc['skins'][0]['joints']
    k=[body.g.doc['nodes'][i]['name'] for i in joints]
    wt=np.stack([body.weight([name]) for name in k],axis=1)
    table=np.c_[body.v,v,norm,body.uv,wt]
    x=table[:,0]-CUT
    tri=body.tri
    span=x[tri]
    split=(span.min(1)<0.)&(span.max(1)>0.)&(body.v[tri,1].min(1)<cut)
    # Cache cuts by original edge. The two panels intentionally do not share
    # indices even where they are coincident in the bind.
    extra=[];signs=[];replace=[];lookup={};seam={};lines=[]
    def vertex(record,sign):
        extra.append(record)
        signs.append(sign)
        return len(table)+len(extra)-1
    def key(q):return (round(float(q[1]),8),round(float(q[2]),8))
    def crossing(a,b,sign):
        a,b=sorted((a,b))
        if (a,b,sign) not in lookup:
            f=x[a]/(x[a]-x[b])
            r=table[a]+f*(table[b]-table[a])
            r[0]=CUT
            lookup[a,b,sign]=(vertex(r,sign),key(r))
            seam[key(r)]=r
        return lookup[a,b,sign]
    for f in tri[split]:
        for sign in [1,-1]:
            face=[];line=[]
            a=f[2]
            for b in f:
                if x[a]*x[b]<0.:
                    point,mark=crossing(a,b,sign)
                    face.append(point)
                    line.append(mark)
                if x[b]*sign>0.:face.append(b)
                a=b
            for i in range(1,len(face)-1):replace.append([face[0],face[i],face[i+1]])
            if sign==1:lines.append(tuple(line))
    # Continue each cut through just the one triangle above the join.
    # Both new edges there have identical coordinates, UVs and weights.
    touch={tuple(sorted((a,b))) for a,b,s in lookup}
    split_ids=np.where(~split & (span.min(1)<0.) & (span.max(1)>0.))[0]
    for j in split_ids:
        a,b,c=tri[j]
        for i in range(3):
            if tuple(sorted((a,b))) in touch:
                assert min(table[a,1],table[b,1])>=cut
                point,_=crossing(a,b,1)
                replace.extend([[a,point,c],[point,b,c]])
                split[j]=True
                break
            a,b,c=b,c,a
    region,(A,B)=islands(lines)
    # Constrained triangles retain all boundary samples, even concave shoes
    # and the separate openings through the fabric above an instep.
    caps=shapely.get_parts(shapely.constrained_delaunay_triangles(region))
    rim=list(seam)
    patch=[seam[p].copy() for p in rim]
    ref={p:i for i,p in enumerate(rim)}
    faces=[]
    for p in caps:
        line=list(p.exterior.coords)[:3]
        arr=[ref[tuple(mark)] for mark in line]
        if not p.exterior.is_ccw:arr.reverse()
        faces.append(arr)
    assert faces
    boundary=set()
    for a,b in lines:boundary.add(tuple(sorted((ref[a],ref[b]))))
    targets=np.asarray([p[1:3] for p in patch])
    # Long edges inside a trouser leg would cut straight through a bent
    # knee. Both triangles sharing an edge receive the same midpoint.
    for depth in range(12):
        mid={}
        work=[]
        for face in faces:
            a,b,c=face
            for side in range(3):
                e=tuple(sorted((a,b)))
                if e not in boundary and mag(patch[a][1:3]-patch[b][1:3])>H*.019:
                    if e not in mid:
                        q=(patch[a]+patch[b])*.5
                        mid[e]=len(patch)
                        patch.append(q)
                a,b,c=b,c,a
            def pieces(a,b,c):
                for _ in range(3):
                    j=mid.get(tuple(sorted((a,b))))
                    if j is not None:
                        pieces(a,j,c);pieces(j,b,c)
                        return
                    a,b,c=b,c,a
                work.append([a,b,c])
            pieces(*face)
        faces=work
        if not mid:break
    for d in (1,-1):
        # Inner panels sample a short strip on the corresponding fold.
        # Do not interpolate atlas coordinates across unrelated UV islands.
        inside={}
        for a,b,c in faces:
            q=(patch[a]+patch[b]+patch[c])/3.
            refst=seam[rim[np.argmin(mag((targets-q[1:3])*[1.6,1.]))]]
            value=[]
            for i in [a,b,c]:
                row=patch[i].copy()
                row[6:9]=[-d,0.,0.]
                row[9:11]=refst[9:11]+np.clip(.044*(row[1:3]-refst[1:3]),-.0016,.0016)
                # Explicit seam UVs, consistent positions and weights.
                pick=(i,tuple(row[9:11]))
                if pick not in inside:inside[pick]=vertex(row,d)
                value.append(inside[pick])
            if d>0:value.reverse()
            replace.append(value)
    data=np.vstack([table,np.asarray(extra)])
    faces=np.vstack([tri[~split],replace]).astype(int)
    sign=np.r_[np.sign(x),signs]
    high=data[:,1]
    release=1.-smooth(cut-.071*H,cut,high)
    open_seam=1.-smooth(cut*.43,cut,high)
    p=data[:,3:6].copy()
    # The cut is jagged where the last strip of triangles crosses the
    # inseam. The two sides must meet only on the segment closing it.
    # Keeping the full top row coincident creates double faces.
    a,b=seam[A][1:3],seam[B][1:3]
    ij=np.flatnonzero((np.arange(len(p))>=len(table)) & (high>=cut-.04*H))
    local=data[ij,1:3]-a
    d=b-a
    f=np.clip(local@d/(d@d),0.,1.)
    w=mag(local-f[:,None]*d)
    high_tab=.0024*H*smooth(.0000001,.012*H,w)*smooth(cut-.04*H,cut,high[ij])
    p[ij,0]+=sign[ij]*high_tab
    normal=unit(data[:,6:9])
    st=data[:,9:11]
    w=data[:,11:].copy()
    for side,d in [('l',1.),('r',-1.)]:
        keep=sign==d
        pc=body.P['calf_'+side]
        foot=body.P['foot_'+side]
        toward=smooth(foot[1]+.012,pc[1],high)
        src=(1.-toward)*foot[0]+toward*pc[0]
        dst=(1.-toward)*base.P['foot_'+side][0]+toward*base.P['calf_'+side][0]
        gap=np.maximum(H*.008,d*(dst-src))
        pos=data[:,0]+d*gap
        p[keep,0]+=(pos[keep]-p[keep,0])*open_seam[keep]
        for bone in ['thigh_','calf_','foot_','ball_']:
            mine=k.index(bone+side)
            other=k.index(bone+('r' if d>0 else 'l'))
            change=w[keep,other]*release[keep]
            w[keep,mine]+=change
            w[keep,other]-=change
    ids=np.argsort(-w,axis=1,kind='stable')[:,:4]
    strengths=np.take_along_axis(w,ids,axis=1)
    strengths/=strengths.sum(axis=1,keepdims=True)
    assert np.isfinite(p).all() and np.isfinite(strengths).all()
    # Check the seam after welding only positions at float32 precision.
    _,index=np.unique(p.astype('<f4'),axis=0,return_inverse=True)
    top=index[faces]
    edge=np.vstack((top[:,:2],top[:,1:],top[:,[2,0]]))
    side=np.where(edge[:,0]<edge[:,1],1,-1)
    _,ix,n=np.unique(np.sort(edge,axis=1),axis=0,return_counts=True,return_inverse=True)
    assert np.all(n==2) and not np.any(np.bincount(ix,side)),(body.name,np.unique(n,return_counts=True))
    print('split',body.name,'edges',len(lines),'cap faces',len(caps),'vertices',len(data),'triangles',len(faces))
    return p,normal,st,ids,strengths,faces
