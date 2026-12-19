"""Working tools of the four landings. Local X runs through both hands.
Coordinates match landing_moves. Cloth and rattan are modelled as layered volumes.
"""
from bian_mesh import *
from bian_goods import lamp, pitcher
from bian_rigging import coil, lash

def bar(m,r,kind='Bamboo',tint='Cord'):
    m.part='Bamboo shaft'
    m.rod(kind,(-r,0,0),(r,0,0),.0178,12)
    for s in (-1,1):
        m.rod('Brass',(s*(r-.029),0,0),(s*r,0,0),.0198,12)
        m.ring(tint,(s*(r-.033),0,0),.018,.0035,9,X)

def sack(m,at,k=1.,ink='Hemp',tint='Madder',seed=0):
    # Local origin is the middle of the cord between the two ears.
    m.part='Full measure'
    x,y,z=at
    rng=random.Random(1837+seed*713)
    def p(a,h,r):
        sag=1.-.066*sin(2*a)**2-.031*sin(7*a+seed+h*5)-.021*sin(15*a+8*h)
        s=lambda v:(1 if v>0 else -1)*(abs(v)**.794)
        return V((x+k*(.342*r*s(cos(a))*sag+.019*cos(h*6)),
                     y+k*(.188*r*s(sin(a))*sag+.018*sin(h*3+seed)),
                     z+k*(h+.012*sin(3*a+h*11)*r+.072*(abs(cos(a))**3)*ease_bag(h))))
    sections=[(-.514,.53),(-.49,.782),(-.459,.912),(-.39,1.04),(-.353,1.02),(-.313,1.06),
              (-.269,1.08),(-.206,1.046),(-.135,.973),(-.117,.816),(-.098,.882),(-.087,.693),(-.082,.39)]
    m.profile(ink,[[p(tau*i/28,h,r) for i in range(28)] for h,r in sections],True,True)
    for a in (0,pi):
        path=[p(a,h,r*1.012) for h,r in sections[:-1]]
        m.pipe('Straw',path,.008*k,5,Y)
    # Double indigo weft and a crossed merchant's tally.
    for h in (-.369,-.341):
        m.pipe('Cord',[p(a,h,1.076) for a in arc(0,tau,36)[:-1]],.008*k,5,Z,True)
    for s in (-1,1):
        a=s*pi/2
        for t in (-1,1):
            line=[p(a+.173*t*q,-.219+.07*q,1.102-.043*q) for q in arc(-1,1,10)]
            m.pipe(tint,line,.012*k,5,Y)
    for side in (-1,1):
        u=x+side*.301*k
        for s in (-1,1):
            m.pipe('Hemp',[(u-side*.086*k,y+s*.084*k,z-.139*k),(u,y+s*.03*k,z-.061*k),
                (u,y,z+.004*k)],.018*k,6)
        m.post('Hemp',u,y,z-.059*k,.072*k,.029*k,9)
        m.ring('Madder',(u,y,z-.036*k),.031*k,.006*k,8)
    m.rod('Straw',(x-.31*k,y,z),(x+.31*k,y,z),.0176*k,10)

def ease_bag(h):return max(0.,min(1.,(h+.198)/.127))
def bamboo_tags(m):
    bar(m,.246,'Timber')
    m.part='Split tallies'
    m.box('Elm',(0,-.043,-.112),(.421,.026,.22))
    for i in range(12):
        x=(i-5.5)*.0329
        h=.151+.034*sin(i*1.45)
        m.box(('Oak','Bamboo','Hemp')[i%3],(x,-.063,-.1),(.028,.011,h))
        for j in range(1+(i*7)%4):
            m.box('Ink',(x,-.069,-.071-.014*j),(.019,.0024,.0042),.02)
    for x in (-.104,.104):
        m.pipe('Madder',[(x,-.011,.018),(x,.019,.008),(x,-.026,-.215),
               (x,-.07,-.232),(x,-.073,-.014),(x,-.011,.018)],.0056,5,X)
    for j in (-1,1):
        m.box('Brass',(0,-.062,-.112+j*.086),(.416,.021,.013))
        m.box('Timber',(j*.213,-.048,-.122),(.013,.04,.224))
    m.ring('Brass',(0,-.069,-.221),.019,.004,10,Y)

