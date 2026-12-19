"""Printer's stall with a garnished pearwood block and palm-fibre burnisher.
Same measured trestle as the collision stall. +X points toward the seller."""
from bian_shops import stall
from bian_mesh import *
from bian_goods import lamp

def paper(m,x,y,z,w,d,n,key='Cloud',a=0.):
    for i in range(n):
        m.box(key if i%3 else 'Cream',
              (x+.001*sin(i),y+.0013*cos(i*3),z+.00165+i*.0031),(d,w,.003),
              a+.016*cos(i*3+1))
    return z+.0031*n

def bind(m,x,y,z,n=1):
    for i in range(n):
        dye=['Woad','Charred','Indigo','Green'][i%4]
        m.box(dye,(x,y,z+.004),(.248,.146,.008))
        m.box('Cloud',(x,y,z+.019),(.241,.142,.024))
        m.box(dye,(x,y,z+.034),(.248,.146,.006))
        m.box('Cream',(x+.033,y-.033,z+.0375),(.106,.033,.001))
        m.box('Vermilion',(x-.052,y-.034,z+.0375),(.021,.019,.001))
        for v in (.043,.055):m.rod('Paper',(x-.118,y+v,z+.038),(x+.118,y+v,z+.038),.0018,6)
        for u in [-.102,-.048,.046,.103]:
            m.pipe('Cream',[(x+u,y+.043,z+.038),(x+u,y+.075,z+.038),(x+u,y+.075,z-.0003),(x+u,y+.049,z-.0003)],.0015,6)
        z+=.039
        x+=.008*sin(i+1)
        y+=.0021
    return z

def brush(m,tip,heel,size=1.):
    a,b=V(tip),V(heel)
    axis=lambda t:a.lerp(b,t)
    m.rod('Bamboo',axis(.207),b,.0054*size,9)
    m.rod('Charred',axis(.183),axis(.286),.007*size,10)
    m.rod('Brass',axis(.267),axis(.284),.0075*size,10)
    m.rod('Cream',axis(.088),axis(.199),.0081*size,9,.0069*size)
    m.rod('ReedChar',axis(.0),axis(.096),.0007*size,8,.0081*size)
    m.rod('Charred',axis(.961),b,.0061*size,8)

def tools(m,x,y,z):
    m.lathe('DeepCeladon',(x,y,z),[(0,.036),(.007,.039),(.008,.046),(.121,.05),(.128,.051),(.13,.046),(.126,.043),(.029,.043)],18)
    for a in arc(0,tau,7)[:-1]:
        brush(m,(x+.015*cos(a),y+.015*sin(a),z+.035),
              (x+.077*cos(a),y+.071*sin(a),z+.271+.031*sin(4.*a+.3)))
    m.ring('Celadon',(x,y,z+.119),.05,.002,19)
    m.ring('Brass',(x,y,z+.031),.047,.002,19)

def well(m,x,y,z):
    m.lathe('ReedChar',(x,y,z),[(0,.078),(.008,.094),(.026,.098),(.031,.09),(.031,.08),(.023,.078),(.014,.02)],28,.816)
    m.lathe('InkPaper',(x,y,z),[(.02,.078),(.023,.078),(.023,0)],24,.816)
    m.ring('Charred',(x,y,z+.01),.079,.002,18)
    m.box('Charred',(x+.016,y-.121,z+.012),(.135,.031,.024),-.16)
    for i in range(3):m.box('Brass',(x-.006+i*.019,y-.121-.003*i,z+.0245),(.011,.011,.001),-.16)

def scroll(m,x,y,z,tint,angle=0):
    a=V((x,y,z+.024))
    b=V((cos(angle),sin(angle),0))
    def rod(c,r,l):m.rod(c,a-b*l,a+b*l,r,16)
    rod('Charred',.011,.202);rod('Oak',.014,.194);rod(tint,.024,.163)
    for s in (-1,1):
        for k in [0.,.005,.01]:m.ring('Cream',a+s*(.147+k)*b,.024,.0012,14,b)
    m.ring('Madder',a,.024,.0026,18,b)
    m.ring('Madder',a+.006*b,.024,.0026,18,b)
    m.cord('Madder',a+.023*Z,a+.012*Z+V((.012,.031,0)),.002,.002,6)

