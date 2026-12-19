"""Lantern cranes in sections. Dimensions in metres, local +X towards the bill.
The wrist, neck, hips and crown turn independently. No reference art is embedded.
"""
from bian_mesh import *

C='HempPaper';G='WovenGold';W='BambooWhite';K='InkPaper';R='VermilionSeal';B='ReedChar';L='ColdPaper'

def tubing(m,key,rows,n=14,trim=(),colour=G):
    rings=[]
    for j,(x,y,z,ry,rz) in enumerate(rows):
        p=V((x,y,z))
        a=V(rows[max(j-1,0)][:3])
        b=V(rows[min(j+1,len(rows)-1)][:3])
        v=(b-a).normalized()
        w=v.cross(Y).normalized()
        face=[p+ry*Y*cos(i*tau/n)+rz*w*sin(i*tau/n) for i in range(n)]
        rings.append(face)
        if j in trim:m.pipe(colour,face,.0046,5,X if abs(v.x)>.741 else Z,True)
    m.profile(key,rings,smooth=True)

def body():
    m=Kit('StrawCrane')
    m.part='Bellied lantern'
    tubing(m,C,[(-.498,0,-.041,.022,.036),(-.36,0,-.029,.113,.107),
       (-.164,0,-.007,.176,.157),(.031,0,.0,.204,.181),
       (.129,0,.02,.171,.166),(.233,0,.061,.107,.121),
       (.273,0,.081,.062,.069)],22,(1,2,3,4))
    # Open lattice under the light crop and finial.
    m.part='Golden coverts'
    for side in (-1,1):
        for j in range(3):
            m.pipe(G,[(-.42,side*.06,-.062),(-.203,side*(.104+.019*j),-.137+.016*j),
                       (.041,side*(.083+.023*j),-.163+.021*j),(.182,side*(.084+.018*j),-.101+.021*j),
                       (.242,side*.056,.021+.019*j)],.005,5)
        m.rod(K,(.107,side*.107,.05),(.107,side*.216,.05),.082,14,.061)
        m.ring(G,(.107,side*.216,.05),.059,.009,13,Y)
        m.rod(R,(.107,side*.216,.05),(.107,side*.226,.05),.029,14)
        for j in range(4):
            a=V((-.223,.136*side,.027-.034*j))
            b=V((-.596-.086*j,.043*side,-.084-.037*j))
            m.pipe(K,[a,mid(a,b,.39)+Z*.039,b],[.041,.052,.007],8)
            m.pipe(G,[a+Y*.04*side,mid(a,b,.36)+Y*.053*side+Z*.039,b],.003,4)
    for j in range(7):
        v=(j-3)/3.
        p=V((-.209,.103*v,.075))
        q=V((-.681+.059*abs(v),.141*v,.194-.047*v*v))
        m.pipe(W if j%3 else C,[p,mid(p,q,.627)+Z*.042,q],[.041,.042,.006],7)
    m.part='Throat light'
    m.melon(W,(.128,.0,-.106),.103,.116,.057,12)
    m.ring(G,(.128,0,-.127),.095,.008,14)
    m.melon(R,(.128,0,-.166),.022,.022,.02,7)
    return m

def collar():
    m=Kit('BowReed')
    m.part='Dark silk collar'
    tubing(m,K,[(-.041,0,-.011,.069,.074),(.039,0,.018,.077,.069),
                (.151,0,.021,.046,.044),(.295,0,-.014,.031,.033),
                (.362,0,-.015,.031,.032)],13,(1,2,4))
    for side in (-1,1):
        m.pipe(C,[(.002,.039*side,.016),(.043,.046*side,.065),(.143,.024*side,.053),
               (.302,.017*side,.007),(.362,.015*side,.012)],[.017,.024,.019,.012,.008],8)
    return m
def throat():
    m=Kit('BlackThroat')
    m.part='Wrapped neck'
    tubing(m,B,[(-.029,0,0,.035,.033),(.086,0,-.006,.032,.031),(.253,0,-.005,.033,.031),
                (.33,0,-.003,.046,.044),(.371,0,0,.043,.041)],13,(0,3))
    m.pipe(C,[(-.011,0,.027),(.091,0,.021),(.243,0,.023),(.362,0,.031)],.016,9)
    for j in range(3):
        m.ring(G,(.118+j*.014,0,-.004),.033,.0023,10,X)
    return m
def bill():
    m=Kit('ScarletCap')
    m.part='Red crown'
    tubing(m,K,[(-.04,0,-.009,.031,.04),(.009,0,.007,.065,.061),(.076,0,.016,.062,.062),
                (.112,0,.011,.039,.036)],15)
    m.melon(R,(.041,0,.058),.068,.048,.023,14,7)
    for d in (-1,1):
        m.pipe(W,[(-.019,.023*d,.036),(.007,.049*d,.019),(.048,.049*d,-.014),(.094,.037*d,-.009)],
               [.018,.021,.017,.007],7)
        m.rod(G,(.069,.052*d,.023),(.069,.067*d,.023),.0186,14)
        m.rod(B,(.069,.066*d,.023),(.069,.071*d,.023),.0128,12)
        m.melon(W,(.076,.071*d,.028),.0037,.0046,.0044,6)
    m.part='Split bill'
    tubing(m,G,[(.097,0,.015,.034,.019),(.167,0,.011,.024,.014),(.338,0,-.004,.0024,.0021)],9)
    tubing(m,B,[(.097,0,-.005,.031,.012),(.167,0,-.005,.022,.009),(.331,0,-.009,.0021,.0011)],8)
    return m

