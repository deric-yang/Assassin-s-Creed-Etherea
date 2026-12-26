"""Small joinery for a paper guild, a greenware kiln and a cypress store.
X is the public face. Cases are ordered and lit in pale_stock.
"""
from bian_dusk import *
from bian_pale import stem
from pale_yards import BED,NOOK,EDGE

def sunburst(m,x,y,z,r,ink='Rag'):
    # Alternating folds just like the collars on the paper horses.
    o=V((x,y,z))
    u=m.rng.uniform
    for j in range(2):
        rows=[]
        for i in range(39):
            t=i*tau/38
            a=.906+.054*sin(t*7.)+.041*sin(t*11.+3)
            v=V((0.,cos(t),sin(t)))
            d=.07 if i%2==1 else -.042
            s=(1.-j*.286)*r
            rows.append([o+v*h+X*(w+.086*r*j) for h,w in
                 [(.038,0),(.42*s,d*r+.012),(a*s,d*.86*r+.027)]])
        m.patch(ink,rows)
        m.patch('PaperAsh' if ink=='Rag' else ink,rows,False,True)
    for i in range(13):
        t=tau*i/13
        m.melon('HempPaper' if ink=='Rag' else 'Burnished',o+X*.094+V((0,cos(t),sin(t)))*r*.172,
                r*.103,r*.101,r*.142,6,4)
    m.melon('Ink' if ink=='Rag' else 'Brass',o+X*.146,r*.119,r*.136,r*.122,8,4)

def money(m,p,a,r,k='Rag'):
    # Perforated paper offerings have a square centre.
    v=V(p)
    u=ray(a);d=Z.cross(u)
    points=[]
    for j in range(21):
        t=j*tau/20.
        e=u*cos(t)+d*sin(t)
        h=.217*r/max(abs(cos(t)),abs(sin(t)))
        points.append([v+e*h,v+e*r+Z*.006*(1.+sin(3*t))])
    m.patch(k,points,False,False)
    m.patch(k,points,False,True)

def scraps():
    m=Kit('PaleCastoff')
    u=m.rng.uniform
    for i in range(32):
        a=V((u(-.416,.475),u(-1.41,1.43),u(.0075,.034)))
        if i%3==0:
            money(m,a,u(0,tau),u(.068,.105),'Rag' if i%2 else 'PaperAsh')
            continue
        d=ray(u(0,tau))
        v=Z.cross(d)
        r=u(.024,.107)
        strip=[]
        for j in range(5):
            p=a+d*(.037*j)+Z*(.006+j*.004+.016*sin(6.204*j+i))
            strip.append([p+v*q for q in (-r,r)])
        m.patch('Rag',strip,True)
        m.patch('Rag',strip,True,True)
    return m

def vigil(m,p,k='Rag',r=.061,h=.361):
    a=V(p)
    m.lathe('Brass',a,[(.001,r*1.67),(.037,r*1.681),(.064,r*.731),(.117,r*.709),
                      (.153,r*2.11),(.174,r*2.157),(.182,r*1.784)],12)
    m.post(k,*a.xy,a.z+.178,h,r,10)
    tip=a+Z*(.184+h)
    m.rod('Cord',tip,tip+Z*.029,.007,5)
    m.melon('WickCore',tip+Z*.052,.019,.021,.047,7,5)
    for j in range(5):
        t=j*2.394
        m.rod(k,tip+ray(t)*r-Z*h*(.093+j*.061),tip+ray(t)*r,.009,5,.016)

def table():
    m=Kit('PaleStand')
    # 2.62 m long altar table. The usable surface lies at exactly .813.
    for i in range(5):
        m.box('Oak' if i%3 else 'Timber',((i-2)*.193,0,.779),(.191,2.62,.068))
    for s in (-1,1):
        for x in (-.364,.364):
            y=1.176*s
            m.box('Charred',(x,y,.377),(.101,.114,.753))
            m.box('Oak',(x,y,.071),(.126,.135,.144))
            m.ring('Brass',(x,y,.148),.061,.012,8)
            m.beam('Timber',(x,y,.418),(x,y-.314*s,.66),.085)
        for z,w in ((.179,.046),(.66,.13)):
            m.box('Timber',(0,1.172*s,z),(.795,.071,w))
        for z in (.204,.683,.77):
            m.box('Elm',(.39*s,0,z),(.089,2.399,.103 if z>.32 else .063))
        for z in (.616,.753):
            m.box('Brass',(.433*s,0,z),(.024,2.407,.021))
    return m

