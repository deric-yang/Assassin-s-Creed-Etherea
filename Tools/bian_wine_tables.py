"""Shared tables, lacquered stools, turned cups and partition screens.
The seats can be moved independently of a table. The dishes are
interchangeable Tripo castings centred on the empty glazed trivets.
"""
import sys
from bian_mesh import *
from bian_precincts import plaque
from bian_goods import pitcher,lamp
from bian_studio import cup,saucer,oil_tip,curtains,tassel
from bian_dusk import drape
from bian_fengle import plank
from wine_people import BOARD,HEIGHT

def bowl(m,p,k=1.):
    # The foot of a stem cup rests over the pad of the open hand.
    m.lathe('Porcelain',p,[(h*k,r*k) for h,r in [
        (0,.024),(.004,.028),(.009,.025),(.014,.017),(.027,.013),
        (.033,.019),(.038,.029),(.048,.036),(.066,.044),(.072,.046),
        (.073,.043),(.059,.037),(.044,.026),(.042,.004)]],14)
    m.ring('Brass',p+Z*.071*k,.045*k,.0017*k,15)
    m.ring('Jade',p+Z*.041*k,.031*k,.0026*k,15)
    m.rod('Tea',p+Z*.058*k,p+Z*.063*k,.037*k,14)
def salutation():
    m=Kit('SongStem')
    m.lathe('Celadon',(0.,0.,0.),[(h,r) for h,r in [
        (-.062,.003),(-.061,.035),(-.057,.039),(-.052,.034),(-.044,.017),
        (.034,.017),(.042,.019),(.046,.033),(.053,.044),(.074,.053),
        (.095,.057),(.096,.053),(.073,.048),(.056,.033),(.054,.005)]],22)
    for h,r in [(-.057,.038),(.046,.032),(.095,.056)]:m.ring('Brass',(0.,0.,h),r,.0017,24)
    m.rod('Tea',(0.,0.,.074),(0.,0.,.081),.049,22)
    return m
def tray():
    m=Kit('SongService')
    m.lathe('OldLacquer',(0,0,0),[(0,.204),(.011,.268),(.035,.287),(.042,.286),(.042,.27),(.018,.25),(.017,.01)],24)
    m.ring('Burnished',(0.,0.,.036),.282,.005,21)
    pitcher(m,0.,0.,.018,.61,'Porcelain')
    for x in [-1,1]:
        for y in [-1,1]:bowl(m,V((x*.139,y*.121,.019)))
    return m

def stool():
    m=Kit('SongStool')
    m.part='Bamboo legs'
    for i in (-1,1):
        for j in (-1,1):
            p=V((i*.183,j*.148,.002))
            m.lathe('Elm',p,[(0,.031),(.014,.03),(.037,.041),(.057,.035),(.072,.033),(.38,.034),(.409,.049),(.451,.045)],7)
            for z in [.078,.358]:m.post('Brass',p.x,p.y,z,.014,.036,7)
        m.box('Timber',(0.,i*.148,.116),(.379,.034,.035))
        m.box('Vermilion',(0.,i*.152,.391),(.389,.046,.095))
        m.box('Timber',(i*.183,0.,.167),(.031,.319,.031))
        m.box('OldLacquer',(i*.183,0.,.4),(.036,.307,.077))
    m.box('Elm',(0.,0.,.441),(.471,.397,.036))
    m.box('GoldCord',(0.,0.,.454),(.462,.388,.007))
    m.box('Madder',(0.,0.,HEIGHT-.019),(.453,.379,.038))
    for s in (-1,1):
        m.beam('Straw',(-.22,.187*s,.467),(.22,.187*s,.467),.006,.005)
    return m

