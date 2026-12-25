"""Three working counters by the old gate.

Local origin at counter height above the regular interaction mark. +X is
away from the visitor, +Y to their right. One unit = one metre. No collision,
wind or imported components. Keep the centres in RiverSupper.cpp in sync.
"""
from bian_apron import FittedKit, V, X, Y, Z, arc, pi, tau, cos, sin, words, stems, vase

def loop(m,p,z,r,t=.002,key='Burnished',axis=Z):
    m.ring(key,V(p)+Z*z,r,t,28,axis)
def saucer(m,p,body='Jade',rim='Cream',r=.097):
    p=V(p)
    m.lathe(body,p,[(.0,.053),(.012,.052),(.016,.061),(.023,r*.9),(.034,r),(.037,r),(.034,r-.005),(.025,.812*r),(.019,.046),(.018,.002)],32)
    loop(m,p,.036,r,.0018,rim)
    loop(m,p,.023,.706*r,.0015,rim)
def caddy(m,p,size=1.,body='Vermilion'):
    p=V(p);k=size
    m.lathe(body,p,[(z*k,r*k)for z,r in [(0,.054),(.013,.053),(.026,.058),(.114,.06),(.137,.05),(.143,.041)]],24)
    m.lathe('OldLacquer',p,[(.131*k,.061*k),(.14*k,.062*k),(.146*k,.054*k),(.152*k,.018*k),(.16*k,.015*k),(.171*k,.018*k)],24)
    for z,r in [(.022,.057),(.106,.06),(.119,.059),(.139,.062)]:loop(m,p,z*k,r*k,.0015*k)
    for i in range(14):
        t=i*tau/14
        m.melon('Burnished',p+V((.06*cos(t),.06*sin(t),.08))*k,.0026*k,.0026*k,.006*k)
def pad(m,p,d,w,finish='Madder'):
    p=V(p)
    m.box(finish,p+Z*.003,(d,w,.006))
    for s in (-1,1):
        m.box('Cream',p+Y*((w/2-.013)*s)+Z*.006,(d-.018,.006,.0016))
        m.box('Cream',p+X*((d/2-.013)*s)+Z*.006,(.006,w-.02,.0016))
        for t in (-1,1):
            m.box('Burnished',p+X*((d/2-.025)*s)+Y*((w/2-.026)*t)+Z*.006,(.017,.017,.002),45)
def note(m,p,phrase,size=.053):
    x,y,z=p
    half=size*(.4+.555*len(phrase))
    m.box('Timber',(x,y,z+size*.74),(.026,half*2,size*1.48))
    m.box('Charred',(x-.014,y,z+size*.74),(.005,half*2-.01,size*1.48-.01))
    words(m,(x-.018,y,z+size*.74),phrase,size,'Hemp',Y)
    for d in (-1,1):
        m.box('Oak',(x+.003,y+d*half*.8,z+.01),(.075,.02,.021))
def water_bowl(m,p,body='Porcelain',key='Jade'):
    p=V(p)
    m.lathe(body,p,[(0,.043),(.009,.044),(.013,.053),(.019,.061),(.026,.072),(.041,.084),(.061,.094),(.077,.099),(.083,.104),(.086,.103),(.084,.098),(.068,.093),(.039,.076),(.024,.058),(.019,.044),(.019,.002)],40)
    for z,r in [(.01,.045),(.063,.095),(.078,.1),(.086,.102),(.057,.086)]:
        loop(m,p,z,r,.0016,key if z<.086 else 'Burnished')
    for i in range(14):
        a=i*tau/14
        m.pipe(key,[p+V((rr*cos(a+t),rr*sin(a+t),z))for t,rr,z in ((-.118,.091,.055),(-.083,.085,.042),(0,.079,.033),(.083,.085,.042),(.118,.091,.055))],.0016,5)