def dresser():
    m=Kit('PalePress')
    for s in (-1,1):
        for sign in (-1,1):
            m.box('Elm',(s*.304,sign*1.27,1.371),(.113,.102,2.74))
            m.box('Brass',(s*.304,sign*1.27,.109),(.122,.111,.089))
        m.box('Timber',(-.286,s*.618,1.399),(.068,1.201,2.332))
    for h in (.301,1.071,1.841,2.657):
        m.box('Oak',(0,0,h-.042),(.714,2.732,.084))
        m.box('Charred',(.365,0,h-.059),(.047,2.751,.103))
        for i in range(14):
            m.melon('Brass',(.386,(i-6.5)*.192,h-.066),.019,.023,.023,6,4)
        if h<2:
            m.box('Timber',(.016,0,h+.349),(.602,.072,.734))
            for s in (-1,1):
                m.beam('Elm',(.281,1.248*s,h+.444),(.281,.993*s,h+.697),.055)
    m.box('Charred',(0,0,2.702),(.817,2.933,.102))
    return m

def bower():
    m=Kit('PalePall')
    m.box('Iron',(0,0,3.614),(.197,4.113,.146))
    for t in (-1,1):
        p=V((0,1.891*t,0))
        stem(m,p,3.623,'Ink')
        # Narrow tied panels gather to a point halfway down. Every strip
        # is sewn to the same hem, avoiding cracks on the oblique shots.
        rows=[]
        for i in range(28):
            f=i/27
            k=1.-.861*(sin(pi*f)**1.69)
            row=[]
            for j in range(31):
                g=j/30
                wave=.574+.471*k
                h=(3.58-f*3.547)+f**6*(.042+.047*sin(32*g))
                row.append(V((.103+wave*.083*sin(g*36.31+f*1.31)+.133*sin(pi*f),
                              t*(1.831-.834*g*k-.135*sin(pi*f)),h)))
            rows.append(row)
        for flip in (True,False):m.patch('Rag',rows,True,flip)
        for j in (1,29):m.pipe('PaperAsh',[r[j]for r in rows],.017,6,X)
        for i in range(5):
            m.ring('Ink',(.213,t*1.653,1.777+i*.031),.142,.026,13)
        drape(m,(.233,.033,3.614),(.221,1.851*t,3.576),.381,.257,'Rag',t)
        sunburst(m,.304,t*1.653,1.826,.248)
    sunburst(m,.26,0,3.503,.442)
    return m

def cordage():
    m=Kit('PaleTwine')
    # End hooks disappear into the cave. The central binding and all
    # lanterns sit on the same parabolic rope, even in raking light.
    a,b=V((0,-5,0)),V((0,5,0))
    m.cord('Cord',a,b,.872,.028,42)
    u=m.rng.uniform
    for s in (-1,1):
        p=V((0,5*s,0))
        m.rod('Cord',p,p+Z*9.628,.023,6)
        m.ring('Iron',p,.062,.013,10,X)
    for i in range(-12,13):
        y=i*.386
        p=V((0,y,-.872*(1.-y*y/25.)))
        if i%4==0:
            hanging(m,*p,.488,'ColdPaper')
        else:
            v=p
            for j in range(4):
                d=ray(i*2.394+j*.394)
                n=v+Z*u(-.268,-.159)+d*u(.017,.098)
                m.rod('Cord',v,n,.005,4)
                votive(m,n,d,.076,'PaperAsh',i+j)
                m.box('Rag',n-Z*.102,(.018,.057,.129),i*47.)
                v=n
    return m

def slings():
    m=Kit('PaleHooks')
    for s in (-1,1):
        m.rod('Cord',(0,s*5,0),(0,s*5,9.48),.029,6)
        m.ring('Brass',(0,s*5,-.018),.059,.015,8,X)
    return m

