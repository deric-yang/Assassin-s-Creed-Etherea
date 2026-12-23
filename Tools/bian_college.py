"""Four still lives at the college. Matcha preparation, two friends'
table, the landscape behind a daybed, and an interrupted game of go.
"""
from bian_fixtures import *
from bian_studio import sheets
from bian_roofs import roof
from chambers import LECTURE_X,LECTURE_Y,SETBACK,SEATS,STOOL_TOP,REED_MAT

def cake(m,p,k=.097,white=False):
    o=V(p)
    m.lathe('Cloud' if white else 'Loquat',o,[(0,k*.846),(k*.116,k),(k*.272,k*.997),(k*.357,k*.924),
             (k*.411,k*.639),(k*.421,.012)],16)
    for j in range(7):
        d=ray(j*tau/7)
        m.pipe('Burnished' if not white else 'Cream',[o+Z*.425*k+d*k*a for a in (.21,.49,.681)],
               [.003,.008,.002],5)
    m.melon('SealingWax',o+Z*k*.407,k*.092,k*.091,.008)

def tea(m,p,k=1.,light=True):
    q=V(p)
    saucer(m,q,.168*k,'OldLacquer')
    cup(m,q+Z*.016*k,.096*k,'Hare' if light else 'Porcelain','Cloud' if light else 'Tea')
    if light:
        for j in range(12):
            t=2.41*j; r=m.rng.uniform(.003,.065)*k
            m.melon('Cream',q+Z*.088*k+ray(t)*r,.006,.006,.003,5,3)

def shoot(m,p,k=1.,bloom=False):
    q=V(p)
    for i in range(5):
        d=ray(i*2.381)
        p=q+Z*.033*k
        a=q+Z*.193*k
        b=a+d*(.134*k)+Z*m.rng.uniform(.066,.36)*k
        c=b+d*(.121*k)+Z*.088*k
        m.pipe('Laurel',[p,a,b,c],[.008*k,.005*k,.005*k,.003],5)
        for j in range(5):
            at=mid(a,c,.23+j*.17)
            leaf(m,'ElmSpray',at,ray(j*2.4)*k*.136+Z*.084*k,.516,.041*k)
        if bloom:
            for j in range(6):
                t=ray(j*pi/3)
                m.melon('Cloud' if i%2 else 'Lotus',c+t*.016*k,.013*k,.013*k,.009*k,7,3)
            m.melon('Ochre',c,.008,.008,.011)

def kettle(m,p,k=.489,metal='Brass'):
    q=V(p)
    # Slender, curved spout and banded handle for pouring a thread.
    m.lathe(metal,q,[(h*k,r*k) for h,r in [(0,.276),(.083,.312),(.114,.363),(.236,.47),(.37,.476),
        (.529,.411),(.687,.252),(.731,.178),(.799,.183),(.817,.216),(.846,.216),(.883,.061),(.963,.057)]],26)
    for h,r in [(.099,.342),(.539,.403),(.731,.18),(.826,.229)]:m.ring('Burnished',q+Z*h*k,r*k,.006,24)
    m.pipe('Elm',[q+V((0,.406,.546))*k,q+V((0,.769,.616))*k,q+V((0,.728,.324))*k,q+V((0,.413,.291))*k],
           [.061*k,.052*k,.049*k,.059*k],8)
    m.pipe(metal,[q+V((0,y,h))*k for y,h in [(-.38,.327),(-.478,.372),(-.618,.621),(-.715,.733),(-.96,.871)]],
           [k*r for r in [.107,.097,.066,.042,.031]],10)
    m.rod('Ink',q+V((0,-.953,.87))*k,q+V((0,-.965,.875))*k,.025*k,9)

def whisk(m,p,k=1.):
    q=V(p)
    m.lathe('Bamboo',q,[(0,.039*k),(.044*k,.037*k),(.106*k,.026*k),(.139*k,.039*k)],12)
    m.ring('Cord',q+Z*.123*k,.036*k,.006,16)
    for j in range(29):
        d=ray(j*tau/29)
        m.pipe('Straw',[q+(d*r+Z*h)*k for r,h in [(.033,.134),(.069,.216),(.071,.261),(.056,.282)]],.0024*k,4)

