"""Two fitted kitchens opposite the bookstalls. No shared inn shell.
The outer row, ridge, doors and stove remain at distance. Woodturnings,
enamel, barley sugar, fresh dough and tableware cull as a separate layer.
"""
from bian_apron import (FittedKit, V, X, Y, Z, pi, tau, sin, cos, arc, table, meal,
                        words, board, pitcher, lantern, vase, scroll, tassel, stems,
                        shelving, cup, book, stool, leaves, matwork, bundle)
from bian_roofs import roof
from noodle_lane import SOUP,BAKE,FLOOR as f,room,FIT,PLOTS,stools


def enclosure(k,m):
    bakes=k==BAKE
    _,_,d,w,eave,rise=PLOTS[k]
    a,b,c=room(k)
    trim='OldLacquer' if bakes else 'Charred'
    light='Celadon' if bakes else 'Bamboo'
    cloth='Jade' if bakes else 'Reserve'
    roof(m,eave,w,d,rise,hip=0.)
    m.part='Court'
    m.box('Brick',(0,0,.019),(a*2+.257,b*2+.224,.292))
    n=int(b*8.2)
    for i in range(n):
        v=b*((2*i+1)/n-1)
        m.box(('Deck','Oak','Deck','Timber','Deck')[i%5],(0,v,f-.023),(2*a+.111,2*b/n-.004,.046))
    m.box('Stone',(a+.361,0,.03),(.486,2*b,.152))
    for j in range(10):
        m.box('Grey',(a+.606,(j-4.5)*.2*b,.067),(.037,.199*b-.007,.078))
    m.box('Timber',(a+.079,0,f-.064),(.097,2*b,.128))
    m.box('Timber',(-a,0,c/2),(.19,b*2,c))
    count=int(b*7)
    for i in range(count):
        v=b*((2*i+1)/count-1)
        m.box('Oak' if i%4 else 'Elm',(-a+.093,v,c/2),(.048,b*2/count-.009,c-.119))
    m.box('Charred',(0,0,c+.074),(2*a+.212,2*b+.227,.176))
    for i in range(-4,5):
        m.box('Deck',(0,b*i*.202,c-.019),(a*2,.063,.082))
    for sign in (-1,1):
        m.box('Lime',(0,sign*b,c/2),(2*a,.181,c))
        m.box('Brick',(0,sign*b,.479),(2*a,.226,.951))
        m.box('Oak',(0,sign*b,.961),(2*a,.265,.082))
        for u in (-a,-1.713,1.237,a):
            p=V((u,sign*b,f))
            m.lathe(trim,p,[(0,.176),(.24,.153),(c-f,.126)],12)
            for dz in (.195,c-1.089,c-.656):
                m.ring('Brass',p+Z*dz,.146,.014,12)
            q=V((u,sign*(b-.095),c-.511))
            m.beam('Elm',q,q-Y*sign*.449+Z*.37,.129,.093)
            m.box('Elm',(u,sign*b,c-.181),(.31,.413,.209))
            m.box(light,(u,sign*(b-.269),c-.261),(.19,.1,.053))
        for u,sz in ((-2.92,1.43),(-.22,2.06),(2.653,1.825)):
            for h in (1.256,2.823):
                m.box(trim,(u,sign*(b-.147),h),(sz+.155,.121,.089))
            m.box('Paper',(u,sign*(b-.111),2.04),(sz,.048,1.5))
            for j in arc(-sz/2,sz/2,12):
                m.box(trim,(u+j,sign*(b-.167),2.04),(.04,.076,1.507))
            for j in [-1.,1.]:
                for h in (1.538,2.542):
                    m.box('Elm',(u,sign*(b-.204),h+j*.086),(sz+.04,.035,.041))
        q=V((a,sign*1.559,0))
        m.lathe(trim,q,[(.156,.138),(.487,.124),(c,.105)],12)
        m.lathe('Grey',q,[(.111,.177),(.336,.178),(.357,.163),(.418,.143)],8)
        for h in (.49,.533,2.76,2.81):m.ring('Brass',q+h*Z,.123,.009,12)
        m.box('Charred',q+X*.126+Z*1.611,(.039,.338,1.932))
        pair=('老火烘新麦','香风越远山') if bakes else ('半日读书好','一碗趁热来')
        words(m,q+X*.149+Z*1.618,pair[int(sign<0)],.247,'WovenGold',-Y,Z,True)
        m.box(trim,(a+.227,sign*1.559,c-.102),(.95,.108,.126))
        lantern(m,(a+.425,sign*1.559,c-.161),.639,.745,'Amber' if bakes else 'Paper')
        if bakes:
            m.box(trim,(a+.036,sign*(b+1.528)*.5,2.968),(.215,b-1.5,.142))
            for j in range(5):
                v=sign*(1.585+(b-1.604)*(j+.5)/5)
                linen(m,a+.103,v,2.899,(b-1.604)/5-.012,.474,.069,cloth)
    for u in [-a,-1.713,1.237,a]:
        m.box(trim,(u,0,c-.132),(.221,2*b+.238,.183))
    lantern(m,(-1.713,b-.69,c-.22),.585,.711,'Paper')
    lantern(m,(1.237,-b+.713,c-.22),.585,.688,'Paper')
    m.box(trim,(a,0,c-.269),(.25,2*b,.448))
    board(m,(a+.191,0,c-.3),'胡炉烤饼' if bakes else '槐下面馆',2.641,.664,
          'OldLacquer' if bakes else 'Charred','WovenGold' if bakes else 'Cream')
    m.part='Shopfront'
    if bakes:
        for sign in [-1.,1.]:
            p=V((a+.808,3.531*sign,0))
            m.lathe('Gritstone',p,[(0.,.283),(.17,.275),(.25,.151),(.271,.194),(.309,.19)],8)
            m.rod(trim,p+Z*.293,p+Z*1.859,.066,8)
            m.box(trim,p+Z*1.479,(.084,.727,1.265))
            m.box('Madder',p+X*.042+Z*1.473,(.012,.615,1.132))
            words(m,p+X*.052+Z*1.473,'新麦' if sign<0 else '炙肉',.411,'Hemp',-Y,Z,True)
            m.melon('Brass',p+Z*2.148,.072,.072,.078)
    else:
        # Steam escapes between the individual indigo strips.
        for y in (-2.336,2.528):
            m.rod('Elm',(5.923,y,0),(5.923,y,2.863),.069,9)
            m.beam('Timber',(3.681,y,3.274),(6.192,y,2.796),.097,.128)
            m.beam('Elm',(5.923,y,2.299),(5.399,y,2.929),.071)
        m.rod('Oak',(5.954,-2.56,2.792),(5.954,2.745,2.792),.064,8)
        for i in range(9):
            v=(i-4)*.588+.096
            m.beam(cloth if i!=4 else 'Hemp',(a+.15,v,3.231),(6.142,v,2.854),.584,.027)
            linen(m,6.141,v,2.858,.576,.485+.02*cos(i),.031,cloth if i!=4 else 'Hemp')
            if i==4:words(m,(6.179,v,2.618),'面',.37,'Ink')
        m.beam('Elm',(a+.07,-2.886,3.408),(6.015,-2.886,3.408),.083)
        m.box('Madder',(5.501,-2.886,2.401),(.778,.044,1.996))
        for j in (-1.,1.):
            words(m,(5.503,-2.886+j*.026,2.408),'汤饼',.559,'Cream',X*j,Z,True)
            m.rod('Brass',(5.101,-2.886,2.405+j*.962),(5.915,-2.886,2.405+j*.962),.047,6)


