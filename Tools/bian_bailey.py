"""Paired rampart watchhouses and their fitted stores. Local X faces the walk."""
from bian_apron import (Kit,FittedKit,V,X,Y,Z,arc,tau,pi,sin,cos,board,words,
                        vase,lantern,table,pitcher,book,cup)
from bian_roofs import roof,brackets
from bailey import TOWERS,STORES


def cage(m,o=V((0,0,0))):
    for h,r in ((0.,.214),(.182,.161),(.99,.128)):
        m.rod('Iron',o+Z*h,o+Z*(h+.061),r,8)
    m.rod('Sealed',o+Z*.026,o+Z*1.143,.091,8,.077)
    m.lathe('Brass',o+Z*1.012,[(0,.128),(.065,.165),(.093,.132),(.142,.234),(.18,.222)],8)
    m.lathe('Amber',o+Z*1.19,[(0.,.197),(.361,.222)],8)
    m.lathe('Glaze',o+Z*1.54,[(0.,.224),(.044,.304),(.171,.149),(.285,.071)],8)
    for a in arc(0.,1.75*pi,7):
        ray=V((cos(a),sin(a),0.))
        m.rod('Charred',o+Z*1.16+ray*.211,o+Z*1.572+ray*.239,.022,6)
    m.rod('Burnished',o+Z*1.84,o+Z*1.925,.052,8,.01)


def flag(m,p,side,colour):
    m.rod('Oak',p,p+Z*3.46,.048,10,.031)
    m.rod('Burnished',p+Z*3.432,p+Z*3.739,.076,7,.004)
    m.melon('Brass',p+Z*3.356,.072,.072,.061,8)
    def sample(t,u):
        q=p+Z*(3.217-u*1.163)-Y*side*(.038+t*1.834)
        q+=t*V((.367*sin(4.914*t+u*.617)+.712*t,.262*side*u,-.32+.072*cos(5.*t+.632*u)))
        return q
    for i in range(12):
        for j in range(8):
            a,r=i/12,j/8
            xy=lambda x,y:sample(x*(1.-.182*abs(y-.5)),y)
            pts=[xy(a,r),xy(a+1/12,r),xy(a+1/12,r+.125),xy(a,r+.125)]
            key='Brass' if i==0 or j in (0,7) else 'Hemp' if ((i-5)**2+(j-3.5)**2)<4 else colour
            m.face(key,m.ids(pts))
            m.face(key,m.ids(pts[::-1]))
    for j in range(5):
        q=sample(.891,.25*j)
        m.pipe('DrySilk',[q,q+X*.182-Y*side*.327-Z*.081,q+X*.443-Y*side*.623-Z*.22],.021,5)


def signal(m,bell):
    p=V((-1.949,-1.816,.155))
    for s in [-1.,1.]:
        q=p+Y*s*.748
        m.box('Charred',q+Z*.048,(1.041,.129,.096))
        m.box('Elm',q+Z*1.087,(.136,.14,2.173))
        for e in (-1.,1.):
            m.beam('OldLacquer',q+X*e*.423,q+Z*.57,.076)
        m.rod('Brass',q+Z*1.979,q+Z*2.077,.116,8)
    m.box('Oak',p+Z*2.137,(.17,1.867,.131))
    m.rod('Iron',p+Z*1.526,p+Z*2.172,.035,9)
    if bell:
        m.lathe('Brass',p,[(.352,.553),(.408,.552),(.445,.514),(.705,.464),(1.511,.392),
                           (1.591,.34),(1.653,.118),(1.653,.015)],28)
        for h,r in [(.417,.552),(.583,.491),(.664,.478),(1.326,.407),(1.396,.404),(1.532,.397)]:
            m.ring('Burnished',p+Z*h,r,.023,26)
        for i in range(12):
            a=i*tau/12
            for j in range(4):
                m.melon('OldLacquer',p+V((cos(a)*(.456-.014*j),sin(a)*(.456-.014*j),.777+.134*j)),.043,.043,.043,8,5)
        m.ring('Iron',p+Z*1.776,.134,.032,13,X)
        for s in [-1.,1.]:
            q=p+X*.744+Y*s*.319+Z*.937
            m.rod('Cord',q,p+Y*s*.528+Z*2.151,.018,6)
        m.rod('Elm',p+V((.744,.597,.937)),p+V((.744,-.597,.937)),.104,9)
    else:
        q=p+Z*1.132
        m.rod('Cinnabar',q-X*.313,q+X*.313,.644,28)
        for s in [-1.,1.]:
            m.rod('DrumSkin',q+X*s*.31,q+X*s*.358,.607,28)
            for r in [.19,.227,.54]:
                m.ring('Sealed',q+X*s*.361,r,.014,22,X)
            m.ring('Iron',q+X*s*.272,.647,.029,24,X)
            for i in range(22):
                a=i*tau/22
                m.melon('WovenGold',q+X*s*.322+V((0,cos(a)*.618,sin(a)*.618)),.036,.027,.027,6,4)


