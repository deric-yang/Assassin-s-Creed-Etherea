"""Paired carp and the silk lantern scaffold. All lengths are in metres.
The lanterns use bent ribs over tissue and twisted brass edging. The
ornamental fish use their own proportions and have no borrowed geometry.
"""
from bian_peony import *
from bian_goods import lamp
from bian_rigging import lash

def curve(points,t):
    """Cubic Hermite with a tangent along the two neighbouring sections."""
    n=len(points)-1
    a=min(n-1,max(0,int(n*t)))
    w=t*n-a
    p,q=V(points[a]),V(points[a+1])
    d=.5*(q-V(points[max(a-1,0)]))
    e=.5*(V(points[min(a+2,n)])-p)
    return p+(q-p)*(w*w*(3.-2.*w))+d*(w*(1.-w)**2)+e*(w*w*(w-1.))

def lantern(green=False):
    # The reference point lies below the middle suspension eye.
    m=Kit('ReedCarp' if green else 'CopperCarp')
    m.part='Basket'
    bright='SeaFoam' if green else 'ScaleLight'
    dark='Reserve' if green else 'Sealed'
    medium='Jade' if green else 'JewelPaper'
    light='MoonScale'
    edge='GoldCord'
    shapes=[(-.812,.064,.064),(-.678,.077,.091),(-.43,.151,.186),
           (-.204,.207,.279),(.008,.238,.335),(.221,.246,.331),
           (.343,.233,.302),(.497,.196,.237),(.634,.114,.132),(.697,.061,.066)]
    def at(t,b,more=0.):
        x,y,z=curve(shapes,t)
        centre=.055*sin((t-.178)*pi*1.71)-.041*sin(t*2.*pi)-.021
        tangle=.121*sin(t*6.1+.56)*((1.-t)**1.61)
        return V((x,tangle+cos(b)*(y+more),centre+sin(b)*(z+more)))
    arcs=arc(-pi/2,pi*1.5,28)
    for i,(a,b) in enumerate(each(arcs)):
        tint=light if i<2 or i>25 else (medium if 9<=i<=18 else bright)
        m.patch(tint,[[at(t,f) for f in (a,b)] for t in arc(0,1,35)],True)
        if i%4==0:m.pipe('Burnished',[at(t,a,.001) for t in arc(0,1,26)],.004,4)
    for t in arc(0.,1.,13):
        m.pipe(dark if t<.04 or t>.68 else 'Ochre',[at(t,b,.004) for b in arcs[:-1]],.0075 if t>.65 else .004,4,X,True)
    # Rows of individually bent crescent scales and foiled cheek plates.
    m.part='Scales'
    for j in range(6):
        for k in range(14):
            section=.177+.078*j+.037*(k%2)
            rad=(k+.36)*tau/14.
            a=[at(section-.04*cos(s),rad+.26*sin(s),.011) for s in arc(-pi*.53,pi*.53,8)]
            m.pipe(edge if j%3==1 else dark,a,.0084,4)
    m.part='Mask'
    for side in (-1,1):
        c=V((.462,.209*side,.064));n=V((.354,.923*side,.198)).normalized()
        for r,d,k in [(.118,.0,dark),(.101,.014,light),(.078,.026,edge),(.055,.036,'Ink')]:
            m.rod(k,c+n*(d-.014),c+n*(d+.006),r,28,r*.962)
        m.ring('Burnished',c+n*.019,.102,.009,28,n)
        m.melon('Wick',c+n*.045+X*.021+Z*.018,.013,.013,.013)
        def cheek(q):
            return at(.659+.046*cos(q),(.0 if side>0 else pi)+side*.977*sin(q),.017)
        m.pipe(edge,[cheek(q) for q in arc(1.5,4.91,22)],.014,6)
        m.pipe('Burnished',[curve([(.649,side*.041,-.127),(.681,side*.148,-.173),
            (.608,side*.242,-.282),(.482,side*.315,-.335),(.397,side*.391,-.262),
            (.464,side*.411,-.233)],q) for q in arc(0,1,37)],.008,6)
    lip=at(1.,0.)-Y*.061
    m.rod('Ink',lip,lip+X*.007,.066,18)
    m.ring(edge,lip+X*.011,.071,.016,24,X)
    m.part='Fins'
    def fin(surface,shade,ribs=6):
        us,vs=arc(0,1,ribs),arc(0,1,12)
        m.patch(shade,[[surface(u,v) for u in us] for v in vs],True)
        for j,u in enumerate(us):
            m.pipe(edge if j in (0,ribs) else 'Burnished',[surface(u,v) for v in vs],.0068 if j in (0,ribs) else .0042,4)
        m.pipe(light,[surface(u,1.) for u in us],.0079,5)
    for s in (-1,1):
        def sidefin(u,v):
            return V((.234-.138*u-.352*v,s*(.215+.16*v+.07*sin(pi*v+.232*u)),
                -.091-.052*u-.221*v*(1.-u)+.054*sin(pi*v)-.048*v*v))
        fin(sidefin,medium)
        def tail(u,v):
            p=at(.025,pi*.5*s,.003)
            p.z*=.44*u
            angle=sin(v*pi*.74)*(u+.2)
            return p+V((-.543*v+.341*v*v*(1.-u)**1.52,.04+.213*sin(v*pi-.693)*u-.07*s*v,
                s*(.08*u+.378*angle-.047*v+.114*v**4*u)))
        fin(tail,bright if s>0 else medium,9)
    def dorsal(u,v):
        return at(.253+.424*u,pi*.5)+V((-.162*v,.086*v*sin(pi*u*1.977),(.053+.127*u+.033*cos(u*pi*9.))*v))
    fin(dorsal,medium,12)
    m.part='Wire'
    for t in (.291,.536):
        c=at(t,pi*.5,.006)
        m.rod('Hemp',c,V((0,0,.612)),.008,5)
    m.ring('Brass',(0,0,.647),.039,.009,10,Y)
    tassel(m,at(.441,-pi*.5),.037,.25)
    return m

