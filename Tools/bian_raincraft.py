"""Open-bottom eave runoff, crosswind litter and river scud. Height marks occupy the UV integer."""
from bian_mesh import *
from bian_weather import pane
EAVES=[('Gallery',3.146),('Shade',2.583),('Gable',3.768),('Ridge',7.369)]
def eave(name,h,k):
    m=Kit('Falls'+name)
    u=m.rng.uniform
    for j in range(37):
        y=(j-18)*.2205+u(-.066,.067)
        x=u(-.031,.037)
        z=h+.117*(y/4.21)**6
        # The lip beads into strings interspersed with a few thicker short streams.
        if j%4==0 or u(0,1)>.765:
            m.part='Threads'
            l=u(.227,1.043)*(.67 if k==1 else 1)
            c=V((x,y,z-l/2))
            w=u(.009,.021)
            identity=m.rng.randrange(256)
            for d in X,Y:pane(m,'Spout',c,d*w,Z*(l*.5),identity)
        m.part='Falling drops'
        for i in range(m.rng.choice([1,1,2,3,4,5])):
            idx=m.rng.randrange(64)
            age=(idx+.5)/64.
            c=V((x+u(-.018,.019),y+u(-.033,.033),z-h*age**2))
            w=u(.007,.0135)
            length=u(.023,.127)
            for d in X,Y:pane(m,'Runoff',c,d*w,Z*length,idx+k*64)
        m.part='Stone splashes'
        for i in range(m.rng.choice([3,4,6])):
            idx=m.rng.randrange(256)
            c=V((x+u(-.09,.101),y+u(-.081,.076),u(.013,.026)))
            a=u(0,tau);w=u(.006,.015)
            pane(m,'Pearl',c,(cos(a)*X+sin(a)*Y)*w,Z*w*u(1.3,1.96),idx)
    return m
def author():
    for i,(name,h) in enumerate(EAVES):yield eave(name,h,i)
    m=Kit('Leaves');m.part='Willow leaves'
    u=m.rng.uniform
    for i in range(43):
        idx=m.rng.randrange(256)
        c=V((u(-3.1,2.52),u(-2.53,2.54),4.613-4.57*(idx+.5)/256))
        a=u(0,tau)
        pane(m,'Breeze',c,(X*cos(a)+Y*sin(a))*u(.056,.096),Z*u(.019,.042),idx)
    yield m
    m=Kit('Ritual');m.part='Paper offerings'
    u=m.rng.uniform
    # Each paper is pinned to a circular outer hoop and a real square aperture.
    # In Blender v points up. The glTF writer inverts it on the way to Unreal.
    for i in range(53):
        idx=(107*i+13)%256;t=(idx+.5)/256
        c=V((u(-2.74,2.16),u(-1.699,1.583),6.145-6*t))
        hoops=[]
        for k in range(3):
            ring=[]
            for a in arc(0,tau,24)[:-1]:
                x=cos(a);y=sin(a)
                r=[.251/max(abs(x),abs(y)),.534,u(.948,.986)][k]
                p=c+X*x*r*.08+Z*y*r*.08
                ring.append((p,(idx+.5+x*r*.375,.5-y*r*.5)))
            hoops.append(ring)
        ids=[m.ids([p for p,uv in h]) for h in hoops]
        for k in range(2):
            for j in range(24):
                q=[(k,j-1),(k+1,j-1),(k+1,j),(k,j)]
                m.face('Petition',[ids[a][b] for a,b in q],[hoops[a][b][1] for a,b in q])
    yield m
    m=Kit('Drift');m.part='River scud'
    u=m.rng.uniform
    for i in range(12):
        idx=m.rng.randrange(256)
        a=u(0,tau)
        c=V((u(-3.123,3.428),u(-6.281,6.1),u(.227,1.203)))
        pane(m,'RiverVeil',c,(X*cos(a)+Y*sin(a))*u(3.81,9.528),Z*u(.492,1.901),idx)
    yield m