def tower(key,sheets):
    b=key=='BellEnd'
    m=FittedKit(key)
    top=sheets[0][0]
    trim='OldLacquer' if b else 'Vermilion'
    lining='Jade' if b else 'Sealed'
    for z,w,d,r,h in sheets:
        roof(m,z,2*w,2*d,r,h,temple=True)
    m.part='Bond'
    m.box('Brick',(0.,0.,-.004),(6.488,6.729,.245))
    for i in range(27):
        m.box('Deck' if i%4 else 'Elm',(0,(i-13)*.241,.133),(6.368,.237,.046))
    m.box('Brick',(-3.055,0.,1.647),(.373,7.896,3.677))
    m.box('Timber',(0.,0.,top-.204),(6.766,7.214,.382))
    for i in range(-3,4):
        m.box('Deck',(i*.942,0.,top-.409),(.136,6.514,.106))
    for j in (-1.,1.):
        # Cut actual narrow lights into the return instead of painting
        # arrow slits on plaster. Splayed internal jambs face the city.
        m.box('Brick',(.06,j*3.244,.495),(6.485,.304,1.107))
        m.box('Lime',(.06,j*3.244,2.978),(6.485,.307,1.037))
        for x in (-2.77,-1.337,.082,1.497,2.819):
            m.box('Lime',(x,j*3.244,1.755),(1.019,.286,1.415))
        for x in (-2.064,-.624,.784,2.16):
            for s in (-1.,1.):
                m.box('Charred',(x+s*.177,j*3.239,1.755),(.103,.387,1.487),s*j*12)
            m.rod('Elm',(x,j*3.244,1.049),(x,j*3.244,2.461),.021,7)
        for z in (1.043,2.476,3.034):
            m.box('Grey' if z<1.2 else 'Timber',(0.,j*3.231,z),(6.487,.437,.133))
        m.box('Brick',(3.101,j*2.524,.568),(.344,1.515,1.132))
        m.box('Lime',(3.101,j*2.524,2.188),(.232,1.52,2.091))
        for i in range(12):
            m.box(trim,(3.23,j*(1.809+i*.119),2.188),(.075,.063,2.069))
        for z in (1.101,1.643,2.427,2.561):
            m.box('Oak',(3.254,j*2.509,z),(.15,1.632,.094))
        for x in (-3.051,0.,3.051):
            for v in ([1.658,3.208] if x else [3.208]):
                m.lathe(trim,(x,j*v,.054),[(.031,.227),(.406,.195),(top-.503,.162)],12)
                m.lathe('Stone',(x,j*v,.103),[(0,.283),(.136,.269),(.179,.251),(.313,.194)],10)
                for z in (.432,.542,2.645,2.69):
                    m.ring('Brass',(x,j*v,z),.193,.018,12)
                if x:brackets(m,x,j*v,top-.886,(1 if x>0 else -1),.814,True)
        for x in (-3.042,3.042):
            m.beam('Oak',(x,j*1.663,2.604),(x,j*1.048,top-.462),.137)
            m.box(trim,(x+.108,0,top-.714),(.247,7.767,.297))
        m.box('Grey',(-3.078,j*3.596,.587),(.667,.784,1.206))
        lantern(m,(3.426,j*1.799,top-.551),.671,.769,'Amber')
        m.box('Elm',(3.398,j*1.799,top-.563),(.672,.173,.14))
        flag(m,V((5.01,j*3.718,1.101)),j,'Woad' if b else 'Madder')
        m.beam('Iron',(5.01,j*3.718,1.187),(3.119,3.196*j,1.194),.089)
        m.beam('Iron',(5.01,j*3.718,2.214),(3.119,3.196*j,2.613),.079)
        m.beam('Iron',(5.01,j*3.718,1.187),(3.119,3.196*j,2.613),.073)
    board(m,(3.384,0.,top-.702),'听更' if b else '望火',2.328,.65)
    m.part='Equipment'
    signal(m,b)
    table(m,(-2.,1.968,.156),1.128,1.604,.916)
    book(m,-2.,2.306,1.082,-19,.776,True)
    pitcher(m,-2.312,1.466,1.081,.948,'Sealed')
    cup(m,(-1.752,1.57,1.079),.111,'Hare')
    m.box('Hemp',(-2.858,1.416,1.987),(.031,1.899,1.433))
    for s in [-1,1]:
        m.box('Oak',(-2.821,1.416,1.99+s*.728),(.071,2.144,.068))
    words(m,(-2.821,1.416,2.393),'城上更次',.249,'Ink')
    for i in range(5):
        words(m,(-2.819,2.059-.324*i,1.83),['初','二','三','四','五'][i],.177,'Sealed')
        m.box('Ink',(-2.826,2.059-.324*i,1.561),(.018,.178,.019))
    if not b:
        m.part='Turret'
        m.box('Charred',(0,0,5.424),(4.244,5.74,2.727))
        for i in [-1,1]:
            m.box('Vermilion',(i*2.167,0,6.486),(.179,6.063,.472))
            for j in range(-3,4):
                m.box('Amber',(2.136*i,j*.753,5.652),(.083,.637,.963))
                for o in (-1,0,1):m.box('Timber',(i*2.185,j*.753+o*.143,5.652),(.055,.044,.971))
            for z in (5.019,5.6,6.221):
                m.box('Oak',(2.214*i,0,z),(.112,5.867,.092))
                m.box('Oak',(0,2.942*i,z),(4.479,.153,.106))
            for j in (-1,1):
                m.rod('Vermilion',(2.193*i,j*2.881,4.642),(2.193*i,j*2.881,6.713),.144,9)
                brackets(m,i*2.193,j*2.881,6.178,i,.743,True)
            for j in range(-2,3):
                m.box('Paper',(j*.74,i*2.894,5.644),(.629,.086,.965))
                for o in (-1,0,1):m.box('Timber',(j*.74+o*.138,i*2.962,5.644),(.05,.061,.963))
    return m