def crown_bank():
    m=Kit('ScaleCrown')
    roof(m,8.71,12.747,3.45,1.273,.695,temple=True)
    m.part='Racks'
    for k in range(-4,5):
        brackets(m,-.192,k*1.334,7.852,-1,.914,True)
    for z,w,d,h,key in [(7.836,11.24,.383,.269,'Sealed'),(8.19,11.448,.384,.158,'Burnished'),
                          (8.411,11.946,.35,.292,'Vermilion'),(8.545,12.077,.192,.101,'Brass')]:
        m.box(key,(-.243-(z-7.836)*1.185,0,z),(d,w,h))
    return m

def swell(m,corner,s,k=1.,band='Brass'):
    # Woven waves curling under the knots of the lantern wall.
    p=V(corner)
    def lens(t,inside=0.):
        q=curve([(0,0,0),(.73,-.029,.095),(1.04,.041,.252),(1.473,.122,.713),
                  (1.897,.083,.91),(2.285,.049,.878),(2.54,.087,.725),
                  (2.597,.114,.48),(2.453,.11,.38),(2.285,.103,.411),
                  (2.219,.121,.532),(2.282,.134,.611),(2.341,.14,.54)],t)
        q.x*=s
        return p+q*k*(1.-.049*inside)+V((s*.103*inside,.002*inside,-.086*inside))*k*min(t*5.8,1.)
    for i in range(3):
        m.pipe(band if i!=1 else 'Jade',[lens(t,i) for t in arc(0,1.-i*.173,51-i*8)],k*(.027 if i==0 else .018),6,Y)
    for j in range(4):
        r=(.056-.006*j)*k
        m.melon('Burnished' if j%2 else 'MoonScale',lens(.365+j*.037)+V((-.107*s,.0,.134))*k,r,r*.79,r*1.203,9,4)

