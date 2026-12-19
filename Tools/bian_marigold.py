"""The Wu brothers' paper lion, the leader's silk pearl, two stave drums.
All pivots live in the model. Face +Y. The gimbal lies between the two
bamboo hand holds. The eyelids hinge just above their painted pupils.
"""
from bian_mesh import *

RED='RoseBrocade'; WOAD='InkPaper'; TEAL='DeepCeladon'
MILK='HempPaper'; JET='HideInk'; SUN='GoldCord'; PALE='MoonScale'
FIRE='ScaleLight'; FLOSS='BambooWhite'; DEEP='RedHide'; LAKE='LagoonSilk'

def disk(m,p,axis,a,b,layers,n=32):
    """Painted domed disc in a transverse plane, layers outside in."""
    u=axis.normalized()
    h=Z.cross(u).normalized()
    v=u.cross(h)
    def rim(d,z):
        return [p+u*z+d*(h*(cos(t)*a)+v*(sin(t)*b)) for t in arc(0,tau,n)[:-1]]
    for key,r,s,y,z in layers:
        m.profile(key,[rim(r,y),rim(s,z)],False,True)
def plait(m,p,u,v,k=0,r=.083):
    d=u.cross(v).normalized()
    c=[p+r*(.54+.36*sin(t*pi))*(u*cos(t*2*pi)+v*sin(t*2*pi))+t*.022*d for t in arc(0,1,20)]
    m.pipe([PALE,RED,MILK][k%3],c,[r*(.307+.17*sin(t*pi)) for t in arc(0,1,20)],6,d)
    c=[p+r*(.075+.603*t)*(u*cos(t*tau*1.27)+v*sin(t*tau*1.27))+.036*d for t in arc(0,1,17)]
    m.pipe([RED,SUN,FIRE][k%3],c,[r*(.125+.126*t) for t in arc(0,1,17)],6,d)
def tuft(m,c,end,wide,tone,n=5,dip=.0):
    path=(end-c).normalized()
    y=path.cross(Y if abs(path.y)<.93 else Z).normalized()
    z=path.cross(y).normalized()
    for j in range(n):
        a=tau*j/n
        strand=[c.lerp(end,k)+wide*(cos(a)*y+sin(a)*z)*(.71+.155*sin(3.*k+a)-.578*k*k)
            +Y*(dip*sin(pi*k))+.2*wide*z*sin(6*k+a)+.282*wide*k*k*sin(2*a-.73)*path for k in arc(0,1,5)]
        m.pipe(tone if j%5 else (MILK if tone==FLOSS else PALE),strand,
              [wide*s for s in (.415,.51,.48,.383,.189,.039)],4)
def band(m,key,c,rx,ry,z,thick):
    m.pipe(key,[c+V((rx*cos(t),ry*sin(t),z)) for t in arc(0,tau,36)[:-1]],thick,7,closed=True)