def spindle(m):
    m.part='Revolving drum'
    c=V((0,0,-.077))
    m.rod('Oak',c-.379*X,c+.379*X,.024,12)
    for s in (-1,1):
        v=c+s*.254*X
        m.rod('Brass',v-.028*X,v+.028*X,.052,12)
        for rad in (.219,.232):
            m.ring('Oak',v,rad,.011,36,X)
        for j in range(8):
            a=j*tau/8
            b=v+.232*(Y*cos(a)+Z*sin(a))
            m.beam('Bamboo',v,b,.018,.022,X)
            m.rod('Madder',b-X*.024,b+X*.024,.013,7)
        m.beam('Elm',v,v+.077*Z,.027,.023)
    # Flat skein in the centre and concentric guide rings.
    for h in (-.085,.085):
        m.rod('Timber',c+X*(h-.009),c+X*(h+.009),.103,14)
        m.ring('Brass',c+X*h,.101,.005,16,X)
    for j in range(14):
        v=c+(.01055*(j-6.5))*X
        m.rod('Cloud' if j%5!=0 else 'Cream',v-.006*X,v+.006*X,.077+.005*sin(j*1.7),20)
    bar(m,.255)
    m.part='Swing arms'
    m.rod('OldLacquer',(-.114,0.,0.),(.114,0.,0.),.022,10)

def creel(m,o,k=1.,silk=True,carried=False,pattern=0):
    # Low oval baskets woven under the rim. Closed deck crates use the same
    # dimensions. The light wicker handle can freely swing clear of the knees.
    x,y,z=o
    m.part='Split cane'
    c=V(o)
    def edge(t,h,d=0):
        swell=1.-.15*((.28-h)/.28)**2+d
        return c+V((cos(t)*.286*swell,sin(t)*.169*swell,h))*k
    outline=[(0,.216),(.068,.252),(.253,.282),(.26,.26),(.091,.23),(.026,.211)]
    m.lathe('Straw',o,[(h*k,r*k) for h,r in outline],22,.59)
    for i in range(12):
        h=.017+i*.022
        m.pipe('Straw' if i%2 else 'Bamboo',[edge(t,h,.014*sin(12*t+pi*i)) for t in arc(0,tau,48)[:-1]],k*.008,4,Z,True)
    for j in range(22):
        m.pipe('Bamboo',[edge(tau*j/22,h,.01) for h in arc(0,.253,4)],k*.011,4,X)
    for j in (0,1):
        m.pipe('Cord' if j else 'Hemp',[edge(t,.249+j*.01,.035) for t in arc(0,tau,28)[:-1]],k*.009,5,Z,True)
    if carried:
        for s in (-1,1):
            for v in (-1,1):
                m.pipe('Oak',[edge((.49*v if s==1 else pi-.49*v),.156),edge((.49*v if s==1 else pi-.49*v),.26),
                             (x+.257*k*s,y+.04*k*v,z+.414*k),(x+.261*k*s,y,z+.459*k)],k*.011,6)
            m.post('OldLacquer',x+s*.26*k,y,z+.414*k,.061*k,.023*k)
        bar(m,.273*k)
    if not silk:return
    rng=m.rng
    m.part='Spring cocoons'
    m.melon('Cream',(x,y,z+.222*k),.249*k,.144*k,.078*k,12,6)
    for j in range(6):
        for i in range(11):
            u,v=(i-5)*.045+rng.uniform(-.009,.009),(j-2.5)*.041+rng.uniform(-.007,.007)
            q=(u/.234)**2+(v/.127)**2
            if q>1.1:continue
            h=(.315-.064*q)+rng.uniform(-.017,.013)
            m.melon(rng.choice(['Cloud','Cream','Cloud','Cloud','Porcelain']),
                    c+V((u,v,h))*k,k*rng.uniform(.02,.035),.02*k,.021*k,7,4)

def jar(m,o,k=1.,ink='OldLacquer',tied=True,cap=True):
    m.part='Oil stoneware'
    x,y,z=o
    def p(a,b,h):return(x+k*a,y+k*b,z+k*h)
    shape=[(0,.182),(.017,.197),(.061,.2),(.223,.241),(.36,.259),(.433,.242),(.489,.218),
           (.55,.15),(.567,.134),(.601,.137),(.614,.155),(.636,.154),(.639,.128),(.546,.113)]
    m.lathe(ink,o,[(h*k,r*k) for h,r in shape],18)
    for a,h,r,w in [('Ochre',.018,.197,.006),('Brass',.575,.137,.008),('Bamboo',.61,.151,.005)]:
        m.ring(a,p(0,0,h),r*k,w*k,18)
    for s in (-1,1):
        m.pipe(ink,[p(s*(.164+.113*sin(t)),0.,.523+.063*cos(t)) for t in arc(0,pi,10)],.021*k,7,Y)
    if tied:
        for i in range(8):
            a=i*pi/4.
            m.pipe('Straw',[p(cos(a)*(r+.009),sin(a)*(r+.009),h) for h,r in shape[:9]],.009*k,5,X)
        for h,r in [(.338,.268),(.362,.268),(.511,.206)]:
            m.ring('Bamboo',p(0,0,h),r*k,.011*k,20)
        for v in (-1,1):
            m.pipe('Madder',[p(.052*t,-.271,.251+.049*t*v) for t in arc(-1,1,3)],.015*k,5)
    if cap:
        m.post('OldLacquer',x,y,z+.625*k,.043*k,.17*k)
        m.lathe('Madder',p(0,0,.663),[(h*k,r*k) for h,r in [(-.087,.217),(-.036,.146),(.001,.184),(.026,.151)]],12)
        m.ring('Hemp',p(0,0,.616),.163*k,.011*k,13)

