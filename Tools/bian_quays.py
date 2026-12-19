"""Wharves and tide stairs. The local X axis points from the water onto the bank."""
from bian_mesh import *
from bian_goods import lamp, pitcher, weave, oil
from bian_carpentry import board
from bian_rigging import pole,lash,coil
from bian_stone import block,rubble,grass
from town import flights, SLIP_X, SLIP_Z, SLIP_R

def seam(m,key,a,b,cross=.014):
    a,b=V(a),V(b)
    d,y,z=frame(a,b)
    n=round((b-a).length/.188)+1
    m.pipe(key,[mid(a,b,t)+m.rng.uniform(-.011,.011)*y+Z*m.rng.uniform(-.001,.004) for t in arc(0.,1.,n)],cross,5)

def platform(j):
    m=Kit('WharfFloor'+str(j))
    m.part='Underworks'
    r=m.rng;u=r.uniform
    # Mount at the outer lip. Cover span of 3.2 metres between the mooring piles.
    for x in (.214,1.442,2.657):
        m.beam('Charred',(x,-1.6,-.246),(x,1.6,-.246),.217,.217)
        for y in (-1.534,1.541):
            m.beam('Timber',(.103,y,-.422),(2.83,y,-.422),.127,.18)
        if x>.25:
            m.post('Charred',x,0.,-2.1,2.01,.122)
            m.post('Timber',x,0.,-.477,.105,.175)
    m.beam('Oak',(.221,0,-.373),(2.835,0,-.373),.139,.154)
    m.beam('Timber',(.26,0,-.277),(1.372,0,-1.27),.11,.136)
    m.box('Charred',(1.404,0,-.161),(2.801,3.189,.073))
    m.part='Deck timbers'
    count=15+j
    marks=arc(-1.6,1.6,count)
    for k in range(1,count):marks[k]+=u(-.027,.027)
    for i,(a,b) in enumerate(each(marks)):
        y=(a+b)*.5
        z=u(-.013,.011)
        key=r.choice(['Deck','Deck','Timber','Deck','Timber','Oak'])
        left=u(-.008,.108);end=u(2.753,2.82)
        if i in (2+j,9,11+j):
            q=u(1.411,1.48)
            board(m,key,(left,y,z),(q-.009,y,z),b-a-.01,.141)
            board(m,r.choice(['Timber','Oak']),(q+.004,y,z),(end,y,z+u(-.012,.006)),b-a-.011,.149)
        else:board(m,key,(left,y,z),(end,y,z+u(-.016,.009)),b-a-.008,.127)
        if i%4==0:
            seam(m,'Moss',(2.233,b,.004),(2.776,b,.004),.007)
        if i%5==2:
            board(m,r.choice(['Deck','Oak']),(.652,y-.092,z+.032),(1.767,y+.079,z+.031),.119,.039,pins=True)
    m.part='Shells and twigs'
    for k in range(4):
        p=(u(2.594,2.758),u(-1.4,1.413),.009)
        rubble(m,p,.036,(.082,.24),int(u(4,8)))
        if k in (1,3):grass(m,p,.113,n=8)
    for k in range(7):
        p=V((u(.113,2.63),u(-1.48,1.492),.023))
        a=u(0,tau)
        d=X*cos(a)+Y*sin(a)
        w=Z.cross(d)*.024
        m.face(r.choice(['Moss','Reed','Oak','Laurel']),m.ids([p,p+w+d*.047+Z*.011,p+d*.112,p-w+d*.06]))
    return m

def sill():
    m=Kit('WharfStone')
    m.part='Outer wharf stones'
    for j in range(4):
        y=(j-1.5)*.8
        block(m,'Stone' if j!=1 else 'Grey',(.408,y,.001),.85,.793,.422,.043,.0)
        if j!=3:
            rubble(m,(.355,y+.396,.0),.021,(.379,.028),6)
            if j%2:grass(m,(.741,y+.393,.015),.134,11)
    return m