def shin():
    m=Kit('OnyxLeg')
    m.part='Bamboo tarsus'
    m.rod(B,(-.014,0,0),(.385,0,0),.0186,9,.0121)
    m.melon(K,(.0,0,0),.029,.022,.022,8)
    m.melon(K,(.382,0,0),.022,.019,.019,8)
    for q in (.031,.332,.35,.363):
        m.ring(G,(q,0,0),.019 if q<.05 else .0128,.0034,8,X)
    return m
def foot():
    m=Kit('InkClaw')
    m.part='Claws'
    for d in range(-1,2):
        m.pipe(B,[(-.02,0,0),(.053,.018*d,-.004),(.112,.041*d,-.012),(.139,.067*d,-.033)],
                 [.014,.012,.009,.003],7)
        m.rod(G,(.136,.065*d,-.027),(.149,.073*d,-.045),.007,6,.002)
    m.rod(K,(0,0,0),(-.059,0,-.024),.01,7,.0061)
    return m

def wing(outside,d):
    m=Kit(('Outer' if outside else 'Inner')+('Port' if d<0 else 'Starboard'))
    def v(x,y,z):return V((x,y*d,z))
    def plane(key,rows):m.patch(key,rows,smooth=True,flip=d>0)
    def vane(origin,delta,width,mat,tip,spine,curve=-.021):
        # A shaft in gold leaf with convex webs either side and a narrowing finger.
        perp=delta.cross(Z).normalized()*d
        def at(t,s):
            w=(.087+.911*(sin(t*pi)**.492))*width
            q=t*(1.-t)
            return origin+delta*t+perp*(w*(s+.107)+curve*t*t)+Z*(q*(.148-.082*s*s)+.011*s*t)
        steps=[0.,.21,.467,.617,.788,.945,1.]
        rows=[[at(t,s) for s in (-1.,-.044,.19,1.)] for t in steps]
        plane(mat,rows[:5]);plane(tip,rows[4:])
        if spine:m.pipe(G,[at(t,.033)+Z*.003 for t in steps[:-1]],.0024,4)
    if not outside:
        # Shoulder and wrist in the flight pose. The raised elbow gives the wing camber.
        m.part='Elbow rail'
        def a(t):return v(.051*t-.117*sin(t*pi),.676*t,.067*sin(pi*t))
        p=[a(u) for u in arc(0.,1.,19)]
        m.pipe(C,p,[.061-.034*u for u in arc(0.,1.,19)],10)
        m.pipe(G,[q+.032*Z+.029*X for q in p],.009,5)
        m.part='Secondaries'
        for j in range(12):
            t=(j+.081)/11.5
            k=sin(t*pi)
            vane(a(t),v(-.493+.181*t-.045*k,.094+.096*t,-.091-.097*(1.-t)),.067-.024*t,
                 K if j<5 else C,K if j<9 else L,True)
        m.part='Wing coverts'
        for j in range(10):
            t=(j-.071)/9.4
            vane(a(t)+.021*Z,v(-.287+.106*t,.062+.095*t,-.021-.022*sin(pi*t)),.073,C if j%2 else L,W,False)
        cap=[]
        for t in arc(0.,1.,11):
            cap.append([a(t)+v((-1.+u)*(.224-.084*t),.073*(1.-u),.013+.054*sin(pi*u)) for u in arc(0,1,5)])
        plane(W,cap)
        m.pipe(G,[q[0] for q in cap],.0072,5)
        m.melon(G,(.051,.676*d,.0),.042,.047,.043,7)
    else:
        m.part='Fan of primaries'
        # The ten distal shafts spread from the wrist, following the leading edge.
        def a(t):return v(.082*sin(pi*.89*t)-.017*t,.334*t,.039*sin(pi*t))
        p=[a(u) for u in arc(0,1,10)]
        m.pipe(W,p,[.031-.017*u for u in arc(0,1,10)],9)
        m.pipe(G,[q+.014*X+.016*Z for q in p],.006,5)
        for j in range(11):
            t=j/10
            pt=v(-.316+.548*t-.171*t*t,.209+.493*sin(t*1.391),-.091-.032*sin(t*pi))
            h=a(t)
            vane(h,pt-h,.069-.038*t,C if j%3 else W,K if j<3 else L,True,.011+.012*t)
        for j in range(9):
            t=j/8
            h=a(t)+Z*.015
            vane(h,v(-.189+.123*t,.131+.012*t,-.029-.069*t),.054,W,C,False,.006)
        m.part='Cinnabar seal'
        p=a(.375)+v(-.079,.004,.039)
        m.melon(R,p,.058,.062,.017,12)
        m.ring(G,p+Z*.007,.045,.006,14)
        m.pipe(W,[p+v(.026,.019,.009),p+v(-.02,0,.022),p+v(.026,-.017,.008)],.006,6)
    return m

def shaft():
    # A little three-leaf fragment that catches the light in the wake of a bird.
    m=Kit('GildedLeaf')
    m.part='Fleck'
    p=[V((-.062,0,0)),V((.0,-.021,.003)),V((.099,0,.016)),V((.014,.014,.011))]
    m.face(G,m.ids(p))
    m.face(W,m.ids([p[0],p[2],p[3]+.004*Z]))
    return m

def author():
    return [body(),collar(),throat(),bill(),shin(),foot()]+[wing(o,d) for o in (False,True) for d in (-1,1)]+[shaft()]
