"""Cloud ford. The head of the spouting lip is the common origin of
a static column and a flowing jet. No particles or simulated bodies.
"""
from bian_mesh import *

JET=.428
WATER=.88
LIP=1.489
def marble(m,x,y,a,length):
    p=tr(x,y,0.,a)
    n=round(length/.594)
    for h,t,r,key in [(.086,.157,.281,'Stone'),(.164,.047,.282,'Brass'),
        (.481,.59,.241,'Glaze'),(.803,.143,.249,'DeepCeladon'),
        (.846,.018,.289,'Burnished'),(.882,.055,.305,'Jade')]:
        m.box(key,p(0,0,h),(r,length,t),a)
    # A contrasting dado, blocks keyed at different spacings, rounded top.
    for j in range(n):
        s=length*((j+.5)/n-.5)
        d=length/n
        m.box('Porcelain' if m.rng.random()<.65 else 'Haze',p(0.,s,.946),(.32,d-.006,.087),a)
        m.rod('Cloud',p(.129,s-.493*d,.978),p(.129,s+.493*d,.978),.032,7)
        m.rod('Cloud',p(-.129,s-.493*d,.978),p(-.129,s+.493*d,.978),.032,7)
        for b in (-1.,1.):
            m.box('DeepCeladon',p(b*.122,s,.486),(.017,.878*d,.492),a)
            m.box('Celadon',p(b*.136,s,.486),(.012,.803*d,.439),a)
            # Glazed tile medallion. Eight curved porcelain petals.
            x=b*.146
            m.ring('Jade',p(x,s,.486),.176,.009,18,p(1.,0.,0.)-p(0.,0.,0.))
            m.melon('Brass',p(x,s,.486),.019,.039,.04)
            for k in range(8):
                ang=tau*k/8.
                m.rod('Porcelain',p(x,s+.049*cos(ang),.486+.049*sin(ang)),
                      p(x,s+.14*cos(ang+.28),.486+.14*sin(ang+.28)),.026,6,.01)

def tap(m,x,y):
    # Face into -X. The lip is JET metres back from the point of contact.
    m.part='Valve'
    m.lathe('Brass',(x,y,.968),[(0.,.131),(.083,.145),(.103,.112),
        (.23,.063),(.261,.086),(.452,.073),(.489,.114),(.568,.119),(.61,.088),(.657,.014)],18)
    for h in (1.131,1.357,1.566):
        m.ring('Burnished',(x,y,h),.093,.019,15)
    m.rod('DeepCeladon',(x,y,LIP),(x-.324,y,LIP),.079,16,.066)
    for dx in (.143,.278,.319):
        m.ring('Brass',(x-dx,y,LIP),.07,.012,14,X)
    m.rod('Ink',(x-.321,y,LIP),(x-.327,y,LIP),.052,14)
    m.post('Brass',x,y,1.619,.106,.023)
    for k in range(4):
        a=tau*k/4
        b=(x+.157*cos(a),y+.157*sin(a),1.701)
        m.rod('Burnished',(x,y,1.701),b,.022)
        m.melon('Burnished',b,.032,.031,.028)

def drip():
    m=Kit('MistDischarge')
    m.part='Warm water'
    around=13
    for j in range(18):
        def ring(t):
            radius=.051-.016*t+.005*sin(12*t)
            return m.ids([(-JET*t,radius*cos(a),-t*t*(LIP-WATER+.032)+radius*sin(a))for a in arc(0.,tau,around)])
        a=j/18.
        b=(j+1)/18.
        l=ring(a)
        r=ring(b)
        for i in range(around):
            m.face('SteamJet',[l[i],r[i],r[i+1],l[i+1]],
             [(i/around,a),(i/around,b),((i+1)/around,b),((i+1)/around,a)],True)
    return m