def supper():
    m=FittedKit('SoupTable')
    pad(m,(.57,-.047,0),.34,.635,'Reserve')
    p=V((.544,-.142,.006))
    water_bowl(m,p)
    # Hairline crack with two butterfly staples. The two brass ends are sunk.
    for s in (-.43,-.106):
        for i in (-1,1):
            m.pipe('Iron',[p+V((-r*cos(a),r*sin(a),z))for z,r,a in [(.041,.082,s+i*.048),(.055,.093,s),(.069,.094,s+.015)]],.0011,4)
        for z,r in [(.048,.088),(.061,.094)]:
            m.pipe('Brass',[p+V((-v*cos(s+t),v*sin(s+t),z))for t,v in [(-.109,r-.006),(-.088,r+.003),(.088,r+.003),(.109,r-.006)]],.0026,6)
    for j in range(2):
        m.rod('Bamboo',(.448,-.29-j*.015,.018),(.691,-.323-j*.015,.015),.0056,7,.0032)
    m.box('Celadon',(.628,-.314,.011),(.021,.068,.015),-8.)
    p=V((.577,-.563,0))
    saucer(m,p,'Porcelain','Jade',.129)
    for j in range(3):
        at=p+.057*V((cos(j*2.09),sin(j*2.09),.89))
        m.melon('Cloud',at,.049,.048,.035,16,8)
        for k in range(8):
            a=k*pi/4
            m.pipe('Cream',[at+V((cos(a+t)*r,r*sin(a+t),z))for r,t,z in [(.037,0,.022),(.023,.05,.031),(.009,.33,.036),(.004,.64,.033)]],.0017)
    # Keep the arrangement behind the clear working patch.
    vase(m,(.835,-.777,0),.333,'Celadon')
    stems(m,(.835,-.777,.295),.72)
    for i in range(2):
        caddy(m,(.843,-.403+i*.154,0),1.-.13*i,('Madder','Jade')[i])
    note(m,(.843,.034,0),'早行汤',.069)
    yield m
    m=FittedKit('SoupEwer')
    p=V((0,0,0))
    m.lathe('Jade',p,[(0,.051),(.008,.053),(.014,.049),(.02,.052),(.057,.073),(.075,.078),(.112,.074),(.141,.064),(.163,.043),(.172,.033),(.189,.033),(.2,.041)],36)
    for z,r in [(.009,.052),(.039,.064),(.132,.068),(.147,.059),(.185,.033),(.2,.041)]:loop(m,p,z,r)
    for i in range(16):
        a=i*tau/16
        m.pipe('Celadon',[(r*cos(a),r*sin(a),z)for r,z in [(.055,.024),(.073,.057),(.078,.076),(.074,.111),(.069,.129)]],.002,5)
    m.lathe('Porcelain',p,[(.198,.043),(.202,.045),(.208,.038),(.216,.009),(.225,.012),(.228,.008)],28)
    # Gently incurved cane grip. Its throat and lip are also the animation contacts.
    for s in (-1,1):
        m.pipe('Burnished',[(-x,y*s,z)for x,y,z in [(.045,.0,.052),(.082,.005,.049),(.12,.006,.062),(.138,.006,.084),(.138,.006,.136),(.129,.005,.162),(.105,.006,.18),(.086,.008,.18),(.03,.005,.165)]],.0056,8)
    for j in range(8):
        m.ring('Hemp' if j%3 else 'Oak',(-.138,0,.086+.007*j),.012,.0037,12)
    m.pipe('Jade',[(0,-y,z)for y,z in [(.056,.085),(.088,.096),(.107,.121),(.118,.15),(.131,.175),(.145,.187),(.15,.19)]],[.025,.021,.016,.014,.012,.011,.012],14,X)
    axis=V((0,-.865,.5))
    m.ring('Burnished',(0,-.15,.19),.0116,.002,20,axis)
    m.melon('Charred',(0,-.151,.19),.0085,.004,.007,12,5)
    yield m
    # The garnish rides the broth; the whole surface widens as the level rises.
    m=FittedKit('ClearSoup')
    m.lathe('Ochre',(0,0,0),[(-.006,.089),(-.002,.093),(0,.093),(.0002,.02),(.0001,.002)],36)
    for i in range(24):
        a=i*2.408
        r=.037+.042*(i%4)/3
        p=V((cos(a)*r,sin(a)*r,.001))
        if i%3==0:
            m.ring('Bud',p,.005,.0019,10)
        elif i%3==1:
            m.box('LotusLeaf',p,(.013,.007,.003),i*37.)
        else:m.melon('Cream',p,.008,.006,.003,8,4)
    yield m

