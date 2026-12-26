"""Secondary ledges on the bare shoulders seen from the river and upper town.

The two source surfaces are the precise exported triangulations. Existing
summit pines and cliff ribs have separate UV ranges and are not terrain.
Keep visible tips and the heels of strata clear of the signed paths.
"""
from math import pi,tau,sin,cos,hypot,atan2
import hashlib,json,struct
from collections import Counter
from pathlib import Path
import numpy as np
from mathutils.bvhtree import BVHTree
from bian_mesh import Kit,V,Z,OUT
from bian_woodland import ray,leaf

def surface():
    chunks=[];base=[];start=0
    catalog=json.loads((OUT/'kit.json').read_text())
    for key,x,z in (('Headwaters',31.,-.3),('OrchardRidge',0.,0.)):
        data=(OUT/('SM_'+key+'.glb')).read_bytes()
        assert hashlib.sha256(data).hexdigest()==catalog[key]['sha256']
        size=struct.unpack_from('<I',data,12)[0]
        doc=json.loads(data[20:20+size])
        def view(index):
            a=doc['accessors'][index]
            b=doc['bufferViews'][a['bufferView']]
            assert not b.get('byteStride')
            dtype={5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']]
            width={'SCALAR':1,'VEC2':2,'VEC3':3}[a['type']]
            pos=28+size+b.get('byteOffset',0)+a.get('byteOffset',0)
            return np.frombuffer(data,dtype,count=a['count']*width,offset=pos).reshape(-1,width)
        for group in doc['meshes'][0]['primitives']:
            mat=doc['materials'][group['material']]['name']
            if mat not in ('Mat_Laurel','Mat_Moss','Mat_Brick','Mat_Haze'):continue
            attrs=group['attributes']
            p=view(attrs['POSITION'])[:,[0,2,1]]+[x,0.,z]
            u=view(attrs['TEXCOORD_0'])[:,0]
            good=(p[:,2]>-1)&(np.abs(p[:,0])<555)&(np.abs(p[:,1])<555)
            good&=(u>=-.2)|((u> -9.5)&(u< -7.95))
            idx=view(group['indices']).reshape(-1,3)[:,[0,2,1]]
            idx=idx[np.all(good[idx],axis=1)]
            ids,mapping=np.unique(idx,return_inverse=True)
            chunks.append(p[ids]);base.append(mapping.reshape(-1,3)+start)
            start+=len(ids)
    return BVHTree.FromPolygons(np.concatenate(chunks).tolist(),np.concatenate(base).tolist(),all_triangles=True)


def crown(m,pt,heading,h,cold):
    """Wind-snapped leaders with the greater mass on the leeward side."""
    r=m.rng;u=r.uniform
    d=ray(heading)
    foot=pt-Z*.41*h
    fork=pt+h*(Z*.46+d*u(.11,.22))
    lip=pt+h*(Z*.921+d*u(.06,.21))
    m.rod('Bark',foot,fork,h*.047,6,h*.031)
    m.rod('Bark',fork,lip,h*.031,5,h*.016)
    count=5 if h>4.4 else 3
    for i in range(count+1):
        side=ray(heading+i*2.398)
        end=i==count
        a=fork.lerp(lip,i/count*.86)
        tip=lip if end else a+side*u(.27,.418)*h+Z*.094*h
        bend=tip.lerp(a,.378)-Z*.068*h
        if not end:
            m.rod('Bark',a,bend,.017*h,4,.011*h)
            m.rod('Bark',bend,tip,.011*h,4,.008*h)
        k=h*u(.282,.411)*(.897 if cold else 1.12)
        hue='FirSpray' if cold or r.random()>.39 else 'ElmSpray'
        # Irregular fan and underside. Each leaf is an overlapping painted
        # branch fan. Offset their tips so light filters through the fringe.
        for j in range(9):
            axis=ray(2.4*j+heading)*u(.742,1.13)
            axis.z=u(-.29,.62)+(.321 if end else 0.)
            leaf(m,hue,tip-axis*k*.212,axis*k,u(-1.05,1.06),k*u(.42,.783))


def fractured(m,rings,root,r,h):
    """Retain all placement decisions, the feet and the line supporting
    the trunk. Make each chipped face broad with smaller arrises. Use
    local samples so no random draws move neighbouring foliage."""
    n=len(rings[0])
    # Intermediate sections keep the undercut at about half height.
    # Insert a little more geometry only on faces within the near belt.
    def ridge(v,i):
        q=v.x*1.46-v.y*.459+.18*v.z
        return (.59*sin(3.3*q+.73*v.z)+.28*cos(v.y*5.26+v.z*3.76)+
                .13*cos(11.13*v.x+v.z*.7+i))
    lines=[]
    for j,row in enumerate(rings):
        if j and (j<=2 or j==len(rings)-2) and r>1.48:
            lines.append([p.lerp(q,.52+.073*ridge(q,i)) for i,(p,q)
                          in enumerate(zip(rings[j-1],row))])
        lines.append(row)
    def curve(q):
        return max(.0,1.-abs(q-.541)*2.01)
    out=[]
    for j,row in enumerate(lines):
        layer=[]
        f=j/(len(lines)-1)
        for i,c in enumerate(row):
            l=row[(i-1)%n]
            d=row[(i+1)%n]
            t=.19+.083*ridge(c,i)
            # Asymmetric shoulders take the sharpest edge off a silhouette.
            for k,p in enumerate((c.lerp(l,t),c.lerp(d,.32-t*.42))):
                x=ridge(p,i*2+k)
                away=V((p.x-root.x,p.y-root.y,0.)).normalized()
                scuff=(.031+.062*curve(f))*x*min(2.17,r)
                layer.append(p+away*scuff+Z*(x*min(.037*h,.075)))
        out.append(layer)
    weather=sin(.327*root.x+.281*root.y+.17*root.z)
    m.profile('CliffBand' if weather<.688 else 'MossySpur',out,True,True)


def ledge(m,base,along,front,r,h,slope,skew,near=False):
    # The near face flakes off in overlapping inclined strata. One chipped
    # edge tracks through every layer. Do not raise free-standing square caps.
    u=m.rng.uniform
    if m.name=='WesternEscarpment' and abs(base.x+217.36)<.13 and abs(base.y+151.79)<.13:
        # Reduce the nose that projected through the retaining wall.
        r*=.417
    width=r*u(.53,.97)
    turning=u(-.16,.17)
    sections=[]
    n=13 if near else 10
    power=u(.753,1.205)
    def edge(t):return abs(t)**power*(1 if t>=0 else -1)
    for j in range(n):
        a=(j+u(-.166,.146))*tau/n
        x=edge(cos(a))*r
        y=edge(sin(a))*width
        jag=u(.79,1.143)
        # Cracks open into the valley. Pull one twin spur back inside
        # the slope so ridges are not made of constant-width columns.
        if j==2 and u(0.,1.)<.65:jag*=.68
        sections.append(((along*x+front*y)*jag,skew*x-slope*y+h*u(-.116,.115)))
    tip=base+Z*h
    pitch=u(.177,.643)
    tooth=u(.19,.45)
    heel=front*r*u(.15,.437)
    def ring(t,w):
        # The heel carries scree, the summit leans back into the slope.
        point=tip+Z*t+heel*(-t/h)+along*turning*t
        return [point+v*(w*u(.893,1.066))+Z*(rise*w+u(-.072,.052)*h*w)
                for v,rise in sections]
    levels=[(-h-.737*r,.814),(-h-.097,1.145),(-.617*h,1.029),
            (-.49*h,.816),(-.441*h,.938),(-.171*h,pitch+.31),(0.,tooth)]
    if not near and r<1.521:levels=levels[:2]+levels[4:]
    rings=[ring(t,w) for t,w in levels]
    # The long-distance pigment in RiverHills has no fine joint detail.
    # The outcrops just beyond the accessible rim need the same rock and
    # rain cuts as the gorge. Distant layers still share the horizon mesh.
    if not near and max(abs(base.x)-187.,abs(base.y)-251.)<78.:
        fractured(m,rings,base,r,h)
    elif near:
        m.profile('MossySpur' if m.rng.random()<.43 else 'CliffBand',rings,True,True)
    else:
        # Same triplanar bedding as the neighbouring hills. The reserve
        # U channel records relative exposure, from the root to the lip.
        lo=len(m.uv)
        m.profile('Moss',rings,True,True)
        for i,(x,y) in enumerate(m.uv[lo:]):
            phase=(i-2*n)/((len(levels)-1)*n*4)
            q=min(1.,max(0.,phase)) if i>=2*n else float(i>=n)
            m.uv[lo+i]=(-12.133-.706*q,y)
    return tip


def author():
    land=surface()
    def cast(x,y):
        p,n,_,_=land.ray_cast(V((x,y,324.)),-Z,322.)
        if p is None or abs(n.z)<.15:return None,None
        return p,n if n.z>0 else -n
    def clearance(p):
        return max(abs(p.x)-187.,abs(p.y)-251.)
    def eligible(p,r):
        if clearance(p)<r+1.47 or abs(p.x)<27.+r:return False
        # The westward shelter, its original pine leaders and cliff must
        # remain visible from the upper balcony of the nearest shrine.
        if -247.-r<p.x< -189.+r and 49.-r<p.y<141.+r:return False
        return True
    for east in (True,False):
        m=Kit(('Eastern' if east else 'Western')+'Escarpment')
        rng=m.rng;u=rng.uniform
        stats=Counter()
        for x in range(16 if east else -476,492 if east else 16,11):
            for y in range(-477,480,11):
                if max(abs(x)-187,abs(y)-251)<-9:continue
                k=V((x+u(-4.98,4.98),y+u(-4.98,4.98),0.))
                if not eligible(k,.8) or k.length>492.:continue
                p,n=cast(k.x,k.y)
                if p is None or p.z<3.71:continue
                far=p.length>365
                toward=V((23.-p.x,-p.y,0.)).normalized()
                # Empty skyline saddles remain open. Where the face is
                # turned away from the viewer, break the upper profile only.
                aspect=n.dot(toward)
                if aspect<-.157 and n.z<.79:continue
                sight=p+Z*(7.12 if far else 3.91)
                if land.ray_cast(sight,toward-Z*.14,54.)[0] is not None:continue
                field=.49+.25*cos(.078*p.x+.04*p.y)+.219*sin(.11*p.y-.083*p.x+.142*p.z)
                wind=atan2(toward.y,toward.x)
                size=(1.446 if far else 1.)*min(1.27,.634+p.z*.016)
                m.part='Stone crests'
                if rng.random()<(.142+.507*field+.357*(1.-n.z)) and p.z>4.:
                    angle=wind+u(-.64,.64)
                    if n.length_squared-n.z*n.z>.096:angle=.0+atan2(n.y,n.x)+u(-.19,.19)
                    front=ray(angle);along=front.cross(Z)
                    radius=u(1.164,4.176)*size
                    pad=(.654+.58*field)
                    h=radius*u(.391,1.56)*pad*(1.212-.48*n.z)
                    skew=u(-.37,.338);slope=u(.133,.552)
                    if not eligible(p,radius*2.):continue
                    stats['ribs']+=1
                    for j in [0,1,-1,2,-2,3][:rng.randint(3,6)]:
                        f=1. if j==0 else u(.431,.926)/(1+.223*abs(j))
                        probe=p+along*j*radius*u(.859,1.371)+front*radius*u(-.35,.695)
                        root,_=cast(probe.x,probe.y)
                        if root is None or abs(root.z-p.z)>2.1*radius or not eligible(root,2.23*f*radius):continue
                        tip=ledge(m,root,along,front,radius*f,h*f,slope,skew)
                        stats['slabs']+=1
                        if j==0 and not far and rng.random()<.255 and radius>2.:
                            crown(m,tip,angle,u(2.44,4.19),True);stats['trees']+=1
                    if n.z<.757:continue
                if not far and rng.random()<.162+.288*(1.-field):
                    m.part='Pines on the ledges'
                    for j in range(rng.randint(2,5)):
                        b,o=cast(p.x+u(-4.,4.),p.y+u(-3.9,3.9))
                        if b is None or o.z<.617 or b.z>75. or not eligible(b,6.):continue
                        crown(m,b,wind+u(-1.46,.79),u(1.791,5.768),b.z>17.)
                        stats['trees']+=1
        print('Escarpment',m.name,dict(stats),len(m.v),flush=True)
        assert stats['slabs']>175 and stats['trees']>23
        # Authoring includes fins; verify the *actual* extent too.
        assert all(abs(x)>187. or abs(y)>251. for x,y,z in m.v)
        yield m
