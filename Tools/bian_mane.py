"""The Changqing lion school. Parallel spectator courts, drums and spring couplets."""
from bian_littoral import *
from bian_apron import *
from bian_roofs import brackets
from bian_studio import curtains
from bian_fixtures import mat

def crackers(m,top,k):
    c=V(top)
    bot=c-Z*1.668*k
    m.rod('GoldCord',c,bot,.021*k,6)
    for off in (-1,1):
        for j in range(16):
            p=c-Z*(.173+j*.087+off*.011)*k+X*(.038*(j%3-1))*k
            q=p+V((.073*cos(j*2.38),(.087+.066*((j%2)+.193))*off,-.204))*k
            m.rod('Vermilion' if j%4 else 'Madder',p,q,.041*k,7)
            for u in (.09,.82):
                m.rod('WovenGold',p.lerp(q,u),p.lerp(q,u+.078),.0429*k,7)
            m.rod('Hemp',q,q+(q-p)*.095,.024*k,6)
    m.rod('Brass',c-Z*.212*k,c-Z*.085*k,.143*k,10)
    m.melon('SealingWax',c-Z*.118*k,.108*k,.104*k,.117*k)
    tassel(m,bot,.34*k,'Vermilion',.047*k)

def wall(m,a,b,lo,top,style):
    p=V((*a,lo));q=V((*b,lo))
    d=(q-p).normalized();side=Z.cross(d)
    if style=='rail':railing(m,p,q,side,top-lo,'OldLacquer');return
    h=top-lo
    garden=style=='garden'
    m.beam('Lime',p+Z*h/2.,q+Z*h/2.,.227,h)
    m.beam('Brick',p+Z*.259,q+Z*.259,.29,.518)
    m.beam('Grey',p+Z*.534,q+Z*.534,.339,.103)
    m.beam('Vermilion' if not garden else 'Stone',p+Z*(h-.16),q+Z*(h-.16),.319,.186)
    m.beam('Glaze',p+Z*(h-.024),q+Z*(h-.024),.418,.123)
    if not garden:return
    num=round((q-p).length/3.356)
    for j in range(num+1):
        c=p.lerp(q,j/num)
        m.box('Brick',c+Z*1.537,(.51,.51,3.074))
        m.box('Grey',c+Z*3.103,(.644,.645,.154))
        m.post('Jade',*(c+Z*3.181),.25,.213,8,.041)
        if j==num:continue
        r=c.lerp(p.lerp(q,(j+1)/num),.5)+Z*1.631
        for s in (-1,1):
            t=r+.12*side*s
            m.rod('Ink',t,t+.016*side*s,.62,8)
            for radius in (.626,.717):m.ring('Brick',t,radius,.063,8,side)
            for n in range(6):
                e=t+.041*side*s+d*(n-2.5)*.188
                hh=.594 if n in (1,2,3,4) else .405
                m.rod('Grey',e-Z*hh,e+Z*hh,.022,5)
            m.ring('Stone',t+.067*side*s,.357,.035,8,side)