def service(m):
    q=table(m,'Heat','Elm',True)
    # Tea cake, a grooved grinder with projecting handles, a sieve box and
    # a beaten cup. Pans, unused spoons and cotton wipe have separate places.
    p=q-X*.932
    m.box('Elm',p+Z*.038,(.445,.503,.069))
    for s in (-1.,1.):m.box('Brass',p+X*s*.103+Z*.093,(.073,.476,.111))
    m.box('Ink',p+Z*.077,(.136,.462,.023))
    o=p+Z*.239
    m.rod('Iron',o-X*.035,o+X*.035,.163,27)
    m.rod('Oak',o-X*.289,o+X*.291,.026,12)
    m.ring('Burnished',o+X*.037,.124,.008,16,X)
    p=q+V((-.398,.08,0.))
    m.lathe('Bamboo',p,[(0,.148),(.132,.148),(.14,.131),(.12,.124)],18)
    m.ring('Cord',p+Z*.092,.149,.006,16)
    m.lathe('Moss',p,[(.123,.126),(.166,.041)],17)
    p=q+X*.102
    saucer(m,p,.234,'Porcelain')
    for i in range(3):cake(m,p+Z*(.023+.058*i),.134)
    whisk(m,q+X*.501+Y*.061)
    tea(m,q+X*.906+Y*.061,1.3)
    for j in range(4):
        p=q+X*(.551+j*.083)-Y*.247+Z*.011
        m.rod('Bamboo',p,p+X*.133+Y*.063,.005,5)
        m.melon('Bamboo',p,.022,.012,.005,8,3)
    q=table(m,'Brazier')
    m.lathe('Iron',q,[(0,.173),(.093,.221),(.239,.202),(.239,.178),(.147,.165)],18)
    for j in range(16):
        m.melon('Lamp' if j%3 else 'Charred',q+Z*.172+ray(j*2.41)*m.rng.uniform(.0,.153),.051,.058,.034,6,4)
    for j in range(3):
        p=q+ray(j*tau/3)*.147
        m.rod('Iron',p+Z*.184,p+Z*.271,.032,6)
    kettle(m,q+Z*.271,.52,'Iron')
    p=table(m,'Well','Timber')
    for i in range(3):
        vase(m,p+X*(-.897+i*.441),.521 if i==0 else .38,['Celadon','Hare','Glaze'][i],i==0)
    for i in range(4):
        c=p+X*.465+X*.214*i
        for j in range(3):cup(m,c+Z*.052*j,.097,'Porcelain' if i%2 else 'Hare',None)
    for t in (1,-1):
        q=loc('Heat')+V((t*.633,.197,1.284))
        m.rod('Elm',q,q+Z*1.264,.016)
        lantern(m,q,.548,.472)
    m.part='Sampling tray'
    q=V((-67.,-97.,S+.804))
    mat(m,q+Y*.56,.861,.231,'Reserve','Hemp')
    for j in range(3):cake(m,q+X*.214*(j-1)+Y*.56+Z*.04,.077,j!=1)
    p=q-X*.548-Y*.414;vase(m,p,.267,'Glaze');shoot(m,p+Z*.238,.583,True)
    saucer(m,q+X*.336-Y*.381,.18)
    for j in range(5):
        m.melon('Peach' if j%2 else 'Orange',q+X*.336-Y*.381+Z*.077+ray(j*tau/5)*.096,.053,.056,.063)
    whisk(m,q-Y*.337,.76)
    # A table for two under the tree. Cups and sweets are set facing
    # the guests. To the side a wine jar is being opened.
    p=table(m,'Pair','Vermilion',True)
    mat(m,p,1.729,.793,'OldLacquer','Hemp')
    p+=Z*.041
    for i in (-1,1):
        tea(m,p+X*.577*i+Y*.084,1.064,i>0)
        c=p+X*.227*i-Y*.181
        saucer(m,c,.173,'Celadon')
        for j in range(3):cake(m,c+Z*.021+ray(j*tau/3)*.074,.058,i<0)
        for j in range(2):
            q=p+X*i*.705+Y*(.292+j*.024)+Z*.011
            m.rod('Elm',q-X*.145,q+X*.146,.006,6,.003)
        stool(m,V((p.x+i*1.49,p.y,.023)),.344)
    c=p+Y*.171;vase(m,c,.541,'Hare');shoot(m,c+Z*.476,.971,True)
    p=table(m,'Elbow')
    vase(m,p+X*.236,.661,'OldLacquer',True);cup(m,p-X*.136,.113,'Glaze','Tea')
    cup(m,p-X*.372,.092,'Jade',None)
    lantern(m,(-68.,-99.62,3.379),.813,.823)