def paper_lamp():
    m=Kit('PaleEclipse')
    for h,r in [(3.886,.072),(3.27,.081),(2.639,.112)]:
        m.ring('Iron',(0,0,h),r,.021,10,X)
    m.post('Cord',0,0,2.479,1.689,.018,7)
    for t in arc(0,tau,8)[:-1]:
        a=ray(t)
        m.rod('Brass',a*.076+Z*3.083,a*.51+Z*2.764,.016,5)
        b=a*.484+Z*2.466
        vigil(m,b,r=.048,h=.24+.081*sin(t*4.72))
        m.post('Brass',b.x,b.y,2.414,.164,.037,8)
    for h in (2.753,2.521):m.ring('Iron',(0,0,h),.494,.024,8)
    m.lathe('Brass',(0,0,0),[(2.283,.082),(2.383,.17),(2.461,.417),(2.505,.519),(2.526,.524)],16)
    m.lathe('Paper',(0,0,0),[(2.523,.162),(2.616,.264),(2.835,.311),(2.943,.172)],12)
    return m

def ledgers():
    m=Kit('PaleLedger')
    for j in range(4):
        a=(j-1.5)*.504
        for i in range(8):
            t=m.rng.uniform(-3.,3.)
            x=m.rng.uniform(-.098,.01)
            m.box('PaperAsh',(x,a,i*.05+.023),(.401,.343,.041),t)
            m.box('Ink' if i%3==0 else 'Woad',(x,a,i*.05+.048),(.409,.349,.008),t)
            m.box('Iron',(x+.186,a,i*.05+.022),(.038,.366,.047),t)
        for s in (-1,1):
            m.box('MountedHemp',(-.004,a+s*.093,.206),(.459,.021,.416))
    return m

def temple():
    m=Kit('PaleTablet')
    # Five mourning labels in a rack. Only one is blank.
    for i in range(5):
        y=(i-2)*.441
        k='Ink' if i%2 else 'Sealed'
        m.box('OldLacquer',(0,y,.053),(.27,.379,.106))
        m.box('Brass',(0,y,.122),(.199,.293,.049))
        m.box(k,(0,y,.52),(.087,.217,.863))
        m.rod(k,(-.044,y,.956),(.044,y,.956),.109,12)
        for t in [-1,1]:m.box('Brass',(.047,y+t*.091,.553),(.019,.019,.751))
        if i!=3:plaque(m,('无名客','离乡人','早归人','寄客','夜渡人')[i],(-.021,y,.569),0,.117,'GoldCord',k,True)
    for t in [-1,1]:vigil(m,(.257,1.071*t,0))
    return m

def wheel():
    m=Kit('PalePottery')
    m.lathe('Charred',(0,0,0),[(0,.417),(.112,.494),(.131,.48),(.212,.188),(.58,.146),(.59,.537),(.648,.543)],20)
    m.lathe('ClayField',(0,0,0),[(.648,.163),(.705,.174),(.897,.294),(.991,.271),(1.093,.188),
        (1.14,.194),(1.148,.178),(1.094,.161),(.994,.239),(.914,.268),(.741,.13),(.715,.004)],27)
    for j in range(4):
        m.ring('Timber',(0,0,.646),.41-.047*j,.009,27)
    for j in range(5):
        m.ring('ClayField',(0,0,.953+j*.017),.293-.006*j,.011,24)
    for j in range(8):
        c=ray(j*2.47)*(.661+.024*j)
        m.melon('ClayField',c,.198,.148,.058,8,4)
    return m

def arbour():
    m=Kit('PaleBamboo')
    u=m.rng.uniform
    # Split-cane rolls are bound with a pair of sash knots.
    for i in range(29):
        a=ray(i*2.394)*.035*sqrt(i)
        b=a*1.413+Z*u(1.463,2.151)
        m.rod('Oak' if i%3 else 'Bamboo',a,b,.022,6,.017)
        for j in range(4):
            p=a.lerp(b,.204*j+.234)
            m.rod('MountedHemp',p,p+Z*.025,.023,6)
    for h in (.451,1.223):
        for j in range(6):
            m.ring('Cord',(0,0,h+j*.021),.199+.038*h,.015,13)
    return m

def drying():
    m=Kit('PaleReeds')
    for t in (-1,1):
        m.beam('Elm',(-.387,t*1.451,.054),(.387,t*1.451,.054),.089,.111)
        m.post('Bamboo',0,t*1.451,.087,2.56,.051,8)
        for k in (-1,1):
            m.beam('Elm',(.305*k,t*1.451,.078),(0,t*1.451,.617),.049)
        for h in (1.331,2.456):
            for j in range(4):
                m.ring('Cord',(0,t*1.451,h+j*.028),.071,.019,8)
    for h in (1.405,2.5):
        m.rod('Bamboo',(0,-1.612,h),(0,1.613,h),.036,8)
        for i in [-1,0,1]:
            t=i*.858
            # Rice-paper folios with linen tabs, open along the bottom.
            r=[]
            for a,b in [(.037,-.961),(.045,-.294),(.042,.01),(.032,.045),(0,.052),
                        (-.032,.045),(-.048,.011),(-.052,-.862)]:
                r.append([V((a+.012*sin(7.1*q+a*23+t)*abs(b),q+t,h+b+.033*sin(9*q+t)*b*b))for q in arc(-.397,.397,12)])
            for flip in (True,False):m.patch('Rag' if i else 'PaperAsh',r,True,flip)
            m.box('Ink',(.046,t+.24,h-.335),(.022,.061,.412))
    return m