def crown():
    m=Kit('SunLion')
    m.part='Lacquered bamboo frame'
    # Hollow lower opening and visor. The dancer can see through the mouth.
    m.lathe(DEEP,(0,-.011,0),[(-.202,.326),(-.107,.437),(.082,.451),(.204,.414),(.321,.305),(.373,.151),(.38,.025)],36,.907)
    m.melon(RED,(0,.03,.139),.432,.4,.244,34,14)
    band(m,SUN,V((0,-.024,0)),.38,.36,-.149,.035)
    m.melon(JET,(0,.328,-.179),.29,.202,.097,27,9)
    m.melon(RED,(0,.426,-.111),.368,.13,.119,36,10)
    m.melon(JET,(0,.468,-.093),.298,.127,.105,32,11)
    for s in (-1,1):
        m.part='Bamboo grab'
        m.rod('Bamboo',(s*.257,.038,-.267),(s*.257,.225,-.104),.018,9)
        m.rod(SUN,(s*.257,-.085,-.138),(s*.257,.054,-.252),.012,7)
        m.part='Painted cheek'
        m.melon(TEAL,(s*.379,.154,-.029),.111,.18,.161,18,9)
        m.ring(SUN,V((s*.468,.149,-.031)),.092,.011,22,X)
        m.melon(RED,(s*.486,.149,-.031),.013,.056,.056,16,7)
        m.melon(MILK,(s*.499,.149,-.031),.007,.02,.02,8,4)
        for j in range(7):
            a=j*tau/7
            m.melon(PALE,(s*.483,.149+.068*cos(a),-.031+.068*sin(a)),.009,.011,.01,6,4)
        for j in range(7):
            a=(-.27+j/6*1.41)*pi
            p=V((s*(.367+.074*cos(a)),.058,.047+.227*sin(a)))
            plait(m,p,V((0,-s,0)),Z,1+j,.074)
            tuft(m,p,p+V((s*(.122+.021*cos(a)),-.167,.087*sin(a)-.123)),.059,RED,5,-.045)
        # Sunburst in cream, red and blue over the two temples and crown.
        for j in range(9):
            a=(j+.68)*pi/19
            x,z=sin(a),cos(a)
            root=V((s*.404*x,-.017,.103+.257*z))
            tuft(m,root,root+V((.181*s*x,-.18,.154*z-.033)),.061,MILK,6,.035)
            root.y+=.076
            tuft(m,root,root+V((.164*s*x,-.084,.159*z-.013)),.06,RED,5,.052)
            root.y+=.064
            plait(m,root,X,Z,1+j%2,.062)
        # Eyeballs are fixed. Iris cassettes move on the local pitch axle.
        c=V((.224*s,.354,.128))
        m.part='Roundel'
        m.melon(JET,c,.201,.141,.194,28,13)
        m.melon(PALE,c+Y*.026,.192,.143,.178,24,14)
        m.ring(SUN,c+Y*.087,.166,.023,27,Y)
        m.ring(RED,c+Y*.107,.159,.018,31,Y)
        m.ring(JET,c+Y*.117,.144,.0117,32,Y)
        for j in range(13):
            a=j*tau/13+.042
            k=V((cos(a),0,sin(a)))
            m.melon(FLOSS,c+Y*.123+.167*k,.012,.009,.012,8,4)
        m.part='Cloud brow'
        for j in range(10):
            t=j/9
            p=V((s*(.066+.353*t),.335-.084*t,.249+.087*sin(t*pi)+.036*t))
            u=V((s*(.062+.024*t),.014,.106+.028*sin(t*3)) )
            tuft(m,p,p+u,.035,MILK,6,.013)
        for k,key in enumerate([WOAD,SUN,RED]):
            m.pipe(key,[V((s*(.039+.398*t),.382-.124*t,.234+.043*k+.071*sin(t*1.08*pi)+.049*t)) for t in arc(0,1,18)],
                    [.012+.023*sin(t*pi) for t in arc(0,1,18)],7)
        plait(m,V((s*.42,.281,.248)),X,Z,1,.081)
        m.part='Upper lip'
        m.melon(RED,(s*.133,.524,-.082),.195,.092,.079,23,8)
        m.melon(MILK,(s*.145,.541,-.056),.158,.086,.071,20,8)
        for j in range(11):
            t=j*pi/10
            c=V((s*(.139+.145*cos(t)),.585,-.067+.058*sin(t)))
            m.melon(MILK,c,.038,.044,.041,9,4)
        for j in range(4):
            a=(.043+.066*j)
            m.melon(FLOSS,(s*a,.545-.093*j*j/16,-.159+.017*j),.03,.04,.046,9,6)
        m.pipe(FLOSS,[(s*.25,.455,-.128),(s*.254,.484,-.172),(s*.239,.507,-.209),(s*.226,.531,-.225)],
                 [.034,.025,.015,.002],10)
        m.part='Whisker sweep'
        for j in range(6):
            p=V((s*(.201+.019*j),.518-.009*j,-.08-.005*j))
            m.pipe([MILK,PALE,SUN][j%3],[p+V((s*t*(.194+.017*j),-.017*t-.28*t*t,-.058*t+(.044-.021*j)*sin(pi*t)+.131*t*t)) for t in arc(0,1,13)],
                   [.0048*(1.04-t) for t in arc(0,1,13)],5)
        tuft(m,V((s*.394,.324,-.021)),V((s*.434,.376,-.304)),.072,MILK,11,.016)
        m.ring(SUN,V((s*.393,.314,-.033)),.073,.012,16,Y)
        m.melon(RED,(.084*s,.597,.038),.113,.066,.066,20,10)
        m.melon(JET,(.087*s,.638,.035),.069,.033,.041,23,7)
        # Crest stripes follow the dome across the occiput.
        for j,key in enumerate((SUN,RED,TEAL,MILK,RED)):
            a=.028+.26*j
            p=[V((s*.435*sin(a)*cos(t),.025-.413*cos(a)*cos(t),.104+.284*sin(t))) for t in arc(-.531,1.272,15)]
            m.pipe(key,p,.027,7)
    m.part='Muzzle'
    m.melon(TEAL,(0,.482,.044),.167,.134,.082,24,11)
    m.melon(RED,(0,.511,.096),.068,.059,.084,24,8)
    m.pipe(SUN,[(-.17,.623,.024),(-.119,.641,.084),(-.046,.639,.1),(0,.627,.079),(.046,.639,.1),(.119,.641,.084),(.17,.623,.024)],.012,8)
    m.melon(RED,(0,.63,.041),.059,.049,.049,18,8)
    m.melon(SUN,(0,.674,.052),.022,.014,.018,11,5)
    m.part='Forehead mirror'
    p=V((0,.387,.28))
    disk(m,p,Y,.077,.087,[(TEAL,1.,.833,.005,.035),(SUN,.833,.713,.035,.049),
         (JET,.713,.65,.049,.054),(FLOSS,.65,.001,.054,.075)])
    for j in range(12):
        a=tau*j/12
        m.melon(RED,p+V((.074*cos(a),.019,.083*sin(a))),.015,.016,.015,8,4)
    m.part='Pompom'
    m.pipe(SUN,[(0,.186,.316),(0,.176,.43),(0,.135,.51),(0,.106,.566)], [.039,.052,.027,.016],13)
    m.melon(RED,(0,.154,.502),.084,.084,.084,19,8)
    for i in range(64):
        a=2.4*i
        t=(i+.5)/32-1.
        p=V((sqrt(1-t*t)*cos(a),sqrt(1-t*t)*sin(a),t))
        m.melon([RED,FIRE,RED,RED,DEEP][i%5],V((0,.154,.502))+.073*p,.03,.03,.03,6,4)
    return m

