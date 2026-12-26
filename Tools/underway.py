"""West stair, overburden and the blind turn beneath the outer farm.
World metres. The two long profiles of the excavated passage are shared
by the dressed hills and the four collision slabs in town.Layout.
"""
from math import hypot, atan2, degrees
WELL=(-174.42,-168.98,-20.23,4.25)
LAND=(-171.70,-17.51,-10.42)
THROAT=(-200.,-168.85,-20.35,-14.67)

def divided(rect,hole):
    x0,x1,y0,y1=rect
    a,b,c,d=hole
    assert x0<a<b<x1 and y0<c<d<y1
    return [(x0,a,y0,y1),(b,x1,y0,y1),(a,b,y0,c),(a,b,d,y1)]

def cut(m):
    """Trim only crossing faces of the two terrain skins. Preserve the
    original per-corner UVs, winding and smooth groups on all new edges.
    Vertical cuts are closed by the lined walls of the descent.
    """
    west=m.name=='OrchardRidge'
    assert west or m.name=='Headwaters'
    # Vertex coordinates in Kit are mirrored in Y for export to Blender.
    def local(rect,margin=0.):
        a,b,c,d=rect
        x=0 if west else 31
        return a-x-margin,b-x+margin,-d-margin,-c+margin
    mouth=local(WELL,.12 if west else .17)
    elbow=local(THROAT)
    def outside(poly,b):
        x=[p[0] for p in poly]
        y=[p[1] for p in poly]
        return min(x)>=b[1] or max(x)<=b[0] or min(y)>=b[3] or max(y)<=b[2]
    def slices(poly,b):
        if outside(poly,b):return [poly]
        parts=[]
        for axis,k,sign in [(0,b[0],1),(0,b[1],-1),(1,b[2],1),(1,b[3],-1)]:
            yes=[];no=[]
            i=poly[-1]
            a=sign*(i[axis]-k)
            for j in poly:
                t=sign*(j[axis]-k)
                if (a<0<t or t<0<a):
                    w=a/(a-t)
                    p=tuple(i[l]+w*(j[l]-i[l]) for l in range(5))+(None,)
                    yes.append(p);no.append(p)
                if t<=0:no.append(j)
                if t>=0:yes.append(j)
                i=j;a=t
            if len(no)>=3:parts.append(no)
            if len(yes)<3:break
            poly=yes
        return parts
    faces=[];index=[];uv=[];smooth=[]
    vi={}
    def vertex(p):
        if p[5] is not None:return p[5]
        pt=tuple(round(q,7) for q in p[:3])
        if pt not in vi:vi[pt]=len(m.v);m.v.append(pt)
        return vi[pt]
    def keep(i,f,tex):
        faces.append(f);uv.extend(tex);smooth.append(m.smooth[i]);index.append(m.index[i])
    offset=0
    n=0
    slot=m.slots.index('Laurel')
    for i,f in enumerate(m.f):
        t=m.uv[offset:offset+len(f)]
        offset+=len(f)
        if m.index[i]!=slot or m.v[f[0]][0]<elbow[0]-5. or m.v[f[0]][0]>mouth[1]+6. or abs(m.v[f[0]][1])>28.:
            keep(i,f,t);continue
        poly=[(*m.v[j],*tex,j) for j,tex in zip(f,t)]
        deep=not west and min(v[2] for v in poly)<-1.
        if outside(poly,mouth) and (not deep or outside(poly,elbow)):
            keep(i,f,t);continue
        n+=1
        for piece in slices(poly,mouth):
            for sub in (slices(piece,elbow) if deep else [piece]):
                ids=tuple(vertex(p) for p in sub)
                if len(set(ids))>=3:keep(i,ids,[p[3:5] for p in sub])
    assert offset==len(m.uv)
    print('BIAN quarry',m.name,n,len(faces)-len(m.f),'new vertices',len(vi))
    m.f,m.index,m.uv,m.smooth=faces,index,uv,smooth

def basement(box,x0,x1,y0,y1,zc,depth):
    # Avoid clipping the large triangular caps with a concave L-shaped
    # polygon. A deep slot through the right-angle landing clears the old
    # false foundation even when the camera is trailing on the upper run.
    a,b,c,d=WELL
    u,v,w,h=THROAT
    for x,X,y,Y in ((x0,u,y0,y1),(u,v,y0,w),(u,a-.13,h,y1),
                    (a-.13,v,d+.22,y1),(v,x1,y0,y1)):
        box('Laurel',(.5*(x+X)-31.,.5*(y+Y),zc),(X-x,Y-y,depth))