def rest():
    m=Kit('PaleHorse')
    for i in (-1,1):
        x=i*.839
        for s in (-1,1):
            m.beam('Timber',(x,.447*s,.01),(x,.016*s,.572),.128,.107)
        m.beam('Elm',(x,-.568,.517),(x,.568,.517),.172,.126)
        m.beam('Oak',(x,-.326,.273),(x,.326,.273),.104,.084)
        for j in range(-2,3):
            m.ring('Cord',(x,j*.033,.473),.181,.019,9,Y)
    for s in (-1,1):m.beam('Charred',(-.957,.156*s,.339),(.959,.156*s,.339),.124,.097)
    return m

def votive(m,c,d,r,ink,k):
    # Wind-twisted paper with a square punched centre and a scalloped edge.
    y=Z.cross(d)
    a=sin(k*5.41)*.42
    rows=[]
    for i in range(25):
        t=i*tau/24
        e=y*cos(t+a)+Z*sin(t+a)
        w=r*.273/max(abs(cos(t)),abs(sin(t)))
        cup=.016*r*i/24+.116*r*cos(t*3+.421*k)
        rows.append([c+e*w,c+e*r*(1. if i%2 else .912)+d*cup])
    rows[-1]=rows[0]
    for flip in (True,False):m.patch(ink,rows,True,flip)

def string():
    m=Kit('PaleHang')
    u=m.rng.uniform
    m.rod('Bamboo',(0,-1.588,3.539),(0,1.588,3.539),.043,9)
    for s in (-1,1):
        m.post('Cord',0,1.401*s,3.437,.669,.021,7)
    for i in range(13):
        y=(i-6)*.228
        v=V((0,y,3.61))
        n=6+(2*i+1)%3 if i%4 else 11
        for j in range(n):
            p=v+V((.043*cos(j*.829+i),.033*sin(i*17.43+j*1.512),-.196))
            m.rod('Charred',v,p,.006,5)
            d=ray(u(-.987,.943))
            votive(m,p,d,u(.072,.109),'Rag' if j%4 else 'PaperAsh',i*3+j)
            v=p
        for t in (-1,1):
            m.beam('Rag',v,V((v.x-.023,v.y+t*.038,v.z-.286)),.024,.027)
    return m