def repose(m):
    # A painting interrupted by the actual folds of the screen. The back
    # may be read from the north walk (right to left in the reader's frame).
    fold(m,'Snow','SnowInSummer',verse=['思无邪','学而时习','行有余力','絜矩之道','慎终追远','松柏后凋'])
    q=table(m,'Rest','OldLacquer',True)
    for s in (-1,1):
        for h in (.221,.337):
            m.box('Elm',q+X*1.416*s+Z*h,(.051,1.171,.063))
        for d in (-.531,-.261,0.,.261,.531):
            p=q+X*1.419*s+Y*d
            m.rod('OldLacquer',p,p+Z*.341,.022,12)
            m.melon('Burnished',p+Z*.363,.023,.023,.042)
        m.box('Elm',q+Y*.54+Z*(.222+.119*s),(2.837,.071,.067))
        for j in range(8):
            a=q+X*(.123+j*.166)*s+Y*.532
            m.beam('Oak',a,a+Z*.362,.027)
    mat(m,q,2.775,1.029,'Woad','Cream')
    # Porcelain headrest, a half-unrolled painting, and a rush fan.
    p=q+V((1.027,-.037,.04))
    m.box('Celadon',p+Z*.082,(.289,.474,.164))
    for i in (-1.,1.):m.box('Glaze',p+Z*.139+X*.13*i,(.04,.493,.109))
    m.ring('Hare',p-Y*.242+Z*.091,.05,.007,18,Y)
    m.melon('Porcelain',p-Y*.241+Z*.091,.049,.01,.045)
    leaves(m,q-X*.648+Z*.043,4,-86.,'风过竹林',k=1.37)
    for s in (-1.,1.):
        p=q-X*(.649+.315*s)+Z*.121
        m.rod('Cloud',p-Y*.205,p+Y*.205,.057,16)
        m.rod('Elm',p-Y*.231,p+Y*.231,.021,12)
    p=q+V((.342,-.133,.047))
    m.rod('Cream',p,p+Z*.012,.202,37)
    m.ring('Brass',p+Z*.006,.201,.005,33)
    m.rod('Elm',p-X*.459-Y*.122+Z*.018,p-X*.097-Y*.032+Z*.019,.019,9,.004)
    for j in range(17):
        t=pi*(.187+j*.041)
        m.rod('Bamboo',p-X*.188+Z*.013,p+ray(t+pi*1.5)*.198+Z*.013,.0023,4)
    p=table(m,'Chess','Elm',True)
    m.box('Bamboo',p+Z*.055,(.863,.874,.112))
    for i in range(19):
        for d in (-1.,1.):
            m.box('Ink',p+Z*.113+X*((i-9)*.044) if d>0 else p+Z*.113+Y*((i-9)*.044),
                  (.0021,.796,.003) if d>0 else (.796,.0021,.003))
    for x in (-6,0,6):
        for y in (-6,0,6):m.melon('Ink',p+Z*.116+X*x*.044+Y*y*.044,.006,.006,.003)
    # Corners and a fight over the lower edge. No intersecting stones.
    for j,seq in enumerate([[(3,3),(15,4),(5,14),(14,15),(15,13),(13,13),(13,12),(14,11),(13,11),
                         (13,10),(12,10),(3,8),(2,12),(5,6),(6,14),(4,14),(4,12),(11,3),(15,8),(9,14)],
                         [(15,15),(2,15),(14,14),(4,5),(5,5),(6,5),(7,6),(10,4),(12,5),(12,3),(13,4),
                          (3,14),(3,13),(5,15),(5,16),(3,16),(13,14),(14,13),(14,12),(15,11)]]):
        col='Hare' if j==0 else 'Porcelain'
        for x,y in seq:m.melon(col,p+Z*.127+V((x-9,y-9,0))*.044,.02,.02,.012,10,5)
        w=p+V((.514,.52,0))*(1.-2*j)
        cup(m,w,.135,'OldLacquer',None)
        for t in range(17):m.melon(col,w+Z*.082+ray(t*2.392)*.021*sqrt(t),.022,.023,.014)
        stool(m,V((p.x,p.y+(1.-2*j)*.976,S)),.22,'Reserve')
    lantern(m,(-77.731,-94.776,2.935),.38,.749)
    curtains(m,(-77.841,-94.738,2.932),-X,4.052,2.767,'Woad',.143)
    m.part='Summer beams'
    for x in [-79.845,-75.832]:
        for y in [-92.261,-94.787]:
            base(m,x,y,S,2.989,.103)
        m.box('Elm',(x,-93.504,2.921),(.183,3.442,.191))
    for y in [-92.261,-94.787]:
        m.box('Elm',(-77.814,y,2.961),(5.476,.183,.177))
        for s in (-1.,1.):
            q=V((-77.814+2.02*s,y,2.821))
            m.beam('Oak',q-X*s*.472,q-Z*.474,.062,.063)
    for i in range(16):
        x=-80.363+i*.342
        for s in (-1.,1.):
            m.beam('Timber',(x,-93.504+s*1.578,2.984),(x,-93.504,3.891),.08,.086)

