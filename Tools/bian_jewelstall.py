"""Woodcut stall, chestnut range and tea service in the theatre lane.
Each module faces local +Y. Wordless trade prints are original reliefs.
"""
from bian_lanterns import *
from bian_goods import weave,crate,cask,bundle,signet
from bian_ware import cup,caddy,furniture
from bian_drapery import curtain,hang_chain

def rails(m,ink):
    m.part='Table'
    tint='Woad' if ink else 'Madder'
    furniture(m,0,0,0,1.965,.742,.868)
    start=len(m.v)
    for side in (-1,1):
        m.rod('Elm',(.924*side,-.176,.256),(.924*side,-.176,2.484),.044,10,.036)
        m.beam('Oak',(.924*side,-.176,1.788),(.924*side,.356,2.195),.055)
        m.beam('Elm',(.924*side,-.619,2.513),(.924*side,.749,2.106),.056)
        m.rod('Brass',(.924*side,.674,2.127),(.924*side,.795,2.095),.046,10,.041)
        m.beam('Oak',(.924*side,-.18,1.506),(.924*side,.286,.873),.043)
        for z in (.983,1.758,2.218):
            m.post('Brass',side*.924,-.176,z,.056,.047,10)
        # Two small parts give clearance underneath the end caps.
        tassel(m,(side*.924,.664,2.119),.024,.273)
    for y,z in [(-.609,2.514),(-.174,2.368),(.686,2.116)]:
        m.rod('Bamboo',(-1.124,y,z),(1.124,y,z),.031,8)
    m.part='Canopy'
    def pt(t,j,h):
        f=t/12.
        x=-1.054+2.108*(j+h)/7.
        a=.076*sin(pi*f)
        return V((x,-.632+1.334*f,2.571-f*.411-a-.047*cos(x*pi/2.)+.016*sin(h*3.14)))
    for j in range(7):
        forstrip=[[pt(i,j,h) for h in (0,.364,.636,1.)] for i in range(13)]
        m.patch(tint if j%3 else ('Indigo' if ink else 'Sealed'),forstrip,True)
        m.pipe('Hemp',[pt(t,j,.0) for t in range(13)],.0064,4)
    for s in [-1,1]:
        # Lanterns on the short side outriggers, out of the circulation lane.
        yy,zz=(.667,2.123) if ink else (.069,2.305)
        m.rod('Burnished',(s*.933,yy,zz),(s*1.263,yy-.003,zz),.025,8)
        hang_chain(m,s*1.143,yy-.004,zz+.028,1,.515,'MoonScale')
    curtain(m,tint,(0.,.347,.867),1.862,.532,.042,.016,pi*.5,False,27,.036)
    m.rod('Timber',(-1.037,.411,.846),(1.037,.411,.846),.029,9)
    for x in (-.763,-.612,.612,.763):
        m.ring('GoldCord',(x,.411,.846),.035,.009,12,X)
    m.part='Valance'
    for i in range(7):
        x=(i-3)*.301
        def tab(a,t):
            v=.14+.094*cos(.5*pi*a)
            return V((x+a*.146,.711+.033*sin(4.*a)*t-.011*t,2.117-v*t+.029*abs(x)))
        m.patch(tint,[[tab(a,t) for a in arc(-1,1,9)] for t in [0.,.36,1.]],True,True)
        m.pipe('Burnished',[tab(a,.941) for a in arc(-1,1,13)],.0055,4,Y)
        if i%2:ornament(m,(x,.745,2.018+.029*abs(x)),.077,'Hemp',tint,5)

    # Leave hot air above the brazier and a clear view over the lane.
    # Raise the entire cap together. Only the two uprights get longer.
    if not ink:
        for i in range(start,len(m.v)):
            x,y,z=m.v[i]
            if z>1.68:m.v[i]=(x,y,z+.438)

