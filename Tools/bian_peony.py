"""The Peony Shed. East of Reed Bridge. Stage modules in metres face downstream.
The timber rhythm, reliefs, walkways and performance rig are original designs.
"""
from bian_mesh import *
from bian_tea import flooring,fret,screen,pivot
from bian_carpentry import board
from bian_roofs import brackets,roof
from bian_indigo import spar,cap,apron
from bian_goods import lamp,oil,pitcher
from peony import *
from math import ceil,exp

def ornament(m,center,size,tint='Brass',fill='Sealed',count=8,axis=X,normal=Y):
    c=V(center)
    up=normal.cross(axis)
    def point(t,h=1.,d=0):
        return c+size*(axis*(h*cos(t))+up*(h*sin(t))+normal*d)
    m.rod(fill,c-normal*size*.044,c+normal*size*.012,size,24)
    m.ring(tint,c+normal*size*.032,size*.961,size*.034,26,normal)
    for j in range(count):
        t=tau*j/count
        vs=[point(t+s*tau/count,r,d) for s,r,d in [
            (0,.19,.066),(-.301,.51,.079),(-.289,.693,.086),(-.167,.797,.062),
            (0,.857,.079),(.167,.797,.062),(.289,.693,.086),(.301,.51,.079)]]
        m.face(tint,m.ids(vs))
    m.rod(tint,c,c+normal*.116*size,size*.185,12)

def floor():
    m=Kit('PeonyApron')
    m.part='Belly'
    # Local origin is at the centre of the proscenium, Y=-78 m.
    m.box('Timber',(0,-1.348,.549),(16.376,9.59,1.102))
    m.box('Stone',(0,-1.348,.107),(16.82,9.99,.208))
    m.box('OldLacquer',(0,-1.348,.915),(16.612,9.72,.197))
    for i in range(11):
        x=-7.4+i*1.48
        m.box('Sealed',(x,3.534,.557),(1.347,.109,.572))
        m.box('Elm',(x-.728,3.556,.535),(.143,.198,.659))
        for z in (.267,.853):
            spar(m,'OldLacquer',(x-.742,3.596,z),(x+.744,3.596,z),.082,.074)
            m.beam('Brass',(x-.681,3.616,z+.035),(x+.69,3.616,z+.035),.015)
        for side in (-1,1):
            x0=x+side*.362
            m.beam('Woad',(x0,3.604,.36),(x0,3.604,.766),.591,.044,up=Y)
            fret(m,(x0-.313,3.646,0),(x0+.313,3.646,0),.381,.35,2)
        ornament(m,(x,3.722,.569),.207)
    m.part='Planks'
    flooring(m,-8.35,8.35,-6.261,3.673,STAGE,True)
    spar(m,'Elm',(-8.411,3.707,1.081),(8.411,3.707,1.081),.159,.182)
    m.beam('Brass',(-8.38,3.788,1.083),(8.38,3.788,1.083),.014,.028)
    for x in (-8.269,8.269):
        for k in range(8):
            m.box('Elm',(x,-5.44+k*1.207,.607),(.19,.154,.872))
    m.part='Rug'
    m.box('Madder',(0,.32,1.191),(11.70,5.63,.032))
    for w,h,key in [(5.78,2.734,'Woad'),(5.677,2.62,'Hemp'),(5.43,2.415,'Brass')]:
        for s in (-1,1):
            m.box(key,(s*w,.32,1.208),(.046,2*h,.006))
            m.box(key,(0,s*h+.32,1.208),(2*w+.043,.039,.006))
    for s in (-1,1):
        for k in range(-13,14):
            x=k*.39
            p=V((x,.32+s*2.509,1.215))
            d=.126*X
            t=.079*Y
            m.face('Ochre',m.ids([p-d,p-t,p+d,p+t]))
        for k in range(144):
            x=-5.753+11.52*k/143
            r=m.rng.uniform
            p=V((x,.32+s*2.8,1.201))
            m.beam('Hemp' if k%2 else 'Ochre',p,p+V((r(-.027,.027),s*r(.061,.142),-.017)),.013,.006)
    return m