def stairs():
    m=Kit('WaterStair')
    r=m.rng;u=r.uniform
    m.part='Front stair'
    # One 19 cm rise per tread, with a broad working surface just above water.
    for i,(a,b,h) in enumerate(flights()):
        x0,x1=a-SLIP_X,b-SLIP_X
        z=h-SLIP_Z
        width=x1-x0
        if i<7:
            xx=(x0+x1)*.5
            block(m,['Stone','Grey','Brick'][i%3],(xx,.004,z+.002),width-.003,SLIP_R*2,.273,.026)
            seam(m,'Moss',(xx+.127,-1.09,z-.002),(xx+.135,-.383,z-.002),.01)
            m.box('Brick',(xx,0,z-.617),(width,2*SLIP_R,1.128))
            for side in [-1,1]:
                rubble(m,(xx,side*.966,z+.008),.030,(.127,.116),7)
                if (i+side)%3==0:grass(m,(xx,.953*side,z-.018),.099,10)
        else:
            m.box('Charred',(0,0,-.171),(1.122,2*SLIP_R,.107))
            for y in (-.965,-.42,.392,.991):
                m.box('Timber',(.025,y,-.168),(1.25,.108,.127))
            for j in range(6):
                x=x0+width*(j+.5)/6
                board(m,r.choice(['Deck','Deck','Oak','Timber']),(x,-SLIP_R,.0),(x,SLIP_R,.0),width/6-.007,.127)
            # Offcuts at the landing, lying outside the kneeling footprint.
            coil(m,(-.237,.761,.0),.153,3,.013,.9,tail=False)
            pitcher(m,.31,-.741,.008,.69,'Celadon',0)
            pitcher(m,.094,-.791,.008,.62,'Tea',1)
            for sign in (-1,1):
                m.post('Charred',-.459,sign*.996,-1.1,1.331,.087,11,.079)
                lash(m,(-.459,sign*.996,.104),Z,.081,4,.009)
    m.part='Coffer walls'
    top=-.36-SLIP_Z
    for s in (-1,1):
        by=s*(SLIP_R+.037)
        for j in range(9):
            m.post('Timber' if j%2 else 'Charred',.18+.301*j,by,.003,top-.121,.141,8)
        for z in [.26,.54,.826,1.045,1.212]:
            m.beam('Timber',(.078,by,z),(2.741,by,z),.152,.186)
        board(m,'Deck',(.044,by,top+.009),(2.822,by,top+.018),.272,.162)
        for x,h in [(.543,.219),(1.71,1.126),(2.638,1.621)]:
            m.post('Timber',x,s*.923,-.1,h+.382,.068,9,.052)
        pole(m,(.54,s*.925,.443),(2.831,s*.925,1.986),.072)
        for k in range(3):
            x=.62+k*.988
            lash(m,(x,s*.925,.487+.671*(x-.62)),V((1,0,.677)),.079,6,.008)
        grass(m,(.158,s*1.035,top-.011),.216,n=21)
    for j in range(2):
        x=2.559+(j+.5)*.126
        board(m,'Timber',(x,-SLIP_R,top),(x,SLIP_R,top),.123,.172)
    m.part='Offering tray'
    for j in range(4):
        xx=-.603+j*.103
        board(m,'Charred',(xx,-.239,.094),(xx,.239,.094),.101,.057,pins=False)
    for b in [-.222,.222]:
        m.box('Oak',(-.453,b,.056),(.447,.044,.107))
        m.rod('Brass',(-.665,b,.102),(-.233,b,.102),.012,7)
    return m

def mooring_line():
    m=Kit('QuayLine')
    # Keep a low salt-stained capping rail between the two mooring
    # piles. Its top and depth match the Line solid used by the hands.
    m.part='Capping'
    m.box('Oak',(0,0,.3265),(.162,3.181,.108))
    m.box('Timber',(-.081,0,.303),(.016,3.181,.048))
    for t in [-1.256,-.552,.552,1.256]:
        m.box('Iron',(0,t,.326),(.169,.035,.115))
        m.post('Brass',0,t,.381,.008,.012,8)
    m.part='Cordage'
    for k in (0,1):
        a=V((.0,-1.61,.216+k*.204));b=V((.0,1.61,.222+k*.231))
        m.cord('Cord' if k else 'Straw',a,b,.236+k*.043,.021+k*.005,19)
    for s in (-1,1):
        lash(m,(0,s*1.595,.453),Z,.161,4,.017)
        m.ring('Iron',V((-.179,s*1.598,.18)),.081,.013,12,X)
        m.melon('Bamboo',(0,s*.894,.316),.049,.111,.047,8)
    return m

def wharf_lamp():
    m=Kit('WharfBeacon')
    # A short, irregular timber jib atop the mooring pile.
    m.post('Charred',.041,0,.506,2.114,.069,10,.048)
    m.post('Deck',.041,0,2.563,.071,.052,10,.047)
    m.beam('Timber',(-.059,-.187,2.302),(-.018,.985,2.39),.098,.121)
    m.beam('Oak',(.023,.024,1.901),(-.032,.449,2.324),.071,.093)
    for h in [.806,.926,2.222,2.446]:lash(m,(.041,0,h),Z,.073,5,.0084)
    lash(m,(-.036,.82,2.379),Y,.079,3,.008)
    lamp(m,-.036,.82,1.952,.653,'Amber',False,.259)
    for k in range(4):
        p=V((.063+.01*k,.82,2.347))
        q=p+Z*(-.12-k*.062)
        m.rod('Cord',p-X*.1,q-X*.1,.008,4)
    return m

def fisher_net():
    m=Kit('HerringNet')
    m.part='Staves'
    for side in (-1,1):
        pole(m,(.127,side*1.235,-.21),(.023,side*1.636,2.261),.052)
        for h in [.21,1.38,1.928]:lash(m,(.111-h*.038,side*(1.269+h*.161),h),Z,.061,4,.009)
    def pt(i,j):
        a=i/24;b=j/10
        x=.073+.042*sin(tau*(a+.281*b))+.026*sin(21.*a+2*b)
        y=(a-.5)*(3.164-b*.266)
        z=1.947-4*a*(1-a)*.557-b*(1.001+.091*sin(tau*a*1.31)+.076*cos(j*.441*i))
        return V((x,y,z))
    m.part='Net and floats'
    m.pipe('Cord',[pt(i,0) for i in range(25)],.017,5)
    for j in range(11):
        m.pipe('Straw' if j==10 else 'ReedOil',[pt(i,j) for i in range(25)],.0071 if j==10 else .0048,3)
    for direction in (-1,1):
        for origin in range(-10,35):
            seq=[pt(origin+direction*j,j) for j in range(11) if 0<=origin+direction*j<=24]
            if len(seq)>1 and origin%2==0:m.pipe('ReedOil',seq,.0054,4)
    for i in range(1,25,3):
        p=pt(i,0)
        m.melon('Bamboo',p,.044,.086,.041,8)
        m.ring('Cord',p,.045,.006,8,Y)
        m.melon('Grey',pt(i,10)-Z*.02,.029,.036,.047,7)
    return m

def author():
    for i in range(3):yield platform(i)
    yield sill();yield stairs();yield mooring_line();yield wharf_lamp();yield fisher_net()