def linen(m,x,y,z,w,h,fold,tint):
    def cloth(t,s):
        return V((x+fold*(.467*sin(3*pi*s+.433*t)+.615*t*t),y+w*(s-.5),z-h*t+.023*t*t*cos(7*s)))
    grid=[[cloth(i,j) for j in arc(0.,1.,10)] for i in (0.,.28,.823,1.)]
    for reverse in [False,True]:m.patch(tint,grid,True,reverse)
    for t in (.881,.949):
        m.pipe('Burnished',[cloth(t,j)+X*.002 for j in arc(0.,1.,10)],.006,4)

def loaf(m,p,r=.128):
    m.lathe('Ochre',p,[(0.,.018),(.003,r*.88),(.013,r),(.027,.92*r),(.033,.75*r),(.029,.004)],14)
    m.ring('Cream',V(p)+Z*.031,r*.643,.007)
    for j in range(9):
        a=j*2.4
        v=V((cos(a),sin(a),0))*(.052+.013*(j%3))
        m.melon('Hemp',V(p)+v+Z*.038,.003,.006,.002,5,3)

def hearth(m,o,k,soup):
    if soup:
        m.box('Brick',o+Z*.468,(1.618,2.738,.919))
        for h in (.071,.177,.775,.872):
            m.box('Grey',o+Z*h,(1.658,2.786,.046))
        for j in (-1.,1.):
            a=o+Y*j*.566+Z*.461+X*.821
            m.box('Charred',a,(.042,.744,.502))
            for s in (-1.,1.):
                m.box('Grey',a+Y*.412*s,(.124,.09,.532))
                m.rod('Elm',a-X*.06+Y*.125*s-Z*.167,a+X*.237+Y*.211*s-Z*.18,.066,8)
            m.box('Iron',a+Z*.263,(.147,.842,.093))
            m.box('Lamp',a+X*.021-Z*.12,(.015,.48,.056))
            b=o+X*.305+Z*.934+Y*j*.51
            m.lathe('Iron',b,[(-.013,.219),(.056,.339),(.205,.446),(.237,.448),(.22,.416),(.157,.361)],18)
            m.rod('Tea',b+Z*.147,b+Z*.207,.395,18)
            m.ring('Burnished',b+Z*.216,.437,.012,24)
            m.rod('Oak',b+Z*.238,b+Z*.579-X*.359+Y*j*.36,.022,7)
            for t in range(18):
                a=t*2.4
                c=b+V((cos(a)*.257,sin(a)*.261,.209))
                m.melon('Willow' if t%3 else 'Pear',c,.016,.033,.011,6,3)
            m.lathe('Oak',b-X*.827,[(0.,.22),(.09,.217),(.128,.206),(.23,.198),(.273,.177),(.339,.013)],10)
            for s in (.055,.117,.232):m.ring('Bamboo',b-X*.827+Z*s,.219-s*.095,.014)
        return
    # A clay tandoor with actual open mouth and glowing bed of charcoal,
    # broken brick spandrels, chimney and the baker's long shovel.
    for s in (-1.,1.):
        for i in range(9):
            x,y,z=o+V(((i-4)*.243,s*1.123,.208))
            m.box('Brick' if i%3 else 'Gritstone',(x,y,z),(.233,.195,.412))
    m.lathe('Russet',o,[(0.,1.035),(.537,1.038),(.65,.985),(.795,.943),(1.089,.742),
            (1.282,.51),(1.348,.445),(1.35,.317),(1.289,.318),(1.169,.438),(.657,.688)],26)
    for z,r in [(.102,1.045),(.501,1.056),(.798,.952),(1.298,.502),(1.351,.458)]:
        m.ring('Brick' if z<.8 else 'Iron',o+Z*z,r,.041,24)
    m.rod('Charred',o+Z*.662,o+Z*.727,.718,24)
    for i in range(37):
        v=V((cos(i*2.4),sin(i*2.4),0))
        m.melon(('Lamp','Charred','Amber','ReedFlame')[i%4],o+v*(.5*i/37)+Z*.753,.089,.114,.059,7,3)
    for i in range(18):
        a=i*tau/18
        m.box('Gritstone' if i%4 else 'Brick',o+V((cos(a)*.53,sin(a)*.53,1.282)),(.135,.166,.101),a*180/pi)
    q=o+V((.32,-.283,1.463))
    m.melon('Oak',q,.257,.199,.033,14)
    loaf(m,q+Z*.032)
    m.rod('Bamboo',q,q+V((.84,-.716,.091)),.022,8)
    for i in range(3):
        m.ring('Iron',q+V((.731+.021*i,-.623-.018*i,.08)),.023,.003,8,V((.84,-.7,.09)))
    matwork(m,o+X*.989+Z*.657,.64,.228,bg='OldLacquer',text='火')