def front():
    m=Kit('PeonyHouse')
    m.part='Columns'
    for x in [-7.74,7.74]:
        for y in (2.11,-2.8,-5.98):
            # Vermilion columns sit in carved stone shoes. A dark iron collar
            # and many small copper plugs catch the moving footlights.
            m.lathe('Stone',(x,y,STAGE),[(0,.42),(.106,.42),(.116,.382),(.169,.31),(.252,.313),(.334,.362),(.359,.33)],20)
            m.post('Sealed',x,y,1.51,6.78,.249,24,.201)
            for z in (1.61,1.764,2.479,6.102,7.442,7.768,7.987):
                r=.25-.0061*(z-1.5)
                m.post('Brass' if z in (1.764,7.768) else 'Charred',x,y,z,.048,r+.017,24)
                if z in (1.61,7.442):
                    m.post('Iron',x,y,z-.073,.082,r+.013,24)
                    for j in range(16):
                        p=V((x,y,z-.048))+V((cos(j*tau/16),sin(j*tau/16),0))*(r+.008)
                        m.melon('Brass',p,.017,.017,.017,6,3)
            apron(m,(x,y,7.54),X if x<0 else -X,1.643)
            for d in [-Y,Y]:
                if y==2.11 and d.y>0:continue
                apron(m,(x,y,7.62),d,1.029)
            brackets(m,x,y,8.02,1 if x>0 else -1,1.263,True)
        m.box('OldLacquer',(x,-1.921,7.84),(.44,8.937,.51))
        m.box('Timber',(x,-1.921,8.86),(.468,9.49,.429))
        for y in (1.75,.65,-.45,-1.55,-2.65,-3.75,-4.85,-5.95):
            m.beam('Elm',(x*.93,y,8.62),(x*1.22,y,8.97),.189,.172)
        s=1 if x>0 else -1
        for j in range(4):
            a=-6.171+1.79*j
            screen(m,(x,a),(x,a+1.74),1.206,4.68,'screen')
            screen(m,(x,a),(x,a+1.74),4.68,7.57,'screen')
    m.part='Tie beams'
    for y in (2.12,-2.825,-5.99):
        for z,d,b,key in [(7.69,.343,.285,'OldLacquer'),(8.043,.542,.491,'Sealed'),(8.337,.591,.135,'Charred'),(8.939,.457,.268,'Elm')]:
            spar(m,key,(-8.24,y,z),(8.24,y,z),d,b,.029)
        m.box('Brass',(0,y+.27,7.943),(15.88,.023,.037))
        for s in (-1,1):
            m.box('Timber',(6.53*s,y,8.57),(.316,.362,.68))
            m.beam('Vermilion',(7.712*s,y,7.515),(5.982*s,y,8.91),.274,.208)
        for x in (-6.,-4.,-2.,0.,2.,4.,6.):
            if y>0:ornament(m,(x,2.412,8.086),.153,'Brass','Woad')
    # Theatre flies above the actors are wood, never open to the sky.
    m.box('Elm',(0,-1.92,9.166),(17.78,10.94,.156))
    for x in arc(-8.84,8.84,52):
        m.beam('Timber',(x,-7.782,9.09),(x,3.926,9.09),.134,.17)
        m.box('Jade',(x,3.923,9.09),(.142,.067,.17))
        m.box('Ochre',(x,3.961,9.09),(.051,.031,.066))
    m.part='Rear corridor'
    m.box('Charred',(0,-4.92,4.81),(16.07,2.846,7.229))
    for k in range(9):
        x=-7.91+k*1.758
        screen(m,(x,-6.438),(x+1.721,-6.438),1.17,4.817,'screen')
        screen(m,(x,-6.438),(x+1.721,-6.438),4.817,8.738,'plaster')
        m.post('Sealed',x,-6.531,1.18,7.64,.101,10)
    m.box('OldLacquer',(0,-6.619,4.82),(16.155,.308,.343))
    return m

def crown():
    m=Kit('PeonyCrown')
    roof(m,9.307,20.281,12.23,3.628,.518,temple=True)
    for s in (-1,1):
        for j in range(-4,5):
            brackets(m,s*4.087,1.859*j,8.276,s,1.16,True)
        # The ridge bears a turned bronze jewel on a lotus seat.
    m.lathe('Brass',(0,0,13.022),[(0,.36),(.168,.365),(.22,.281),(.301,.18),(.531,.218),(.82,.037)],20)
    return m