def portico():
    m=FittedKit('ManeGallery')
    for x1,x2,y1,y2 in f.GALLERY:
        m.part='Viewing'
        extent=x2-x1
        span=y2-y1
        m.box('Timber',((x1+x2)/2,(y1+y2)/2,3.917),(extent,span,.206))
        N=round(span/.314)
        for j in range(N):
            m.box('Deck' if j%3 else 'Oak',((x1+x2)/2.,y1+span*(j+.5)/N,4.057),(extent-.002,span/N-.004,.086))
        for z in (3.79,7.053):
            for j in range(ceil(extent/1.838)+1):
                m.box('Oak',(x1+(x2-x1)*j/ceil(extent/1.838),(y1+y2)*.5,z),(.18,span,.211))
            for s in (y1+.056,y2-.056):m.box('OldLacquer',((x1+x2)*.5,s,z+.045),(extent,.206,.284))
            for s in (x1+.056,x2-.056):m.box('OldLacquer',(s,(y1+y2)*.5,z+.045),(.207,span,.283))
        m.box('Oak',((x1+x2)/2.,(y1+y2)/2.,7.305),(extent,span,.177))
        m.box('Grey',((x1+x2)/2.,(y1+y2)/2.,-.086),(extent,span,.246))
    m.part='Enclosure'
    for row in f.parapets():wall(m,*row)
    for i,(a,b) in enumerate(f.STAIRS):
        bridge(m,(*a,.02),(*b,4.1),2.25,stairs=True,one=True,wood='Vermilion')
        side=1-2*i
        x,y=b
        # Each short deck meets the cross gallery AND the side gallery.
        # The 18.4 cm bearing at the side has no second visible top face.
        lo,hi,rim,far=f.landing_deck(i)
        centre=(lo+hi)*.5
        m.box('Timber',(centre,(rim+far)*.5,3.935),(hi-lo-.002,far-rim-.004,.162))
        n=round((far-rim)/.314)
        depth=(far-rim)/n
        for j in range(n):
            m.box('Oak' if j%3 else 'Deck',(centre,rim+depth*(j+.5),4.057),
                  (hi-lo-.002,depth-.004,.086))
        # Shoulder the return into the face of the existing long rail.
        # Share the stair's top newel instead of placing a second finial.
        joint=V((f.RETURN_RAIL_X[i]+side*.058,y+side*1.11,4.1))
        top=V((x,y+side*(2.25*.5-.055),4.1))
        railing(m,joint,top,Y,posts=False)
        m.rod('OldLacquer',joint-Z*.063,joint+Z*.94,.073,9,.065)
        m.rod('Burnished',joint+Z*.874,joint+Z*.94,.079,8)
        m.melon('Glaze',joint+Z*.988,.069,.069,.094,9,5)
        for k in (-1,1):
            p=V((*b,0.))+k*Y*.856-side*X*.169
            m.post('Vermilion',*p,3.86,.114)
            m.post('Stone',*p,.388,.169)
    m.part='Finials'
    for i,(x,y) in enumerate(f.POSTS):
        m.post('Vermilion',x,y,.0,7.301,.164,14,.141)
        m.post('Grey',x,y,.0,.358,.253,10,.234)
        m.post('Stone',x,y,.333,.064,.236,10)
        for z in (.457,3.366,4.291,6.743):
            m.post('Burnished',x,y,z,.082,.168,12)
            m.ring('Jade',(x,y,z+.106),.169,.014,12)
        brackets(m,x,y,6.832,1 if x>104.5 else -1,.975,True)
        if y not in (133.72,158.28) and x not in (92.11,116.89):continue
        v=V((0.,1 if y<146. else -1,0.)) if y in (133.72,158.28) else V((1 if x<104.5 else -1,0.,0.))
        p=V((x,y,7.106))
        m.rod('Timber',p,p+v*.94,.066)
        m.rod('Timber',p-Z*.677,p+v*.636,.048)
        lantern(m,p+v*.78,1.05,.919,'Lamp' if i%3 else 'Paper')
        if i%2==0:
            a=p+v*.418-Z*3.388
            m.rod('Charred',a-v*.418,a+v*.187,.052,8)
            if i%4==2:crackers(m,a,.838)
            else:lantern(m,a,.847,.757,'Lamp')
    return m

def court():
    m=FittedKit('ManeField')
    m.part='Arena'
    m.box('ClayField',(104.5,146.,-.074),(24.16,24.15,.19))
    c=V((104.5,146.,.026))
    for a in (6.418,6.701,10.662,10.854):
        m.ring('Straw',c,a,.019,96)
    for k in range(8):
        d=V((cos(tau*k/8),sin(tau*k/8),0.));r=Z.cross(d)
        for j in range(3):
            p=c+d*(9.321+j*.349)
            if k&(1<<j):m.beam('Brick',p-r*1.407,p+r*1.407,.187,.012)
            else:
                for s in (-1,1):m.beam('Brick',p+r*.114*s,p+r*1.407*s,.187,.012)
    for i,(x,y,z,r) in enumerate(f.PILES):
        group=2 if i>=26 else 1 if i>=18 else 0
        p=V((x,y,0.))
        paint=('OldLacquer','Vermilion','Jade')[group]
        m.lathe(paint,p,[(.029,r*.764),(.121,r*.756),(.167,r*.4),(z-.235,r*.351),(z-.13,r*.762),(z-.055,r*.897)],14)
        m.post('Grey',x,y,.017,.115,r*.802)
        m.post('Brass',x,y,z-.145,.107,r*.899,16,r)
        m.post('Charred',x,y,z-.062,.05,r*1.022,16)
        m.post('DrumSkin',x,y,z-.019,.019,r*.977,16)
        m.ring(paint,(x,y,z+.003),r*.797,.019,20)
        for j in range(10):
            a=tau*j/10
            q=p+(cos(a)*X+sin(a)*Y)*r*.958+Z*(z-.082)
            m.melon('WovenGold',q,.028,.028,.028,6,4)
        for h in (.128,z-.226):
            for g in range(3):m.ring('GoldCord',p+Z*(h+g*.022),r*.436,.013,10)
    m.part='Entry'
    for x,d in ((88.13,-1),(120.87,1)):
        u=Y*(-d)
        m.box('Charred',(x,146.,3.431),(.477,4.921,.759))
        for sign in (-1,1):
            y=146.+2.206*sign
            m.post('Vermilion',x,y,.0,3.978,.213,14)
            m.post('Grey',x,y,.0,.424,.311,12)
            m.post('Brass',x,y,.484,.071,.222,12)
            a=V((x+d*.276,y,1.916))
            m.beam('Madder',a-.244*u,a+.244*u,.086,2.68)
            words(m,a+.057*d*X,'一鼓唤醒千家梦' if sign==d else '双狮踏出满堂春',.304,'WovenGold',u,Z,True)
            lantern(m,(x+d*.574,y-sign*.556,3.746),.927,.997,'Lamp')
            p=V((x+d*.207,y+sign*.904,3.35))
            m.rod('Charred',p-X*d*.286,p+X*d*.618,.044)
            crackers(m,p+.47*d*X,1.217)
        board(m,(x+d*.303,146.,3.47),'长庆狮馆' if d<0 else '步步生风',3.27,.933,'Charred','WovenGold',u)
        for i in (-1,1):
            curtains(m,(x-i*d*.387,146.,3.161),u,3.726,2.87,'Madder',.136)
    return m

