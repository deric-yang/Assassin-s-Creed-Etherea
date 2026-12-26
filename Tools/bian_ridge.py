"""A wooded escarpment far outside the playable town. World-space boughs follow the same axes as the trees at the cave."""
from bian_mesh import *
from bian_horizon import ray
from bian_neighbours import plane, loft
from foothill import earth,advance

def relief(survey=False):
    m=Kit('OrchardRidge')
    m.part='Earth'
    rows=[]
    for x in arc(-122.,-366.,329):
        row=[]
        for y in arc(-231.,231.,537):
            z=earth(x,y)
            z-=31.*advance(169,231,abs(y))
            row.append(V((x,y,z)))
        rows.append(row)
    m.patch('Laurel',rows,True)
    from bian_highwood import ledges
    ledges(m)
    if survey:return m
    from bian_terrace_grade import seat
    seat(m)
    from underway import cut
    cut(m)
    return m
def cypress():
    # On the western ridge a four-tree stand is repeated well past the
    # stream head. Curved leaders and descending secondary twigs leave
    # flecks of sky between the skirts, even on the high camera.
    from bian_woodland import crown,leaf
    m=Kit('Cypress')
    for j in range(4):
        rnd=random.Random(5193+j)
        u=rnd.uniform
        d=ray(2.4*j)
        pt=d*(0 if not j else 3.+u(.6,1.151))
        h=[12.18,9.6,7.82,11.74][j]
        bend=d*u(-.72,.934);side=Z.cross(d)
        def trunk(v):
            return pt+Z*v*h+bend*(v*min(1.,v))+side*(.073*cos(8.71*v)+.126*sin(5.13*v))
        parts=[-.511,.033,.148,.288,.42,.62,.764,.93,1.]
        m.pipe('Bark',[trunk(t) for t in parts],[.299,.248,.204,.177,.14,.112,.092,.061,.026],8)
        for i in range(19):
            level=.233+.039*i
            n=trunk(level)
            dd=ray(2.4176*i+1.319*j+u(-.22,.28))
            cross=Z.cross(dd)
            size=u(.891,1.28)*(.251+(1.-level)**.75)
            branch=dd*size*(2.11 if j%2 else 1.713)
            shift=cross*u(-.327,.374)
            b=n+branch*.43+shift*.219-Z*(.173*size)
            c=n+branch*.799+shift+Z*u(-.281,.148)
            v=n+branch+shift+Z*u(.14,.774)
            m.pipe('Bark',[n,b,c,v],[.087*size,.061*size,.037*size,.013],5)
            if i<2 and j!=1:
                m.rod('Bark',b,c-shift,.043,5,.014)
                continue
            crown(m,5616+124*j+i,v,.91*size,'FirSpray',5,True,True)
            for k in range(3):
                t=.461+.198*k
                o=n.lerp(c,t)-Z*.044
                s=(-1 if k%2 else 1)
                a=o+cross*size*(s*u(.418,.844))+branch*.237+Z*u(-.157,.578)
                m.rod('Bark',o,a,.046*size,5,.013)
                for f in range(7):
                    direction=(.71*dd+cross*(s*.611+u(-.798,.666))+Z*u(-.36,.852))*size*u(.67,1.23)
                    leaf(m,'FirSpray' if (k*j+i+f)%17 else 'ElmSpray',o.lerp(a,(f+1)/7),direction,
                         u(-1.19,1.24),direction.length*.423)
        crown(m,4429+j,trunk(.987),.926,'FirSpray',11,True,True)
    return m

