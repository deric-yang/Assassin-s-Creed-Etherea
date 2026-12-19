"""The potters' double chain pump, perforated trestle, troughs and frames."""
from bian_mesh import *
from bian_pageant import edge,local,fan,baluster,pier,fret,lamp,pitcher,weave,cask,crate
from lamp_dragon import briar,flag,hand_paint
import mountain as t

def gird(m,x,y,z,r,h,key='Vermilion'):
    m.post(key,x,y,z,h,r,16,r*.974)
    for end in (z+.021,z+h-.038):
        m.ring('Brass',(x,y,end),r*1.003,.014,14)

def bend(m,p,rad,ri,side,samples=14):
    x,y,z=p
    points=[(x,y+rad*cos(a),z+side*rad*sin(a)) for a in arc(0,pi,samples)]
    m.pipe('Straw',points,ri,7)

def works(m,hand):
    m.part='Chain pump'
    x=t.ROLL_X
    y=t.WHEELS[1][1]-t.Y
    y*=hand
    xn=t.WHEELS[1][0]
    za=t.RETURN_Z
    zb=t.DELIVERY_Z
    for dx in (-.228,.228):
        for u in (-t.ROLL_R,t.ROLL_R):
            m.post('Straw',x+dx,y+u,za,zb-za,.0145,7)
        bend(m,(x+dx,y,za),t.ROLL_R,.0145,-1)
        bend(m,(x+dx,y,zb),t.ROLL_R,.0145,1)
    for xx in (xn-.428,xn-.378):
        for dy in (-.337,.337):
            m.post('Straw',xx,y+dy,t.WHEELS[1][2],zb-t.WHEELS[1][2],.016,7)
        bend(m,(xx,y,t.WHEELS[1][2]),.337,.016,-1)
        bend(m,(xx,y,zb),.337,.016,1)
    # Painted posts enclosing the hoist. Keep the front and back faces clear of buckets.
    for xs in (-1,1):
        for ys in (-1,1):
            px=x+xs*.402
            py=y+ys*.71
            pier(m,px,py,r=.101,top=8.649,key='Timber')
            m.box('Brick',(px,py,.17),(.286,.243,.282))
            for h in (.572,1.247,3.429,5.036,7.294,8.504):
                gird(m,px,py,h,.119,.132)
        for h in (za,zb):
            m.beam('Timber',(px,y-.79,h),(px,y+.79,h),.12,.142)
            m.rod('Brass',(px-.081,y,h),(px+.081,y,h),.147,16)
            m.ring('Burnished',(px+xs*.082,y,h),.124,.018,16,X)
    for yd in (-.714,.714):
        for h in (.479,1.272,3.548,4.921,6.037,7.374,8.533):
            m.beam('Vermilion',(x-.456,y+yd,h),(x+.456,y+yd,h),.079,.074)
            m.beam('Brass',(x-.456,y+yd,h+.049),(x+.456,y+yd,h+.049),.083,.018)
        for bottom,height in ((.687,.434),(1.421,.923),(2.53,.893),(5.14,.716),(6.197,1.046)):
            for u in (-1,1):
                m.beam('Brass',(x-.343*u,y+yd,bottom),(x+.343*u,y+yd,bottom+height),.038)
            m.rod('Vermilion',(x,y+yd-.034,bottom+height*.5),(x,y+yd+.036,bottom+height*.5),.136,10)
            m.rod('Brass',(x,y+yd-.04,bottom+height*.5),(x,y+yd+.04,bottom+height*.5),.081,10)
    m.part='Reservoir'
    m.box('Grey',(t.WINCH,y,.113),(2.651,1.593,.204))
    for dx in (-1.279,1.279):
        m.box('Stone',(x+dx,y,.326),(.121,1.59,.434))
    for yd in (-.763,.763):
        m.box('Stone',(x,y+yd,.326),(2.463,.116,.434))
    m.box('VesselSpring',(x,y,.412),(2.444,1.445,.027))
    # Narrow delivery chute behind the mask, descending from the upper collector.
    xx=x-.914
    m.box('DeepCeladon',(xx,y,8.053),(.946,1.479,.812))
    for z in (7.684,7.894,8.411):
        m.box('Brass',(xx,y,z),(.974,1.51,.072))
    for yr in arc(-.668,.668,5):
        m.box('Vermilion',(xx-.48,y+yr,8.037),(.061,.061,.721))
    m.beam('Brass',(xx,y,8.298),(x-.309,y,8.299),.684,.16)
    pipe=briar([(xx,y,7.85),(xx-.264,y,7.451),(118.742,y,7.199),
                 (118.23,y,7.132),t.snout(hand,-.317,0,-.087)],5)
    m.pipe('Brass',pipe,.146,14)
    for i in range(2,len(pipe),4):
        m.ring('Charred',pipe[i],.158,.026,14,(pipe[i]-pipe[i-1]).normalized())
    # The protected face of the drive wheel. Twin dragon handles continue
    # the belt stripes without projecting into the centre walking space.
    for x0 in (x+.458,xn-.638):
        m.post('Timber',x0,y,t.HIGH,3.247,.083,12)
        for h in (5.094,5.885,6.168,7.907):
            gird(m,x0,y,h,.1,.105)
    m.rod('Brass',(xn-.758,y,6.074),(xn-.491,y,6.074),.162,12,.139)
    m.box('Charred',(xn-.021,y,4.973),(.776,2.107,.104))
    for yz in (-.997,.997):
        m.beam('Jade',(xn-.688,y+yz*.708,5.128),(xn+.191,y+yz,5.128),.133,.116)
    # Flowery hexagonal screens hide the column behind the lift on the ground floor.
    for dx in (-1.21,1.178):
        x0=x+dx
        for off in (-.653,.653):
            pier(m,x0,y+off,r=.112,top=4.469,key='Vermilion')
        for h in (.627,1.132,3.849,4.281):
            m.beam('Charred',(x0,y-.693,h),(x0,y+.693,h),.13,.091)
            m.beam('Jade',(x0,y-.694,h+.064),(x0,y+.694,h+.064),.122,.031)
        for rkey,sz in [('Brass',.411),('Vermilion',.429)]:
            m.ring(rkey,(x0,y,2.414),sz,.022,10,X)
        fan(m,(x0,y,2.414),.388,axis=X)
        for off in (-.383,.383):
            m.beam('Brass',(x0,y+off,1.136),(x0,y+off,3.895),.026)
        for j in [1,3]:
            fret(m,(x0,y-.611,.75 if j==1 else 3.913),Y,1.211,rail=True)
        for h in (1.524,3.479):
            lamp(m,x0,y,h,.526,'Lamp',True,.5)