def table(v):
    m=Kit('SongDinner'+str(v))
    h=BOARD
    m.part='Wine table'
    outer='OldLacquer' if not v else 'Timber'
    for s in (-1,1):
        y=s*.438
        for x in [-.906,.906]:
            m.box('Timber',(x,y,(h-.061)*.5),(.079,.079,h-.071))
            for z,u,r,finish in [(.064,.127,.094,'OldLacquer'),(.123,.021,.098,'Brass'),
                            (h-.162,.083,.116,'Elm'),(h-.093,.023,.103,'Brass')]:
                m.box(finish,(x,y,z),(r,r,u))
            p=V((x,y,h-.124))
            m.beam(outer,p-Z*.182,p-X*(x*.234),.055,.043)
        m.box(outer,(0.,y,h-.101),(1.78,.066,.091))
        m.box('Brass',(0.,y,h-.094),(1.82,.071,.009))
        m.box('Timber',(s*.906,0.,.178),(.039,.913,.041))
        m.box(outer,(s*.906,0.,h-.106),(.068,.946,.118))
        plank(m,outer,(-1.,s*.498,h),(1.,s*.498,h),.036,.084,.009)
        plank(m,outer,(s*.982,-.481,h),(s*.982,.481,h),.036,.084,.008)
        m.box('Burnished',(0.,s*.517,h-.034),(1.93,.004,.008))
    for i in range(3):
        y=(i-1)*.32
        plank(m,'Deck' if v else 'Timber',(-.968,y,h-.001),(.968,y,h-.001),.319,.056,.002)
    # Served at the corners so there is still a lane for dishes down
    # the middle. The glowing tip is a single two-sided animated material.
    for i in [-1.,1.]:
        for j in [-1.,1.]:
            p=V((.514*i,j*.368,h+.001))
            saucer(m,p,.107,'Celadon' if v else 'Porcelain')
            p+=X*.151*i
            for u in [0.,.016]:
                m.rod('Bamboo',p+Y*j*.119+Z*.005+X*i*u,p-Y*j*.148+Z*.008+X*i*(u+u*.1),.0042,5,.0034)
            if i*j<0:bowl(m,p+X*i*.131,.9)
    # Small altar lights, skirted to shield the flame from the wind.
    p=V((-.852,.011,h))
    m.lathe('Brass',p,[(0,.087),(.016,.086),(.021,.076),(.039,.041),(.047,.017),(.213,.014),(.236,.037),(.26,.046),(.29,.088)],12)
    m.rod('PaperAsh',p+Z*.283,p+Z*.516,.035,12)
    m.rod('Charred',p+Z*.516,p+Z*.528,.005,5)
    oil_tip(m,p+Z*.521,.774)
    for j in [-1.,1.]:
        x=.132*j+.016
        p=V((x,j*.346,h+.001))
        saucer(m,p,.091,'Jade')
        for a in arc(0,tau,5)[:-1]:
            m.melon('Pear' if v else 'Peach',p+V((cos(a)*.046,sin(a)*.043,.038)),.026,.022,.024,7,4)
    return m

def pearls():
    m=Kit('SongBeads')
    m.part='Pearl strings'
    m.box('Elm',(0,0,3.746),(.183,3.924,.284))
    m.box('Burnished',(0,0,3.647),(.193,3.954,.028))
    m.box('Vermilion',(0,0,3.914),(.265,3.971,.116))
    for i,y in enumerate(arc(-1.876,1.876,34)):
        length=.249+abs(y/1.911)**2.39*1.192+.084*cos(i*1.12)
        n=max(4,round(length/.083))
        p=V((.006,y,3.651))
        m.rod('Brass',p,p-Z*length,.009,4)
        for j in range(1,n+1):
            c=p-Z*j*length/n
            m.melon('Celadon' if j%4==0 else 'Burnished',c,.027,.029,.037,5,3)
        m.rod('GoldCord',c,c-Z*.091,.024,5,.009)
        if i%4==1:tassel(m,c-Z*.076,.152,'Vermilion',.019)
    for s in (-1.,1.):
        m.box('OldLacquer',(0.,s*1.894,1.926),(.12,.12,3.854))
    curtains(m,(.043,0.,3.663),Y,3.746,3.61,'Woad',.144,False)
    return m