def eyes():
    m=Kit('LionMoon')
    # Local +Y outward. Each disk has a small eccentric cloud highlight.
    m.melon(FLOSS,(0,.117,0),.145,.047,.144,26,12)
    m.ring(WOAD,Y*.144,.104,.014,32,Y)
    m.ring(TEAL,Y*.157,.094,.009,32,Y)
    m.melon(WOAD,(0,.161,0),.088,.018,.088,24,8)
    m.melon(FLOSS,(-.037,.179,.039),.027,.005,.027,11,6)
    m.melon(MILK,(.033,.181,.014),.012,.003,.012,9,4)
    m.melon(SUN,(0,.179,-.06),.03,.004,.007,13,5)
    return m
def lid():
    m=Kit('LionCloud')
    # Cap of a sphere, rotating around local X. A blue trailing edge and
    # a line of seed pearls read from far away as a closed eye.
    def pt(phi,theta):
        a=.1907*cos(phi)
        return V((a*cos(theta),a*sin(theta),.182*sin(phi)))
    for name,lo,hi,n in [(WOAD,.00,.059,2),(SUN,.059,.137,2),(RED,.137,1.055,10),(DEEP,1.055,1.564,5)]:
        m.patch(name,[[pt(p,t) for t in arc(-.071,pi+.071,24)] for p in arc(lo,hi,n)],True)
    for t in arc(.26,pi-.26,13):
        m.melon(MILK,pt(.164,t),.009,.009,.009,6,4)
    return m
def ear():
    m=Kit('LionLeaf')
    for tint,r,v in ((DEEP,.128,.0),(MILK,.116,.022),(RED,.087,.045),(TEAL,.06,.064)):
        m.melon(tint,(.013,v,.134),r,.029,r*1.39,20,12)
    plait(m,V((.014,.093,.148)),X,Z,1,.052)
    for j in range(15):
        a=.14+j*2.86/14
        p=V((.013+.103*cos(a),-.008,.154+.129*sin(a)))
        tuft(m,p,p+V((.043*cos(a),-.026,.067*sin(a)+.017)),.025,MILK,4,.016)
    return m