def brushpot(m,c,n=9):
    q=V(c)
    m.lathe('Bamboo',q,[(0,.084),(.215,.092),(.22,.079),(.013,.076)],15)
    for h in (.045,.199):m.ring('OldLacquer',q+Z*h,.091,.006,16)
    for j in range(n):
        d=ray(j*tau/n)
        a=q+Z*.076
        b=q+Z*m.rng.uniform(.328,.534)+d*.166
        m.rod('Oak' if j%2 else 'Elm',a,b,.011,8)
        m.rod('Brass',b-Z*.024,b,.013,8)
        m.pipe('Charred' if j%3 else 'Cloud',[b,b+Z*.03+d*.015,b+Z*.081+d*.03],[.012,.019,.002],7)

def rack(m,o,w,h):
    q=V(o)
    for u in (-1.,1.):
        p=q+X*u*w*.466
        m.box('Timber',p+Z*.024,(.068,.236,.048))
        m.beam('Elm',p,p+Z*h,.041)
        m.box('Brass',p+Z*h,(.057,.059,.043))
    m.box('Elm',q+Z*h*.908,(w+.112,.044,.044))
    for i in range(int(w/.102)):
        p=q+X*((i+.5)*.094-.436*w)+Z*h*.908
        m.rod('Brass',p,p+Y*.076,.009)
        m.ring('Cord',p+Y*.043-Z*.028,.028,.004,9,Y)
        a=p+Y*.046-Z*.051
        b=a-Z*(m.rng.uniform(.569,.729)*h)
        m.rod('Bamboo' if i%2 else 'OldLacquer',a,b,.012 if i%2 else .016)
        m.rod('Brass',b,b+Z*.036,.017)
        m.pipe('Porcelain' if i%4 else 'Charred',[b,b-Z*.032,b-Z*.088],[.017,.023,.003],8)

