"""A walk across the old towpath. Cut, leaned and chipped individual flags.
No new walkable collision. Tops of the stone faces are within 18mm of the
greybox, and the exposed joint bed is the existing ground. Units are metres.
"""
from bian_mesh import *
from math import ceil

SPAN=7.2
WIDTH=8.64
def courses(seed,start,stop,num,ease):
    spans=[seed.uniform(1-ease,1+ease) for _ in range(num)]
    div=sum(spans)
    return [start+(stop-start)*sum(spans[:i])/div for i in range(num+1)]

def slab(m,L,H,A,B,gutter=0.,breaker=False,mend=False):
    rng=m.rng
    u=rng.uniform
    # Adjacent stones preserve the underlying packer's courses, but the
    # worn corners no longer describe a perfect rectangle.
    x=(L+H)/2
    y=(A+B)/2
    dx=(H-L)*.5
    dy=(B-A)*.5
    broad=cos(1.27*x+.38*sin(3*y))*.5+cos(1.89*y-.34*x)*.5
    h=u(.0105,.01355)+broad*.00191-gutter*.00453
    tone=u(.066,.812)
    if mend:tone=u(.691,.839)
    if breaker:
        phi=u(.26,.81)
        dx0,dx1=dx*(phi*2-1),dx*min(.67,max(-.73,phi*2+u(-1.42,-.58)))
        parts=[[(-dx,-dy),(dx0,-dy),(dx1,dy),(-dx,dy)],
               [(dx0,-dy),(dx,-dy),(dx,dy),(dx1,dy)]]
    else:parts=[[(-dx,-dy),(dx,-dy),(dx,dy),(-dx,dy)]]
    for piece in parts:
        centre=sum((V((i,j)) for i,j in piece),V((0.,0.)))*.25
        perimeter=[]
        bevel=u(.0054,.0171)
        joint=u(.0016,.0049)
        sx=u(-.00121,.00144)
        sy=u(-.00169,.00186)
        for aa,bb in each(piece,True):
            p,q=V(aa),V(bb)
            length=(p-q).length
            n=max(2,ceil(length/u(.148,.267)))
            c0=u(.009,.061) if not mend else .019
            c1=u(.009,.063) if not mend else .018
            turn=u(-.0023,.0023)
            for j in range(n+1):
                f=(j+u(-.206,.206))/n
                if j==0:f=min(c0/length,.244)
                if j==n:f=1-min(c1/length,.226)
                base=p.lerp(q,f)
                toward=centre-base
                inset=joint+u(-.0006,.0016)+turn*(f-.5)
                ding=0.
                if rng.random()<(.077 if mend else .151):
                    ding=u(.004,.037)
                distance=max(.043,toward.length)
                rise=h+sx*base.x+sy*base.y+u(-.00079,.00081)
                perimeter.append((base,toward/distance,inset,ding,rise))
        # Reserve the integer part of V for gutter staining. The
        # local UV is flipped into glTF by Blender's exporter.
        if abs(y)>3.66:tone+=2.
        elif abs(y)>3.11:tone+=1.
        layers=[]
        # Undercut right down to the old mortared bed, a wet facet,
        # then a visibly abraded face. No triangles below the old ground.
        for k in range(3):
            points=[]
            for v,d,inset,chip,rise in perimeter:
                edge=[0.,.337,1.][k]
                # Keep the very narrow drain edges ordered even with a deep chip.
                depth=min(inset+(bevel+chip)*edge,.64*(v-centre).length)
                q=v+d*depth
                level=(.00084 if not k else max(.00137,rise*(.758 if k==1 else .961)-chip*(.142 if k==1 else .041)))
                points.append((x+q.x,y+q.y,min(.0173,level)))
            layers.append(m.ids(points))
        mat='RiverFlag'
        for j,(one,two) in enumerate(each(layers)):
            for k in range(len(one)):
                nxt=(k+1)%len(one)
                t=tone+.002*k
                high=.0049 if j==0 else bevel+.012
                low=.0010 if j==0 else .0049
                m.face(mat,[one[k],one[nxt],two[nxt],two[k]],[(low,t),(low,t+.002),(high,t+.002),(high,t)])
        mid=m.ids([(x+centre.x,y+centre.y,min(h+u(-.00068,.00114),.0176))])[0]
        for k,(a,b) in enumerate(each(layers[-1],True)):
            t=tone+.002*k
            m.face(mat,[a,b,mid],[(bevel+.012,t),(bevel+.012,t+.002),(.137,tone+.019)])
    return h