def gong():
    m=FittedKit('ManeGong')
    for d in (-1,1):
        y=.999*d
        m.post('Vermilion',0.,y,.06,2.788,.099)
        m.box('Grey',(0.,y,.099),(1.006,.373,.198))
        m.ring('Brass',(0.,y,2.614),.098,.018)
        m.rod('Timber',(0.,y,1.98),(0.,y*.413,2.531),.064)
        m.rod('GoldCord',(0.,y*.428,2.59),(0.,y*.366,1.939),.022,8)
        tassel(m,(0.,y*1.299,2.564),.867,'Madder',.062)
        m.melon('Burnished',(0.,y,2.821),.138,.131,.147)
    m.beam('OldLacquer',(0.,-1.417,2.589),(0.,1.417,2.589),.193,.203)
    a=V((0,0,1.368))
    for off,r,o,key in ((0.,.697,.092,'Burnished'),(.059,.614,.058,'Brass'),(.115,.41,.017,'Burnished')):
        m.rod(key,a+X*off-X*o*.5,a+X*off+X*o*.5,r,48)
    m.melon('Brass',a+X*.134,.117,.213,.211,24,14)
    for r in (.301,.371,.482,.537,.663):m.ring('WovenGold',a+X*(.132 if r<.415 else .092 if r<.63 else .049),r,.007,40,X)
    m.rod('Oak',(.432,-.956,.162),(.142,-.972,1.265),.037)
    m.melon('RedHide',(.141,-.976,1.317),.086,.091,.126)
    return m

def locker():
    m=FittedKit('ManeLoom')
    table(m,(0,0,0),1.107,3.093,.933)
    for j in (-1,1):
        m.post('Vermilion',-.397,1.418*j,.894,1.946,.059)
        m.post('Oak',0.,j*.778,.933,.386,.048)
        m.post('Bamboo',0.,j*.778,1.282,.099,.238)
        for r in (.231,.273):m.ring('Bamboo',(0.,j*.778,1.359),r,.014)
        tassel(m,(-.369,j*1.423,2.653),.607,'GoldCord',.042)
        for i in range(3):
            m.box(('Woad','Madder','DrySilk')[i],(.008,.617*j,.242+.13*i),(.743,1.086,.147))
    m.beam('Oak',(-.392,-1.648,2.731),(-.392,1.648,2.731),.118,.156)
    board(m,(-.307,0.,2.661),'点睛',1.074,.47)
    return m

def stand():
    m=FittedKit('ManeBench')
    table(m,(0.,0.,0.),.625,2.653,.474,'Oak')
    table(m,(0.,0.,.471),.641,.712,.301,'Elm')
    pitcher(m,0.,.016,.775,.693,'Glaze',1)
    for d in (-1,1):
        cup(m,(.085,.211*d,.775),.081)
        mat(m,(0.,.855*d,.474),.587,.708,'OldLacquer','DrySilk')
    return m

def ribbons():
    m=FittedKit('ManeSpan')
    # Pull the cord tight between its original end knots. See the front
    # and rear landings from the visitor drum above the south rail.
    for j in range(14):
        a=lambda v:V((v*1.5,0.,.249*v*v-.247))
        p=a((j-7)*2/14.)
        q=a((j-6)*2/14.)
        v=(q-p).normalized()
        t=p.lerp(q,.5)
        m.rod('Cord',p,q,.016,7)
        key=('Vermilion','DrySilk','OldLacquer','WovenGold')[j%4]
        c=t-Z*(.255+.041*(j%3==0))+Y*.099
        for f in (1,-1):m.face(key,m.ids([p-.015*Z,q-.015*Z,c][::f]))
        if j%2:m.ring('GoldCord',t-Z*.13+Y*.038,.048,.01,9,Y)
    return m

def author():
    yield portico()
    yield court()
    yield gong()
    yield locker()
    yield stand()
    yield ribbons()
    for i,(x,y,w,a) in enumerate(f.CANOPIES[::2]):
        m=FittedKit(('ManeTile','ManeReturn')[i])
        roof(m,7.61,w,6.38,1.65,.999 if i else .494,rich=True)
        yield m