def stock(m):
    z=.8665
    m.part='Register'
    # Edge of the sheet x=17.84 to 18.10, centre 17.97. The approach
    # is kept open. Spare prints are tied down beneath the paperweight.
    m.box('Timber',(-.321,0,z+.009),(.529,1.162,.018))
    m.box('Deck',(-.321,0,z+.019),(.519,1.152,.004))
    for s in (-1,1):
        m.box('Oak',(-.322,.565*s,z+.021),(.524,.02,.011))
        for x in (-.54,-.126):
            m.post('Brass',x,.565*s,z+.026,.002,.0043,8)
    m.part='Pearwood'
    m.box('Charred',(-.43,0,.904),(.289,.421,.032))
    m.box('Timber',(-.43,0,.9228),(.282,.412,.0056))
    for s in [-1,1]:
        for x in (-.541,-.319):
            m.box('Bamboo',(x,s*.206,.913),(.027,.012,.012))
            m.box('Brass',(x,s*.206,.919),(.009,.014,.002))
    m.part='Paper'
    level=paper(m,-.307,-.391,z+.021,.258,.389,9)
    m.box('Celadon',(-.211,-.382,level+.014),(.045,.209,.028),-.043)
    for s in (-1,1):
        m.ring('DeepCeladon',(-.211+.003*s,-.382+.076*s,level+.014),.022,.004,12,V((0,1,0)))
    m.part='Ink'
    well(m,-.207,.372,z+.021)
    tools(m,-.209,.509,z+.021)
    for y in [.643,.737]:
        brush(m,(-.419,y,z+.017),(-.071,y-.023,z+.015),1.25)
    for x in (-.383,-.147):
        m.box('Oak',(x,.696,z+.005),(.021,.239,.01))
    m.part='Thread'
    bind(m,.064,-.317,z,4)
    bind(m,.043,-.557,z,2)
    bind(m,.072,.651,z,6)
    for i in range(9):
        scroll(m,-.149,-.676-.052*i,z,['Cream','Cloud','Indigo'][i%3],.009*cos(i*5))
    for i in range(4):
        scroll(m,-.167,-.701-.052*i,z+.043,'Paper')
    for j in range(3):
        m.box('Oak',(.007,.992,z+.017+.036*j),(.323,.39,.034))
        m.box('Bamboo',(-.154,.98,z+.017+.036*j),(.003,.138,.016))
    m.part='Paperweights'
    for dx,dy,n,shade in [(-.101,.231,.064,'Woad'),(-.193,.163,.086,'DeepCeladon'),(-.129,.131,.048,'Vermilion')]:
        m.box(shade,(dx,dy,z+.5*n),(.039,.039,n))
        m.box('Madder',(dx,dy,z+.005),(.04,.04,.01))
        m.melon('Brass',(dx,dy,z+n+.005),.014,.013,.009,8)
    for i,tint in enumerate(['Paper','Cream','Cloud']):
        x,y=.18,-1.19+i*.123
        m.post(tint,x,y,z,.451+.056*i,.061,18)
        m.post('Oak',x,y,z,.489+.056*i,.017,10)
        for r in [.256,.253,.244]:m.ring('Madder',(x,y,z+r),.062,.003,15)
    # A close task light under the roof. Keep the low camera lane clear.
    m.part='Light'
    m.rod('Timber',(.302,-1.316,2.586),(.302,-.857,2.586),.014,7)
    lamp(m,.302,-.951,1.991,.568,'Amber',True,.298)


def burnisher():
    m=Kit('PalmRubber')
    m.part='Palm fibres'
    # Brushed with the long edge across the paper, tip running on its
    # underside. All dimensions local to the centre of the sole.
    for j in range(15):
        x=(j-7)*.0068
        h=.023+.0015*sin(9*j)
        m.box('Straw' if j%4 else 'Bamboo',(x,0,.5*h),(.0069,.058-.00016*abs(j-7),h))
    m.box('Bark',(0,0,.026),(.097,.054,.013))
    m.box('Oak',(0,0,.035),(.089,.043,.01))
    m.melon('Timber',(0,0,.039),.043,.0198,.009,14,5)
    m.part='Hand wound'
    for centre in (-.031,.031):
        for i in range(5):
            x=centre+.0014*(i-2)
            m.pipe('Madder' if i!=2 else 'GoldCord',[(x,-.0293,.014),(x,-.027,.032),(x,-.015,.043),(x,0,.045),(x,.015,.043),(x,.027,.032),(x,.0293,.014)],.00092,6)
        for s in (-1,1):
            m.box('Madder',(centre,s*.029,.011),(.008,.002,.012))
    return m


def author():
    shop=stall(3,custom=True)
    shop.name='PearwoodShop'
    stock(shop)
    yield shop
    yield burnisher()
