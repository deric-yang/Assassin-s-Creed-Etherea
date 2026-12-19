"""A wooded escarpment far outside the playable town. Model geometry, no billboards."""
from bian_mesh import *
from bian_horizon import foliage,sprays,ray
from bian_neighbours import plane, loft
from foothill import earth,advance

def relief():
    m=Kit('OrchardRidge')
    m.part='Earth'
    rows=[]
    for x in arc(-122.,-366.,169):
        row=[]
        for y in arc(-231.,231.,294):
            z=earth(x,y)
            z-=31.*advance(169,231,abs(y))
            row.append(V((x,y,z)))
        rows.append(row)
    m.patch('Laurel',rows,True)
    return m
def cypress():
    m=Kit('Cypress')
    u=m.rng.uniform
    for j in range(4):
        d=ray(2.4*j)
        pt=d*(0 if not j else 3.+u(.6,1.151))
        h=u(7.411,13.444)
        bend=d*u(-.754,.73)
        def trunk(v):return pt+Z*v*h+bend*(v*v)
        m.rod('Bark',trunk(-.47),trunk(1.014),.223,6,.087)
        for i in range(18):
            level=.292+.039*i
            dd=ray(2.45*i+1.319*j)
            branch=dd*((1.-level)**.701)*3.08
            b=trunk(level)+branch+Z*u(.024,.481)
            m.rod('Bark',trunk(level-.066),b,.085,4,.037)
            color='Laurel' if m.rng.random()<.761 else 'Moss'
            r=u(.746,1.418)*(1.27-.439*level)
            foliage(m,b,1.104*r,.964*r,u(.514,.844),color,7)
            for i2 in range(3):
                q=b+ray(i2*2.094+i)*r*.72+Z*u(-.043,.498)
                foliage(m,q,.473*r,.459*r,.399,color,5)
        foliage(m,trunk(1.012),.769,.747,1.02,'Laurel',6)
    return m

def spring():
    m=Kit('SpringGrove')
    u=m.rng.uniform
    for i in range(3):
        origin=ray(i*2.391)*3.394
        h=u(5.684,9.184)
        m.rod('Bark',origin-Z*3.2,origin+Z*h,.244,7,.091)
        for j in range(9):
            a=j*2.396
            tip=origin+ray(a)*u(.811,2.173)+Z*(h*u(.669,1.141))
            tint=m.rng.choice(['Russet','Russet','Moss','Ochre','Cinnabar'])
            m.rod('Bark',origin+Z*h*.494,tip,.108,5,.046)
            foliage(m,tip,1.124,1.237,.902,tint,7)
            for k in range(7):
                b=tip+ray(a+k*2.412)*u(.618,1.48)+Z*u(-.322,.851)
                foliage(m,b,.582,.636,u(.374,.677),tint,6)
                sprays(m,b,tint,1)
    return m

def cloud():
    m=Kit('CloudHall')
    m.part='Brick foundation'
    m.box('Brick',(0,0,-.285),(18.012,20.681,5.849))
    m.box('Haze',(0,0,2.777),(18.541,21.243,.281))
    for z,d,w,h in [(2.985,7.677,8.635,4.263),(8.966,6.174,7.526,3.84)]:
        loft(m,z,d,w,h,6,'Vermilion',False,True)
        plane(m,0,0,z+h,2*d+5.447,2*w+4.842,3.611 if z<4 else 5.881,.966,4.24,rib=27)
    for side in (-1,1):
        for y in arc(-9.72,9.72,6):
            m.post('Brick',side*8.713,y,2.818,1.155,.17,6)
        m.box('Stone',(side*8.67,0,3.751),(.272,19.91,.226))
    return m
def shrine():
    m=Kit('CourtShrine')
    m.part='Foundations'
    m.box('Brick',(0,0,-.698),(11.689,13.619,3.826))
    loft(m,1.246,4.896,5.857,3.907,4,'Timber')
    plane(m,0,0,5.183,13.713,15.322,3.282,.713,3.551,rib=19)
    return m
def author():return (f() for f in [relief,cypress,spring,cloud,shrine])