def bolt(m,a,k,dir=Z):
    # Bare steel head, lacquered shaft, two knife-cut goose flights.
    b=a+dir*(k-.093)
    m.rod('Bamboo',a,b,.009,6)
    m.rod('Iron',b,b+dir*.066,.024,4,.001)
    for s in [-1.,1.]:
        q=Y*s*.031
        p=[a+dir*.016,a+q,a+dir*.118+.82*q,a+dir*.17]
        for v in (p,p[::-1]):m.face('Hemp',m.ids(v))
    m.rod('Sealed',a+dir*.159,a+dir*.184,.011,6)


def quiver(m):
    for j,rad in enumerate((.171,.166,.181)):
        p=V(((.122 if j==1 else -.071),(j-1)*.344,.055))
        m.lathe(('Sealed','OldLacquer','Elm')[j],p,[(0.,.128),(.416,.134),(.581,rad),(.684,rad),
               (.676,rad-.023),(.534,.121)],12)
        for z,r in ((.057,.131),(.46,.144),(.652,rad)):
            m.ring('Brass',p+Z*z,r,.017,12)
        m.melon('WovenGold',p+X*.151+Z*.469,.012,.058,.057,10,6)
        for i in range(15):
            v=V((cos(i*2.4),sin(i*2.4),0.))*(i/15)
            s=p+v*.089+Z*(.923+.102*sin(i*12.78+j))
            bolt(m,s,.779,(v*.053-Z).normalized())
        m.rod('Cord',p-Z*.022,p+Z*.047,.148,12)
    m.box('Oak',(0,0,.034),(.587,1.076,.068))
    for s in (-1.,1.):
        m.box('Elm',(s*.263,0,.129),(.053,1.073,.158))