def trough(m,s):
    m.part='Receiving basin'
    c=V((t.SUMP,t.POSTS[0]*s,0))
    def corners(x,y,w,z):
        return [c+V((a,b,z)) for a,b in [(-x,-y+w),(-x+w,-y),(x-w,-y),(x,-y+w),
                                     (x,y-w),(x-w,y),(-x+w,y),(-x,y-w)]]
    def stone(key,values):
        m.profile(key,[corners(*q) for q in values])
    stone('Stone',[(1.224,1.06,.223,.002),(1.239,1.073,.241,.114),(1.142,.976,.24,.185)])
    stone('Grey',[(1.118,.967,.217,.179),(1.097,.948,.216,.464),(1.193,1.039,.24,.55)])
    stone('DeepCeladon',[(1.099,.951,.218,.378),(1.137,.982,.211,.431)])
    stone('Brass',[(1.106,.961,.216,.384),(1.106,.961,.216,.398)])
    # The inner ring descends to the bed. No cap across the aperture.
    ring=[(1.165,1.014,.243,.526),(1.221,1.068,.226,.567),(1.234,1.078,.221,.642),
          (1.196,1.034,.195,.709),(.995,.857,.19,.709),(.96,.828,.207,.664),(.954,.824,.204,.517)]
    m.profile('Grey',[corners(*r) for r in ring],False)
    m.pipe('Brass',corners(1.173,1.012,.197,.706),.013,6,closed=True)
    m.pipe('DeepCeladon',corners(1.227,1.074,.224,.592),.024,6,closed=True)
    stone('VesselSpring',[(.98,.842,.186,.589),(.98,.842,.186,.612)])
    for j in range(4):
        d=V((round(cos(pi/2*j)),round(sin(pi/2*j)),0.))
        lat=Z.cross(d)
        p=c+d*(1.119 if j%2==0 else .956)+Z*.28
        for f in (-.63,-.303,0,.303,.63):
            pc=p+lat*f
            m.rod('Jade',pc-d*.057,pc+d*.014,.102,8,.094)
            m.ring('Brass',pc+d*.017,.089,.011,12,d)
            m.rod('Burnished',pc+d*.008,pc+d*.042,.039,8,.027)
        for u in (-.776,.776):
            b=c+d*(1.092 if j%2==0 else .928)+lat*(u*.71)+Z*.712
            for k in range(5):
                v=k*tau/5
                off=d*cos(v)+lat*sin(v)
                m.melon('Moss',b+off*.032,.029,.033,.009,6,3)

def sources():
    m=Kit('FeastSources')
    for s in (-1,1):
        works(m,s)
        trough(m,s)
    return local(m)