def fallen(m,x,y,z,r):
    start=len(m.v)
    u=m.rng.uniform
    ang=u(0,tau)
    length=u(.62,1.32)*r
    w=length*u(.136,.272)
    dp=V((cos(ang),sin(ang),0))
    dr=V((-sin(ang),cos(ang),0))
    P=V((x,y,z))
    alias=u(.02,.839)
    warp=u(-.0047,.0098)
    for side in (-1,1):
        leaf=[]
        for i in range(5):
            t=i/4.
            spine=P+dp*((t-.5)*length)+dr*.0089*sin(pi*t)+Z*max(-.0025,warp*sin(1.33*pi*t))
            tip=spine+dr*side*w*max(.021,sin(pi*t)**.712)*(1.+.159*cos(i*1.29))+Z*(.002+.003*(1-t))
            leaf.append((spine,tip))
        rings=[m.ids(p) for p in leaf]
        for j,(a,b) in enumerate(each(rings)):
            f0=alias+.112*j/4
            f1=alias+.112*(j+1)/4
            q=(a[0],a[1],b[1],b[0])
            uv=((0,f0),(1,f0),(1,f1),(0,f1))
            if side==1:q=q[::-1];uv=uv[::-1]
            m.face('PlaneLeaf',q,uv,True)
    m.beds.append((start,len(m.v),'blade'))

def rill(m,y,span,k):
    u=m.rng.uniform
    cuts=courses(m.rng,-span*.5,span*.5,14,.469)
    # Dark joint, worn edges and stone covers laid over a narrow drain.
    m.box('Rill',(0,y,.0008),(span,.180,.0012))
    for j,(a,b) in enumerate(each(cuts)):
        w=b-a
        if (j+k)%6==0 or (j+k)%5==0:
            slab(m,a,b,y-.089,y+.089,1.,False,True)
            if w>.25:
                for dx in (-.119,.02,.119):
                    if w*.5>abs(dx)+.038:
                        first=len(m.v)
                        # A tapered rebate, split at the centre, follows the crown.
                        m.patch('Rill',[[(.5*(a+b)+dx+sign*(.012-.005*abs(t)**3),y+.045*t,.002)
                                          for sign in (-1,1)] for t in (-1,-.75,0.,.75,1.)])
                        m.beds.append((first,len(m.v),'slot'))
        else:
            for d in (-1,1):
                slab(m,a,b,y+.062*d-.025,y+.062*d+.025,.693,False,True)
            for i in range(m.rng.randint(1,6)):
                fallen(m,u(a,b),y+u(-.042,.042),.0039,u(.033,.088))
            for i in range(m.rng.randint(4,9)):
                p=V((u(a,b),y+u(-.07,.07),u(.00121,.00349)))
                r=u(.0031,.0212)
                m.melon('Rill',p,r,r*.62,r*.432,5,2)
def leaves(m,y,n,range_y):
    u=m.rng.uniform
    for group in range(n):
        xc=u(-3.31,3.31)
        yc=y+u(-range_y,range_y)
        for i in range(m.rng.randint(7,16)):
            x=xc+u(-.29,.28);k=yc+u(-.15,.128)
            fallen(m,x,k,u(.0134,.0189),u(.048,.136))
        for i in range(3):
            P=V((xc+u(-.064,.064),yc+u(-.067,.092),.01466))
            Q=P+V((u(-.19,.175),u(-.135,.149),.003))
            start=len(m.v)
            m.rod('Rill',P,Q,u(.0018,.0041),4,.0017,False)
            m.beds.append((start,len(m.v),'twig'))