def wheat():
    m=FittedKit('FlourBoard')
    m.box('Oak',(.584,0,.016),(.38,1.091,.032))
    for i in range(4):
        m.box(('Hemp','Bamboo','Hemp','Straw')[i],(.584+.094*(i-1.5),0,.034),(.094,.977,.01))
    for s in (-1,1):
        m.box('Brass',(.584,.513*s,.034),(.38,.047,.01))
        for dx in (-.139,.139):
            m.melon('Charred',(.584+dx,.513*s,.039),.005,.005,.0017)
        water_bowl(m,(.919,.154*s,0),'Porcelain','Vermilion')
        for d in (-1,1):
            m.rod('Bamboo',(.788,.293*s+.008*d,.008),(1.016,.273*s+.008*d,.006),.005,6,.0037)
    # Wind-blown dust round a pair of clean arcs on the working board.
    for _ in range(220):
        x=m.rng.gauss(.563,.071)
        y=m.rng.uniform(-.44,.44)
        if .404<x<.769 and abs(abs(y)-.246-.08*sin(x*17))>.033:
            m.melon(m.rng.choice(('Cloud','Porcelain','Cream')),(x,y,.0391),m.rng.uniform(.002,.009),m.rng.uniform(.003,.021),m.rng.uniform(.0008,.0021),6,3)
    m.rod('Oak',(.75,-.334,.071),(.75,.32,.071),.013,14)
    m.rod('Bamboo',(.75,-.237,.071),(.75,.224,.071),.032,20)
    for s in (-1,1):
        loop(m,(.75,s*.214,.071),0,.032,.0016,'Brass',Y)
    p=V((.604,-.73,0))
    m.lathe('Hare',p,[(0,.111),(.023,.124),(.05,.148),(.116,.148),(.122,.144),(.12,.139),(.067,.132)],26)
    loop(m,p,.116,.146,.004,'Russet')
    m.melon('Cloud',p+Z*.091,.144,.142,.071,22,7)
    m.rod('Bamboo',p+V((.0,-.016,.109)),p+V((-.126,-.136,.214)),.014,8,.019)
    m.melon('Oak',p+V((-.043,-.055,.152)),.047,.032,.027,14,6)
    for j in range(3):
        p=V((.906,-.7,.046*j));water_bowl(m,p,'Jade','Porcelain')
    note(m,(.937,.434,0),'一面两吃',.06)
    yield m
    for wide in (False,True):
        m=FittedKit('CutWide' if wide else 'CutFine')
        # Mirrored bowls share the same origin. Each ribbon folds over the next.
        m.lathe('Ochre',(0,0,.071),[(-.021,.08),(-.005,.088),(0,.093),(0,.003)],30)
        for j in range(6 if wide else 13):
            c=.073-.004*j;t=.011 if wide else .004
            path=[V((c*cos(a+.47*j),c*.794*sin(a+.61*j),.075+.016*sin(a*2-j*.632)+.00168*j))for a in arc(.071*j,2.431*pi,32)]
            if wide:
                m.profile('Cloud',[[p+V((x*cos(.47*j+a),x*sin(.61*j+a),h+x*sin(3*a)*.53))for x,h in ((-t,-.003),(t,-.003),(t,.003),(-t,.003))]for p,a in zip(path,arc(.071*j,2.431*pi,32))])
            else:m.pipe('Cloud',path,t,6)
        for j in range(13):
            a=j*2.38
            p=V((.038*cos(a),.033*sin(a),.101+.003*sin(j)))
            if j%2:m.ring('Willow',p,.006,.002,8)
            else:m.box('Madder',p,(.012,.007,.004),j*73.)
        yield m