def players(m,x,y,z,s=1.):
    # A monochrome broadside in three ink colours. The players form a rising line.
    def p(a,b,d=.0):return V((x+a*s,y+d*s,z+b*s))
    def mark(t,r=.007,colour='Ink'):
        m.pipe(colour,[p(*pt,.008) for pt in t],r*s,5,Y)
    def dab(a,b,r,key='Ink',broad=1.):
        m.melon(key,p(a,b,.01),r*s,.009*s,r*s*broad,10,6)
    def plate(vertices,colour,depth=.02):
        ring=[p(a,b,depth) for a,b in vertices]
        # Local +Y is the printed side.
        if sum(a.x*b.z-b.x*a.z for a,b in each(ring,True))>0:ring.reverse()
        m.face(colour,m.ids(ring))
    m.box('Cream',(x,y-.009*s,z),(.812*s,.021*s,.824*s))
    for w in (.375,.357):
        mark([(-w,w),(w,w),(w,-w),(-w,-w),(-w,w)],.003 if w>.36 else .005,'Madder')
    for k in (-1,1):
        mark([(k*.321,-.229),(k*.321,.251)],.008,'Woad')
        mark([(k*.305,.251),(k*.337,.251),(k*.316,.297),(k*.305,.251)],.006,'Madder')
        dab(k*.321,.303,.014,'Sealed')
    mark([(a,.207-.063*(1-(a/.318)**2)) for a in arc(-.318,.318,21)],.005,'Tea')
    mark([(-.182,.157),(-.166,.202),(-.134,.209),(-.106,.156)],.014)
    dab(-.14,.231,.028,'Madder',1.14)
    dab(-.154,.287,.019)
    plate([(-.164,.228),(-.139,.271),(-.118,.242),(-.083,.225),(-.112,.215),
           (-.086,.177),(-.153,.187),(-.189,.18),(-.165,.215),(-.196,.225)],'Sealed')
    plate([(-.159,.213),(-.146,.218),(-.117,.196),(-.091,.182),
           (-.107,.194),(-.143,.231)],'Ochre',.022)
    dab(-.137,.277,.013,'Hemp',1.06)
    mark([(-.227,.234),(-.195,.247),(-.149,.225),(-.105,.254),(-.071,.271)],.009)
    mark([(-.281,.229),(-.046,.275)],.004,'Sealed')
    mark([(-.058,.261),(-.027,.211),(.021,.227),(.052,.222)],.006,'Madder')
    for i,k in enumerate((-1,1)):
        a=.161*k
        mark([(a+.062,-.241),(a+.032,-.142),(a-.023,-.153),(a-.067,-.233)],.017,'Woad')
        dab(a,-.104,.04,'Sealed' if i else 'Ink',1.849)
        dab(a+.009,-.006,.032)
        dab(a+.022,.026,.014)
        def shape(points,col,depth=.019):
            plate([(a+d*k,h) for d,h in points],col,depth)
        robe='Madder' if i else 'Woad'
        shape([(-.08,-.036),(-.061,-.048),(-.028,-.057),(.027,-.048),(.077,-.007),
               (.077,-.058),(.046,-.079),(.033,-.083),(.036,-.127),(.067,-.173),
               (.043,-.187),(-.015,-.166),(-.071,-.187),(-.048,-.137),(-.033,-.091),
               (-.07,-.068)],robe,.022)
        shape([(-.038,-.091),(.038,-.109),(.046,-.086),(.034,-.112),
               (.069,-.123),(.102,-.109),(.112,-.129),(.075,-.133),
               (.038,-.118),(-.038,-.105)],'Ochre',.024)
        shape([(-.027,.006),(-.008,.009),(.014,-.001),(.026,.0),(.026,-.019),
               (.003,-.033),(-.004,-.045),(-.014,-.033),(-.011,-.022),(-.026,-.022)],'Hemp',.03)
        shape([(-.047,.012),(.004,.038),(.036,.021),(.034,.005),(-.004,.011)],'Ink',.032)
        shape([(-.037,-.15),(-.012,-.174),(-.061,-.221),(-.089,-.221)],'Tea',.014)
        shape([(.028,-.149),(.068,-.182),(.068,-.221),(.041,-.219)],'Tea',.014)
        mark([(a-.071,-.006),(a-.061,-.058),(a,-.091),(a+.041,-.072),(a+.084,-.017)],.013)
        mark([(a-.032,-.124),(a-.065,-.157),(a-.083,-.144),(a-.106,-.163)],.007,'Madder')
        for j in (-1,1):mark([(a+j*.06,-.235),(a+j*.091,-.234)],.012)
    for a,b in [(-.25,.038),(-.17,.094),(-.06,.037)]:
        dab(a,b,.019,'Madder')
    for j in range(3):
        mark([(.177+.017*j,.028),(.191+.021*j,.071),(.237+.011*j,.089),
              (.233+.018*j,.115),(.273+.013*j,.132)],.009 if j<2 else .005,'Madder' if j!=1 else 'Ochre')
    mark([(-.25,-.272),(-.081,-.271),(.013,-.286),(.214,-.267)],.006)
    m.box('Madder',p(.298,-.287,.006),(.054*s,.012*s,.051*s))
    for j in range(3):
        mark([(-.287+.053*j,-.314),(-.252+.053*j,-.314)],.003,'Woad')