def printworks(m):
    # Enter by the front, sort in a three-sided bay. Ink and blank paper
    # never share a bench. The short end of the hall is for trimming.
    q=table(m,'Ink','Elm',True)
    mat(m,q,2.393,.759,'Hare','Woad')
    q+=Z*.039
    for x in (-.309,.426):
        o=q+X*x
        m.lathe('Glaze',o,[(0,.184),(.057,.191),(.062,.161),(.043,.158)],19,.87)
        m.melon('Ink',o+Z*.053,.151,.131,.006,21)
        m.box('Charred',o+Z*.073+Y*.172,(.197,.061,.035),-11.)
        m.box('Burnished',o+Z*.091+Y*.173,(.156,.014,.005),-11.)
        o+=X*.198+Y*.141
        vase(m,o,.215)
    rack(m,q-X*.805,.584,.741)
    brushpot(m,q+X*.916-Y*.172)
    for j in range(3):
        p=q+X*(.871+j*.062)+Y*.153+Z*.027
        m.rod('Bamboo',p-Y*.229,p+Y*.195,.013)
    p=table(m,'Fold','Bamboo')
    stack(m,p-X*.961,5)
    leaves(m,p+X*.611,13,11.,'请借此卷',True,1.24)
    bound=tr(*(p-X*.171),-3.)
    for j in range(12):
        m.box('Cloud',bound(0,0,.007+j*.007),(.729,.526,.007),-3.)
    m.box('Hemp',bound(0,0,.091),(.719,.519,.011),-3.)
    # The spine is half sewn. Leave the needle and a coil of silk.
    for j in range(6):
        q=bound(-.333,j*.081-.207,.097)
        m.rod('Vermilion',q,q-X*.045,.005,5)
        m.rod('Vermilion',q-X*.045,q-X*.045-Z*.097,.005,5)
    m.pipe('Vermilion',[q,q+X*.079-Y*.076,q+X*.112-Y*.106,q+X*.326-Y*.114],.003,4)
    m.rod('Iron',q+X*.322-Y*.114,q+X*.407-Y*.241,.003,6)
    for j in range(5):m.ring('DrySilk',bound(.228,.111,.107+j*.008),.086-j*.004,.007,13)
    # Drying racks. The furthest leaves already have the small red proof mark.
    x,y,z,w,d,h=BENCH['Dry']
    m.part='Dry'
    for s in (-1,1):
        c=V((x,y+s*(d*.5-.048),z))
        m.beam('Timber',c,c+Z*h,.067)
        m.box('Elm',c+Z*.062,(.483,.114,.114))
        m.box('Brass',c+Z*h,(.095,.094,.081))
    for j in range(2):
        o=V((x,y,z+h-.087-j*1.049))
        m.rod('Bamboo',o-Y*d*.5,o+Y*d*.5,.031,10)
        for i in range(6):
            if (i,j) in ((5,0),(3,1)):continue
            t=o+Y*(i-2.5)*.57
            t.z-=.014
            def page(a,b):
                return t+Y*(a*.241)+X*(.081*sin(b*pi)+.013*cos(a*7+b*3)-.013)-Z*(b*.787+.027*sin(a*2+b*7))
            for hand in (1,-1):
                m.patch('Cloud' if j else 'Cream',[[page(a,b)+X*.002*hand for a in arc(-1,1,10)] for b in arc(0.,1.,16)],True,hand<0.)
            for s in (1,-1):m.box('Ochre',t+Y*s*.134,(.084,.029,.114))
            # Seen from positive X, decreasing Y is screen right.
            sheets(m,(i+6*j)%10,lambda a,b:page(1.-a*2,b)+X*.006,10,16)
    q=table(m,'Paste')
    for i in range(3):
        p=q+X*(-1.094+.386*i)
        saucer(m,p,.176,'Celadon')
        cup(m,p+Z*.026,.137,'Porcelain',['Hemp','Cream','Madder'][i])
        m.rod('Bamboo',p+Z*.092,p+Z*.381-X*.083,.013)
    for s in (1,-1):
        p=q+X*.677+Y*.367*s+Z*.037
        m.rod('Elm',p-X*.522,p+X*.556,.032)
    for j in range(15):m.box('Cloud',q+X*.677+Z*(.008*j+.003),(.971,.513,.008),m.rng.uniform(-2,2))
    m.box('Grey',q+X*.71+Z*.187,(.516,.313,.136),2.3)
    x,y,z,w,d,h=BENCH['Type']
    lattice(m,(x,y,z),d,h,-90.,'Woad')
    p=table(m,'Cut')
    m.box('Oak',p+Z*.025,(.417,1.601,.044))
    for i in range(8):
        m.box('Hemp',p+Z*(.049+i*.006)+Y*.112,(.323,1.111,.006),m.rng.uniform(-3.3,3.3))
    m.box('Jade',p+Z*.107,(.038,1.277,.021),4.)
    m.box('Iron',p+X*.113+Z*.099,(.08,.271,.009))
    m.box('Elm',p+X*.113+Z*.105-Y*.203,(.042,.158,.025))
    fold(m,'Grid',n=5,dye='Reserve',verse=['印','裁','校','缀','藏'])
    for x in (-59.229,-53.731):
        lantern(m,(x,-128.018,4.124),1.214,.898,'Paper')
        scroll(m,(x,-135.595,2.371),X,.94,2.369,'汲泉磨墨' if x<-56 else '展卷听松')