def apothecary():
    # A two-pan balance. Suspend the load from the ends of the rocking beam,
    # not from the scale's pivot, so the pans remain horizontal.
    m=FittedKit('PeelStand')
    pad(m,(.696,.011,0),.493,.857,'Reserve')
    p=V((.665,0,.006))
    m.box('OldLacquer',p+Z*.017,(.255,.118,.034))
    m.box('Brass',p+Z*.033,(.231,.106,.007))
    m.box('Timber',p+Z*.04,(.223,.098,.011))
    for k in (-1,1):
        at=p+X*(.039*k)
        m.lathe('Elm',at,[(.044,.029),(.056,.03),(.067,.022),(.085,.017),(.292,.013),(.312,.021),(.33,.018),(.372,.018)],18)
        for z,r in [(.056,.03),(.078,.018),(.313,.02),(.37,.018)]:loop(m,at,z,r,.003)
        m.melon('Burnished',at+Z*.379,.019,.019,.016,16,6)
    # Ivory tick behind the free needle.
    m.box('Cloud',p+V((-.068,0,.273)),(.012,.084,.049))
    for j in range(-2,3):
        m.box('Madder' if j==0 else 'Charred',p+V((-.075,.017*j,.279)),(.002,.004,.018 if j else .032),-1.)
    m.rod('Burnished',p-X*.094+Z*.349,p+X*.074+Z*.349,.011,16)
    note(m,(1.114,-.037,0),'旧秤',.073)
    caddy(m,(1.081,-.293,0),1.52,'Jade')
    caddy(m,(1.09,.208,0),1.14,'Madder')
    # Cut peels and folded brown paper. Keep the clerk's books clear.
    p=V((.596,.558,0))
    saucer(m,p,'Celadon','Porcelain',.119)
    for j in range(14):
        angle=j*2.4
        peel(m,p+V((.061*cos(angle),.061*sin(angle),.025+.015*(j//5))),angle,.79)
    for j in range(4):
        m.box('Hemp' if j%2 else 'Cream',(.977,.534,.003+j*.005),(.182,.189,.005),j*7.)
    for j in range(2):
        at=V((.756,.824,j*.043))
        m.box('Hemp',at+Z*.021,(.161,.183,.042),0)
        m.box('Madder',at+Z*.022,(.162,.011,.045))
        m.box('Madder',at+Z*.022,(.011,.186,.045))
    yield m
    m=FittedKit('ScaleYoke')
    m.rod('Elm',(0,-.232,0),(0,.232,0),.012,12)
    for s in (-1,1):
        for i in range(12):
            loop(m,(0,s*(.056+.011*i),0),0,.012,.0012 if i%4 else .002,'Burnished',Y)
        m.rod('Burnished',(0,s*.198,0),(0,s*.232,0),.014,14)
        m.melon('Brass',(0,s*.224,0),.017,.014,.017,12,6)
    m.box('OldLacquer',(-.035,0,0),(.112,.026,.026))
    m.post('Madder',-.088,0,-.094,.09,.003,8,.009)
    m.melon('Burnished',(-.091,0,0),.013,.016,.016,12,6)
    yield m
    m=FittedKit('ScaleTray')
    # The cord descends into three ears from a brass ring at the *upper* origin.
    loop(m,(0,0,0),-.019,.012,.0025,'Burnished',X)
    p=V((0,0,-.245))
    m.lathe('Brass',p,[(0,.034),(.005,.067),(.019,.099),(.026,.103),(.03,.101),(.026,.096),(.013,.065),(.008,.031),(.008,.002)],30)
    loop(m,p,.028,.101,.0026)
    loop(m,p,.009,.043,.0014,'Oak')
    for j in range(3):
        t=(j-1)*2*pi/3
        a=p+V((.101*cos(t),.101*sin(t),.028))
        m.melon('Burnished',a,.007,.007,.007)
        m.rod('Cord',a,(0,0,-.03),.0025,6)
    yield m
    m=FittedKit('ScalePoise')
    m.lathe('Iron',(0,0,0),[(0,.02),(.005,.022),(.023,.02),(.028,.016),(.031,.009),(.036,.009)],14)
    loop(m,(0,0,0),.006,.021,.0018)
    loop(m,(0,0,0),.043,.009,.0022,'Burnished',X)
    yield m
    m=FittedKit('PeelCurl')
    peel(m,(0.,0.,0.),0.,1.)
    yield m
    m=FittedKit('PeelWrap')
    m.box('Hemp',(0,0,.022),(.145,.118,.044))
    for k in (-1,1):
        m.beam('Cream',(-.07,.044*k,.045),(.063,.015*k,.045),.043,.006)
        m.box('Madder',(0,.019*k,.026),(.148,.006,.053))
    m.box('Vermilion',(0,0,.026),(.006,.119,.053))
    m.melon('Madder',(0.,0.,.053),.016,.014,.005,12,6)
    for d in (-1,1):
        m.pipe('Madder',[(.012*sin(a),d*(1-cos(a))*.024,.055+.012*sin(.5*a))for a in arc(0,tau,12)],.002,5)
    yield m
def peel(m,p,t,k):
    # Each strip shows a dark skin outside and pale pith where it curls back.
    p=V(p);u=V((cos(t),sin(t),0));v=Z.cross(u)
    for key,h in [('Cream',-.002),('Orange',.002)]:
        m.profile(key,[[p+k*(u*(.028*sin(a))+v*((.015+side)*cos(a))+Z*(.014+.009*sin(1.7*a)+.35*side*cos(2*a)+h+thick))for side,thick in ((-.012,-.002),(.012,-.002),(.012,.002),(-.012,.002))]for a in arc(.1,4.06,13)])
def author():
    yield from supper()
    yield from wheat()
    yield from apothecary()
