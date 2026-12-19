"""Street kitchens, made from the spoken menu of each keeper."""
from trades import *

@pitch(2)
def ginger(m):
    z=stockpot(m,.045,-.648,'Ochre')
    for i in range(7):
        a=i*2.39996
        m.melon('Cream',(.045+.126*cos(a),-.648+.123*sin(a),z),.037,.024,.007,7)
    lid(m,-.005,-1.115,DECK,.196,'Brick')
    cups(m,.097,-.189,5)
    p=tray(m,.002,1.01,.218)
    for t in range(5):
        a=(t-2)*.062
        for j in range(4):
            m.melon('Bamboo' if (t+j)%2 else 'Ochre',
                ((j-1.5)*.057,1.01+a+.025*sin(j*2+t),p+.041+.022*sin(t+j)),.062,.044,.036)
    m.rod('Bamboo',(-.181,.017,DECK+.013),(-.177,.73,DECK+.013),.012,7)

@pitch(6)
def pastry(m):
    x,y=.007,.837
    for i in range(3):
        z=DECK+.065*i
        m.lathe('Bamboo' if i%2 else 'Straw',(x,y,z),
              [(0,.249),(.058,.255),(.068,.251),(.068,.238),(.042,.231)],15,smooth=False)
        m.ring('Oak',(x,y,z+.016),.252,.007)
    m.post('Bamboo',x,y,z+.02,.022,.239,14)
    def batch(x,y,z):
        for i in range(8):
            t=i*tau/7
            u,v=(x,y) if i==7 else (x+.154*cos(t),y+.154*sin(t))
            m.lathe('Cream',(u,v,z),[(0,.05),(.013,.062),(.044,.063),(.05,.055)],9)
            m.melon('Ochre' if i%2 else 'Orange',(u,v,z+.048),.058,.058,.014,9)
            for k in range(3):
                a=i+k*2.094
                m.melon('BambooWhite',(u+cos(a)*.019,v+sin(a)*.019,z+.061),.004,.008,.002,5,3)
    batch(x,y,z+.041)
    for y in [-.388,.224]:
        top=tray(m,.07,y,.276,.062,key='Oak')
        m.box('Cloud',(.07,y,top+.001),(.376,.359,.002),12)
        batch(.07,y,top+.003)
    lid(m,.143,-.951,DECK,.24,'Straw')
    for k in range(7):
        m.box('Cream' if k%2 else 'Cloud',(-.26,-.904,DECK+.002+.004*k),(.229,.362,.004),-8+2*k)

@pitch(16)
def curd(m):
    x,y=.023,.799
    stockpot(m,x,y,'Cloud')
    m.post('Bamboo',x,y,DECK+.061,.165,.247,18)
    for i in (0,1):m.ring('Timber',(x,y,DECK+.078+.128*i),.245,.009,18)
    z=slab(m,.014,-.022,.618,.821)
    for i in range(4):
        for j in range(5):
            if i==3 and j>2:continue
            m.box('BambooWhite' if (i+j)%4 else 'Cloud',
                (.014+(i-1.5)*.141,-.022+(j-2)*.143,z+.043),(.133,.138,.086),(-1)**j*.7)
    m.rod('Iron',(.259,.14,z+.011),(.259,.327,z+.011),.009)
    cups(m,.129,-1.113,3)
    pitcher(m,-.163,-.803,DECK,.743,'Tea',2)

@pitch(9)
def slice_pears(m):
    for x,y,s in [(.093,-.645,1.084),(.096,.82,1.019),(-.188,1.108,.634)]:fruit(m,x,y,DECK,'Pear',s)
    z=slab(m,.071,.061,.55,.639)
    for j in range(3):
        for k in [-1,1]:
            x,y=.182,.051+(j-1)*.169
            m.melon('Pear',(x+k*.063,y,z+.047),.054,.066,.057)
            m.melon('BambooWhite',(x+k*.063,y,z+.083),.047,.057,.024)
            m.melon('Tea',(x+k*.059,y,z+.106),.005,.012,.006)
    m.box('Iron',(-.124,.112,z+.006),(.074,.244,.011),-6)
    m.rod('Oak',(-.129,.001,z+.015),(-.143,-.153,z+.015),.018,8)
    m.box('Cream',(.079,-1.145,DECK+.013),(.464,.256,.026),1)
    m.post('Stone',.089,-1.128,DECK+.026,.033,.057,11)

