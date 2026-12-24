"""Three working shops in the old gate buildings and the school street.
Only the ground floor changes. All upper galleries retain their route marks.
"""
from bian_mesh import *
from bian_shops import shop
from bian_studio import vase,lamp,cup,tassel
from bian_precincts import book,candle,lantern
from bian_fixtures import glyph,stool,scroll,stack,rolls,leaves
from bian_goods import pitcher,bundle,cask,weave,crate,fruit
from orchards import ROOMS
from math import ceil

def words(m,p,phrase,size,tint='Hemp',u=-Y,v=Z,vertical=False):
    p=V(p)
    for j,c in enumerate(phrase):
        if c!=' ':glyph(m,c,p+(j-(len(phrase)-1)/2)*size*1.106*(-v if vertical else u),u,v,size,tint)
def board(m,p,phrase,width,high,wood='Charred',tint='WovenGold',u=-Y):
    p=V(p);n=Z.cross(u)
    m.beam(wood,p-u*width*.5,p+u*width*.5,.088,high)
    for d in [-1,1]:
        q=p+n*.05+Z*d*(high*.5-.058)
        m.beam('Brass',q-u*(width*.5-.042),q+u*(width*.5-.042),.019,.018)
        r=p+n*.05+u*d*(width*.5-.052)
        m.beam('Brass',r-X*.0001-Z*(high*.5-.058),r+Z*(high*.5-.058),.02,.018,n)
        m.melon('WovenGold',r,.025,.021,.043)
    words(m,p+n*.054,phrase,min(.709*high,.835*width/len(phrase)),tint,u)

def table(m,p,d,w,h,wood='Elm',apron='OldLacquer'):
    x,y,z=p
    for i in (-1,1):
        for j in (-1,1):
            m.box(wood,(x+i*(d/2-.068),y+j*(w/2-.068),z+h*.47),(.083,.083,h*.94))
            m.box('Burnished',(x+i*(d/2-.068),y+j*(w/2-.068),z+.04),(.09,.09,.062))
        m.box(wood,(x+i*(d/2-.067),y,z+.139),(.056,w-.13,.044))
        m.box(wood,(x,y+i*(w/2-.064),z+h-.219),(d-.115,.053,.043))
    m.box(apron,(x,y,z+h-.12),(d-.049,w-.052,.134))
    m.box(wood,(x,y,z+h-.038),(d,w,.075))
    for j in (-1,1):
        m.box('Brass',(x+d*.5-.015,y,z+h-.117+j*.034),(.026,w-.075,.009))
def shelving(m,p,d,w,h,ny,nz,wood='Elm'):
    x,y,z=p
    m.box('Charred',(x-.48*d,y,z+h*.5),(.05,w,h))
    for k in range(ny+1):
        m.box(wood,(x,y+w*(k/ny-.5),z+h*.5),(d,.055,h))
    for i in range(nz+1):
        m.box(wood,(x,y,z+.076+(h-.111)*i/nz),(d,w,.066))
def stems(m,p,k=1.,tint='Willow'):
    x,y,z=p
    for i in range(7):
        v=V((cos(i*2.4),sin(i*2.4),0))
        b=V(p);e=b+v*m.rng.uniform(.12,.38)*k+Z*m.rng.uniform(.27,.67)*k
        m.rod('Bamboo',b,e,.008*k,5,.003*k)
        for n in range(4):
            q=b.lerp(e,.46+n*.18);r=(v+Z.cross(v)*(.91-1.82*(n%2))).normalized()
            points=[q,q+r*.07*k+v*.027*k+Z*.049*k,q+r*.198*k+Z*.066*k,q+r*.079*k-v*.04*k+Z*.054*k]
            m.face(tint,m.ids(points));m.face(tint,m.ids(points[::-1]))
        if i%2:m.melon('Bud',e,.026*k,.021*k,.032*k,6,4)