def bloom(m,c,r):
    # Repousse peony. Each petal curls out of the disc and exposes a gilt rim.
    c=V(c)
    for k,(n,b,e,mat) in enumerate([(14,.37,.94,'OldLacquer'),(10,.21,.745,'Madder'),(8,.113,.497,'Cinnabar'),(6,.024,.294,'Ochre')]):
        for j in range(n):
            t=tau*(j+.267*k)/n
            def at(a,u):
                edge=e*(.759+.21*(1-a*a)+.096*sin(pi*a)**2+.033*sin(a*pi*3))
                s=r*(b*(1-u)+edge*u)
                q=t+pi/n*(a*(.66+u*.67)+.219*u)
                h=r*(.047+.028*k+.082*(1-a*a)*sin(pi*u)+.013*sin(a*pi*2)*u)
                return c+X*(s*cos(q))+Z*(s*sin(q))+Y*h
            points=arc(-1,1,14)
            m.patch(mat,[[at(a,u) for a in points] for u in arc(0,1,6)],True)
            m.pipe('Brass',[at(a,1.) for a in points],.009*r,5,Y)
    for j in range(26):
        t=tau*j/26
        a=c+Y*r*.149
        b=a+r*(X*cos(t)+Z*sin(t))*m.rng.uniform(.053,.164)+Y*r*m.rng.uniform(.03,.081)
        m.rod('Ochre',a,b,r*.008,6)
        m.melon('Brass',b,r*.021,r*.022,r*.022,7,3)

def clouds(m,base,s,side,key):
    shape=[(-.14,0),(.514,.03),(.802,.054),(.944,.098),(1.021,.174),
       (1.036,.236),(1.,.295),(.906,.321),(.863,.367),(.826,.456),(.725,.494),
       (.608,.501),(.512,.463),(.439,.385),(.363,.325),(.286,.292),
       (.128,.276),(-.11,.256),(-.368,.23),(-.453,.197),(-.508,.136),(-.665,.096),(-.997,.093)]
    pts=[V(base)+X*w*s*side+Z*d*s for w,d in shape]
    m.pipe(key,pts,.021*s,7,Y)
    pts=[V(base)+X*(.695+.008*t*cos(t))*side*s+Y*.008+Z*s*(.275+.008*t*sin(t)) for t in arc(.1,19.1,55)]
    m.pipe(key,pts,.018*s,6,Y)

def peony():
    m=Kit('PeonyRelief')
    m.part='Backcloth'
    m.box('Woad',(0,-3.41,4.461),(11.44,.279,6.464))
    for side in (-1,1):
        for j in range(4):
            x1=side*(2.66+j*.75)
            m.box('Elm',(x1,-3.209,4.632),(.113,.144,6.28))
            for k in range(10):
                v=1.516+k*.568
                a=V((x1,-3.216,v))
                b=a+X*.337*side+Z*.52
                m.beam('Reserve',a,b,.032,.041)
                m.beam('Jade',a+Z*.054-X*.358*side,b+Z*.014-X*.352*side,.024,.036)
        for j,(x,z,r) in enumerate([(3.1,3.311,1.51),(3.754,4.413,1.14),(2.792,6.216,1.708),(1.922,2.22,1.211)]):
            clouds(m,(x*side,-3.056,z),r,side,'Ochre')
        m.box('Elm',(side*5.38,-3.16,4.506),(.187,.295,6.601))
    m.part='Moon'
    center=V((0,-2.976,4.911))
    m.rod('Elm',center-.36*Y,center,2.62,96)
    m.rod('Paper',center,center+.032*Y,2.469,96)
    for q,t,mat in [(2.60,.092,'OldLacquer'),(2.513,.044,'Brass'),(2.324,.034,'Sealed'),
                    (2.141,.015,'Brass'),(1.971,.012,'Brass'),(1.893,.036,'Oak')]:
        m.ring(mat,center+Y*.056,q,t,116,Y)
    for i in range(64):
        u=i*pi/32
        p=center+Y*.062+2.225*(X*cos(u)+Z*sin(u))
        m.melon('Brass',p,.043,.032,.043,6,3)
    m.rod('Reserve',center+Y*.033,center+Y*.065,1.88,90)
    bloom(m,center+Y*.064,1.735)
    m.part='Waves'
    for j in range(4):
        for k in range(-8,9):
            pts=[V((.584*k+.285*(j%2)+.341*cos(t),-3.074+j*.027,1.279+j*.138+.347*sin(t))) for t in arc(.105,pi-.105,10)]
            m.pipe('Jade' if j%2 else 'Brass',pts,.021,5,Y)
    return m

