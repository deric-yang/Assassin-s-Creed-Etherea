"""Open-to-sky light well above the Moon Bridge. Axes are gameplay metres.

The shaft leans up toward the actual stupa. At datum the opening stops
short of the west quay slab. Nothing penetrates the walk-in staircase.
Rendering, stonework and rejection of floating foliage use the same planes.
"""
from math import hypot,atan2

# Inward normals at the datum, and signed change with height. The eastern
# bevel meets a vertical stop before the mouth of the old descent.
PLANES=[(1,0,-.16,235.73),(-1,0,1.12,-187.23),(0,1,.216,5.70),
        (0,-1,-.417,22.4),(-1,-1,.443,-171.15),(-1,1,1.2,-184.57),
        (1,1,0.,229.),(1,-1,-.565,252.),(-1,0,0.,-179.22)]
MANTLE=('Headwaters','OrchardRidge','ScreeWest','WesternEscarpment')

def inside(x,y,z,pad=0.):
    return all(a*x+b*y+c*z+d+pad*hypot(a,b)>0. for a,b,c,d in PLANES)

def keep_ledge(row):
    # The full and --carry paths can both contain the uncut planting
    # survey. Only drop high accents, never the steps or their guard rails.
    p=row.split()
    if p[0] not in ('bay','bud') or p[-2]!='0':return True
    x,y,z=map(float,p[2:5])
    return not(-249.<x<-177. and z>-10. and abs(y-10.)<29. and inside(x,y,z,2.4))

def polygon(z):
    # Counter-clockwise from +X looking down from above.
    points=[]
    for i,(a,b,c,d) in enumerate(PLANES):
        r=-(c*z+d)
        for u,v,w,s in PLANES[:i]:
            t=-(w*z+s)
            det=a*v-b*u
            if not det:continue
            x=(r*v-t*b)/det
            y=(t*a-r*u)/det
            if inside(x,y,z,.0001):
                points.append((x,y))
    return sorted(points,key=lambda p:atan2(p[1]-9.,p[0]+212.))

def planting_base(key,survey=False):
    """Regrow the unbroken substrate for deterministic scatter. Making the
    quarry changes the number of hits on seeded rays. This keeps every
    plant and rock outside the pocket in its original, reviewed position.
    The offline cache is optional and never enters the game content.
    """
    from bian_mesh import OUT,export_one
    import hashlib,bpy
    import bian_horizon,bian_ridge
    name='SM_'+key+'.glb'
    if survey:
        ground=OUT.parents[1]/'QA'/'Eaves'/'Uncut'
        ground.mkdir(exist_ok=True,parents=True)
        if not (ground/name).exists():
            raw=bian_horizon.banks(True) if key=='Headwaters' else bian_ridge.relief(True)
            obj,info=export_one(raw,ground)
            mesh=obj.data
            bpy.data.objects.remove(obj,do_unlink=True)
            bpy.data.meshes.remove(mesh)
            print('BIAN alluvium',key,info['sha256'],flush=True)
        stamp={'Headwaters':'031edbf512f0dc40e6c46fc47bfec0dd3b7deb00acd96738ce4d5d1119882504',
               'OrchardRidge':'c1d7481338a90b5f618b9f157b83822be23461f6c92d1ba9b60452b97387142f'}[key]
        data=(ground/name).read_bytes()
        assert hashlib.sha256(data).hexdigest()==stamp,('Uncut survey mismatch',key)
        return data
    cache=OUT.parents[1]/'QA'/'Eaves'/'Alluvium'
    cache.mkdir(exist_ok=True,parents=True)
    stamp={'Headwaters':'d63f1832016609a03d2ea0757bf3424084c95773e3da1f123a8aca751c53d19a',
           'OrchardRidge':'c9cef654ca87c32de28fd44c2fe15008aa3809f35b2bb1a87cd501b50ce5f9e8'}[key]
    if not (cache/name).exists():
        data=(OUT/name).read_bytes() if (OUT/name).exists() else b''
        if hashlib.sha256(data).hexdigest()==stamp:
            (cache/name).write_bytes(data)
        else:
            raw=bian_horizon.banks() if key=='Headwaters' else bian_ridge.relief()
            obj,info=export_one(raw,cache)
            mesh=obj.data
            bpy.data.objects.remove(obj,do_unlink=True)
            bpy.data.meshes.remove(mesh)
            assert info['sha256']==stamp,('Blender 4.5.17, fresh soil pass required',key)
    data=(cache/name).read_bytes()
    assert hashlib.sha256(data).hexdigest()==stamp,key
    return data