def matwork(m,c,w,h,u=-Y,bg='Woad',text=None):
    p=V(c);n=Z.cross(u)
    m.beam(bg,p-u*w*.5,p+u*w*.5,.031,h)
    for i in range(7):
        a=p+u*((i-3)*w/7.)
        m.beam('Straw',a-Z*h*.5,a+Z*h*.5,.019,.045,n)
    for s in (-1,1):
        m.rod('Charred',p+u*w*s*.5-Z*h*.5,p+u*w*s*.5+Z*h*.5,.043,8)
        for sign in (-1,1):
            a=p+Z*(.457*h*s+.013*sign)
            m.beam('Elm',a-u*w*.5,a+u*w*.5,.055,.018)
    if text:words(m,p+n*.039,text,min(.25,h/(len(text)+1)),'Cream',u,Z,True)
def meal(m,c,angle=0,r=.114,noodles=False):
    x,y,z=c
    cup(m,c,r,'Porcelain','Tea')
    for j in range(3):
        point=(x+(j-1)*r*.37,y+r*.21,z+r*.8)
        m.melon(('Pear','Jade','RustTower')[j],point,r*.21,r*.15,r*.106,7,3)
    if noodles:
        for k in range(5):
            m.pipe('Hemp',[V(c)+V((cos(a+.45*k)*r*(.64-k*.055),sin(a)*r*.44+(k-2)*r*.14,.86*r+r*.04*sin(4*a))) for a in arc(0,tau,13)],.005,4)
    side=V((cos(angle),sin(angle),0));far=Z.cross(side)
    for i in (-1,1):
        s=V(c)+side*(r+.044+i*.009)
        m.rod('Bamboo',s-far*.137+Z*.016,s+far*.13+Z*.009,.007,6,.0034)

def inn(m,key,p,d,w,h):
    x,y,z=p;top=z+h
    if key=='RoundTable':
        m.lathe('Elm',p,[(0,.316),(.053,.369),(.113,.27),(.232,.133),(.571,.113),(.665,.39)],20)
        m.post('OldLacquer',x,y,top-.119,.11,d*.466,36)
        m.post('Elm',x,y,top-.074,.074,d*.5,40)
        m.ring('Brass',(x,y,top-.019),d*.498,.01,40)
        for j in range(3):
            th=tau*j/3+(.76 if y<0 else -.76)
            meal(m,(x+.396*cos(th),y+.396*sin(th),top),th+pi/2)
            stool(m,(x+.937*cos(th),y+.937*sin(th),z),.246,'Reserve')
        pitcher(m,x-.03,y,top,.941,'Celadon',2)
        cup(m,(x+.166,y-.094,top),.075,'Hare')
    elif key=='WineBar':
        table(m,p,d,w,h)
        m.box('OldLacquer',(x+.28,y,z+.451),(.097,w-.221,.822))
        for j in range(5):
            u=y+(j-2)*.542
            m.box('Elm',(x+.336,u,z+.461),(.047,.458,.654))
            m.melon('Brass',(x+.365,u,z+.666),.02,.026,.029)
            if j<3:pitcher(m,x-.09,u,top,1.342-j*.23,'Celadon',2)
        book(m,x,y+.844,top+.003,11.,.888,True)
        candle(m,(x-.11,y+1.429,top),1.46)
    elif key in ('JarStore','Cabinet'):
        shelving(m,p,d,w,h,3,3)
        for i in range(3):
            for j in range(8):
                r=.255+m.rng.random()*.159
                vase(m,(x+.018,y+(j-3.5)*w/8.7,z+.11+i*(h-.111)/3),r,('Hare','Jade','Glaze','Celadon')[j%4],not j%4)
    elif key=='Screen':
        matwork(m,(x,y,z+h/2),w,h,-Y,'Madder','春风入座')
    elif key=='FamilyTable':
        table(m,p,d,w,h)
        for i in (-1,1):
            for j in (-1,1):
                meal(m,(x+i*.442,y+j*.568,top))
                stool(m,(x+i*.92,y+j*.55,z),.228)
        weave(m,x,y,top,.74,False)
        for j in range(6):fruit(m,x+.124*cos(j),y+.117*sin(j),top+.257,'Orange',1.16)
        lamp(m,(x,y+1,top),.71)
    else:
        table(m,p,d,w,h)
        vase(m,(x,y,top),.613,'Celadon')
        stems(m,(x,y,top+.543))
        for dy in (-.51,.51):cup(m,(x,y+dy,top),.143,'Hare')