def screen(number=None,name='SongSilkScreen'):
    m=Kit(name)
    m.part='Lakeside screen'
    m.box('OldLacquer',(0.,0.,1.96),(.095,3.85,3.92))
    # A pair of restful rooms seen through round windows, with layered
    # gold ridgelines and fine square fretwork above the sill.
    for y in [-1.876,1.876]:
        m.box('Elm',(0.,y,1.967),(.175,.133,3.949))
        m.box('Brass',(0.,y,.27),(.193,.169,.177))
    for z,h,k in [(.141,.226,'Charred'),(.246,.02,'Burnished'),(.763,.107,'OldLacquer'),(.829,.041,'Brass'),
                (3.521,.147,'Cinnabar'),(3.646,.152,'Jade'),(3.755,.072,'Burnished'),(3.871,.149,'OldLacquer')]:
        m.box(k,(0.,0.,z),(.181,3.923,h))
    for s in (-1.,1.):
        m.box('Paper',(s*.053,0.,2.109),(.034,3.638,2.721))
        for i,y in enumerate(arc(-1.712,1.712,22)):
            if abs(y)>1.24:
                m.box('Elm',(s*.091,y,2.167),(.045,.039,2.762))
            if i%3==1:
                m.box('Timber',(s*.067,y,.512),(.046,.451,.386))
                m.rod('Brass',(s*.09,y,.507),(s*.114,y,.507),.066,8)
        for j in [-1.,1.]:
            for z in [1.031,1.271,1.799,2.697,3.201,3.371]:
                m.box('Vermilion',(s*.105,j*1.519,z),(.041,.638,.041))
            m.box('Vermilion',(s*.085,j*1.176,2.116),(.061,.073,2.712))
        q=V((s*.118,0,2.125))
        m.ring('Brass',q,1.074,.032,42,X)
        m.ring('Elm',q,1.115,.048,42,X)
        m.rod('Cream',q-X*.019,q+X*.019,1.087,42)
        if number is not None:
            # From the front of a Song screen the viewer's right is -sY.
            # Keep a silk rim inside the brass lip. Mips never cross the
            # crop into a different painting, even at the side balconies.
            c=q+X*(s*.022)
            r=1.065
            m.part='Round painting'
            u=.25+.5*(number%2)
            v=.75-.5*(number//2)
            points=[];uv=[]
            for i in range(56):
                a=i*pi/28.
                points.append(c+Y*(s*r*cos(a))+Z*(r*sin(a)))
                uv.append((u-.244*cos(a),v+.241*sin(a)))
            idx=m.ids([c]+points)
            for i in range(56):
                j=(i+1)%56
                m.face('SongPetals',[idx[0],idx[1+i],idx[1+j]],[(u,v),uv[i],uv[j]])
            m.ring('GoldCord',c,1.054,.009,56,X)
            # Carved openwork lozenges echoed above and below the painting.
            for t in (-1.,1.):
                for e in (-1.,1.):
                    origin=q+V((s*.007,t*.984,e*.996))
                    for dh,dc in [(.141,'Elm'),(.108,'Brass')]:
                        loop=[origin+Y*(cos(i*pi/2)*dh)+Z*(sin(i*pi/2)*dh) for i in range(4)]
                        for p,j in zip(loop,loop[1:]+loop[:1]):
                            m.rod(dc,p,j,.019 if dc=='Elm' else .008,6)
                    m.rod('Celadon',origin,origin+X*s*.033,.079,8,.057,angle=pi/8)
            m.part='Lakeside screen'
            continue
        a=q+Y*s*.298+Z*.434
        m.rod('GoldCord',a-X*.023,a+X*.023,.197,20)
        for i in range(3):
            xs=arc(-1.+i*.078,1.-i*.078,21)
            ridge=[]
            for y in xs:
                h=min(sqrt(1.081-y*y),(.517*cos(y*4.45-i*2.847)+.116*sin(y*21.91)+.051*sin(y*48.96))*(1.-.164*i)-.25*i)
                base=-sqrt(1.088-y*y)
                point=q+V((s*(.024+.004*i),y,max(base,h)))
                ridge+=[(point,V((point.x,y,q.z+base)))]
            m.patch(['Jade','Celadon','DeepCeladon'][i],ridge,False,s>0)
    return m

def vats():
    m=Kit('SongSideboard')
    m.part='Serving rail'
    m.box('Elm',(-.169,0.,1.74),(.097,3.74,3.48))
    for i,y in enumerate([-1.894,-.634,.634,1.894]):
        m.box('OldLacquer',(.039,y,1.812),(.525,.087,3.614))
        for h in (.294,1.057,2.129,3.349):m.box('Burnished',(.309,y,h),(.029,.095,.058))
    for z in [0.,.76,1.35,1.957,2.57,3.19,3.52]:
        m.box('Timber',(.061,0.,z+.043),(.573,3.88,.085))
        m.box('Brass',(.358,0.,z+.034),(.029,3.81,.023))
    for y in (-1.27,0.,1.27):
        for x in (-.28,.28):
            m.box('Vermilion',(.18,y+x,.447),(.259,.564,.627))
            m.box('Timber',(.315,y+x,.461),(.027,.456,.472))
            m.ring('Brass',(.349,y+x*.498,.479),.056,.009,10,X)
        for i,h in enumerate([.844,1.434,2.041,2.654]):
            for j in [-1,0,1]:
                if m.rng.random()<.24:continue
                if j==0 and i in (0,3):
                    for w in range(4):cup(m,(.135,y,h+.04*w),.094,'Porcelain')
                else:
                    pitcher(m,.104,y+.374*j,h,m.rng.uniform(.779,1.034),m.rng.choice(['Celadon','Porcelain','Hare','Glaze']),2)
    return m

def stage():
    m=Kit('SongBackcloth')
    m.part='Singers'
    for s in (-1.,1.):
        m.box('Vermilion',(0,s*4.224,1.801),(.211,.224,3.602))
        for k in range(3):
            y=s*(1.341+.986*k)
            m.box('Elm',(.021,y,1.577),(.137,.986,3.154))
            m.box('Paper',(-.056,y,1.616),(.031,.91,2.89))
            for v in arc(-.37,.37,5):m.box('Vermilion',(-.094,y+v,1.501),(.041,.025,2.721))
            for h in (.52,.691,2.432,2.671,2.874):m.box('OldLacquer',(-.128,y,h),(.061,.958,.074))
        m.box('GoldCord',(-.151,0,s*.038+3.056),(.068,8.419,.029))
        hanging_point=V((-.641,s*3.329,3.25))
        lamp(m,hanging_point.x,hanging_point.y,2.364,.998,'Amber',True,.592)
        m.beam('Timber',hanging_point,hanging_point+X*.65,.171)
    m.box('OldLacquer',(.071,0.,1.662),(.184,1.89,3.324))
    m.box('Vermilion',(0.,0.,3.182),(.311,9.196,.219))
    m.box('Elm',(-.07,0,.486),(.191,8.48,.831))
    m.ring('Elm',(-.183,0.,1.804),1.25,.088,64,X)
    m.rod('Jade',(-.191,0.,1.804),(-.211,0.,1.804),1.223,64)
    for r in [1.019,1.202,1.302]:m.ring('GoldCord',(-.241,0.,1.804),r,.021,53,X)
    for i in range(24):
        a=tau*i/24
        ray=Y*cos(a)+Z*sin(a)
        q=V((-.246,0.,1.804))
        m.rod('GoldCord',q+ray*.775,q+ray*1.117,.026,5,.012)
        m.rod('Burnished',q+ray*.686,q+ray*.757,.051,6,.025)
    curtains(m,(-.261,0.,3.206),Y,8.652,3.219,'Madder',.182,True)
    return m

def lute():
    m=Kit('SongLuteDesk')
    plank(m,'Elm',(0.,-.818,.701),(0.,.818,.701),.514,.063,.012)
    for s in (-1.,1.):
        m.box('Burnished',(.253*s,0.,.683),(.013,1.601,.012))
        m.box('Vermilion',(.207*s,0.,.624),(.054,1.395,.032))
        m.box('GoldCord',(.219*s,0.,.613),(.037,1.396,.008))
        m.box('Elm',(0.,s*.711,.143),(.471,.084,.089))
        for d in (-1.,1.):
            m.box('Timber',(.202*d,.711*s,.305),(.061,.071,.702))
            m.box('Brass',(.202*d,.711*s,.107),(.072,.086,.045))
    return m

def fan():
    m=Kit('SongFan')
    m.post('Timber',0.,0.,-.089,.384,.011,11,.009)
    m.post('Vermilion',0.,0.,-.064,.132,.017,12)
    for h in (-.064,-.061,.062,.066):m.ring('Brass',(0.,0.,h),.0174,.0014,14)
    for i in (-1,1):m.post('Brass',0.,0.,.076+.107*i,.042,.012,8)
    q=V((0.,0.,.277))
    m.ring('Vermilion',q,.154,.005,34,Y)
    m.ring('Brass',q,.145,.003,34,Y)
    m.rod('Hemp',q-Y*.002,q+Y*.002,.15,41)
    for s in (-1.,1.):
        # A twig and plum flowers.
        stem=q+s*Y*.003
        p=stem-X*.111-Z*.093
        for j in range(7):
            b=p+X*(.026+.004*sin(j*5.))+Z*(.018+.016*cos(j*3.))
            m.rod('Ink',p,b,.0031,5,.0016)
            a=b+X*.004+Z*(.028+.006*sin(j))
            m.rod('Timber',b,a,.0016,5)
            m.melon('Madder' if j%2 else 'Cinnabar',a,.012,.003,.013,6,3)
            p=b
    tassel(m,(0.,0.,-.089),.149,'Vermilion',.013)
    return m

def author():
    items={'SongLuteDesk':lute,'SongFan':fan,'SongStem':salutation,'SongService':tray,'SongStool':stool,
           'SongDinner0':lambda:table(0),'SongDinner1':lambda:table(1),
           'SongBeads':pearls,'SongSilkScreen':screen,'SongSideboard':vats,'SongBackcloth':stage}
    for key,fn in items.items():
        if '--only' not in sys.argv or key in sys.argv:yield fn()