def spring():
    # Small, uneven islands of red and new growth, with no opaque core.
    from bian_woodland import crown
    m=Kit('SpringGrove')
    u=random.Random('west bend').uniform
    for i in range(3):
        origin=ray(i*2.391)*3.394
        h=u(6.241,9.137)
        spine=[origin-Z*5.381,origin,origin+Z*h*.274+X*.091,origin+Z*h*.501-Y*.274,
               origin+Z*h*.699+X*.331,origin+Z*h*.851-Y*.418,origin+Z*h]
        m.pipe('Bark',spine,[.294,.26,.224,.181,.12,.089,.027],7)
        for j in range(11):
            a=j*2.396
            d=ray(a);v=Z.cross(d)
            root=spine[min(5,2+j//3)]
            size=1.-.0412*j
            bend=root+d*u(.61,1.13)*size+Z*.739
            tip=bend+d*u(.821,1.882)*size+v*u(-.43,.651)+Z*(h*u(.104,.233)*size)
            tint='Kerria' if i==1 or (j+3*i)%7==0 else 'ElmSpray'
            m.pipe('Bark',[root,bend,tip],[.106,.069,.027],6)
            crown(m,61432+153*i+j,tip,1.486*size,tint,9,False,True)
            for k in range(3):
                c=bend.lerp(tip,.416+.259*k)
                b=c+ray(a+k*2.412)*u(.681,1.229)+Z*u(.119,.715)
                m.rod('Bark',c,b,.036,6,.013)
                crown(m,5693+393*i+j*17+k,b,.873*size,tint,3)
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
def ridge_fretwork(m,z,d,w,h,n,vermilion=True):
    from bian_roofs import brackets
    from bian_precincts import lantern
    tint='Vermilion' if vermilion else 'Elm'
    fill='Jade' if vermilion else 'Oak'
    for s in (-1.,1.):
        for i,y in enumerate(arc(-w,w,n)):
            p=V((s*d,y,z))
            m.rod(tint,p,p+Z*(h-.533),.18,10,.162)
            m.rod('Gritstone',p+Z*.096,p+Z*.331,.25,12,.223)
            brackets(m,p.x,y,z+h-.739,s,1.038,vermilion)
            m.rod('Brass',p+Z*(h-.871),p+Z*(h-.83),.19,11)
            if i==n:continue
            q=p+Y*(w/n)
            m.box(fill,q+Z*(h-.636),(.223,2*w/n-.211,.514))
            m.box('Burnished',q+X*s*.114+Z*(h-.854),(.037,2*w/n-.16,.059))
            for sign in (-1.,1.):
                m.box('Woad' if vermilion else 'Charred',q+X*s*.133+Z*(h-.558)+Y*w/n*.572*sign,(.041,w/n*.659,.219))
            if i in (0,n-1) and vermilion:
                # Lanterns hang from supported beams, clear of the leaves.
                plate=q+X*.7*s+Z*(h-.228)
                m.beam('Timber',plate-X*.712*s,plate+X*.172*s,.145,.18)
                lantern(m,plate,1.587,1.27,'Amber')
            v=q-X*s*.521+Z*(.546*h)
            m.box('Cream',v,(.103,1.575*w/n,h*.445))
            for l in range(-3,4):
                m.box('Timber',v+X*s*.072+Y*l*w/n*.218,(.096,.06,h*.467))
            for j in (-1.,0.,1.):
                m.box(fill,v+X*s*.072+Z*j*.201*h,(.092,1.561*w/n,.094))
        m.box('Timber',(s*d,0,z+h-.154),(.451,2*w+.523,.246))
        m.box('Tile',(s*(d+.159),0,z+1.178),(.177,2*w+.328,.08))
        m.box('Tile',(0,s*(w+.102),z+1.178),(2*d+.271,.171,.091))
        for i in arc(-d,d,n*4):
            m.box(tint,(i,s*(w+.116),z+.605),(.084,.062,.97))

def sunward():
    # The last visible building above the waterfall is partly lost behind
    # the trees. The two sets of brackets support different roof profiles.
    from bian_roofs import roof
    m=FittedKit('Sunward')
    m.part='Steps and abutment'
    m.box('Brick',(0,0,-1.797),(18.038,20.827,8.572))
    for z,w,d in [(.37,19.132,21.397),(.967,18.751,21.134),(2.629,18.881,21.317)]:
        m.box('Gritstone',(0,0,z),(w,d,.369))
    for s in (-1.,1.):
        for y in arc(-10.01,10.01,10):
            m.post('Gritstone',s*9.119,y,2.696,1.314,.146,8)
            m.melon('Gritstone',V((s*9.119,y,4.056)),.182,.182,.176,8,4)
        for z in [3.186,3.861]:
            m.box('Gritstone',(s*9.119,0,z),(.193,20.078,.17))
    for j,(z,d,w,h) in enumerate([(2.925,7.677,8.635,4.713),(8.864,6.169,7.349,4.737)]):
        loft(m,z,d,w,h,5,'Vermilion',False,False)
        ridge_fretwork(m,z,d,w,h,5)
        roof(m,z+h,2*w+5.047,2*d+5.257,4.668 if j else 2.992,.621 if j else 1.,temple=True,rich=False)
        m.box('Sealed',(d+.19,0,z+h-.732),(.194,2.683,.889))
        for side in (-1.,1.):
            m.box('Brass',(d+.294,0,z+h-.732+side*.392),(.034,2.586,.053))
        from bian_fixtures import glyph
        for i,t in enumerate('阁云停' if j else '风松听'):
            glyph(m,t,V((d+.294,(i-1)*.713,z+h-.723)),Y,Z,.551,'Hemp')
    return m

def shrine():
    from bian_roofs import roof
    m=FittedKit('CourtShrine')
    m.part='Foundations'
    m.box('Brick',(0,0,-.754),(11.689,13.619,3.867))
    m.box('Gritstone',(0,0,1.173),(12.083,13.971,.284))
    loft(m,1.326,4.896,5.857,3.907,4,'Timber')
    ridge_fretwork(m,1.326,4.896,5.857,3.907,4,False)
    roof(m,5.261,15.474,13.713,3.581,.773,temple=True,rich=False)
    return m

def author():return (f() for f in [relief,cypress,spring,cloud,sunward,shrine])