def bezel(m):
    m.part='The jewel'
    origin=V((0,1.304,5.53))
    m.rod('Iron',(0,.118,5.53),origin,.163,12)
    # Two fixed rings and a faceted silk core suspended in a brass lattice.
    for i,(r,t,key) in enumerate([(.922,.023,'Brass'),(.868,.028,'GoldCord'),(.689,.03,'Sealed'),(.653,.02,'MoonScale')]):
        m.ring(key,origin-Y*.325,r,t,54,Y)
    for j in range(18):
        def pt(w,h,d=.0):
            a=tau*(w+j)/18
            return origin+V((cos(a)*h,d-.325,sin(a)*h))
        m.pipe('Burnished',[pt(-.55,.871),pt(0,.697,.066),pt(.55,.871)],.019,5,Y)
        if j%2==0:
            m.melon('GoldCord',pt(0,.919,.0),.058,.079,.053,8,5)
        m.rod('GoldCord',pt(0,.375,.317),pt(0,.653),.0164,5)
    m.melon('MoonScale',origin,.472,.472,.472,28,19)
    for j in range(13):
        def wire(v):
            angle=tau*j/13+sin(v)*.713
            return origin+.476*(sin(v)*Z+cos(v)*(X*cos(angle)+Y*sin(angle)))
        m.pipe('Burnished',[wire(v) for v in arc(-pi/2.,pi/2.,19)],.0092,4)
    m.ring('GoldCord',origin,.474,.015,28,Z)
    for d in (-1,1):
        m.post('Brass',origin.x,origin.y,origin.z+d*.461-.035,.07,.122,14)
    tassel(m,(0,1.304,5.04),.054,.456)

def screen_bank():
    m=Kit('FishBank')
    m.part='Rails'
    # Deep lacquer panel and coloured frames behind the suspended lanterns.
    for j in range(-4,5):
        x=j*1.334
        m.box('Sealed',(x,.117,4.),(.268,.259,7.787))
        m.lathe('Gritstone',(x,.122,0),[(0,.25),(.14,.25),(.215,.19),(.264,.193),(.32,.171)],8)
        for z in (.426,2.776,7.397,7.65):
            m.box('Brass',(x,.112,z),(.292,.281,.061))
    for j in range(-4,4):
        x=(j+.5)*1.334
        m.box('MotherVat',(x,.016,5.26),(1.144,.089,4.87))
        for z in [2.83,7.58]:
            m.box('Sealed',(x,.183,z),(1.209,.126,.148))
            m.box('GoldCord',(x,.245,z),(1.192,.036,.039))
        m.box('Woad',(x,.068,1.522),(1.157,.146,2.21))
        for k in (-.461,0,.461):
            m.box('Elm',(x+k,.161,1.47),(.068,.067,2.232))
        for z in (.313,2.684):m.box('OldLacquer',(x,.15,z),(1.281,.263,.192))
        m.part='Lattice'
        for k in (-1,1):
            for z in (.679,2.021):
                a=[(x,.221,z-.347),(x+k*.408,.223,z),(x,.222,z+.347)]
                for f,t in each(a):m.beam('Brass',f,t,.038)
        ornament(m,(x,.222,1.348),.263,'Burnished','OldLacquer',7)
    m.part='Clouds'
    for k in (-1,1):
        for n in range(3):
            clouds(m,(k*(1.73+n*1.392),.296,6.837+.156*(n%2)),.982,k,'Brass' if n!=1 else 'GoldCord')
            swell(m,(k*(n*1.527+.043),.276,2.986+.064*sin(n*4)),k,.963+n*.052)
            swell(m,(k*(n*1.632+.034),.328,2.818),k,.702,'GoldCord')
        for j in range(4):
            z=7.14-.958*j
            lamp(m,k*5.73,.895,z,.985,'JewelPaper',True,.198)
        m.rod('GoldCord',(k*5.73,.895,7.64),(k*5.73,.895,8.423),.032,6)
        tassel(m,(k*5.73,.895,3.92),.069,.57)
    bezel(m)
    return m

def pool_levels():
    yield 0.,3.604
    for side in (-1,1):
        for i in [1,2]:
            yield side*.921*i,3.604-.941*i