def windlass(m):
    table(m,(0,0,.014),.789,1.733,.676,'Charred','Vermilion')
    # Bow spans across the stock. Load and string are on the upper face.
    q=V((.047,0,.793))
    m.box('Elm',q,(1.143,.114,.126))
    m.box('Oak',q+X*.034+Z*.053,(.831,.143,.053))
    m.box('Iron',q+Z*.082,(.891,.028,.012))
    m.box('Brass',q-X*.211-Z*.094,(.073,.029,.164))
    for s in [-1.,1.]:
        p=[q+Y*s*d+X*x+Z*.056 for d,x in [(0.,.389),(.196,.387),(.404,.345),(.598,.263),(.762,.091),(.845,.107)]]
        m.pipe('Iron',p,[.045,.044,.041,.033,.024,.021],8)
        for a,b in [(p[1],p[2]),(p[4],p[5])]:
            m.rod('Brass',a,a.lerp(b,.247),.045,8)
        m.rod('Hemp',p[-1],q-X*.284+Z*.102,.007,5)
        for x in [-.296,.299]:
            m.box('Brass',q+X*x+Y*s*.074,(.046,.021,.133))
        m.ring('Burnished',q+Y*s*.068-X*.331,.037,.011,11,Y)
        m.box('Sealed',q+X*.091+Y*s*.411-Z*.065,(.578,.151,.048))
        for i in range(3):
            bolt(m,q-X*.347+Y*s*(.387+.033*i)+Z*.011,.618,X)
        m.box('Iron',(0.,s*.721,.297),(.111,.071,.584))
    m.ring('Iron',q+X*.661,.106,.019,12,Y)


def stand(m,fire):
    for s in [-1.,1.]:
        p=Y*s*(.708 if fire else .746)
        m.box('Elm',p+Z*.052,(.626,.111,.104))
        m.box('Oak',p+Z*.682-X*.157,(.113,.096,1.359))
        m.rod('Burnished',p-X*.157+Z*1.351,p-X*.157+Z*1.412,.076,8,.016)
        for i in [-1,1]:
            m.beam('Timber',p+X*i*.241+Z*.094,p-X*.157+Z*.607,.053)
    for h in (.166,1.168):
        m.box('OldLacquer',(-.104,0,h),(.107,1.568,.163))
        m.box('Brass',(-.046,0,h+.047),(.016,1.536,.02))
    for j in range(-3,4):
        p=Y*j*(.186 if fire else .211)+X*.095+Z*.079
        dir=(Z-X*.073).normalized()
        end=p+dir*(1.789 if fire else 2.078)
        m.rod('Bamboo' if fire else 'Elm',p,end,.027,8)
        m.rod('Iron',p,p+dir*.125,.029,7)
        m.rod('Brass',p+dir*.944,p+dir*1.184,.032,8)
        m.box('Brass',Y*(p.y-.056)+Z*1.201,(.167,.018,.079))
        if fire:
            m.rod('Sealed',end-dir*.498,end+dir*.082,.062,12)
            m.rod('Ink',end+dir*.081,end+dir*.085,.043,10)
            for z in [-.472,-.214,-.079,.069]:
                m.ring('Burnished',end+dir*z,.062,.009,10,dir)
            m.pipe('Cord',[end-X*.05-dir*.279,end+Y*.048-dir*.282,end+X*.106-dir*.362],.008,4)
        else:
            m.rod('Iron',end-Z*.211,end,.04,7,.028)
            m.rod('Brass',end-dir*.127,end-dir*.08,.051,8)
            q=end+dir*.052
            m.rod('Glaze',end,q,.028,4,.084)
            m.rod('Stone',q,end+dir*.267,.084,4,.003)
            for o in range(5):
                v=V((cos(tau*o/5),sin(tau*o/5),0.))
                m.pipe('Madder',[end-Z*.142+v*.031,end-Z*.233+v*.057,end-Z*(.414+.032*sin(o))+v*.072],[.013,.027,.004],5)


def author():
    kits=[tower(k,sheets) for k,_,_,sheets in TOWERS]
    light=FittedKit('WatchCage')
    cage(light)
    kits.append(light)
    for i,key in enumerate(STORES):
        m=FittedKit(key)
        m.part='Depot'
        if i==1:quiver(m)
        elif i==2:windlass(m)
        else:stand(m,i==3)
        kits.append(m)
    return kits