def jaw():
    m=Kit('LionLip')
    m.melon(RED,(0,.225,-.013),.287,.229,.056,32,9)
    m.melon(JET,(0,.218,.018),.248,.206,.031,27,9)
    m.melon(FIRE,(0,.25,.028),.204,.204,.041,23,8)
    m.melon(RED,(0,.279,.031),.175,.202,.036,23,8)
    band(m,SUN,V((0,.217,0)),.255,.219,-.04,.011)
    for i in range(14):
        a=.14+2.88*i/13
        m.melon(FLOSS,(.241*cos(a),.21+.221*sin(a),.011),.044,.034,.029,8,5)
    for i in range(18):
        a=.034+3.07*i/17
        t=V((.278*cos(a),.216+.227*sin(a),-.025))
        tuft(m,t,t+V((.039*cos(a),.075*sin(a),-.066)),.034,MILK,4,.011)
    return m
def beard():
    m=Kit('LionFringe')
    for i in range(15):
        k=i/14-.5
        p=V((k*.37,-.22*k*k,.0))
        end=p+V((.067*k,-.038,-.294-.046*sin(i*3)+.59*k*k))
        tuft(m,p,end,.023,MILK,5,.010)
        m.melon(SUN,p,.024,.023,.038,8,4)
        m.ring(RED,p-Z*.024,.021,.006,9,Z)
    return m
def tail():
    m=Kit('LionCurl')
    for j in range(10):
        a=tau*j/10
        d=V((cos(a),sin(a),.0))
        c=V((0,-.123,.156))
        tuft(m,c+d*.048,c+d*.141+V((0,-.053,.176+.062*sin(2*a))),.041,PALE if j%3==0 else RED,6,.056)
    m.melon(SUN,(0,-.123,.156),.088,.085,.084,17,8)
    m.pipe(DEEP,[(0,.0,0),(0,-.091,.022),(0,-.148,.069),(0,-.147,.119),(0,-.121,.183)],
            [.092,.079,.064,.061,.081],14)
    for j in range(4):
        t=j/3
        m.ring(PALE if j%2 else RED,V((0,-.128,.071+.044*t)),.066,.011,18)
    return m
def cuff():
    m=Kit('LionBoot')
    # Shin armour, worn over the two dancers' trouser legs.
    m.lathe(RED,(0,0,0),[(-.095,.073),(-.07,.085),(.051,.088),(.08,.077)],16,1.08)
    for j in range(13):
        a=j*tau/13.
        d=V((cos(a),sin(a),0))
        for k in (0,1):
            p=d*.083+Z*(.049-.087*k+.007*cos(a*3))
            tuft(m,p,p+d*.018-Z*(.088+.011*sin(2*a)),.025,MILK if k else FIRE,5)
    for k in (0,1):
        m.ring(SUN,(0,0,.063-.081*k),.087,.008,20)
    return m