def zither(m,c):
    # Seven strings, thirteen inlaid hui and two projecting feet at tail.
    o=V(c)
    rows=[]
    for j,(x,w,h) in enumerate([(-.67,.131,.083),(-.588,.137,.088),(-.538,.138,.097),(-.514,.111,.102),
                                (-.31,.143,.104),(.076,.128,.103),(.372,.089,.092),(.539,.116,.087),(.687,.112,.082)]):
        rows.append([o+X*x+Y*w*cos(t)+Z*h*(.66+.62*sin(t)) for t in arc(0,tau*13/14.,14)])
    m.profile('Hare',rows,True,True)
    for s in (-1.,1.):
        p=o+X*.599*s
        m.box('Brass',p+Z*.098,(.033,.238,.091))
        for t in (-1,1):m.box('Elm',p+Y*.079*t+Z*.036,(.038,.043,.063))
    for j in range(7):
        p=o+Y*.021*(j-3)+Z*.145
        m.rod('Hemp',p-X*.621,p+X*.621,.00194,4)
        m.rod('Jade',p-X*.633-Z*.068,p-X*.633-Z*.164,.01,8)
        tassel(m,p-X*.633-Z*.157,.149,'Madder',.008)
    for j in range(13):
        m.melon('Porcelain',o+X*(j-6)*.089+Y*.078+Z*.108,.012,.012,.009)

def chart(m,q,r=.352):
    c=V(q)
    m.lathe('Bamboo',c,[(0,r),(.071,r),(.093,.921*r)],32)
    for i in range(5):m.ring('Elm' if i%2 else 'Vermilion',c+Z*.096,(.316+.157*i)*r,.007,55)
    for j in range(32):
        d=ray(j*tau/32)
        m.rod('Ink',c+Z*.096+d*r*(.326 if j%4==0 else .672),c+Z*.096+d*r*.905,.005,6)
    for j,ch in enumerate('东西南北'):
        d=[X,-X,Y,-Y][j]
        glyph(m,ch,c+Z*.105+d*r*.501,X,-Y,.126*r,'SealingWax')
    m.lathe('Brass',c,[(.097,.061),(.124,.054),(.149,.017)],18)
    for s,dye in [(-1,'OldLacquer'),(1,'Glaze')]:
        m.rod(dye,c+Z*.135,c+Z*.137+V((.094,.207,0))*s,.017,9,.002)

def square_seat(m,p,dye):
    m.part='Reeded stool'
    # The recessed apron and lateral rails leave both feet free to
    # reach under a desk. Woven cushion compresses under each sitter.
    b=V(p)+Z*REED_MAT
    h=STOOL_TOP-REED_MAT
    for s in (-1,1):
        for t in (-1,1):
            a=b+X*s*.214+Y*t*.147
            m.box('Elm',a+Z*(h-.062)/2,(.048,.054,h-.062))
            m.box('Oak',a+Z*.029,(.053,.062,.044))
            m.box('Burnished',a+Z*.054,(.053,.062,.006))
        m.box('Elm',b+Y*s*.147+Z*(h-.121),(.448,.04,.068))
        m.box('Oak',b+X*s*.214+Z*.109,(.034,.261,.036))
        m.box('Brass',b+Y*s*.169+Z*(h-.099),(.417,.008,.006))
    m.box('Oak',b+Z*(h-.066),(.536,.42,.058))
    mat(m,b+Z*(h-.036),.518,.406,dye,'Hemp')