def hang(m,p):
    for i in (-1.,1.):
        q=p+X*i*.85
        m.box('Elm',q+Z*.032,(.195,.701,.064))
        m.rod('Bamboo',q,q+Z*1.959,.039,9)
    for z in (.888,1.882):m.rod('Bamboo',p+Z*z-X*.935,p+Z*z+X*.931,.038,8)
    for j in range(2):
        for i in range(56):
            q=p+X*((i-27.5)*.0274)+Z*(.888+.994*j)
            h=m.rng.uniform(.571,.81)
            a=.041+.013*sin(i*12.14)
            m.pipe('Hemp' if i%3 else 'Cream',[q+Y*a-Z*h,q+Y*.046,q+Z*.043,q-Y*.045,
                    q-Y*.048-Z*h*.5,q-Y*a-Z*(h-.02)],.008,4)

def textile(m,p,w,d):
    m.box('Madder',p,(d,w,.016))
    for sign in [-1.,1.]:
        for j,dy in enumerate((.043,.094,.139)):
            colour=('Burnished','Jade','Hemp')[j]
            m.box(colour,p+Y*sign*(w*.5-dy)+Z*.01,(d-2*dy,.017,.011))
            m.box(colour,p+X*sign*(d*.5-dy)+Z*.01,(.017,w-2*dy,.011))
        for x in arc(-d/2+.04,d/2-.04,28):
            m.rod('Straw',p+X*x+Y*sign*w*.5,p+X*x+Y*sign*(w*.5+.087),.006,4)
        for x in arc(-d/2+.279,d/2-.279,8):
            m.box('Cream',p+Y*sign*(w*.5-.235)+X*x+Z*.012,(.093,.093,.022),45)
            m.box('Indigo',p+Y*sign*(w*.5-.235)+X*x+Z*.021,(.062,.062,.012),45)