def settle(m):
    # Raycast against the actual hand-set stones in Blender coordinates.
    # Leaves bridge the cracks. They touch the crown, not a flat elevation.
    from mathutils.bvhtree import BVHTree
    triangles=[]
    for i,f in enumerate(m.f):
        if m.slots[m.index[i]]!='RiverFlag':continue
        for j in range(2,len(f)):
            triangles.append((f[0],f[j-1],f[j]))
    tree=BVHTree.FromPolygons(m.v,triangles,all_triangles=True)
    def contact(x,y):
        hit=tree.ray_cast((x,y,.080),(0,0,-1),.082)[0]
        if hit is not None:return max(.0003,hit.z)
        if abs(abs(y)-3.761)<.0899:return .0014
        return .0001
    def lift(ids):
        return max(contact(*m.v[i][:2])-m.v[i][2] for i in ids)
    for start,end,kind in m.beds:
        ids=range(start,end)
        up=lift(ids)
        for i in ids:
            x,y,z=m.v[i]
            if kind=='slot':z=contact(x,y)+.00042
            elif kind=='blade':
                z=min(contact(x,y)+.0048,z+up+.00049)
            else:z=z+up+.00032
            m.v[i]=(x,y,z)
        if kind=='blade':assert -.00053<=lift(ids)<=-.00046
    # Small fallen chips lodge in the silt next to each drain. Partially
    # sink them into the surface so the fragment does not balance on a point.
    m.part='Road grit'
    u=m.rng.uniform
    for side in (-1,1):
        for _ in range(21):
            xc=u(-3.4,3.4)
            yc=side*u(3.21,4.058)
            for _ in range(m.rng.randint(5,16)):
                x=xc+u(-.152,.152)
                y=yc+u(-.164,.164)
                radius=u(.0039,.019)
                centre=V((x,y,contact(x,-y)-.00065))
                m.melon('Rill',centre,radius,radius*u(.39,.89),radius*u(.324,.659),5,2)
    return m

def road(idx):
    m=Kit('Stoneway'+str(idx))
    m.beds=[]
    u=m.rng.uniform
    # The passage is 8.64 m wide. Dark gutters mark the boundary of
    # the cart road. Block widths and the broken stone pairs are unique.
    ys=courses(m.rng,-3.671,3.671,12+idx%4,.275)
    for col,(a,b) in enumerate(each(ys)):
        m.part='Course %02d'%(col+1)
        count=6+(col+idx)%3
        for j,(x1,x2) in enumerate(each(courses(m.rng,-SPAN*.5,SPAN*.5,count,.323))):
            if (col+idx)%7==3 and j==2:
                seam=u(.43,.57)*(b-a)+a
                for c,d in ((a,seam),(seam,b)):
                    cuts=courses(m.rng,x1,x2,3,.386)
                    for start,end in each(cuts):slab(m,start,end,c,d,0.,False,True)
            else:
                slab(m,x1,x2,a,b,.126*(col%3),u(0,1)<.118)
    m.part='Open joints and covered drains'
    for sign in (-1,1):
        rill(m,sign*3.761,SPAN,idx)
        for k in range(2):
            cy=sign*(3.851+.2345*(k+.5))
            for j,(x1,x2) in enumerate(each(courses(m.rng,-SPAN*.5,SPAN*.5,8+k*4,.21))):
                slab(m,x1,x2,cy-.11725,cy+.11725,.232,False,k==0)
    m.part='Fallen plane leaves'
    for side in (-1,1):
        leaves(m,side*3.427,2+idx%2,.615)
    for i in range(m.rng.randint(6,21)):
        fallen(m,u(-3.47,3.47),u(-3.61,3.61),u(.0147,.0184),u(.048,.105))
    return settle(m)
def author():
    return [road(i) for i in range(6)]
