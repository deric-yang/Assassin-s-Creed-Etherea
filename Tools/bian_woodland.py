"""The temple garden. UV.x runs along a rachis, UV.y across the paired leaves.
Each short spray is a separate pitched plane, never camera-facing.
"""
from bian_mesh import Kit, X, Y, Z, V, cos, sin, tau, pi, random


def ray(t):
    return X*cos(t)+Y*sin(t)


def leaf(m, tint, base, shaft, tilt, width):
    # Parallel to the stem at the centre, a slight droop to the tip.
    across=Z.cross(shaft).normalized()
    w=(cos(tilt)*across+sin(tilt)*shaft.normalized().cross(across))*width
    m.face(tint, m.ids([base-w, base+shaft-w, base+shaft+w, base+w]),
           [(0,0),(1,0),(1,1),(0,1)])


def crown(m,seed,c,size,hue,n=11,fir=False,mountain=False):
    """Overlapping twigs with uneven spaces between the fans."""
    rnd=random.Random(seed)
    u=rnd.uniform
    for j in range(n):
        a=j*2.39996+u(-.21,.27)
        d=ray(a)
        b=d*u(.33,.69)
        b.z=u(-.29,.29) if fir else u(-.56,.57)
        joint=c+b*size
        if mountain:
            # Boughs dip under the foliage before rising to their tips.
            # An exposed wheel of rods reads like a bare star from above.
            side=Z.cross(d)
            root=c-Z*.042*size+side*.053*sin(a*3.)*size
            tip=joint-Z*.031*size
            m.rod('Bark',root,tip,.012*size,4,.004*size)
            braid=random.Random(seed*31+j)
            for i in range(4):
                stem=d*braid.uniform(.29,.572)+side*braid.uniform(-.44,.395)+Z*braid.uniform(.118,.351)
                pt=c.lerp(joint,.043+i*.198)
                colour='ElmSpray' if fir and (seed*7+j*5)%13==0 else hue
                leaf(m,colour,pt,stem*size,braid.uniform(-.81,.849),size*braid.uniform(.12,.24))
        else:
            m.rod('Bark',c,joint,.019*size,4,.0072*size)
        count=7 if fir else 6
        for k in range(count):
            turn=(k-count*.5)*.53+u(-.21,.23)
            q=(d+ray(a+turn)*1.3).normalized()
            q.z=u(-.55,.465) if fir else u(-.91,.641)
            q.normalize()
            stem=q*u(.446,.821)*size
            root=c.lerp(joint,u(.372,1.028))
            leaf(m,hue,root,stem,u(-1.25,1.251),stem.length*u(.298,.431))


def mount(fir):
    m=Kit('TempleFir' if fir else 'TempleMaple')
    u=m.rng.uniform
    for j in range(4 if fir else 3):
        m.part='Stepped grove '+str(j)
        pt=ray(2.4*j)*(0. if j==0 else u(1.914,3.31))
        height=u(8.83,13.5) if fir else u(7.617,10.126)
        tilt=ray(u(0,tau))*u(.43,1.23)
        def trunk(v):
            return pt+Z*v*height+tilt*(v*v)+ray(j+v*4.71)*.266
        m.pipe('Bark',[trunk(t) for t in (-.48,.04,.28,.46,.661,.846,1.)],
               [.265,.246,.184,.147,.111,.085,.039],9)
        levels=18 if fir else 11
        for i in range(levels):
            h=(.247 if fir else .43)+(i+u(-.29,.29))*(.74 if fir else .53)/levels
            a=2.4*i+1.29*j+u(-.243,.225)
            direction=ray(a)
            radius=u(.81,1.273)*((1.08-h)**.701)*3.23 if fir else u(1.624,2.815)
            b=trunk(h-.038)
            f=b+direction*radius*.64+Z*u(.019,.493)
            f+=ray(a+pi/2)*u(-.257,.259)
            if not fir:
                f.z+=u(.212,1.027)
            tip=f+direction*.39*radius+Z*u(.334,.868)
            m.pipe('Bark',[b,f,tip],[.092,.057,.021],6)
            for k in (-1,0,1):
                angle=a+k*.835
                v=f+ray(angle)*radius*u(.279,.5)+Z*u(-.044,.647) if k else tip
                if k:
                    m.rod('Bark',f,v,.04,5,.012)
                scale=u(.669,1.097)*(1.3-.395*h) if fir else u(.866,1.44)
                crown(m,13823+203*j+13*i+k,v,scale,'FirSpray' if fir else 'Kerria',
                      9 if fir else 12,fir,True)
        crown(m,733+j,trunk(1.),.96,'FirSpray' if fir else 'Kerria',17,fir,True)
    return m

def outcrops(m):
    """Ledges on the far side of the gorge, outside the playable terraces."""
    from foothill import earth, nearby
    r=random.Random(333641)
    m.part='Folded sandstone'
    for j in range(424):
        x=r.uniform(-235.,-187.3)
        y=r.uniform(-158.,-26.7)
        top=earth(x,y)
        if top<3.:continue
        faces=[earth(x+dx,y+dy) for dx,dy in ((1.8,0),(-1.8,0),(0,1.8),(0,-1.8))]
        if max(faces)-min(faces)<1.31 and r.random()<.84:continue
        if any(abs(x-a)<w+1.81 and abs(y-b)<d+1.31 for a,b,_,w,d,*_ in nearby(x,y) if a<-196.):continue
        high=min(r.uniform(1.9,5.81),.34*(max(faces)-min(faces))+1.78)
        rx=r.uniform(1.227,3.841); ry=rx*r.uniform(.571,1.21)
        # A narrow stair under the southern gable once passed through
        # the overhang of two contiguous sandstone shelves.
        if -201.4<x<-197.8 and -152.7<y<-150.1:
            x+=1.51
            rx*=.64
            ry*=.82
            high*=.824
            top=earth(x,y)
        sides=r.randint(7,10)
        fan=[k*tau/sides+r.uniform(-.11,.11) for k in range(sides)]
        scale=[r.uniform(.693,1.12) for _ in fan]
        tilt=r.uniform(-.42,.39)
        rings=[]
        for z,s in ((-2.3,.742),(-.731,1.),(-.167,.965),(.252,.976),(.521,.744),(.908,.641),(1.,.506)):
            p=[]
            for a,b in zip(fan,scale):
                t=b*s*r.uniform(.943,1.056)
                p.append(V((x+rx*(t*cos(a)-z*.15),
                            y+ry*(t*sin(a)+z*.08),
                            top+z*high+tilt*t*rx*cos(a)+.132*ry*sin(a)+r.uniform(-.116,.116))))
            rings.append(p)
        m.profile('Stone',rings,True,True)