def print_stall():
    m=Kit('Broadside')
    rails(m,True)
    m.part='The bill'
    players(m,.433,-.077,1.533,1.023)
    m.rod('Bamboo',(-.079,-.136,1.946),(.95,-.136,1.946),.022,9)
    m.rod('Elm',(-.048,-.066,1.095),(.899,-.066,1.095),.024,10)
    m.cord('Hemp',(.03,-.171,2.378),(.03,-.131,1.951),.031,.009)
    players(m,.0,.517,.565,.492)
    for j in (-1,1):m.rod('Hemp',(.163*j,.401,.862),(.163*j,.517,.754),.007,5)
    for j in range(3):
        for i in range(5-j):
            x=.153+.225*j
            z=.881+.022*i
            m.box('Ink' if not i%2 else 'Woad',(x,.154,z),(.207,.279,.023),1.23*i)
            m.box('Cream',(x,.158,z),(.212,.277,.017),1.23*i)
            m.box('Hemp',(x+.064,.211,z+.012),(.037,.099,.003),1.23*i)
    m.part='Ink and tools'
    for j in range(4):
        m.box('Charred',(-.389,.013,.888+j*.032),(.513,.428,.033),.029*j)
    for i in range(8):
        m.box('Elm',(-.389,.011+.046*(i-4),1.006),(.474,.021,.013))
    m.post('Ink',-.702,.214,.874,.055,.093,18)
    m.post('Tea',-.562,-.086,.874,.187,.071,14)
    for i in range(5):
        a=V((-.562,-.086,.923))
        b=V((-.561+.043*(i-2),-.086+.057*sin(i),1.189+.031*cos(i*6.377)))
        m.rod('Bamboo',a,b,.009,6)
        m.rod('Ink',b,b+(b-a)*.189,.016,6,.004)
    for i in range(7):
        y=.192-.052*i
        m.rod('Cream',(-.624,y,.429),(.124,y,.429),.039,11)
    crate(m,0,.062,.006,.87,.53,.371)
    caddy(m,.797,.017,.87,.835,'Sealed')
    return m

def nuts(m,p,r,n,skin=True):
    # Irregular concentric courses with an occasional pale cut.
    for i in range(n):
        ratio=sqrt((i+.372)/n)
        a=i*2.39996
        x,y,z=V(p)+V((cos(a)*ratio*r,sin(a)*ratio*r,.318*r*(1.-ratio*ratio)))
        k=(r/sqrt(n))*m.rng.uniform(.776,1.166)
        m.melon('Russet' if i%4==1 else 'Tea',(x,y,z),k,k*.847,k*.907,7,4)
        if skin and i%3!=0:
            m.melon('Ochre' if i%7 else 'Straw',(x,y,z+k*.818),k*.58,k*.269,k*.156,6,3)

def roasted():
    m=Kit('ChestnutStand')
    rails(m,False)
    m.part='Brazier'
    x,y,z=-.473,-.031,.868
    m.lathe('Iron',(x,y,z),[(.01,.246),(.036,.273),(.201,.312),(.225,.324),(.231,.3),(.223,.291)],24)
    m.ring('Brass',(x,y,z+.184),.308,.012,24)
    for i in range(15):
        angle=tau*i/15.
        point=V((x+.292*sin(angle),y+.292*cos(angle),z+.139))
        m.melon('EmberPaper',point,.036,.036,.017,7)
    m.post('WickRed',x,y,z+.228,.023,.284,28)
    m.lathe('Iron',(x,y,z+.239),[(-.036,.15),(.056,.287),(.138,.34),(.158,.34),(.158,.32),(.116,.3),(.044,.234),(.004,.111)],31)
    m.ring('Brass',(x,y,z+.39),.335,.012,24)
    nuts(m,(x,y,z+.38),.295,115)
    for e in (-1,1):
        m.ring('Iron',(x+e*.346,y,z+.385),.073,.013,14,Z)
        m.rod('Brass',(x+.294*e,y,z+.375),(x+.344*e,y,z+.375),.017,7)
    m.rod('Elm',(x-.04,y,z+.463),(x+.492,y-.141,z+.674),.018,7,.023)
    m.melon('Charred',(x-.079,y+.002,z+.451),.081,.056,.017,9)
    m.part='Folded packets'
    for j in range(4):
        for i in range(2):
            x,y,z=.063+.19*j,-.096+i*.245,.868
            m.lathe('Hemp' if (i+j)%2 else 'Cream',(x,y,z),[(.0,.043),(.062,.064),(.187,.096),(.178,.087),(.142,.066)],6)
            nuts(m,(x,y,z+.184),.074,11)
    m.part='Reed baskets'
    for x,n in ((.559,73),(-.328,47)):
        k=1.134 if x>0 else .85
        weave(m,x,-.048,.007,k,False)
        nuts(m,(x,-.048,.441*k),.252*k,n,False)
    signet(m,.418,.535,.593,.236,0,True)
    m.rod('Hemp',(.413,.418,.854),(.413,.534,.814),.017,7)
    return m

def author():
    return [print_stall(),roasted()]
