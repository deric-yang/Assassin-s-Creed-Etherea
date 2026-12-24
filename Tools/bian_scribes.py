"""The stalls share a continuous roof but their stock and use tell them apart."""
from bian_mesh import *
from bian_apron import board,words,table,stems,matwork
from bian_goods import parasol,weave,pitcher
from bian_roofs import roof
from bian_studio import vase,lamp,cup
from bian_fixtures import lattice,stack,scroll,leaves,rolls,stool
from bian_precincts import book,lantern,candle
from orchards import BAYS
from math import ceil

LABELS={'CopyDesk':('代写家书','一纸平安','信'),
        'PrintRoom':('木版印书','校样待改','刻'),
        'CutPaper':('笺纸小铺','浣花新纸','笺'),
        'ParasolMender':('修伞换骨','借伞还伞','伞'),
        'IndexGarden':('旧书换读','以书会友','书')}
def awning(k,w):
    m=FittedKit(k)
    roof(m,3.514,w,5.394,1.336,.0,rich=True)
    for y in arc(-w*.5+.414,w*.5-.414,round(w/.69)):
        m.beam('Oak',(-2.509,y,3.232),(2.51,y,3.232),.127,.144)
        m.beam('Charred',(0.,y,3.24),(0.,y,4.658),.122,.149)
    for s in (-1,1):m.box('Elm',(1.84*s,0.,3.276),(.224,w,.271))
    return m
def brush(m,p,l,dye):
    q=V(p)
    m.rod('Bamboo',q+Z*.074,q+Z*l,.013,8)
    m.rod(dye,q+Z*.047,q+Z*.118,.016,9)
    m.rod('Hemp',q,q+Z*.066,.002,8,.017)
    m.rod('Ink',q,q+Z*.017,.003,7,.007)
    m.ring('Cord',q+Z*(l+.021),.023,.003,10,X)
