"""Quayside counters. Repeated shell, different trades.
Top surface at z=0. The working edge towards the aisle is at |y|=2.04.
Leave the outer jamb and the counter in front of the window clear.
"""
from bian_mesh import *
from bian_goods import pitcher,crate,cask,weave,oil

def shelf(m,x,y,w,z,d=.284):
    s=1 if y>0 else -1
    m.box('Elm',(x,y,z-.028),(w,d,.056))
    m.box('Burnished',(x,y-s*d*.501,z-.025),(w-.024,.01,.014))
    for k in (-1,1):
        m.box('OldLacquer',(x+k*(.5*w-.037),y,z*.5),( .061,d-.027,z))
        m.box('Burnished',(x+k*(.5*w-.037),y,z*.91),(.071,d-.018,.023))

def glass(m,s):
    a=s*2.547
    shelf(m,.116,a,1.907,.57)
    shelf(m,.116,a,1.907,1.041)
    pal=['DeepCeladon','Celadon','FrostSilk','HideMist','LagoonSilk','Jade','HoneySilk']
    for j,(u,z,n,k) in enumerate([(a,0.,6,.75),(a,.57,6,.714),(a,1.041,5,.827),(s*2.189,.0,7,.615)]):
        for i in range(n):
            x=.117+(i-(n-1)*.5)*1.733/n
            col=pal[(j*4+i+(3 if s>0 else 0))%7]
            if (j+i+(s<0))%3==1:
                pitcher(m,x,u,z,k*.825,col,1)
                m.ring('Burnished',(x,u,z+.155*k),.171*k,.009,13)
                for t in [-1,1]:
                    m.melon('Porcelain',(x+.044*t,u+.019,z+.112*k),.049,.049,.051,9)
                continue
            # Cased glass. Notice the gold lip and foot, and the open neck.
            pitcher(m,x,u,z,k,col,0)
            for b,r in [(.018,.098),(.319,.068),(.408,.077)]:
                m.ring('Burnished',(x,u,z+b*k),r*k,.0065,13)
    # A suspended merchant's rosary, with its larger counting stones.
    for j in range(4):
        x=-.685+j*.473
        z1=2.541;z0=1.69+.061*(j%3)
        m.rod('Cord',(x,a,z0),(x,a,z1),.007,6)
        for i,t in enumerate(arc(z0,z1,10)):
            r=.057 if i%4==0 else .032
            m.melon(pal[(j+i//4)%7],(x,a,t),r,r,r,7,4)

def dye(m,s):
    a=2.435*s
    tones=['Woad','Madder','Jade','DrySilk','Cloud','Ochre','Indigo']
    for t in [-1.,1.]:
        m.rod('Bamboo',(.139+.962*t,a,.0),(.139+.962*t,a,2.085),.041,10)
    m.beam('Elm',(-.896,a,2.073),(1.169,a,2.073),.074)
    for i in range(8):
        x=-.717+.244*i
        key=tones[(i*3+(2 if s>0. else 1))%7]
        m.rod('Bamboo',(x-.118,a,2.119),(x+.118,a,2.119),.019,7)
        z=.729+.243*sin(7.31*i)
        def silk(t,v):
            return (x+v*.103, a-s*(.049+.037*cos(5.91*v+1.12*t)+.028*t*t),2.143-(2.143-z)*t+.018*sin(4.24*v)*t*t)
        for start,end,k in [(0.,.887,key),(.887,.908,'Burnished'),(.908,.981,key),(.981,1.,'Burnished')]:
            rows=7 if start==0. else 2
            pts=[[silk(t,v) for v in arc(-1.,1.,9)] for t in arc(start,end,rows)]
            m.patch(k,pts,True,flip=s>0)
            m.patch(k,[[V(p)+Y*s*.003 for p in row]for row in pts],True,flip=s<0)
        for j in range(6):
            p=V(silk(1.,j/3.-.83))
            m.rod('Ochre',p,p-Z*.054,.006,5,.009)
    for j in range(3):
        for i in range(8-j):
            c=V((-.772+.256*i+.128*j,s*2.337,.115+j*.206))
            m.rod(tones[(i+j*3)%7],c-Y*.234,c+Y*.234,.113,12)
            m.rod('Elm',c-Y*.278,c+Y*.278,.029,9)
            for t in [-.143,.15]:
                m.ring('Cord',c+Y*t,.113,.009,13,Y)
            m.ring('Burnished',c-Y*s*.234,.085,.005,12,Y)

def wine(m,s):
    y=s*2.396
    shelf(m,-.491,y,.843,.553,.582)
    for j in [0,1]:
        for x in [-.692,-.316]:
            k=.874 if j else .901
            pitcher(m,x,y,j*.553,k,'Tea' if j else 'DeepCeladon',2)
            p=V((x,y,j*.553+.446*k))
            m.rod('Madder',p-Z*.039,p+Z*.034,.157,9,.092,False,.36)
            m.ring('Cord',p,.114,.011,11)
            m.box('Paper',(x,y-s*.163,j*.553+.21),(.129,.018,.143))
            m.box('Madder',(x,y-s*.174,j*.553+.21),(.083,.009,.097))
    pitcher(m,.144,y,.001,1.047,'Porcelain',0)
    for x in (.49,.783,1.059):
        for i in range(3):
            pitcher(m,x,y+.169*i-.159,.0,.815,'Cloud' if i==1 else 'Celadon',3)

def ferry(m,s):
    # Boat tickets hang vertically behind a desk, with a scale sailing
    # boat on the other side. Chart rolls, weights and a lamp at the till.
    y=s*2.59
    if s<0:
        for x in (-.701,1.038):
            m.post('Elm',x,y,0.,1.611,.043)
        for j in range(3):
            z=1.602-j*.469
            m.rod('Bamboo',(-.786,y,z),(1.122,y,z),.027)
            for i in range(10):
                x=-.577+i*.164
                a=m.rng.uniform(.079,.153)
                m.cord('Madder',(x-.023,y,z),(x+.023,y,z),a,.011,8)
                m.box('Oak' if (i+j)%3 else 'Jade',(x,y,z-a-.119),(.102,.031,.254))
                m.box('Paper',(x,y+.017,z-a-.108),(.069,.004,.145))
                for n in range(2):
                    m.box('Ink',(x+.004,y+.02,z-a-.064-n*.056),(.029,.004,.032))
        for x in (-.211,.442):
            for i in range(3):
                a=V((x,-2.155-.132*i,.064))
                m.rod('Elm',a-X*.31,a+X*.31,.023)
                m.rod('Cloud',a-X*.277,a+X*.277,.064,11)
                m.ring('Madder',a,.064,.006,9,X)
        oil(m,-.673,-2.213,.0,1.178)
    else:
        for i in [-1.,1.]:m.box('Tea',(.183+.388*i,2.385,.073),(.097,.402,.143))
        for j,k in enumerate(('OldLacquer','Jade','Burnished','Vermilion')):
            for i in [-1.,1.]:
                m.beam(k,(.183,2.385,.17+j*.061),(.183+i*(.664+j*.094),2.385,.312+j*.084),
                       .285+j*.041,.084)
        for x,h,w in [(-.185,1.676,.38),(.463,2.169,.57)]:
            m.post('Bamboo',x,2.386,.371,h-.371,.025)
            for j in range(8):
                y=h-.124*j
                m.beam('Elm',(x-.52*w,2.386,y),(x+.52*w,2.386,y),.028)
                if j!=7:
                    m.patch('Cream', [[(x+w*t,2.39-.124*cos(2.96*t),y-v*.124) for t in arc(-.5,.5,8)]for v in [0,1]],True,flip=True)
                    m.patch('Cream', [[(x+w*t,2.392-.124*cos(2.96*t),y-v*.124) for t in arc(-.5,.5,8)]for v in [0,1]],True)
            for i in [-1,1]:
                m.cord('Cord',(x,2.386,h),(.183+i*.898,2.386,.53),.044,.006,10)

def shell(m,s):
    y=s*2.523
    for j in range(9):
        x=-.86+.239*j
        a=1.234+.268*sin(j*.967)
        m.rod('Cord',(x,y,a),(x,y,2.595),.007)
        for i,t in enumerate(arc(a,2.58,11)):
            r=.045+.013*sin(i*2.112+j)
            m.melon('HideMist' if i%2 else 'Celadon',(x,y,t),r,r,r,7,4)
        m.ring('Burnished',(x,y,a-.092),.085,.017,13,Y)
        m.melon('Porcelain',(x,y,a-.102),.061,.039,.086,9,5)
    for x in [-.686,.944]:
        pitcher(m,x,y-s*.142,.0,.946,'Celadon' if x<0. else 'Porcelain',0)

def net(m,s):
    if s<0:
        cask(m,.722,-2.405,.006,.688)
        crate(m,-.245,-2.4,.0,.799,.51,.322)
    else:
        for i in range(2):
            x=.094+i*.181
            a=V((x,2.482,.998))
            m.rod('Bamboo',a-Z*1.009,a+Z*1.346,.026)
            m.rod('Bamboo',a-Z*.167,a+X*.724+Z*.347,.018,7)
            m.cord('Cord',a+X*.724+Z*.347,a+X*.598-Z*.591,.063,.008,9)
        for j in range(12):
            x=-.872+j*.174
            n=1.53+.179*cos(j*.569)
            a=V((x,2.433,n))
            m.rod('Cord',a,(x,2.433,2.548),.008,6)
            m.melon('Cloud' if j%3 else 'Jade',a,.042,.041,.159,7)
            m.rod('Madder',a,a+Z*.052,.039)
            m.ring('Burnished',a-Z*.061,.039,.006,7)
        for i in range(10):
            m.ring('Cord',(-.505,2.369,.028+i*.046),.241,.026,18)
        weave(m,.874,2.377,.0,.576,True)

def make(key):
    m=Kit('WakeStock'+key)
    fn=dict(Tide=ferry,Shell=shell,Reel=net,Poppy=dye,Pear=wine,Glass=glass)[key]
    for s in [-1.,1.]:fn(m,s)
    return m