def sprig(m,p,j,side):
    # Each leaf has its own brush composition, in shallow raised lacquer.
    # A path of (y,z) knots describes the central stroke of the plum tree.
    def at(y,z,x=.03):return p(x*side,y,z)
    def stroke(knots,r,k='Ink'):
        for i,(a,b) in enumerate(zip(knots,knots[1:])):
            m.rod(k,at(*a),at(*b),r[i],6,r[i+1])
    def bud(a,r,t,petals):
        y,z=a
        for n in range(petals):
            angle=t+n*tau/petals
            q=y+r*.59*cos(angle);w=z+r*.59*sin(angle)
            m.melon('Sealed' if r>.031 else 'Madder',at(q,w,.048),.009,r*.483,r*.507,7,3)
        m.melon('Burnished',at(y,z,.057),.007,r*.256,r*.253,6,3)
    def leaf(a,b):
        s=at(*a,.039)
        f=at(*b,.039)
        v=(f-s).cross(ray(radians(-14*j))).normalized()*.022
        c=s*.58+f*.42
        for flip in (True,False):
            m.patch('Woad',[[s-v*.222,s+v*.222],[c-v*1.14,c+v*.669],[f-v*.071,f+v*.071]],False,flip)
    u=m.rng.uniform
    for w in (1.929,2.017,.386):
        m.rod('Brass',at(-.37,w),at(.37,w),.006,4)
    for f in (-1,1):
        m.rod('Elm',at(.369*f,.376),at(.369*f,2.026),.006,4)
    if j==0:
        o=at(.182,1.638)
        d=ray(radians(-14*j))
        m.rod('Rag',o-d*.006,o+d*.006,.164,32)
        m.ring('Burnished',o,.164,.008,24,d)
    q=j*.087
    knots=[(-.319,.457),(-.154+q,.704),(-.18+q,.899),(.034,1.169+q),(-.036,1.417),(.214,1.645-q)]
    stroke(knots,[.047,.043,.036,.031,.016,.004])
    for i,k in enumerate((1,2,3,4,5)):
        y,z=knots[k]
        t=-1 if i in (1,3,4) else 1
        Y=t*(.328-.03*sin(j*9.17+i*2.47))
        H=min(1.87,z+.239+q*.43)
        a=(y,z);b=(y*.367+Y*.633,z*.78+H*.22)
        c=(y*.297+Y*.703,z*.38+H*.62);d=(Y,H)
        stroke([a,b,c,d],[.013,.012,.008,.003])
        e=(b[0]-.115*t,b[1]+u(.112,.188))
        stroke([b,e],[.011,.003])
        leaf(b,(Y,b[1]-.058))
        leaf(c,(c[0]-.113*t,c[1]+.157))
        for n,pt in enumerate([e,c,d]):
            if pt[1]>1.916:continue
            bud(pt,u(.025,.067),u(0,6.),5 if n!=1 else 3)
    for i in range(3):
        m.box('Sealed',at(.26,.502+i*.056),(.014,.061,.05),-14*j)
    for i in range(11):
        bud((u(-.29,.303),u(.523,1.812)),u(.008,.016),i*.391,3)