def kitchen(m,key,p,d,w,h):
    x,y,z=p;top=z+h
    if key=='Stove':
        m.box('Brick',(x,y,z+h*.5),(d,w,h))
        m.box('Grey',(x,y,top-.058),(d+.06,w+.053,.116))
        for j in (-1,1):
            v=y+j*.529
            m.box('Charred',(x+.644,v,z+.323),(.062,.551,.473))
            for k in range(5):
                m.rod('Bark',(x+.51,v+.087*(k-2),z+.198),(x+.848,v+.093*(k-2),z+.146),.05)
                m.melon('Amber',(x+.676,v+.089*(k-2),z+.224),.056,.045,.069+.1*(k%2),6,4)
            m.lathe('Iron',(x,v,top),[(0,.218),(.09,.318),(.28,.453),(.285,.404),(.137,.263)],20)
            if j==1:
                m.melon('Tea',(x,v,top+.22),.387,.387,.037,22,4)
                m.rod('Elm',(x,v,top+.22),(x+.492,v+.32,top+.629),.021)
            else:
                for i in range(3):
                    m.post('Bamboo',x,v,top+.256+i*.151,.145,.382,24)
                    for t in (-1,1):m.ring('Straw',(x,v,top+.333+i*.151+t*.048),.378,.009,24)
                for k in range(8):m.melon('Hemp',(x+.237*cos(k*.785),v+.241*sin(k*.785),top+.704),.093,.091,.073,10,5)
        m.box('Charred',(x-.263,y,3.164),(1.04,2.55,.484))
        for j in range(13):
            m.box('Elm',(x+.266,y+(j-6)*.19,3.182),(.067,.06,.391))
    elif key=='Knead':
        table(m,p,d,w,h)
        m.melon('Cream',(x,y,top+.042),.362,.432,.056,24,5)
        m.rod('Bamboo',(x-.45,y-.43,top+.095),(x+.383,y-.327,top+.124),.048,12)
        for i in range(12):
            m.rod('Hemp',(x+.083,y+.46+.022*i,top+.009),(x+.527,y+.493+.022*i,top+.009),.008,5)
    elif key=='NoodleTree':
        for j in (-1,1):
            m.post('Bamboo',x,y+j*1.08,z,2.03,.04)
            m.box('Oak',(x,y+j*1.08,z+.053),(.52,.132,.106))
        m.rod('Bamboo',(x,y-1.124,top),(x,y+1.124,top),.029)
        for k in range(58):
            v=y-.949+.033*k
            if k%15>11:continue
            dz=.712+m.rng.random()*.187
            m.pipe('Hemp',[(x-.051,v,top-dz),(x-.041,v,top),(x,v,top+.042),(x+.042,v,top),(x+.049,v,top-.794)],.009,5)
    elif key=='NoodleShelf':
        shelving(m,p,d,w,h,4,3,'Oak')
        for i in range(3):
            for j in range(8):
                a=(x,y+(j-3.5)*.503,z+.108+(h-.111)*i/3)
                if j%3:vase(m,a,.293+.02*j,'Celadon' if i==1 else 'Hare')
                else:
                    for b in range(4):cup(m,V(a)+Z*.053*b,.159,'Porcelain',None)
    elif key=='Flour':
        for i in (-1,1):
            cask(m,x,y+.438*i,z,1.16)
            m.melon('Cream',(x,y+.438*i,z+.882),.36,.36,.078)
    else:
        table(m,p,d,w,h)
        if key=='Dining':
            for j in (-1,1):
                m.box('Elm',(x,y+j*.756,z+.468),(1.26,.307,.083))
                for ix in (-1,1):
                    m.box('Timber',(x+.525*ix,y+j*.756,z+.228),(.12,.245,.456))
                    if ix*j==1:meal(m,(x+.217*ix,y+j*.127,top),0,.137,True)
        else:
            for j in range(6):
                v=x-1.89+j*.75
                if j%2:stool(m,(v,y-.74,z),.215,'Straw')
                if j==2:
                    vase(m,(v,y,top),.273,'Hare')
                    for t in range(13):
                        m.rod('Bamboo',(v,y,top+.129),(v+.08*cos(t),y+.07*sin(t),top+.416+m.rng.random()*.068),.009,6)
                else:meal(m,(v,y,top),.4,.132,True)