def swag(m,x,y,h,span,sag=.49):
    # Bias-cut strips. The alternating points hang at different depths, all
    # well above a courier on the lower cross street.
    for layer in (0,1):
        w=span-.083
        def p(u,v):
            pulse=sin(u*pi)
            height=h-.066-sag*(.728+.272*v)*pulse-v*(.211+.186*pulse)+layer*.187
            wrinkle=.05*cos(12*u*pi+.6*v)+.013*sin(7*u*pi+v*4)
            return V((x-layer*.079-.091*v-.192*pulse+wrinkle,y+(u-.5)*w,height))
        steps=arc(0,1,38)
        rows=[[p(u,v) for v in [0.,.18,.539,.86,1.]] for u in steps]
        m.patch('DrySilk' if layer else 'DeepCeladon',rows,True)
        m.patch('DrySilk',[[v+X*.015 for v in q] for q in rows],True,True)
        for v in (.852,1.):
            m.pipe('Brass',[p(u,v) for u in steps],.013 if v==.852 else .018)
        if layer==0:
            for u in arc(.05,.95,16):
                a=p(u,1.)
                m.rod('Brass',a-Z*.092,a,.014,5)
                m.melon('Burnished',a-Z*.097,.023,.023,.035,6,3)
    for side in [-1,1]:
        c=V((x-.136,y+side*(span/2.-.198),h-.126))
        for j in range(3):
            a=c+Z*(.08*j)
            flag(m,'DrySilk',[a,a+V((-.116,-side*.07,-.281)),
                a+V((-.13,-side*.12,-.46)),a+V((-.066,-side*.05,-.756+.087*j))],
                [.068,.076,.065,.031],7)
        m.ring('Brass',c,.143,.019,16,X)
        m.rod('ReedFlame',c-X*.046,c+X*.143,.124,12,.107)
        m.rod('Burnished',c-X*.055,c-X*.082,.061,10,.039)

def screens():
    from bian_drapery import curtain,hang_chain
    m=Kit('FeastScreens')
    m.part='Scaffold'
    for hand in [-1,1]:
        def q(x,y,z):return V((x,y*hand,z))
        for a,b,rad in [((120.385,6.331,10.624),(118.118,6.35,12.307),.089),
                        ((120.393,4.43,10.733),(117.601,6.003,12.898),.073),
                        ((118.249,7.341,9.38),(116.843,7.731,10.19),.084),
                        ((118.541,6.681,8.426),(116.704,7.14,8.448),.101),
                        ((118.711,6.694,7.172),(116.525,6.051,8.526),.078),
                        ((117.854,4.514,8.902),(116.741,4.25,9.396),.107),
                        ((118.79,2.986,6.593),(117.441,3.084,6.761),.094),
                        ((118.721,2.97,8.414),(117.833,3.112,7.351),.104),
                        ((120.381,3.131,10.782),(119.589,3.046,13.314),.072)]:
            p=q(*a);u=q(*b)
            m.rod('Vermilion',p,u,rad,10)
            d=(u-p).normalized()
            for at in [.181,.233,.746]:
                f=mid(p,u,at)
                m.rod('Brass',f,f+d*.05,rad+.014,8)
        m.cord('Straw',q(122.7,6.673,9.683),q(118.118,6.35,12.307),.062,.017)
        m.cord('Straw',q(121.97,2.52,10.23),q(119.589,3.046,13.314),.052,.016)
        # Narrow dyed pennants. The exterior fringes mark the two flights.
        m.beam('Timber',q(118.846,6.691,6.349),q(117.713,6.601,6.349),.093,.097)
        m.rod('Brass',q(117.889,6.903,6.373),q(117.889,6.312,6.373),.024,7)
        curtain(m,'DrySilk',q(117.889,6.606,6.355),.469,2.538,.048,.087,pi,torn=True,n=13)
        hang_chain(m,117.634,hand*6.279,5.634,3,.722,'Lamp',.09)
        m.beam('Jade',q(117.44,6.268,5.65),q(118.798,6.721,5.65),.067,.072)
        m.part='Drapery'
        swag(m,118.376,hand*4.828,3.966,3.393,.322)
        for k in range(3):
            x=119.782+1.293*k
            m.cord('Straw',(x,hand*3.938,8.619),(x,hand*6.38,8.634),.154,.012)
            for y in [4.548,5.742]:
                lamp(m,x,y*hand,8.047,.482,'Amber',True,.601)
    swag(m,118.343,0.,3.94,5.531,.474)
    swag(m,118.29,0.,8.072,5.539,.367)
    # A bright moon over three peaks, to read the silhouette without signage.
    m.part='Moon and passes'
    c=V((118.094,0.,8.021))
    m.rod('DeepCeladon',c+X*.11,c-X*.119,.637,32)
    m.rod('LanternShadow',c-X*.119,c-X*.151,.576,34)
    for r,d,k in [(.659,.044,'Brass'),(.558,.016,'Brass'),(.607,.021,'Vermilion')]:
        m.ring(k,c-X*.142,r,d,36,X)
    m.rod('Amber',c-X*.152+Z*.199,c-X*.182+Z*.199,.216,26)
    for layer in range(3):
        f=c-X*(.203+layer*.034)-Z*(.05+layer*.093)+Y*((1-layer)*.114)
        ps=[f+Y*j*.107+Z*(.053*cos(3*pi*j/4)+.146-.077*abs(j)) for j in range(-3,4)]
        m.pipe('Brass' if layer!=1 else 'Jade',ps,.024,7)
    for hand in [-1,1]:
        v=c+Y*(.621*hand)-X*.088
        for j in [0,1]:
            p=v-Z*.236*j
            line=[p+Y*hand*a+Z*h for a,h in [(0.,.033),(.357,.064),(.636,.307),(.966,.31),(1.271,.191),
                     (1.453,.19),(1.636,.31),(1.831,.23),(1.681,.132),(1.319,.129),(1.125,.044),
                     (.922,.011),(.743,.109),(.823,.207),(.928,.182)]]
            m.pipe('Brass' if j==0 else 'Jade',briar(line,3),.028,6)
    return local(m)