def picture(m,p,j,side,plate):
    # From either end of the folding leaves the direction of reading is
    # consistent. The backing is .036 thick. The applique sits 8mm proud.
    u0=.012+.5*(plate%2)
    u1=u0+.476
    v0=.514-.5*(plate//2)
    v1=v0+.472
    a=(1-j*side)/3
    b=a+1/3
    u=lambda k:u0+(u1-u0)*k
    pair=(-1,1)
    r=.395;bottom=.394;top=1.99
    def at(y,h,d=.026):return p(side*d,side*y,h)
    m.part='Crossings'
    m.face('SevenCrossings',
           m.ids([at(r,bottom),at(r,top),at(-r,top),at(-r,bottom)]),
           [(u(a),v0),(u(a),v1),(u(b),v1),(u(b),v0)])
    # Thin gold borders, dark silk binding and cloud-head corner tacks
    # keep the three illustrated leaves legible at an angle.
    for y in pair:
        for k,d,w in [('OldLacquer',.403,.008),('GoldCord',.393,.0048)]:
            m.rod(k,at(y*d,.377,.034),at(y*d,2.014,.034),w,5)
    for h,delta in ((bottom,-1),(top,1)):
        m.rod('GoldCord',at(-r,h,.032),at(r,h,.032),.0065,5)
        m.rod('OldLacquer',at(-r,h+delta*.018,.032),at(r,h+delta*.018,.032),.009,5)
        for y in pair:
            a=at(y*.383,h-delta*.013,.034)
            m.melon('Burnished',a,.009,.024,.018,8,4)
            m.rod('Brass',a,at(y*.345,h-delta*.058,.035),.006,6,.014)

def scrim(name='PaleScreen',plate=None):
    m=Kit(name)
    for j in [-1,0,1]:
        p=tr(.111*abs(j),j*.91,0,-14*j)
        for s in (-1,1):
            m.beam('Elm',p(0,s*.447,.014),p(0,s*.447,2.331),.065)
            m.beam('OldLacquer',p(-.25,s*.427,.046),p(.25,s*.427,.046),.086,.091)
            for h in (.566,1.883):m.box('Brass',p(.023,s*.467,h),(.089,.069,.111),-14*j)
        m.box('MountedHemp',p(0,0,1.266),(.036,.857,2.042),-14*j)
        for h in (.18,.288,2.083,2.251):
            m.beam('Charred',p(0,.474,h),p(0,-.474,h),.109,.071)
        for side in (-1,1):
            if plate is None:sprig(m,p,j,side)
            else:picture(m,p,j,side,plate)
    return m

def banner():
    m=Kit('PalePennant')
    for k in (-1,1):
        m.post('Charred',0,.563*k,.012,3.462,.049,10,.036)
        block(m,'Stone',(0,.563*k,.143),.366,.406,.266,.034)
    m.rod('Timber',(0,-.791,3.259),(0,.791,3.259),.047,8)
    for i in range(9):
        y=(i-4)*.108
        h=1.931+.524*cos(i*1.177)
        strip=[]
        for j in range(10):
            d=j/9
            x=.109*sin(2.443*d+i*.114)*d
            strip.append([V((x,y+.0527*t+.066*d,3.298-d*h)) for t in (-1,1)])
        for f in (True,False):m.patch('Rag' if i%4 else 'PaperAsh',strip,True,f)
    sunburst(m,.067,0,2.921,.58)
    return m

def returns():
    """Seven clay figures sit under a single wooden window. The table top
    is the origin. The figures and the votives switch independently."""
    m=Kit('PaleHomeward')
    m.part='Reed sill'
    m.box('Elm',(.019,0,.016),(.482,2.525,.031))
    m.box('PaperAsh',(.063,0,.034),(.377,2.423,.007))
    for v in (-.213,.255):
        m.box('Burnished',(v,0,.034),(.014,2.506,.013))
    for i in range(7):
        y=(i-3)*.344
        # A worn foot ring and an empty label remain when the figure is
        # claimed. The top of each disc is the same level as the ash lamp.
        m.lathe('OldLacquer',(.031,y,0),[(.036,.132),(.046,.139),(.053,.126),(.071,.127),(.076,.121)],18)
        m.ring('GoldCord',(.031,y,.063),.127,.0037,18)
        m.box('Jade' if i%2 else 'DeepCeladon',(.326,y,.015),(.127,.189,.029))
        m.rod('Brass',(.357,y,.026),(.357,y,.037),.017,8)
    m.part='Carved sash'
    for s in (-1,1):
        a=1.238*s
        m.post('OldLacquer',-.385,a,.0,1.316,.046,10)
        m.post('Brass',-.385,a,.023,.127,.066,10)
        m.post('Brass',-.385,a,1.168,.069,.054,10)
        m.beam('Elm',(-.388,a,1.01),(-.379,a*.73,1.228),.047,.052)
        m.beam('Timber',(-.392,a,.817),(-.38,a*.55,1.216),.047,.042)
        m.beam('Timber',(-.392,a,.983),(-.38,a*.61,1.216),.046,.031)
        for z in (.35,.726,1.128):
            m.ring('GoldCord',(-.385,a,z),.046,.008,10)
        m.beam('Charred',(-.445,a,1.281),(-.184,1.493*s,1.254),.041,.039)
        m.rod('Cord',(-.185,1.493*s,1.266),(-.185,1.493*s,1.057),.009,6)
    for z,w,h,k in [(1.217,2.731,.058,'OldLacquer'),(1.266,2.866,.054,'DeepCeladon'),
                    (1.307,2.982,.026,'Brass'),(1.342,3.143,.041,'Charred'),(1.411,3.221,.062,'Oak')]:
        m.box(k,(-.398,0,z),(.22,w,h))
    # The projecting tiles and brass studs echo the main shop front.
    for j in range(19):
        y=(j-9)*.172
        m.rod('Ink' if j%3 else 'Charred',(-.562,y,1.514),(-.192,y,1.421),.069,8,.085)
        m.rod('Brass',(-.186,y,1.421),(-.176,y,1.418),.034,6)
    plaque(m,'归舟',(-.243,0,1.168),0,.206,'GoldCord','Ink')
    return m

def flame():
    m=Kit('PaleBeacon')
    # Shallow celadon oil cup, small yellow flame and a single wick.
    m.lathe('DeepCeladon',(0.,0.,0.),[(.002,.047),(.013,.052),(.021,.044),(.064,.084),(.109,.073),
                                         (.119,.092),(.131,.105),(.141,.104),(.142,.094),(.114,.074)],18)
    m.ring('Burnished',(0,0,.138),.101,.005,16)
    m.ring('Brass',(0,0,.033),.056,.004,14)
    m.post('HoneySilk',0.,0.,.116,.011,.091,18)
    m.post('Cord',0.,0.,.12,.059,.006,6)
    for i in range(9):
        a=ray(tau*i/9)
        m.rod('Jade',a*.073+Z*.067,a*.089+Z*.113,.016,6,.005)
    m.melon('WickCore',(0.,0.,.188),.019,.016,.049,8,5)
    m.rod('WickCore',(0.,0.,.19),(.009,.011,.263),.014,7,.001)
    return m

def lotuses(opened):
    """Little seven-fold boats in the collecting pool at the end of the street."""
    m=Kit('PaleWake' if opened else 'PaleBud')
    m.lathe('OldLacquer',(0.,0.,0.),[(-.064,.166),(.038,.234),(.097,.267),(.121,.267),(.126,.189)],16)
    m.ring('Burnished',(0,0,.091),.274,.016,19)
    # A lotus leaf carries the bowl and catches its light below the rim.
    # All angles are local so a new placement rotates the notch and veins.
    # Third UV band of the same material, no separate water decals.
    last=None
    stations=(0.,.2,.4,.655,.877,.958,1.)
    for j in range(97):
        v=j/96.
        theta=tau*v
        notch=(1.-min(1.,abs(theta-3.141593)*4.16))**3
        rim=.639+.023*cos(5*theta)+.014*cos(12*theta)+.006*cos(27*theta)-.207*notch
        row=[]
        for t in stations:
            p=.141+(rim-.141)*t
            z=.021+.015*t*t+.012*t*t*sin(5*theta+t)+.018*cos(theta*12)*t**4
            z+=.014*notch*t+.019*max(0.,(t-.86)/.14)**2
            row.append(V((p*cos(theta),p*.964*sin(theta),z)))
        ids=m.ids(row)
        uv=[(8.08+.84*t,v) for t in stations]
        if last:
            prev,st=last
            for n in range(len(row)-1):
                m.face('LotusRice',(prev[n],prev[n+1],ids[n+1],ids[n]),
                       (st[n],st[n+1],uv[n+1],uv[n]),True)
        last=ids,uv
    # A single piece of two-sided dyed paper per leaf, one ridge down the
    # middle and two returning creases at the base. The previous coincident
    # faces could show either pigment as the camera moved beside the water.
    stations=12
    folds=(-1.,-.806,-.627,-.343,-.11,0.,.11,.343,.627,.806,1.)
    for k in range(2):
        for i in range(7):
            a=(i+.5*k)*tau/7
            R,T=ray(a),ray(a+pi*.5)
            h=sin(i*7.372+k*5.645)
            last=None
            for j in range(stations+1):
                t=j/stations
                bulge=sin(pi*t)**.821
                width=.005+(.157-.038*k)*bulge*(1.+.084*h)
                radius=.089+(.103+.009*h)*sin(t*2.746)+(.454-.149*k if opened else .026-.076*k)*t
                z=.116+t*(.157+.086*k if opened else .439+.042*k)+(.128 if opened else .041)*t**4
                z+=.017*h*t
                row=[]
                for d in folds:
                    ridge=1.-abs(d)
                    pleat=.021*ridge**2+.009*cos(7.1*d)
                    roll=(.041*abs(d)**1.8-pleat)*bulge
                    dimple=.018*t*t*abs(d)**1.675+.013*t*bulge*h*d
                    # Bending where the fold runs across the plane of the paper.
                    row.append(R*(radius-roll*(.54 if opened else .887))
                               +T*(width*d+.028*h*t*t)
                               +Z*(z+dimple+roll*(.891 if opened else .451)))
                v=m.ids(row)
                uv=[(.08+.84*t+2*k+4*int(opened),.5+.457*d) for d in folds]
                if last:
                    prev,st=last
                    for n in range(len(row)-1):
                        m.face('LotusRice',(prev[n],prev[n+1],v[n+1],v[n]),
                               (st[n],st[n+1],uv[n+1],uv[n]),True)
                last=v,uv
    m.ring('Burnished',(0.,0.,.112),.147,.009,24)
    if opened:
        m.post('PaperAsh',0.,0.,.112,.263,.079,16)
        m.post('OldLacquer',0.,0.,.354,.046,.012,5)
        m.melon('WickCore',(0,0,.446),.046,.042,.081,10,7)
        m.rod('WickCore',(0.,0.,.464),(.031,.023,.607),.044,9,.002)
    return m

def author():
    yield lotuses(True)
    yield lotuses(False)
    for i,name in enumerate(('Ferry','Horses','Cypress','Lotus')):
        yield scrim('PaleScreen'+name,i)
    for fn in (returns,flame,scraps,table,dresser,bower,cordage,slings,paper_lamp,ledgers,temple,
               wheel,arbour,drying,rest,string,scrim,banner):yield fn()