def pharmacy(m,key,p,d,w,h):
    x,y,z=p;top=z+h
    if key=='Drawers':
        # Each drawer has a lip, inset paper label and a ring casting a shadow.
        m.box('Timber',(x,y,z+.5*h),(d,w,h))
        names='陈皮甘草枳实茯苓芍药山楂桔梗生姜大枣丹参瓜蒌防风白芷山药乌梅桂枝红花青皮苏叶山茱'
        for j in range(14):
            v=y+(j-6.5)*.511
            for i in range(8):
                b=z+.234+i*.346
                c=x+d*.5+(m.rng.choice([.074,.062,.091,.076,.069,.075,.091,.228]))
                m.box('Elm' if j%3 else 'Oak',((c+x)*.5,v,b),(c-x,.487,.316))
                m.box('OldLacquer',(c,v,b),(.026,.423,.251))
                if i in (2,5):
                    m.box('Hemp',(c+.018,v,b+.047),(.013,.234,.112))
                    n=2*((2*j+(i==5))%int(len(names)/2))
                    words(m,(c+.029,v,b+.047),names[n:n+2],.094,'Ink')
                m.rod('Brass',(c,v,b-.033),(c+.044,v,b-.033),.026,8)
                m.ring('Brass',(c+.044,v,b-.077),.039,.008,10,X)
        for v in (-2.41,0,2.41):
            lantern(m,(x+.871,v,3.394),.629,.647)
    elif key=='Register':
        table(m,p,d,w,h,'Oak')
        m.box('Elm',(x+.323,y,z+.505),(.18,w-.115,.94))
        for i in range(8):
            m.box('OldLacquer',(x+.425,y+(i-3.5)*.554,z+.475),(.041,.451,.704))
        # Hand balance, tied prescriptions and boats of brown paper.
        v=y-.294
        m.post('Elm',x,v,top,.729,.044)
        m.rod('Brass',(x,v-.529,top+.724),(x,v+.521,top+.687),.02)
        for i in (-1,1):
            loc=V((x,v+i*.488,top+.241-.018*i))
            cup(m,loc,.212,'Brass',None)
            for j in (0.,2.094,4.189):
                m.rod('Cord',loc+Z*.46,loc+V((cos(j)*.201,sin(j)*.201,.172)),.005,5)
        for i in range(7):
            m.box('Hemp' if i%3 else 'DrySilk',(x+.037,y+1.04+.37*(i//3),top+.076+.134*(i%3)),(.363,.316,.143),i*3.)
            m.box('Cord',(x+.028,y+1.04+.37*(i//3),top+.146+.134*(i%3)),(.385,.027,.014))
        book(m,x,y-1.695,top+.006,4.,.92,True)
        candle(m,(x+.17,y-2.11,top),.87)
    elif key=='Pulse':
        table(m,p,d,w,h)
        m.melon('Reserve',(x,y-.37,top+.054),.265,.121,.077,16,6)
        book(m,x,y+.08,top+.013,10.,1.,False)
        cup(m,(x-.315,y+.447,top),.113,'Celadon')
        for s in (-1,1):stool(m,(x+s*.834,y,z),.243,'DrySilk')
    elif key=='Apothecary':
        m.box('Elm',(x,y-.261,z+h/2),(d,.074,h))
        for i in range(4):
            m.box('Oak',(x+(i-1.5)*1.554,y,z+h*.5),(.071,w,h))
        for i in range(5):
            b=z+.071+i*.612
            m.box('Elm',(x,y,b),(d,w,.078))
            if i==4:continue
            for j in range(12):
                a=(x+(j-5.5)*.383,y+.018,b+.041)
                a1=.339+m.rng.random()*.191
                vase(m,a,a1,('Hare','Hare','Celadon','Jade','Hemp')[j%5])
                m.post('Bark',a[0],a[1],a[2]+a1,.033,.082,8)
    elif key=='Screen':
        matwork(m,(x,y,z+h/2),w,h,-Y,'Reserve','望闻问切')
    elif key=='Herbs':
        weave(m,x,y,z,1.,True)
        for i in range(5):stems(m,(x+.143*cos(i),y+.13*sin(i),z+.258),.768,'Verdure')
    else:
        m.lathe('Grey',p,[(0,.308),(.167,.347),(.712,.326),(.853,.401),(.919,.386),(.922,.275),(.727,.201)],18)
        m.rod('Elm',(x,y,z+.73),(x-.343,y+.026,top+.502),.075,14,.04)

SHOPS={'BambooInn':('汴梁酒家',4,inn,'酒','新酿今朝熟','客来且尽杯'),
       'WheatKitchen':('麦香汤饼',2,kitchen,'面','细切银丝面','慢熬一锅汤'),
       'Dispensary':('济生药铺',4,pharmacy,'药','宁可架上药生尘','但愿世间人无病')}

def author():
    for name,(title,k,fn,sign,first,second) in SHOPS.items():
        m=shop(k,2,enter=True);m.name=name
        m.part='Floorboards'
        for j in range(31):
            y=(j-15)*.254
            m.box('Deck' if j%3 else 'Elm',(-.306,y,.325),(7.44,.25,.041))
        # Suspended tie beams, paper lamps and a side entrance pennant.
        m.part='Fittings'
        for u in (-3.67,-1.408,.812,2.82):
            m.box('Timber',(u,0.,3.303),(.197,8.209,.173))
            for j in (-1,1):
                m.box('Oak',(u,j*3.904,1.854),(.168,.168,3.081))
                m.beam('Elm',(u,j*3.868,2.887),(u,j*3.458,3.28),.136)
        for u,v in [(.812,2.51),(.812,-2.33),(-1.408,0),(-3.67,2.32)]:
            if fn==pharmacy and u<0:continue
            if fn==kitchen and u<-3:continue
            lantern(m,(u,v,3.228),.571,.618,'Paper')
        board(m,(4.238,0.,3.033),title,3.094,.77)
        m.beam('Elm',(3.647,2.265,3.374),(5.54,2.265,3.374),.087)
        for i,u in enumerate((-Y,Y)):
            if not i:m.box('Madder',(5.07,2.265,2.575),(.791,.04,1.559))
            words(m,(5.07,2.265+(.031 if i==0 else -.031),2.61),sign,.647,'Hemp',X if i==0 else -X)
        for j in (-1,1):
            m.box('Brass',(5.07,2.265,2.572+.759*j),(.81,.058,.037))
            m.box('Oak',(4.21,2.752*j,1.581),(.054,.443,2.023))
            words(m,(4.239,2.752*j,1.578),first if j<0 else second,.214,'Hemp',-Y,Z,True)
        for item,u,v,d,w,h in ROOMS[name]:
            m.part=item
            fn(m,item,(u,v,.346),d,w,h)
        yield m