def cruet(m):
    bar(m,.229,'Brass')
    m.part='Burnished neck'
    for d in (-1,1):
        m.pipe('Brass',[(d*.144,0,-.209),(d*.178,0,-.169),(d*.224,0,-.082),(d*.224,0,.002)],
                    .012,8,Y)
        m.ring('Brass',(d*.142,0,-.217),.031,.006,10,X)
    jar(m,(0,0,-.446),.565,'Celadon',False,False)
    m.pipe('Celadon',[(0,-.107,-.274),(0,-.158,-.285),(0,-.212,-.263),
             (0,-.246,-.212),(0,-.262,-.146),(0,-.302,-.102)],(.043,.041,.039,.031,.028,.022),10,X)
    m.ring('Brass',(0,-.302,-.102),.025,.006,12,Z-Y)
    m.melon('Brass',(0,0,-.08),.096,.096,.027,12)
    m.post('Celadon',0,0,-.071,.024,.026)
def roll(m,key,k=.232,r=.059):
    m.rod(key,(-k,0.,-.112),(k,0.,-.112),r,12)
    for d in (-1,1):
        m.rod('Oak',(d*k,0.,-.112),(d*(k+.049),0.,-.112),.027,9)
        m.ring('Ochre',(d*k,0.,-.112),r,.004,12,X)
def skein(m):
    bar(m,.246,'Charred')
    # Twist the indigo skein around the batten, leaving the handles clear.
    for i in range(7):
        path=[]
        for q in arc(0,1.,24):
            a=tau*(q+.032*i)
            path.append((.105*cos(a)+.006*(i-3),.031*sin(3*a+i*.84),.032-.334*(.5+.5*sin(a))))
        m.pipe('Woad' if i%2 else 'Indigo',path,.014,6,X)
    m.ring('Straw',(0.,0.,-.202),.079,.008,14)
def bolt(m):
    bar(m,.272,'Oak')
    for s in (-1,1):
        m.pipe('Brass',[(s*.264,0.,0.),(s*.264,0.,-.097),(s*.246,0.,-.112)],.012,6)
    roll(m,'Indigo')
    for j,(left,right,colour) in enumerate([(-.226,-.204,'Ochre'),(-.204,.204,'Indigo'),(.204,.226,'Ochre')]):
        path=[]
        for h in arc(0,1,12):
            row=[]
            for x in arc(left,right,20):
                row.append((x,-.059+.028*h+.014*h*sin(35*x+2*h),-.112-.339*h+.02*h*h*cos(16*x)))
            path.append(row)
        m.patch(colour,path,True,True)
        m.patch(colour,[[V(v)+Y*.003 for v in r] for r in path],True)
    edge=[V(v) for v in path[-1]]
    for h in (-.434,-.402):
        m.pipe('Brass',[(q,-.034+.014*sin(35*q+2),h+.02*cos(16*q)) for q in arc(-.226,.226,26)],.005,5)
    for j in range(23):
        x=(j-11)*.02
        z=-.45+.02*cos(16*x)
        y=-.031+.014*sin(35*x+2)
        m.rod('Straw',(x,y,z),(x+.011,y-.007,z-m.rng.uniform(.023,.049)),.003,4)

def author():
    a=Kit('BurlapSack');sack(a,(0.,0.,0.))
    b=Kit('CountingBoard');bamboo_tags(b)
    c=Kit('SilkCrank');spindle(c)
    d=Kit('CocoonCreel');creel(d,(0,0,-.459),carried=True)
    e=Kit('OilCruet');cruet(e)
    f=Kit('OilCreel');creel(f,(0.,0.,-.459),silk=False,carried=True)
    for n in (-1,1):jar(f,(n*.121,0.,-.413),.449,'Glaze' if n==1 else 'OldLacquer',True)
    g=Kit('WringingCloth');skein(g)
    h=Kit('DyedBolt');bolt(h)
    return [a,b,c,d,e,f,g,h]