def spring_bank():
    m=Kit('PeonyRill')
    m.part='Cistern'
    for z,w,d,h,key in [(.122,10.08,.76,.243,'Gritstone'),(.395,9.801,.662,.317,'Brick'),
                      (.608,9.992,.771,.163,'Stone'),(.694,10.026,.779,.028,'Gritstone')]:
        m.box(key,(0,.332,z),(w,d,h))
    for j in range(-8,9):
        m.box('Gritstone',(j*.579,.657,.404),(.566,.064,.321))
        if j%2==0:ornament(m,(j*.579,.701,.418),.122,'Brass','Jade',7)
    for y in (.193,.666):
        m.box('Stone',(0,y,.758),(9.941,.129,.147))
        m.box('Brass',(0,y,.824),(9.989,.147,.038))
    for side in (-1,1):
        m.box('Stone',(side*4.872,.406,.761),(.181,.513,.151))
        for j in range(3):
            # Carved candle stands at both ends of the trough.
            x=side*(3.782+.342*j)
            a=1.101+.151*j
            m.post('OldLacquer',x,.455,.685,a-.658,.058)
            lamp(m,x,.455,a+.148,.459,'Amber',False,.018)
    m.box('Pond',(0,.418,.769),(9.67,.464,.037))
    m.part='Water clock'
    for x,z in pool_levels():
        y=.487
        r=.421 if x==0 else .373
        for k in (-1,1):
            m.beam('Burnished',(x+k*.154,.155,z-.519),(x+k*.074,.431,z-.309),.057,.073)
        m.rod('Brass',(x,.11,z-.362),(x,.553,z-.362),.051,8)
        m.lathe('Brass',(x,y,z),[(-.361,.051),(-.308,.122),(-.273,.137),(-.199,.103),
              (-.183,.174),(-.107,r*.837),(.006,r),(.026,r*.982),(.026,r-.035),(-.089,r*.691),(-.118,.043)],28,.538)
        m.lathe('Burnished',(x,y,z),[(-.028,r*.948),(-.016,r+.013),(.011,r+.014),(.021,r*1.006),(.019,r*.957),(-.008,r*.943)],28,.538)
        m.lathe('Pond',(x,y,z),[(-.022,r*.899),(.003,r-.028)],28,.538)
    m.rod('Brass',(0,.056,4.651),(0,.489,4.651),.117,19)
    m.post('Burnished',0,.486,4.524,.103,.062,12,.089)
    return m

def drops_bank():
    from bian_weather import pane
    m=Kit('LadleSpill')
    r=m.rng.uniform
    m.part='Spills'
    for x,z in pool_levels():
        flow=[-1,1] if x==0 else ([1] if x>0 else [-1])
        if x==0:flow+=[0]
        for sign in flow:
            a=V((x+(.417 if not x else .362)*sign,.487,z+.013)) if sign else V((0,.487,4.544))
            b=V((x+.921*sign,.487,z-.941 if sign else z))
            v=V((sign*1.208,0.,-.269)) if sign else V((0,0,-.31))
            duration=(v.z+sqrt(v.z*v.z+19.62*(a.z-b.z)))/9.81
            # Thin continuously visible core. Motion in the material follows the same parabola.
            for i in range(3):
                start=a+Y*(i-1)*.031
                pts=[start+v*t-Z*4.905*t*t for t in arc(0.,duration,15)]
                m.pipe('LadleGlass',pts,[.0176-.008*j/15 for j in range(16)],5,Y)
            for i in range(117):
                key=m.rng.randrange(80)+80*(sign+1)
                p=a+Y*r(-.051,.051)+X*r(-.019,.019)
                width=r(.005,.016)
                long=r(.015,.057)
                for d in (X,Y):pane(m,'LadleDrop',p,d*width,Z*long,key)
            for i in range(57):
                key=m.rng.randrange(256)
                p=b+X*r(-.072,.072)+Y*r(-.051,.051)
                pane(m,'LadleBead',p,X*r(.004,.016),Z*r(.008,.028),key)
    return m

def hook():
    m=Kit('FishHanger')
    m.rod('Hemp',(0,0,0),(0,0,1.),.012,8)
    for z in (.063,.117,.935):
        m.ring('GoldCord',(0,0,z),.016,.006,8)
    return m

def author():
    return [lantern(),lantern(True),crown_bank(),screen_bank(),spring_bank(),drops_bank(),hook()]
