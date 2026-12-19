"""Apothecary tools, tied packets, orange rinds and washing pods."""
from trades import *
from bian_press import bind

def bottles(m,x,y,count=3):
    for j in range(count):
        t=y+j*.207
        h=DECK+.143+.016*sin(6.781*j)
        m.lathe('Celadon' if j%2 else 'Glaze',(x,t,DECK),
                [(0,.059),(.028,.071),(.096,.076),(h-DECK-.023,.064),(h-DECK,.039)],13)
        m.post('Oak',x,t,h-.006,.043,.034,9,.045)
        m.box('Cream',(x+.072,t,DECK+.077),(.008,.079,.078))
        m.box('Vermilion',(x+.077,t-.017,DECK+.061),(.003,.029,.024))

def packet(m,x,y,z):
    m.box('Hemp',(x,y,z+.036),(.19,.238,.069))
    for t in [1,-1]:m.box('Cream',(x,y+t*.059,z+.072),(.187,.111,.005))
    m.box('Timber',(x,y,z+.039),(.014,.24,.077))
    m.box('Oak',(x,y,z+.039),(.195,.01,.076))
    m.box('Vermilion',(x+.023,y+.063,z+.076),(.077,.09,.003))
    m.melon('Timber',(x,y,z+.082),.013,.014,.013)
    return z+.076

def mortar(m,x,y):
    m.lathe('Stone',(x,y,DECK),[(0,.082),(.018,.103),(.1,.141),(.184,.146),(.203,.148),
                                (.203,.117),(.096,.089),(.061,.018)],16)
    m.rod('Grey',(x-.049,y+.011,DECK+.074),(x+.17,y+.089,DECK+.382),.046,9,.031)

@pitch(33)
def pods(m):
    for i in [-1,1]:
        z=tray(m,.061,.692*i,.323,.113,ratio=1.52)
        for j in range(23):
            y=.692*i+(j%9-4)*.074+.031*sin(j)
            h=z+.029+.041*(j//9)
            m.pipe(['Bark','Timber','Charred'][j%3],[
                (.067+.439*(k/9.-.5),y+.031*sin(k*.681+.7*j),h+.014*cos(k*.8+2*j)) for k in range(10)],
                [.006]+[.021+.009*(k%2) for k in range(8)]+[.005],6)
    mortar(m,-.057,-.008)
    folded(m,.379,.112,.216,.402,['Cream','Cloud','Celadon','BambooWhite'])

@pitch(97)
def pulse(m):
    bind(m,.023,-.921,DECK,4)
    bind(m,.077,-.674,DECK,3)
    bottles(m,.053,.592,4)
    z=slab(m,.055,-.006,.573,.817,'Timber')
    m.box('Jade',(.041,-.018,z+.052),(.194,.371,.112))
    for s in [-1,1]:
        m.melon('Celadon',(.041,-.018+s*.186,z+.052),.097,.03,.057,10)
        m.box('Burnished',(.041,-.018+s*.153,z+.054),(.198,.016,.114))
    pitcher(m,-.067,-1.169,DECK,.713,'Celadon')
    bowl(m,.279,-.886,.11,soup='Tea')
    for y in [.721,1.024]:
        packet(m,.339,y,DECK)
    m.rod('Bamboo',(.261,-.389,z+.012),(.264,.186,z+.012),.013)

@pitch(98)
def peel(m):
    mortar(m,-.151,.785)
    bottles(m,-.242,-1.063,4)
    for j in range(3):packet(m,.178,.617+.267*j,DECK)
    z=tray(m,.133,-.635,.285,.077,ratio=1.466)
    for i in range(32):
        a=tau*.382*i
        r=.209*sqrt((i+.5)/32)
        x,y=.133+r*cos(a),-.635+r*1.426*sin(a)
        t=z+.024+.016*cos(9*a)+.011*(i%2)
        for k,shade in [(0,'Cinnabar' if i%3==0 else 'Orange'),(1,'Cream')]:
            m.patch(shade,[[(x+q*.026,y+(.057-.006*k)*cos(o),t+.041*(1.-sin(o))+.004*k)
                    for o in arc(-.293,2.91,6)] for q in (-1.,1.)],True,bool(k))
    z=slab(m,.042,.108,.731,.463,'Oak')
    for x in [.047,.231,-.134]:
        m.box('Cloud',(x,.093,z+.006),(.164,.267,.01),-2)
    shears(m,.091,.079,z+.011)
    m.melon('Vermilion',(-.214,.061,z+.046),.036,.039,.049)