def kiosk(name):
    m=FittedKit(name)
    title,note,ch=LABELS[name]
    m.part='Bays'
    m.box('Brick',(0,0,.057),(4.274,7.292,.17))
    for j in range(17):
        m.box('Deck',(-1.993+j*.249,0,.171),(.245,7.286,.061))
    m.box('Lime',(-1.985,0,1.714),(.173,7.219,3.287))
    m.box('Timber',(-1.848,0,.504),(.144,7.251,.57))
    for sign in (-1,1):
        for side in (-1,1):
            a,b=sign*1.86,side*3.41
            m.post('OldLacquer',a,b,.043,3.261,.136)
            m.lathe('Grey',(a,b,.11),[(0,.223),(.153,.212),(.244,.183),(.333,.138)],10)
            m.ring('Brass',(a,b,2.635),.134,.018)
            m.beam('Elm',(a,b,2.754),(a-sign*.46,b,3.277),.124)
        m.box('Elm',(.0,3.412*sign,3.253),(4.75,.225,.22))
        m.box('Timber',(-.89,3.54*sign,1.227),(1.99,.113,2.123))
        matwork(m,(.177,3.5*sign,1.626),1.913,2.33,X if sign<0 else -X,'Straw')
        lantern(m,(2.28,2.88*sign,3.152),.732,.736,'Paper')
        lattice(m,(-1.47,2.11*sign,.204),2.37,2.19,-90,'DrySilk')
        for j in range(4):
            vase(m,(-1.46,sign*(1.223+j*.563),2.411),.364-.038*j,('Hare','Jade','Glaze','Celadon')[j])
    board(m,(1.998,0,2.888),title,2.963,.682)
    scroll(m,(-1.851,0.,1.99),-Y,1.103,2.191,note)
    m.part='Worktop'
    for side in (-1,1):
        for j in range(2):
            m.box('Woad',(.162,j*.629-2.935 if side<0 else j*.629+2.337,2.922),(.024,.614,.583))
        m.beam('Oak',(.162,1.898*side,3.19),(.162,3.344*side,3.19),.049)
        words(m,(.181,side*2.648,2.911),ch,.369,'Hemp')
    table(m,(.726,.068,.201),.79,3.3,.888)
    stool(m,(-.47,-.404,.205),.276)
    lamp(m,(.649,1.467,1.092),.81)
    if name=='CopyDesk':
        for j in range(4):
            leaves(m,(.672,-1.17+.449*j,1.096),3,-83+j*3,('春安','惠存','家书','珍重')[j],True,.906)
        cup(m,(.792,.515,1.096),.115,'Hare','Ink')
        for dy in (-.542,.968):
            m.post('Elm',.473,dy,1.094,.311,.033)
        m.box('Elm',(.473,.213,1.413),(.081,1.688,.078))
        for j in range(10):
            brush(m,(.494,.703-.118*j,1.108+(.026 if j%2 else 0.)),.316-(.026 if j%2 else 0.),'Hare')
        for j in range(3):m.box('SealingWax',(.849,.94+.086*j,1.149),(.072,.072,.111))
        stack(m,(.842,-.711,1.119),2,4,.683)
    elif name=='PrintRoom':
        for j in (-1,1):
            m.box('Bark',(.709,.061+j*.551,1.151),(.638,.862,.119))
            words(m,(.709,.061+j*.551,1.215),'江上' if j==1 else '春早',.266,'Ink',Y,X)
        m.rod('Oak',(.588,-1.148,1.266),(.531,-1.154,1.489),.041)
        m.box('Bamboo',(.588,-1.141,1.181),(.267,.328,.17))
        for i in range(6):
            b=-1.246+i*.487
            m.box('Hemp',(-.659,b,2.588),(.018,.438,.753))
            for j in range(10):
                m.box('Ink',(-.648,b+(j-4.5)*.041,2.583),(.009,.009,.48+.129*cos(j)))
            m.box('Bamboo',(-.646,b,2.949),(.054,.041,.089))
        m.rod('Cord',(-.669,-3.47,2.951),(-.669,3.485,2.951),.011)
    elif name=='CutPaper':
        for j in range(4):
            y=j*.659-.974
            for t in range(6+j):
                m.box(('DrySilk','Madder','Hemp','Reserve')[j],(.694,y,1.108+t*.022),(.527,.564,.021),m.rng.uniform(-5.,5.))
            m.box('Straw',(.694,y,1.113+(5+j)*.022),(.036,.595,.013),-5.)
        for j in range(6):
            a=-1.39+j*.561
            m.box(('DrySilk','Madder','Reserve')[j%3],(-.881,a,2.643+.067*sin(j)),(.018,.54,.763))
        m.rod('Bamboo',(-.884,-3.412,2.98),(-.884,3.42,2.98),.022)
    elif name=='ParasolMender':
        for i in (-1,1):
            parasol(m,.367,2.57*i,2.26,.79,'Madder' if i<0 else 'Reserve',False)
            m.post('Bamboo',.367,2.57*i,.214,2.036,.042)
            m.post('Grey',.367,2.57*i,.186,.288,.182)
        for j in range(13):
            v=V((.655,-.544,1.122))
            m.rod('Bamboo',v,v+V((.29*sin(j*.49),1.72,.026)),.013)
        for j in range(3):m.post('Madder',.732,-1.074+j*.157,1.092,.191,.067)
    else:
        for j in range(4):
            stack(m,(.74,-1.157+j*.658,1.094),n=2+j,angle=8.+j*23,k=.772)
        book(m,.703,.037,1.098,-92.,.944,True)
        for j in (-1,1):
            table(m,(.06,j*2.43,.203),1.81,.851,.584)
            rolls(m,(0.,j*2.44,.798),9,90.)
    return m

def riverbed():
    m=FittedKit('ScribeRing')
    m.lathe('Grey',(0.,0.,0.),[(.0,1.),(.066,1.024),(.099,1.014),(.131,.911),(.494,.911),(.528,.977),(.603,.998),(.637,.978),(.643,.838),(.331,.76)],16)
    m.post('Bark',0.,0.,.146,.425,.838,16)
    m.ring('Brick',(0.,0.,.224),.909,.026,16)
    for i in range(16):
        p=V((cos(tau*i/16),sin(tau*i/16),0.))
        m.rod('Brick',p*.911+Z*.132,p*.911+Z*.492,.028,5)
        m.melon('Moss',p*.736+Z*.574,.097,.064,.041)
        if i%2:stems(m,p*.67+Z*.569,.582,'Reed')
    return m
def author():
    for x,y,a,name in BAYS:yield kiosk(name)
    yield awning('ScribesCover',29.82)
    yield awning('BookCover',7.916)
    yield riverbed()