def tassel(m,p,r=.051,length=.45):
    v=V(p)
    m.lathe('Brass',v,[(0,r*.32),(.062,r*.94),(.083,r),(.127,r*.68),(.158,r*.33)],10)
    m.lathe('Ochre',v,[(-length,r*1.117),(-length*.66,r*.836),(-length*.267,r*.688),(-.024,r*.766),(.012,r*.618)],12)
    for j in range(8):
        t=j*tau/8
        d=V((cos(t),sin(t),0))*r
        m.pipe('Hemp',[v-Z*.032+d*.614,v-Z*length*.73+.973*d,v-Z*length*m.rng.uniform(.954,1.08)+d*1.14],.0049,4)

def curtain():
    m=Kit('PeonySilks')
    m.part='Peony petals'
    # Three gathered swags under the lintel. Upper and lower cords carry
    # different amounts of slack, so the fluting changes direction at the join.
    def swag(x,w,dip,top,offset):
        def at(u,t):
            bow=sin(pi*u)**.81
            fold=sin(5.2*pi*t+.637*sin(2*pi*u))*(.124+.118*bow)
            y=offset+.14*sin(pi*t)+fold+.187*bow+.049*sin(23*pi*u+1.6*t)*(1-t*.76)
            return V((x+w*(u-.5),y,top-.20*t-(.159+t*dip)*bow+.089*fold+.019*sin(15*pi*u)*t))
        us=arc(0,1,72)
        m.patch('DrySilk',[[at(u,t) for u in us] for t in arc(0,1,26)],True)
        for t,w0 in [(.983,.025),(.879,.017)]:
            m.pipe('Brass',[at(u,t)+Y*.019 for u in us],w0,6,Y)
        for i in range(45):
            q=at((i+.5)/45,1.)
            e=q+V((m.rng.uniform(-.022,.022),.014,-.121-.035*cos(2*pi*i/5)))
            m.rod('Ochre',q,e,.014,5,.009)
        for u in (.094,.906):
            p=at(u,1)
            m.rod('Ochre',p,p-Z*.409,.018,7)
            tassel(m,p-Z*.463,.049,.431)
    for i in (-1,1):swag(i*5.041,5.433,1.193,7.694,2.392)
    swag(.0,5.87,1.086,7.772,2.809)
    for s in (-1,1):
        m.part='Gather'
        def at(u,t):
            q=.5-.5*cos(pi*t)
            knot=1.-exp(-((q-.599)*6.24)**2)
            x=4.15+2.713*sin(q*2.38)+(u-.17)*(.51+2.8*knot*(1.-q*.64))
            a=48.2*u+1.39*q+.29*sin(9*u+6*q)+s*.17
            y=1.816+.463*sin(t*pi)+(.14*knot+.037)*sin(a)+.04*sin(a*2)+.16*sin(7*u-q)
            z=7.781-6.506*q-.644*sin(pi*u)*sin(pi*q)*knot+.037*cos(a)
            return V((s*x,y,z))
        us=arc(0,1,96)
        ts=arc(0,1,42)
        m.patch('Madder',[[at(u,t) for u in us] for t in ts],True,s<0)
        for u in (.014,.049,.976):
            m.pipe('Brass',[at(u,t)+.015*Y for t in ts],.018,6,Y)
        for t in (.561,.57,.58):
            p=[at(u,t)+Y*.111 for u in us[::4]]
            m.pipe('Ochre',p,.027,6,Y)
        ori=at(.427,.572)+Y*.168
        ornament(m,ori,.222,'Brass','Reserve')
        tassel(m,ori-Z*.426,.073,.679)
        for j in range(3):
            x=(5.12+j*.852)*s
            base=5.23+j*.389
            lamp(m,x,-.324,base,.885,'EmberPaper' if j!=1 else 'Amber',True,(7.411-base)/.885-.39)
        for i in range(3):
            lamp(m,s*7.79,2.765,6.977-i*.946,.904,'EmberPaper',True,.257)
        for i in range(2):
            x=s*(2.803+i*2.21)
            lamp(m,x,-2.027,6.893-i*.327,.717,'Amber',False,.952+i*.334)
        for k in range(3):
            x=s*(3.88+k*1.504)
            lamp(m,x,3.36,1.581,.762,'Amber',False,.036)
            m.lathe('Elm',(x,3.36,STAGE),[(0,.217),(.09,.193),(.111,.157),(.145,.152)])
    return m

def author():return [floor(),front(),crown(),peony(),curtain()]
