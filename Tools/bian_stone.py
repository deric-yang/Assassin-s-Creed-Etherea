"""Broken arrises, pebbles and plant pockets at a wet masonry joint."""
from bian_mesh import *

def block(m,key,center,width,length,height,edge=.036,angle=0,wear=1.,dressed=False):
    """The height of the top surface is given by center.z."""
    u=m.rng.uniform
    c=V(center);size=min(width,length)
    axis=X*cos(angle)+Y*sin(angle);side=Z.cross(axis)
    h=min(edge*wear,size*.175,height*.21)
    end=(1.774,2.182) if dressed else (.641,1.483)
    coords=[]
    # Paired points at each corner, plus two along the long faces. The same
    # chips continue down the front edge instead of ending on the top plane.
    for s in [-1,1]:
        for j in (0,1):
            a=axis*s if j==0 else side*s
            b=Z.cross(a)
            halfA=(width if j==0 else length)*.5
            halfB=(length if j==0 else width)*.5
            for t in (.036,.294,.685,.959):
                f=(-halfB+h*u(*end) if t<.08 else halfB-h*u(*(end if dressed else (.57,1.51))) if t>.92 else
                    (t-.5+u(-.094,.113))*(halfB*1.67))
                v=halfA-u(-.04,.203)*h
                bite=u(.39,1.232)*h
                if .08<t<.92 and m.rng.random()<.21:bite*=1.63
                coords.append((a*v+b*f,a,bite))
    rings=[]
    for k in range(4):
        sec=[]
        for xy,a,loss in coords:
            top=(xy.dot(axis)*.008+xy.dot(side)*.003)
            if k==0:dz=-height;inset=u(.01,.68)*h
            elif k==1:dz=-min(height*.83,loss*1.311+u(.04,.46)*h);inset=u(-.21,.16)*h
            elif k==2:dz=-loss*.787;inset=u(-.122,.103)*h
            else:dz=top-u(-.029,.145)*h;inset=loss
            sec.append(c+xy-inset*a+dz*Z)
        rings.append(sec)
    if dressed:
        # The clipped corners must keep their order under bevel noise.
        # Use an explicit star fan on the crown. An n-gon can bridge a
        # chipped edge during triangulation or produce long thin faces.
        n=len(coords)
        base=len(m.v)
        m.profile(key,rings,closed=False)
        for j in (0,3):
            centre=sum(rings[j],V())/n
            q=m.ids([centre])[0]
            for i in range(n):
                a,b=(i-1)%n,i
                if j==0:a,b=b,a
                m.face(key,[base+j*n+a,base+j*n+b,q],
                       [(v.dot(axis),v.dot(side)) for v in (rings[j][a],rings[j][b],centre)])
    else:m.profile(key,rings)
    if m.rng.random()<.76 and size>.25:
        fwd=axis if width>length else side
        e=Z.cross(fwd)
        v=m.rng.choice([-1,1])
        p=c+e*u(-.29,.29)*size+fwd*v*(max(width,length)*.5-h*1.56)
        pts=[p-fwd*v*i*size*.061+e*u(-.014,.014)+Z*.005 for i in range(m.rng.randint(3,7))]
        m.pipe(m.rng.choice(['Charred','Grey']),pts,[.0041*(1.-i/len(pts)) for i in range(len(pts))],3)

def rubble(m,center,size,spread,n=12):
    u=m.rng.uniform
    for j in range(n):
        a=u(0,tau)
        c=V(center)+V((cos(a)*u(.022,spread[0]),sin(a)*u(.025,spread[1]),u(-.015,.006)))
        r=size*u(.124,1.05)
        m.melon(m.rng.choice(['Stone','Brick','Grey','Moss','Moss','Oak']),c,r,r*u(.481,1.61),r*u(.187,.606),6,3)

def grass(m,c,span=.17,n=19,wet=True):
    u=m.rng.uniform
    for k in range(n):
        a=k*2.414+u(-.37,.37);d=X*cos(a)+Y*sin(a);s=Z.cross(d)
        p=V(c)+d*u(.01,.071)
        h=span*u(.327,1.629);w=h*u(.021,.074)
        tip=p+d*h*u(.421,1.187)+Z*h*u(.14,.96)
        midp=p+d*h*.283+Z*.68*h
        key=m.rng.choice(['Moss','Green','Willow','Reed'] if wet else ['Reed','Bamboo','Green'])
        m.face(key,m.ids([p,midp+s*w,tip,midp-s*w]),[(0,.5),(.6,0),(1,.5),(.6,1)])