def pool(smaller=False):
    m=Kit('MistOrchid' if smaller else 'MistBasin')
    hx,hy=(1.371,2.125) if smaller else (1.215,3.934)
    x,y=hx-.147,(1.402 if smaller else -1.536)
    m.part='Pool wall'
    for b in (-1.,1.):
        marble(m,b*x,0,0,hy*2.)
        marble(m,0.,b*(hy-.147),90.,2*hx-.618)
    m.box('Tile',(0,0,.04),(2.*hx-.561,2.*hy-.555,.072))
    m.box('Tile',(x-.361,0.,.277),(.49,2*hy-.612,.435))
    if not smaller:
        for j in range(3):
            h=.286+j*.254
            m.box('Jade',(-.183,2.914+j*.302,h*.5),(1.063,.304,h))
    m.part='Glazed pool'
    # Two faces at right angles, one water plane. UV is the distance to impact.
    v=[(-hx+.203,-hy+.211),(hx-.203,-hy+.211),(hx-.203,hy-.211),(-hx+.203,hy-.211)]
    hit=x-.325-JET
    m.face('SteamWater',m.ids([(p,q,WATER)for p,q in v]),[(p-hit,q-y)for p,q in v])
    tap(m,x,y)
    m.part='Soap bubbles'
    for i in range(74):
        a=tau*m.rng.random()
        r=m.rng.uniform(.025,.196)
        b=m.rng.uniform(.008,.029)*(1.1-r*3.)
        m.melon('Porcelain' if i%3 else 'SeaFoam',(hit+cos(a)*r,y+sin(a)*r,WATER+.002),b,b,.022*m.rng.random()+.003,6,3)
    m.part='Marigolds on the water'
    count=96 if smaller else 39
    for i in range(count):
        x0=m.rng.uniform(-hx+.38,hx-.38)
        y0=m.rng.uniform(-hy+.38,hy-.38)
        if (x0-hit)**2+(y0-y)**2<.105:continue
        if smaller and x0>.1 and abs(y0)<.488:continue
        if not smaller and x0>-.05 and .344<y0<1.925:continue
        a=m.rng.uniform(0.,360.)
        p=tr(x0,y0,WATER+m.rng.uniform(.003,.011),a)
        rows=[]
        for t in arc(-1.,1.,4):
            r=.024*sqrt(1.1-t*t)
            rows.append([p(k*r,t*.039,.006*t*t+.008*k*k)for k in (-1.,0.,1.)])
        m.patch(m.rng.choice(('Lotus','RoseBrocade','Wick','BambooWhite','MountedMadder')if smaller else ('Porcelain','Jade','Ochre')),rows,True)
    return m

def breath():
    m=Kit('MistBreath')
    m.part='Warm draughts'
    for j in range(5):
        x,y=.151*cos(j*1.882),.361*sin(j*2.437)
        h=1.241+.874*m.rng.random()
        w=.622+.257*m.rng.random()
        p=tr(x,y,-.083+.051*j,j*69.)
        m.face('SteamCloud',m.ids([p(-w,0.,0),p(w,0.,0),p(w+.258,0,h),p(.197-w,0,h)]),
               [(j,0.),(j+.998,0.),(j+.998,1.),(j,1.)])
    return m

def step():
    m=Kit('MistSteps')
    # Exterior cedar treads from the gallery to the submerged footboard.
    m.part='Treads'
    for j in range(6):
        x=j*.306
        h=(j+1)*.165
        for y in (-.512,.512):
            m.box('Charred',(x,y,.49*h),(.286,.076,h*.966))
        m.box('Oak',(x,0.,h-.054),(.304,1.275,.108))
        for i in range(4):
            m.box('Deck',(x+(i-1.5)*.069,0.,h+.004),(.031,1.029,.011))
        m.rod('Brass',(x-.135,-.603,h-.019),(x-.135,.603,h-.019),.021)
    for y in (-.593,.593):
        for x,h in ((0.,.165),(1.53,.99)):
            m.post('Jade',x,y,h,.743,.047,12)
            m.ring('Brass',(x,y,h+.12),.051,.012)
            m.melon('Burnished',(x,y,h+.823),.064,.064,.085)
        m.rod('Jade',(0.,y,.884),(1.53,y,1.709),.049,14)
    return m

def trial():
    m=Kit('MistMeasure')
    m.part='Cupping bowl'
    m.lathe('DeepCeladon',(0,0,0),[(0.,.239),(.065,.211),(.114,.255),(.164,.193),
        (.195,.091),(.611,.085),(.668,.117),(.672,.18),(.709,.205),(.73,.136)],18)
    m.lathe('Burnished',(0,0,0),[(.73,.104),(.743,.132),(.817,.228),(.881,.238),(.91,.247),
        (.92,.253),(.928,.232),(.9,.219),(.838,.191),(.788,.107)],28)
    for z,r in ((.141,.226),(.277,.092),(.559,.096),(.728,.155),(.896,.234)):
        m.ring('Brass',(0.,0.,z),r,.014,18)
    m.post('SteamWater',0.,0.,.862,.011,.221,24)
    return m