@pitch(52)
def noodles(m):
    x,y=.035,.848
    stockpot(m,x,y,'Ochre')
    z=slab(m,.026,-.044,.718,1.112)
    for side in [-1,1]:
        n=12 if side==1 else 25
        for j in range(n):
            def pt(i):
                return (.27-.092*i+.019*sin(j*.872+i),
                        -.058+side*(.033+j*.398/n+.009*sin(i*1.8+j*.25)),
                        z+.008+.004*cos(i*3+j*.64))
            if side>0:m.patch('Cream' if j%2 else 'Cloud',
                       [[V(pt(i))+Y*u for u in (-.014,.014)] for i in range(6)],True)
            else:m.pipe('Cream' if j%2 else 'Cloud',[pt(i) for i in range(6)],.0066,5)
    m.rod('Oak',(-.271,-.56,z+.037),(-.271,.426,z+.037),.018,9)
    m.rod('Bamboo',(-.271,-.414,z+.037),(-.271,.299,z+.037),.038,12)
    for i in range(3):
        m.melon('Cloud',(-.199,-.754-.181*i,DECK+.074),.138,.089,.084,12)
    for y in (-.82,-1.137):
        z=bowl(m,.163,y,.154,soup='Ochre')
        for j in range(5):
            m.pipe('Cream',[(.162+r*cos(t+j),y+r*sin(t+j),z+.016*sin(t*3+j))
                             for r,t in zip(arc(.012,.101,16),arc(0,tau,16))],.007)
        for j in range(7):
            m.ring('Green',(.218+.031*cos(2.39*j),y+.06*sin(j),z+.016),.009,.003,7)
    for i in [-1,1]:
        m.rod('Bamboo',(.023+i*.01,1.198,DECK+.006),(.302+i*.013,1.214,DECK+.006),.005,7,.008)

@pitch(57)
def persimmons(m):
    # Hanging rings of fruit at the two ends of the awning. Keep the
    # seller clear of the stock as she leans out from the middle.
    for x,y,s in [(0.,-.896,.981),(.075,-.313,.91),(.116,.217,.94),(.031,.859,1.13)]:
        fruit(m,x,y,DECK,'Orange' if y<0 else 'Peach',s)
    for y in [-.775,.992,1.199]:
        m.rod('Bamboo',(-.419,y,2.307),(-.123,y,2.261),.01,6)
        m.post('Cord',-.151,y,1.281,1.,.004,5)
        for j in range(8):
            z=1.318+j*.117
            m.melon('Orange' if j%3 else 'Cinnabar',(-.151,y,z),.07,.068,.052)
            m.post('Moss',-.151,y,z+.041,.018,.041,6,.026)

@pitch(53)
def vinegar(m):
    for j in range(5):
        y=(j-2)*.459
        s=1.113 if j%2 else 1.04
        pitcher(m,-.15,y,DECK,s,'Tea' if j%3 else 'Brick',2)
        m.box('Cream',(.043,y,DECK+.218),(.01,.125,.18))
        m.box('Vermilion',(.05,y-.027,DECK+.181),(.006,.048,.051))
        for i in range(3):
            m.box('ReedChar',(.051,y+.025-i*.028,DECK+.254),(.005,.009,.048+.011*sin(i*4)))
    for j in [-1,1]:
        pitcher(m,.267,.954*j,DECK,.884,'Celadon',0)
        pitcher(m,.278,.632*j,DECK,.673,'Glaze',0)
    for j in range(4):bowl(m,.232,(j-1.5)*.236,.106,key='Cloud',soup='Tea')
    m.melon('Bamboo',(.097,-.113,.902),.053,.055,.034)
    m.rod('Bamboo',(.095,-.103,.911),(.076,.311,.888),.013)