def food(m,o,front=False):
    m.lathe('Porcelain',o,[(0,.183),(.031,.258),(.036,.262),(.04,.234),(.019,.21),(.019,.003)],19)
    if front:
        for j in [-1.,1.]:loaf(m,o+X*(j*.094)+Z*(.031+j*.012))
    else:
        for s in (-1.,0.,1.):
            p=o+X*s*.086+Z*.067
            m.rod('Bamboo',p-Y*.331,p+Y*.235,.007,6)
            for j in range(6):
                m.box(('Russet','Peach','Bud','Russet')[j%4],p+Y*(j-2.5)*.061,(.075,.059,.062),s*7+j*5)

def service(m,k):
    for hand,(name,u,v,d,w,h) in enumerate(FIT[k]):
        p=V((u,v,0. if u>5 else f))
        top=p+Z*h
        m.part=name
        if name=='Kiln' or name=='Hearth':hearth(m,p,k,name=='Hearth')
        if name=='Hang':hang(m,p)
        if name in ('Table','SmallTable'):
            table(m,p,d,w,h)
            for sign in [-1.,1.]:
                if k==SOUP:meal(m,top+X*sign*.347,.125,.133,True)
                else:
                    food(m,top+X*sign*.463,sign<0)
                    for j in [-1.,1.]:cup(m,top+V((.701*sign,.433*j,0)),.086,'Celadon')
            if k==SOUP:
                vase(m,top+Y*.196,.251,'Sealed')
                cup(m,top-Y*.178,.086,'Hare')
            else:
                vase(m,top+Y*.446,.235,'Jade',True)
                stems(m,top+Y*.446+Z*.219,.49)
        if name in ('Counter','Stone','Dais','Fruit','Crock'):
            table(m,p,d,w,h,'Elm','OldLacquer')
            if name in ('Fruit','Dais'):
                if name=='Dais':
                    for j in [-1.,1.]:pitcher(m,*(top+Y*j*.543),1.18,'OldLacquer')
                    vase(m,top,.528,'Celadon')
                    stems(m,top+Z*.512,.766,'Green')
                else:
                    for j,(dx,dy) in enumerate([(.362,.507),(.362,-.507),(-.362,.507),(-.362,-.507)]):
                        a=top+V((dx,dy,.006))
                        m.lathe('Straw',a,[(0,.197),(.128,.283),(.127,.247),(.108,.212),(.058,.034)],12)
                        for n in range(15):
                            b=a+V((cos(n*2.4)*.192*(n/15),sin(n*2.4)*.172*(n/15),.259-.114*(n/15)))
                            m.melon(('Pear','Orange','Peach','OldLacquer')[j],b,.055,.047,.051,8,4)
            if name=='Counter':
                for j in range(4):food(m,top+Y*(j-1.53)*.605,j!=2)
                leaves(m,top+Y*1.246,2,17,'四文')
                vase(m,top-Y*1.429,.22,'Celadon')
            if name=='Stone':
                m.box('Deck',top+Y*.351,(.669,.781,.032))
                for n in range(4):m.melon('Hemp',top+V(((n%2)*.232-.137,.215+.245*(n//2),.081)),.114,.116,.075)
                m.rod('Bamboo',top+V((.249,.778,.053)),top+V((.244,.046,.049)),.036,8)
                meal(m,top-Y*.392,.311,.151,True)
                cup(m,top-Y*.819,.117,'Celadon')
            if name=='Crock':
                for j in range(4):
                    a=top+X*(j-1.5)*.41
                    pitcher(m,*a,1.021,'Sealed' if j%2 else 'Jade')
        if name=='Stiles':matwork(m,p+Z*1.211,2.272,2.409,-Y,'Woad','春日宴')
        if name=='Spice':
            shelving(m,p,d,w,h,6,5)
            for j in range(6):
                for i in range(5):
                    a=p+Y*w*((j+.5)/6-.5)+Z*(.109+(h-.111)*i/5)
                    vase(m,a,.29+.122*((i+j*5)%3)/2,('Hare','Celadon','OldLacquer','Jade','Vermilion')[(j+i)%5])
                    m.box('Sealed',a+Z*.181+X*(d*.5-.036),(.022,.206,.216))
                    words(m,a+Z*.181+X*(d*.5-.019),'丁香姜桂茴杏'[j],.119,'Cream')
        if name=='Rug':
            textile(m,p+Z*.011,w,d)
            table(m,p+Z*.022,.98,2.226,.593,'OldLacquer')
            for j in (-1,1):
                food(m,top+Y*j*.613+Z*.007,j>0)
                for s in (-1.,1.):cup(m,top+Y*j*.818+X*s*.359+Z*.007,.083,'Jade')
            vase(m,top,.37,'Celadon')
        if name=='Grill':
            # A brazier with a narrow frame for a row of skewers.
            m.lathe('Iron',p,[(0,.33),(.111,.33),(.607,.245),(.792,.39),(.895,.39),(.887,.367),(.837,.013)],14)
            for n in range(11):
                m.melon(('Cinnabar','Lamp','Iron')[n%3],p+Z*.847+X*.292*cos(n*2.4)+Y*.292*sin(n*2.4),.072,.063,.059)
            for j in (-1.,1.):
                a=p+Y*j*.408
                m.rod('Iron',a,a+Z*1.345,.021)
                m.rod('Iron',a+Z*.996-X*.324,a+Z*.996+X*.338,.023)
            for j in range(6):
                a=p+Z*1.044+X*(j-2.5)*.118
                m.rod('Iron',a-Y*.487,a+Y*.492,.011,5)
                for t in arc(-.219,.219,5):m.box('Peach' if j%3 else 'Russet',a+Y*t,(.087,.074,.081),j*19)
        if name=='Flour':
            shelving(m,p,d,w,h,2,2)
            for i in range(2):
                for j in range(2):
                    a=p+Y*(.5-j)*.91+Z*(.109+i*(h-.111)*.5)
                    for l in (-1.,1.):
                        vase(m,a+Y*l*.196,.397+.064*i,'Jade' if i else 'Sealed')
            for j in (-1.,1.):
                vase(m,top+Y*j*.497,.459,'Glaze')
                stems(m,top+Y*j*.497+Z*.45,.613)
    for u,v in stools(k):
        stool(m,(u,v,0. if u>5. else f+.019 if u<-1. else f),.212,'Madder' if k==BAKE else 'Woad')

def author():
    kits=[]
    for k in PLOTS:
        shell=FittedKit(k)
        ware=FittedKit(k+'Service')
        enclosure(k,shell)
        service(ware,k)
        kits.extend([shell,ware])
    return kits