def gardens():
    m=Kit('FeastGardens')
    from bian_garden import cluster
    m.part='Festival boughs'
    u=m.rng.uniform
    for hand in (-1,1):
        y=hand*t.POSTS[0]
        for dy in (-.61,.603):
            x=t.SUMP+.706
            q=V((x,y+dy,.62))
            # Water leaves sit to the back of the bowl away from the foam.
            for j in range(5):
                pt=q+V((u(-.245,.061),u(-.092,.087),.006+j*.002))
                def leaf(f,a):
                    return pt+V((.123*f*cos(a),.104*f*sin(a),.011*f*(sin(4*a+.31)*.5+.813)))
                m.patch('LotusLeaf',[[leaf(r,a) for r in [.02,.46,1.]] for a in arc(.09,tau-.177,12)],True,True)
            m.post('Bud',q.x,q.y,.579,.19,.008,6)
            q+=Z*.142
            for j in range(13):
                a=j*2.399
                d=X*cos(a)+Y*sin(a)
                a0=Z.cross(d)
                f=1.-j*.042
                def petal(s,v):
                    return q+d*(.082*f*s+.021*s*(1-v*v))+Z*(.079*s+.058*s*s*(1.-f)-.012*sin(s*pi)) + a0*(sin(pi*s)*v*.041)
                grid=[[petal(s,v) for s in arc(.043,.957,4)] for v in [-1,0,1]]
                m.patch('Lotus' if j<8 else 'Porcelain',grid,True)
                m.patch('Lotus',grid,True,True)
            m.melon('Ochre',q+Z*.048,.022,.02,.021,7,4)
        for dy in (-.343,.361):
            x=117.979
            y0=y+dy
            m.lathe('DeepCeladon',(x,y0,0),[(.004,.111),(.048,.135),(.091,.132),(.263,.196),
                 (.322,.179),(.397,.146),(.413,.169),(.463,.154)],16)
            for h,r in [(.052,.141),(.28,.199),(.401,.166)]:
                m.ring('Brass',(x,y0,h),r,.01,16)
            for j in range(10):
                p=V((x,y0,.414))
                d=X*cos(2.39*j)+Y*sin(2.39*j)
                k=p+d*u(.119,.286)+Z*u(.418,1.24)
                m.pipe('Bark',[p,mid(p,k,.477)-d*.059,k],[.016,.012,.009],6)
                cluster(m,k,u(.38,.631),2.39*j,.181,14,'Willow')
        # A band of old vines hangs clear of the two usable side passages.
        for j in range(15):
            cluster(m,V((118.41,hand*(5.617+.073*j),4.322)),u(.426,.971),
                    u(2.76,3.577),u(.103,.188),12,'Laurel')
        # The terraced rear uses looped garlands hung below the stringers.
        for a,b in ((123.341,124.54),(124.541,126.396)):
            m.cord('Straw',(a,hand*6.57,3.711),(b,hand*6.57,3.711),.321,.024,16)
            for j in range(8):
                f=(j+.5)/8
                cluster(m,V((a+(b-a)*f,hand*6.57,3.711-.321*f*4*(1-f))),u(.238,.486),
                        -hand*1.518,u(.117,.195),9,'Bud')
    return local(m)