def drum():
    m=Kit('RedStaves')
    # Centre of the playing surface at 940 mm. Pivot on the pavement.
    for i in range(4):
        t=i*pi/2+pi*.25
        d=V((cos(t),sin(t),0))
        q=V((-sin(t),cos(t),0))
        m.rod('Timber',d*.324,d*.212+Z*.488,.043,10,.037)
        m.rod(DEEP,d*.318,d*.302+Z*.083,.048,9,.041)
        m.rod(SUN,d*.311+Z*.052,d*.307+Z*.066,.047,10)
        m.beam(DEEP,d*.266+Z*.223,q*.266+Z*.223,.036,.083)
        m.beam('Timber',d*.235+Z*.381,q*.235+Z*.381,.069,.058)
    m.lathe(DEEP,(0,.0,.0),[(.381,.243),(.43,.316),(.562,.354),(.68,.366),(.801,.353),(.93,.314)],36)
    for i in range(36):
        p=lambda t,r,h:V((r*cos(t),r*sin(t),h))
        t=i*tau/36
        m.pipe('Cinnabar',[p(t,r,z) for z,r in ((.475,.333),(.576,.351),(.679,.363),(.787,.355),(.894,.326))],.0061,5)
        for z in (.453,.497,.828,.862,.889):
            m.melon(SUN if z>.82 else 'Burnished',p(t,.362-abs(.67-z)*.138,z),.0105,.0105,.011,7,4)
        if i%6==0:
            axis=V((cos(t),sin(t),0))
            c=axis*.362+Z*.706
            m.melon(SUN,c,.041,.041,.045,10,7)
            m.ring('Burnished',c+axis*.04-Z*.049,.065,.008,15,axis)
        if i%6==3:
            axis=V((cos(t),sin(t),0))
            plait(m,axis*.362+Z*.648,V((-sin(t),cos(t),0)),Z,2,.094)
    for z,r in ((.52,.347),(.525,.347),(.804,.35),(.81,.35)):
        m.ring(SUN,V((0,0,z)),r,.006,37)
    m.lathe('DrumSkin',(0,0,0),[(.891,.331),(.929,.329),(.936,.314),(.938,.294)],44)
    m.rod('Paper',(0,0,.936),(0,0,.94),.301,44)
    for r in (.291,.258,.085):
        m.ring(DEEP if r<.28 else SUN,V((0,0,.939)),r,.003,44)
    for i in range(16):
        t=i*pi/8
        m.melon(DEEP,(.277*cos(t),.277*sin(t),.94),.007,.007,.0016,7,4)
    return m
def stick():
    m=Kit('LionStick')
    m.rod('Timber',-Z*.117,.266*Z,.017,10,.012)
    m.rod(DEEP,-Z*.126,.084*Z,.018,10,.016)
    for h in (-.124,-.11,.083,.071,.237,.248):
        m.ring(SUN,Z*h,.018 if h<.12 else .013,.0034,12)
    m.melon(RED,Z*.275,.032,.032,.032,14,8)
    m.ring(SUN,Z*.265,.031,.003,14)
    return m
def pearl():
    m=Kit('WheelPearl')
    # Silk strips gathered between the embroidered gores.
    m.melon(DEEP,(0,0,0),.163,.163,.163,29,14)
    for j in range(12):
        a=j*pi/6
        def place(u,v):
            theta=a+.525*v-.51*sin(u)
            d=.177+.009*sin(v*pi)
            return d*V((cos(theta)*cos(u),sin(theta)*cos(u),sin(u)))
        shade=[G for G in (RED,PALE,TEAL,RED,SUN,LAKE)][j%6]
        m.patch(shade,[[place(u,v) for v in arc(.005,.995,6)] for u in arc(-1.558,1.558,14)],True)
        m.pipe(MILK,[place(u,.0) for u in arc(-1.56,1.56,15)],.0049,5)
        v=place(0,.5)*1.015
        m.melon(SUN if j%2==0 else RED,v,.019,.019,.019,7,4)
        if j%2==0:tuft(m,v,v*1.39,.023,MILK if j%4==0 else FIRE,5,.004)
    for i in (-1,1):
        m.lathe('Burnished',(0,.0,i*.174),[(-.019,.068),(.0,.057),(.024,.018)],14)
        m.melon(RED,Z*(i*.193),.043,.043,.043,12,7)
    return m
def pole():
    m=Kit('PearlReed')
    m.rod('Bamboo',-.206*Z,.64*Z,.016,10,.013)
    m.rod(DEEP,-.213*Z,.09*Z,.018,10)
    for z in (-.21,-.202,.085,.074,.26,.441,.46):
        m.ring(SUN,Z*z,.017,.003,13)
    for i in range(4):
        a=i*pi/2
        d=V((cos(a),sin(a),0))
        q=V((-sin(a),cos(a),0))
        path=[Z*(.46-.486*t)+d*(.081*sin(t*4)+.136*t)+q*.071*t*sin(7*t) for t in arc(0,1,14)]
        for j in (-1,1):
            m.patch([RED,PALE,LAKE,FIRE][i],[[c+q*v*.016*(1+k/31) for v in (0,1,-1)[1:]] for k,c in enumerate(path)],True,j==1)
        m.pipe(SUN,[c+q*.021 for c in path],.0018,4)
    return m
def author():
    return [crown(),eyes(),lid(),ear(),jaw(),beard(),tail(),cuff(),drum(),stick(),pearl(),pole()]