def lessons(m):
    # The lecturer stands between case and podium, not behind a barrier.
    # There is a through line from the courtyard to the back gate.
    for key in ('Western','Eastern'):
        x,y,z,w,d,h=BENCH[key]
        s=1 if key=='Western' else -1
        lattice(m,(x,y,z),d,h,-90*s)
        p=loc(key)
        rolls(m,p+Y*.872,8,0.)
        for j in range(4):stack(m,p+Y*(.227-j*.419),j+2,90.*s)
        p+=Z*1.16-X*s*.47
        for j,phrase in enumerate(['切磋','琢磨','临渊','履薄'] if s>0 else ['长风','破浪','挂帆','济海']):
            scroll(m,p+Y*(j-1.5)*.708,-Y*s,.587,1.751,phrase,'Woad')
    for i,x in enumerate(LECTURE_X):
        for j,y in enumerate(LECTURE_Y):
            m.part='Students'
            dye='OldLacquer' if i%2 else 'Reserve'
            mat(m,(x,y+.712,1.252),1.298,1.076,dye,'Hemp')
            if (i,j) in SEATS:square_seat(m,(x,y+SETBACK,1.25),dye)
            m.part='Students'
            p=V((x,y,2.049))
            if i==0 and not j:
                # His inkstone has been upset. Link the prop to the line.
                for u in range(22):
                    q=p+V((.623+.094*cos(u*2.43),.167+.132*sin(u*1.53),.0))
                    m.melon('Ink',q,.038+.018*(u%3),.019+.008*(u%5),.004)
                m.melon('Ink',p+Y*.211+X*.671,.078,.046,.009)
                leaves(m,p-X*.382+Y*.219,1,3.,'两岸猿声',k=.619)
            elif (i+j)%3==1:
                cup(m,p-X*.684-Y*.112,.071,'Hare')
            elif i==3 and not j:
                saucer(m,p-X*.708,.101,'Porcelain')
            elif j:
                m.box('Celadon',p+X*.153+Y*.302,(.193,.041,.024),17.)
    q=table(m,'Spare')
    stack(m,q-X*.707,8,1.,1.3)
    rack(m,q+X*.556,.563,.646)
    leaves(m,q-X*.087,6,2.,'性相近')
    p=table(m,'Cups')
    mat(m,p,1.78,.503,'Woad','OldLacquer')
    for j in range(6):
        cup(m,p+X*(j*.186-.253)+Z*.039,.081,'Jade' if j%2 else 'Porcelain',None)
    kettle(m,p-X*.551+Z*.04,.427)
    for i in (-1.,1.):
        x=-72.+i*5.774
        lantern(m,(x,-126.611,6.521),2.51,.986)
        curtains(m,(x,-132.96,6.423),X,6.224,4.648,'Woad',.081,False)
    p=table(m,'Stool','Elm',True)
    leaves(m,p,5,5.,'子曰学而',True,1.4)
    brushpot(m,p+X*.543)
    lamp(m,p-X*.581,1.31,True)
    p=table(m,'Music')
    mat(m,p,2.13,.707,'Madder','Hemp',90)
    # The room runs north-south. Rotate the whole instrument, including
    # strings and tassels. Shadow and material UVs follow the instrument.
    before=len(m.v)
    zither(m,V((0.,0.,0.)))
    for i in range(before,len(m.v)):
        x,y,z=m.v[i];m.v[i]=(p.x+y,-p.y-x,p.z+.044+z)
    book(m,*(p+Y*.902+Z*.042),0,1.)
    vase(m,p-Y*.901+Z*.042,.268,'Glaze')
    mat(m,(p.x+.848,p.y,1.261),.742,1.63,'Woad')
    p=table(m,'Compass','OldLacquer',True)
    chart(m,p-X*.316)
    rolls(m,p+X*.584,7,24.,.934)
    p=table(m,'Stand')
    for i in range(4):stack(m,p+X*(-.722+.481*i),3+i,0.,1.233)
    p=table(m,'Almanac')
    book(m,*(p-X*.146),-6.,1.574,True)
    lamp(m,p+X*.405+Y*.061,1.274,True)
    # Models for reading the sky stand below the real observation balcony.
    p=loc('Compass')+X*.632+Z*.424
    for j,axis in enumerate([Z,Y,X,(X+Y+Z).normalized(),(Z+X).normalized()]):
        m.ring('Burnished' if j%2 else 'Jade',p,.268-.016*j,.019,42,axis)
    m.rod('Brass',p-Z*.394,p+Z*.342,.017,9)
    m.melon('Burnished',p,.081,.081,.081,16,8)
    m.lathe('Jade',p-Z*.316,[(0,.114),(.019,.116),(.094,.027)],16)
    lantern(m,(-91.,-112.06,7.691),2.028,1.029,'Paper')

def author():
    m=FittedKit('AcademyService');service(m);yield m
    m=FittedKit('AcademySnow');repose(m);yield m
    m=Kit('SnowRoof');roof(m,2.996,5.68,3.477,1.02,.36,rich=False);yield m
    m=FittedKit('AcademyInk');printworks(m);yield m
    m=FittedKit('AcademyDesks');lessons(m);yield m
