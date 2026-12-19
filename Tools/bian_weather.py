"""GPU particle geometry. UV integer part stores an independent deterministic phase."""
from bian_mesh import *
from math import floor
def pane(m,key,center,R,U,identity):
    uv=[(identity+a,b) for a,b in ((.125,0.),(.875,0.),(.875,1.),(.125,1.))]
    m.face(key,m.ids([center-R-U,center+R-U,center+R+U,center-R+U]),uv)
def author():
    # An 18 metre cell from canal surface to above the gallery. Moving cells are re-used around the eye.
    m=Kit('Rain');m.part='Drops'
    u=m.rng.uniform
    patter=[]
    for i in range(5480):
        key=m.rng.randrange(256);seed=(key+.5)/256.
        # The rain column spans 27 m, including the 23.78 m gate crest.
        # Keep each sheared ray half a millimetre from texel seams. Rounding
        # world positions at the far end of the district cannot split a quad.
        z=24.42-seed*27.
        def safe(wind):
            return (floor((u(-9,9)+wind*z)*1024.)+.5)/1024.-wind*z
        c=V((safe(.045),safe(-.019),z))
        h=u(.056,.149);a=u(.0033,.0091)
        tilt=V((-.045,.019,1))*h
        pane(m,'Rain',c,X*a,tilt,key)
        pane(m,'Rain',c,Y*a,tilt,key)
        if i%2==0:patter.append((c,key))
    # Paired contacts. Each anchor stores the centre of one corresponding
    # streak at its seed age. Vertex interpolation reconstructs the hit from
    # the sheared height field. V groups distinguish the four effects.
    # The exporter flips V so a band is 2*j to 2*j+1 on the Unreal side.
    for j,group in enumerate(['Rings','Crowns','Beads','Short spray']):
        m.part=group
        for c,key in patter:
            knots=[(-1,-1),(1,-1),(1,1),(-1,1)]
            points=[c+X*(x*.025)+Y*(y*.025) for x,y in knots]
            st=[(key+.5+x*.375,.5+.5*y-2*j) for x,y in knots]
            m.face('Afterdrop',m.ids(points),st)
    yield m
    m=Kit('Spatter');m.part='Spray'
    u=m.rng.uniform
    for i in range(444):
        key=m.rng.randrange(256);angle=u(0,tau)
        dx=X*cos(angle)+Y*sin(angle);dy=Y*cos(angle)-X*sin(angle)
        r=u(.039,.097)
        c=V((u(-6.,6.),u(-6.,6.),u(.009,.013)))
        pane(m,'Foam',c,dx*r,dy*r,key)
    yield m
    m=Kit('Froth');m.part='Wake'
    u=m.rng.uniform
    for i in range(69):
        sign=1 if i%2 else -1
        f=u(-1,1);dx=X*.966+Y*sign*.247;dy=Y*.966-X*sign*.247
        c=V((-6.07+f*2.15,sign*(1.31-.674*f)+u(-.247,.256),u(.02,.041)))
        pane(m,'Foam',c,dx*u(.141,.231),dy*u(.08,.214),m.rng.randrange(256))
        if i>33:continue
        c=V((4.38+f*.88,sign*(.847-.461*f)+u(-.153,.147),u(.03,.09)))
        pane(m,'Foam',c,dx*u(.137,.21),dy*u(.092,.163),m.rng.randrange(256))
    yield m
    m=Kit('Vapour');m.part='Hot water'
    u=m.rng.uniform
    for j in range(18):
        a=j*2.39996
        d=X*cos(a)+Y*sin(a)
        key=m.rng.randrange(256);age=(key+.5)/256
        c=d*u(-.081,.113)+Z*(.06+1.72*age)
        side=d*u(.164,.427)
        pane(m,'Mist',c,side,Z*u(.283,.52),key)
    yield m
    m=Kit('Cinders');m.part='Motes'
    u=m.rng.uniform
    for j in range(34):
        key=m.rng.randrange(256);age=(key+.5)/256.
        c=V((u(-.274,.291),u(-.254,.286),1.73*age+.169))
        r=u(.007,.021)
        for d in [X,Y]:pane(m,'Ash',c,d*r,Z*r*1.207,key)
    yield m