def bracket():
    # The stone lion and lotus used to hang in mid air in front of the
    # lattice. Their shared stepped pedestal bears on the rim and the mullion.
    m=Kit('MistCorbel')
    m.part='Carved foot'
    m.lathe('Glaze',(0,0,0),[(0.,.156),(.063,.163),(.142,.097),(.321,.132),(.614,.113),
           (.668,.151),(.709,.159),(.876,.193),(.905,.258),(1.006,.296)],20,1.07)
    for z,r in ((.08,.159),(.314,.144),(.553,.139),(.69,.166),(.931,.278)):
        m.ring('Burnished',(0,0,z),r,.018,18)
    m.box('DeepCeladon',(-.096,0.,.98),(.84,.615,.109))
    m.box('Porcelain',(-.065,0.,1.034),(.783,.619,.026))
    for s in (-1,1):
        m.beam('OldLacquer',(-.37,.147*s,.516),(-.37,.147*s,.93),.156)
        m.beam('Glaze',(-.426,.145*s,.484),(.131,.145*s,.955),.122)
        m.beam('Brass',(-.422,.218*s,.535),(.064,.218*s,.946),.031)
    for j in range(12):
        a=tau*j/12.
        m.pipe('Celadon',[(r*cos(a),r*sin(a),h)for r,h in ((.151,.615),(.194,.74),(.217,.819),(.258,.892))],
               [.023,.046,.047,.011],7)
    return m

def line():
    # A crossbar between turned stanchions. Each cloth loops round
    # the wood, with its own dropped corners, two selvedges and ties.
    m=Kit('MistRail')
    m.part='Linen press'
    for s in (-1.,1.):
        y=s*.953
        m.box('Timber',(0,y,.046),(.478,.134,.092))
        m.post('OldLacquer',0.,y,.053,1.905,.048,10)
        m.melon('Brass',(0,y,1.971),.061,.061,.083)
        for z in (.134,1.416,1.71,1.858):m.ring('Brass',(0,y,z),.052,.009)
        for x in (-.18,.18):m.beam('Timber',(x,y,.056),(0,y,.37),.051)
    m.rod('Burnished',(0,-1.067,1.785),(0,1.067,1.785),.035,12)
    m.rod('Timber',(0,-.949,.372),(0,.949,.372),.021)
    for j,(w,y,h,cloth,thread) in enumerate((
            (.477,-.611,.946,'Porcelain','DeepCeladon'),(.544,-.024,1.245,'SeaFoam','MountedWoad'),
            (.396,.58,.721,'HempPaper','MountedMadder'))):
        m.part='Woven towels'
        path=[]
        for side in (-1,1):
            edge=h*(1. if side==1 else .562)
            series=[(-.048*side+(.028*side*sin(v*6.) if v>0 else 0.),-edge*v,v)for v in (0.,.2,.4,.6,.813,.841,.874,.922,.94,.975,1.)]
            if side==-1:
                path+=series[::-1]+[(.048*cos(a),.048*sin(a),0.)for a in arc(.02,pi-.02,6)]
            else:path+=series
        def point(i,jj):
            x,z,f=path[i]
            u=jj/18.
            ang=(10.6+2.78*j)*u+.836*f+j
            return (x+.038*f*sin(ang),y+w*(u-.5),1.785+z+f*f*(.027*cos(.64*ang)+.017*u))
        vs=[m.ids([point(i,k)for k in range(19)]) for i in range(len(path))]
        for i in range(len(path)-1):
            f=min(path[i][2],path[i+1][2])
            for k in range(18):
                key=thread if (.811<f<.864 or .912<f<.928 or k in (0,17)) else cloth
                face=[vs[i][k],vs[i][k+1],vs[i+1][k+1],vs[i+1][k]]
                m.face(key,face,smooth=True)
                # Separate back vertices prevent cancellation of the normals.
                p=[(i,k),(i+1,k),(i+1,k+1),(i,k+1)]
                m.face(key,m.ids([point(a,b) for a,b in p]))
        for k in range(1,18,2):
            x0,y0,z0=point(len(path)-1,k)
            m.rod(thread,(x0,y0,z0+.015),(x0+.006,y0+.005,z0-.049+.007*cos(k)),.004,4)
    return m

def author():
    yield bracket()
    yield line()
    yield pool()
    yield pool(True)
    yield drip()
    yield breath()
    yield step()
    yield trial()