def trim(m):
    """Subtract a convex column in world space. Clip crossing faces only,
    keeping their original winding, UV seams, slots and shading groups.
    Shared edge intersections weld to within a tenth of a micrometre.
    """
    dx,dz=(31.,-.30) if m.name=='Headwaters' else (0.,0.)
    planes=[(a,-b,c,a*dx+c*dz+d) for a,b,c,d in PLANES]
    output=[];uv=[];indices=[];smooth=[]
    new={}
    def part(i,f,texture):
        output.append(f);uv.extend(texture)
        indices.append(m.index[i]);smooth.append(m.smooth[i])
    def node(p):
        if p[-1] is not None:return p[-1]
        q=tuple(round(v,7) for v in p[:3])
        if q not in new:
            new[q]=len(m.v)
            m.v.append(q)
        return new[q]
    def save(i,ring):
        if len(ring)<3:return
        ids=tuple(node(p) for p in ring)
        if len(set(ids))==len(ids):
            part(i,ids,[p[3:5] for p in ring])
    def clip(i,ring):
        for a,b,c,d in planes:
            pos=[];neg=[]
            p=ring[-1]
            lo=a*p[0]+b*p[1]+c*p[2]+d
            for q in ring:
                hi=a*q[0]+b*q[1]+c*q[2]+d
                if lo<-1.e-7 and hi>1.e-7 or hi<-1.e-7 and lo>1.e-7:
                    k=lo/(lo-hi)
                    x=tuple(p[j]+(q[j]-p[j])*k for j in range(5))+(None,)
                    pos.append(x);neg.append(x)
                if hi<=1.e-7:neg.append(q)
                if hi>=-1.e-7:pos.append(q)
                p=q;lo=hi
            save(i,neg)
            if len(pos)<3 or len(neg)==len(ring) and len(pos)==len(ring):break
            ring=pos
    offset=0
    count=0
    # Outcodes provide a cheap common-plane reject. Do not reject by the
    # first vertex: a single basement face spans the entire light well.
    masks=[]
    for x,y,z in m.v:
        if x+dx<-250.:mask=1024
        elif x+dx>-178.:mask=2048
        elif y>18.:mask=4096
        elif y<-40.:mask=8192
        else:
            mask=0
            for j,(a,b,c,d) in enumerate(planes):
                if a*x+b*y+c*z+d<=1.e-7:mask|=1<<j
        masks.append(mask)
    for i,f in enumerate(m.f):
        texture=m.uv[offset:offset+len(f)]
        offset+=len(f)
        common=16383
        for k in f:common &= masks[k]
        if common:
            part(i,f,texture);continue
        poly=[(*m.v[k],*t,k) for k,t in zip(f,texture)]
        if any(all(a*p[0]+b*p[1]+c*p[2]+d<=1.e-7 for p in poly) for a,b,c,d in planes):
            part(i,f,texture);continue
        count+=1
        clip(i,poly)
    assert offset==len(m.uv)
    print('BIAN light well',m.name,'trimmed',count,'delta',len(output)-len(m.f),'new vertices',len(new),flush=True)
    m.f,m.index,m.uv,m.smooth=output,indices,uv,smooth

def rim(angle,z):
    # All heights use corresponding sections even where the bevel ends.
    from math import sin,cos
    nx,ny=cos(angle),sin(angle)
    x0=-212.+.134*z
    y0=9.-.237*z
    radius=min((a*x0+b*y0+c*z+d)/(-a*nx-b*ny)
               for a,b,c,d in PLANES if a*nx+b*ny<-.00001)
    return x0+nx*radius,y0+ny*radius

def contact(angle):
    from foothill import earth
    a,b=-10.,41.
    for j in range(17):
        t=(a+b)*.5
        x,y=rim(angle,t)
        if t<earth(x,y):a=t
        else:b=t
    return a

def regraft(objects):
    """Transplant a handful of trees whose roots the shaft removed.
    Keep IDs, counts, headings and existing foliage batches intact."""
    from foothill import earth
    seeds=[(-241.612,12.24),(-226.13,21.54),(-205.77,21.73),(-189.1,19.08),
           (-209.63,-15.7),(-200.07,-14.32),(-218.54,-16.61),(-235.91,14.23),
           (-230.,-8.31),(-234.95,-5.56),(-237.54,8.8),(-232.11,21.232),
           (-237.69,20.35),(-230.9,22.2),(-198.19,-16.561)]
    moved=[]
    for item in objects:
        if item['mesh'] not in ('SpringGrove','Cypress'):continue
        x,y,z=item['p']
        if not -239.<x<-179. or not -9.<y<26.:continue
        if not any(inside(x,y,z+i,1.82) for i in (0,3,6,9)):continue
        u,v=seeds[len(moved)]
        target=(u,v,earth(u,v)-.925*item['scale'][2])
        assert not inside(*target,.61), (x,y,target)
        moved.append((item['mesh'],(x,y,z),target))
        item['p']=target
    return moved