@pitch(32)
def prawns(m):
    # Curled tails are built around the wet wicker tray, not fish on sticks.
    weave(m,.082,-.942,DECK,1.096)
    weave(m,-.024,.891,DECK,.829,False)
    pitcher(m,.271,1.114,DECK,.757,'Glaze')
    z=tray(m,-.037,-.053,.328,.121,ratio=1.56)
    m.post('DeepCeladon',.081,.841,DECK+.347,.015,.124)
    m.lathe('Celadon',(-.037,-.053,z),[(.021,.255),(.034,.25)],18,1.545)
    for i in range(16):
        a=i*2.39996
        r=.202*sqrt((i+.5)/16)
        p=V((-.037+r*cos(a),-.053+r*1.54*sin(a),z+.05+.026*(i%2)))
        u=X*cos(a)+Y*sin(a)
        v=V((-u.y,u.x,0))
        key='Peach' if i%4==0 else ('Glaze' if i%2 else 'Celadon')
        m.pipe(key,[p+u*x+v*y for x,y in [(-.053,.021),(-.037,.003),
                  (0,0),(.027,.016),(.029,.045),(.012,.058)]],
                  [.003,.022,.017,.013,.009,.017],6)
        m.melon('ReedChar',p-.041*u+.006*v+.013*Z,.006,.006,.006,5,3)
        for b in (-1,1):
            m.pipe(key,[p-u*.044+v*.014,p-u*.062+v*(.012+b*.014),
                      p-u*.087+v*(.02+b*.027)],.0019,4)
    m.pipe('Bamboo',[(.36,.592,.88),(.357,.322,.881),(.305,-.269,.882)],.015)
    m.ring('Bamboo',(.299,-.37,.887),.113,.012)

@pitch(85)
def sesame(m):
    z=DECK
    x,y=.012,.614
    m.lathe('Stone',(x,y,z),[(0,.257),(.128,.318),(.187,.372),(.221,.358)],23,smooth=False)
    m.post('Tea',x,y,z+.221,.009,.346,22)
    m.lathe('Grey',(x,y,z),[(.23,.283),(.248,.315),(.366,.309),(.377,.293),(.375,.054),
            (.345,.046),(.244,.034)],23,smooth=False)
    for a in arc(0,tau,15)[:-1]:
        m.rod('Stone',(x+.081*cos(a),y+.081*sin(a),z+.377),
                       (x+.263*cos(a+.163),y+.263*sin(a+.163),z+.377),.004,4)
    m.post('Oak',x+.201,y-.104,z+.349,.16,.018,9)
    m.rod('Timber',(x+.201,y-.104,z+.465),(x+.315,y-.822,z+.466),.027,9)
    m.post('Bamboo',x+.315,y-.822,z+.416,.192,.031,9)
    m.pipe('Bamboo',[(x,y-.331,z+.196),(x,y-.597,z+.158),(x,y-.722,z+.146)],.021)
    bowl(m,x,y-.769,.194,soup='Ochre')
    for j in [-1,1]:pitcher(m,j*.156,-.618,DECK,.895,'Tea',0)
    v=tray(m,0,-1.035,.19)
    m.melon('Cream',(0,-1.035,v+.013),.152,.149,.052)
    for j in range(50):
        a=2.39996*j
        r=.146*sqrt((j+.5)/50)
        m.melon('Oak' if j%2 else 'BambooWhite',(r*cos(a),-1.035+r*sin(a),v+.064-.043*(r/.146)**2),.004,.008,.004,5,3)

@pitch(99)
def preserve(m):
    for i in range(4):
        x=.123 if i%2 else .077
        y=(i-1.5)*.611
        key=['Peach','Pear','Orange','Green'][i]
        z=tray(m,x,y,.262,.093,key='Oak')
        m.melon(key,(x,y,z+.046),.211,.203,.108,10)
        for j in range(24):
            a=(j+7*i)*2.39996
            r=.218*sqrt((j+.35)/24)
            p=V((x+r*cos(a),y+r*sin(a),z+.049+.114*sqrt(1.-(r/.22)**2)))
            m.melon(key,p,.039,.039,.036,7)
            m.melon('Cream',p+.029*Z+.01*X,.008,.006,.006,5,3)
        if i!=2:pitcher(m,-.289,y,DECK,.642,'Tea',2)
    for i in range(12):
        m.box('Cloud' if i%2 else 'Cream',(-.262,.524,DECK+.004*i+.002),(.213,.302,.004),-4+i*.521)
