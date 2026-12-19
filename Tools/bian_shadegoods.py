"""Opposite trades beside the shadow stage. Local +Y faces the court."""
from bian_shadow import *
from bian_goods import lamp
from bian_ware import turn as vessel

def booth(m,tea):
    m.part='Under the awning'
    hue='Woad' if tea else 'Madder'
    panel='Jade' if tea else 'Ochre'
    for x in (-1.872,1.872):
        s=1 if x>0 else -1
        for y in (1.141,-1.131):
            h=3.168-.171*y
            m.post('Elm',x,y,.065,h-.015,.084,14,.068)
            m.lathe('Stone',(x,y,.002),[(0,.141),(.037,.14),(.066,.124),(.108,.118),(.184,.115),(.218,.094)],10)
            for z in (h-.26,h-.296,.719,.755):
                m.ring('ReedOil',(x,y,z),.08,.017,10)
            m.beam('Oak',(x,y,h-.647),(x-s*.586,y,h-.094),.073,.107)
            m.beam('Timber',(x,y,h-.711),(x,y*.456,h-.081),.061,.063)
        m.beam('Elm',(x,-1.91,3.432),(x,1.94,2.764),.133,.103)
        m.rod('Bamboo',(x,-.561,2.178),(x,1.811,2.723),.047,10)
        m.rod('Hemp',(x,1.774,2.745),(x,1.799,2.614),.014,7)
        hang_chain(m,x,1.8,2.653,2,.679 if tea else .754,'Paper' if tea else 'Lamp')
        m.rod('Burnished',(x,1.925,2.768),(x,2.086,2.74),.055,10,.039)
        tassel(m,(x,2.,2.71),.04,.319 if tea else .496)
    for y in (-1.872,-1.131,.068,1.141,1.904):
        z=3.186-y*.172
        m.rod('Bamboo',(-2.272,y,z),(2.272,y,z),.068,10)
    def hem(f,u):
        y=-1.969+3.93*f
        x=-2.36+4.72*u
        z=3.277-.172*y-.029*sin(tau*f*2.)+.018*cos(tau*u*11)-.089*sin(pi*u)
        return V((x,y,z))
    for i in range(11):
        p=[[hem(t/20,(i+q)/11) for q in [0,.223,.485,.776,1.]] for t in range(21)]
        m.patch(hue if i%4!=1 else panel,p,True)
        m.pipe('Hemp',[q[0] for q in p],.011,5)
    for k in range(5):
        curtain(m,hue if k%2==0 else panel,((k-2)*.947,1.929,2.842),.932,.344+.045*cos(pi*k),.044,.021,pi*.5,n=18)
    # Rear face accessible from the shortcut
    if tea:
        # The rear cloth rolls onto a bamboo bar. The shopkeeper can serve
        # from the shortcut and the shelves remain legible from both sides.
        curtain(m,hue,(0,-1.663,3.411),3.849,.76,.043,.026,-pi*.5,n=36)
        m.rod('Bamboo',(-2.042,-1.679,2.617),(2.042,-1.679,2.617),.047,13)
        m.rod(hue,(-1.935,-1.679,2.617),(1.935,-1.679,2.617),.094,19)
        for x in (-1.547,-.572,.572,1.547):
            for offset in (-.018,0,.018):
                m.ring('Hemp',(x+offset,-1.679,2.617),.096,.01,14,X)
            m.rod('Hemp',(x,-1.755,2.623),(x,-1.709,3.371),.013,7)
            tassel(m,(x,-1.766,2.612),.029,.164)
    else:
        curtain(m,hue,(0,-1.663,3.411),3.849,2.973,.129,.037,-pi*.5,n=36)
    for side in [-1,1]:
        h=.745 if tea else 2.762
        curtain(m,panel,(side*1.884,-.823,3.251),1.296,h,.061,.017,0 if side>0 else pi,n=21,gradient=.213)
    furniture(m,0,.998,0,3.892,.794,.976)
    curtain(m,hue,(0,1.386,.935),3.721,.619,.076,.038,pi*.5,n=38)
    for side in (-1,1):
        m.box('Timber',(side*1.764,-1.128,.841),(.086,.734,1.659))
        m.beam('Oak',(side*1.764,-1.383,1.007),(side*1.379,-1.383,1.587),.045)
        m.beam('Timber',(side*1.742,-1.423,.048),(-side*1.669,-1.423,1.592),.068)
    for z in (.227,.674,1.116,1.621):
        m.box('Oak',(0,-1.148,z),(3.641,.768,.053))
        m.beam('Timber',(-1.817,-.771,z),(1.817,-.771,z),.049,.081)
        for i in range(-5,6):
            k=m.rng.uniform(.946,1.361)
            if (i+int(z*3))%8==3:continue
            x=.3079*i+m.rng.uniform(-.022,.022)
            if tea or z<.356:
                caddy(m,x,m.rng.uniform(-1.197,-.978),z+.027,k,m.rng.choice(('Tea','Celadon','Oak','Hare')))
            else:
                for j in range(2 if i%2 else 3):
                    m.rod(m.rng.choice(('RedHide','DyedHide','BallHide','DrumSkin')),
                          (x,-1.333,z+.093+j*.137),(x,-.816,z+.093+j*.137),.066,11)
                    m.rod('Cord',(x,-1.001,z+.093+j*.137),(x,-.964,z+.093+j*.137),.071,11)
                    m.rod('Charred',(x,-.816,z+.093+j*.137),(x,-.812,z+.093+j*.137),.037,11)
    return hue

def service():
    m=Kit('TeaCanopy')
    booth(m,True)
    m.part='Quenching'
    table=.976
    for x in (-1.169,1.168):
        m.lathe('Brass',(x,.963,table),[(0,.284),(.014,.291),(.042,.305),(.047,.3),(.022,.277),(.021,.004)],28)
        for i in range(6):
            a=tau*i/6+.261
            cup(m,x+.192*cos(a),.964+.192*sin(a),.997,.927,17)
        caddy(m,x,.964,.999,.77,'Celadon')
    for x,y,s in [(-.701,1.084,.96),(.208,.979,.682),(.498,.85,1.103),(.609,1.137,.79),(-1.524,.898,1.051)]:
        caddy(m,x,y,table,s,m.rng.choice(('Tea','Celadon','Hare')))
    x,y=-.323,1.045
    # Bronzed brazier with a single open kettle and curled bamboo handle
    m.lathe('Iron',(x,y,table),[(0,.115),(.031,.124),(.108,.158),(.159,.158),(.147,.119)],28)
    m.lathe('Lamp',(x,y,table),[(.114,.131),(.141,.152),(.176,.124)],28)
    m.lathe('Tea',(x,y,table+.156),[(0,.123),(.052,.173),(.111,.186),(.197,.153),(.237,.078),(.277,.086),(.286,.094),(.281,.082),(.222,.071)],28)
    m.pipe('ReedOil',[(x+.221*cos(t),y-.074,.976+.271+.329*sin(t)) for t in arc(-.39,pi+.39,19)],.0174,7)
    m.pipe('Tea',[(x+.151,y,.976+.239),(x+.221,y,.976+.269),(x+.263,y,.976+.385),(x+.314,y,.976+.403)],.042,12)
    m.ring('Brass',(x,y,table+.327),.176,.008,24)
    for s in (-1,1):
        m.ring('Brass',(x+s*.179,y-.054,table+.248),.036,.012,12,Y)
    m.part='Steam sign'
    h=Hide(m,(1.244,1.51,2.034),.368)
    h.disc('Woad',0,0,1.,0,40)
    h.ring('Burnished',0,0,.894,.019,.033,40)
    h.cut('Cream',[(-.612,.026),(.612,.026),(.474,-.256),(.21,-.446),(.193,-.562),(-.193,-.562),(-.21,-.446),(-.474,-.256)],.018)
    for i in (-1,0,1):
        h.line('Cream',[(i*.245+.068*sin(tau*t),.131+t*(.504-.112*abs(i))) for t in arc(0,1,13)],.028,.037)
    for s in (-1,1):
        m.cord('Hemp',(1.244+s*.178,1.41,2.883),(1.244+s*.178,1.512,2.352),.039,.012)
    return m

def mask(m,x,y,z,k,t):
    h=Hide(m,(x,y,z),k)
    shade=('Vermilion','Ochre','Sealed','DyedHide','Woad')[t]
    p=[(-.67,.642),(-.309,.907),(0,.977),(.309,.907),(.67,.642),(.805,.29),
       (.677,-.246),(.579,-.588),(.18,-.914),(-.18,-.914),(-.579,-.588),(-.677,-.246),(-.805,.29)]
    h.cut(shade,p,.0,.081)
    h.outline('Burnished',p,.008,.037)
    for s in (-1,1):
        e=lambda q:[(a*s,b) for a,b in q]
        h.cut('Charred',e([(.073,.071),(.33,.347),(.701,.478),(.6,.281),(.664,.144),(.471,-.213),(.22,-.16)]),.009)
        h.cut('Cream',e([(.166,.014),(.305,.116),(.603,.213),(.382,-.063),(.216,-.077)]),.016)
        h.disc('Charred',s*.353,.025,.091,.022,10)
        h.line('Burnished',e([(.075,.121),(.174,.32),(.404,.47),(.631,.527)]),.023,.044)
        h.line('Cream',e([(.23,-.208),(.395,-.244),(.543,-.156),(.432,-.366)]),.021,.032)
        h.line('Charred',e([(.318,-.573),(.174,-.424),(.104,-.426),(.032,-.505)]),.032,.061)
        h.line('Brass',e([(.251,-.606),(.163,-.555),(.034,-.591)]),.024,.036)
        h.line('Cream',e([(.073,.382),(.24,.638),(.499,.699)]),.033,.048)
        h.cut('Cream',e([(.082,.014),(.16,-.302),(.011,-.249)]),.041)
    h.disc('Burnished',0,.626,.123,.019)
    h.disc('Sealed',0,.626,.068,.027)
    h.line('Cream',[(-.117,-.68),(0,-.769),(.117,-.68)],.028,.038)
    m.rod('Bamboo',(x,y-.054,z+k*.735),(x,y-.054,2.875),.014,8)
    m.ring('Brass',(x,y-.031,z+k*.903),.044,.009,9,X)
    tassel(m,(x,y-.014,z-k*.869),.032,k*1.079)

def saddler():
    m=Kit('CutHide')
    booth(m,False)
    m.part='Procession'
    for i,x in enumerate((-1.348,-.699,.639,1.312)):
        mask(m,x,1.412,2.14+cos(i*2.1)*.127,.284 if i!=1 else .24,(i*3+2)%5)
    m.part='Offcuts'
    for i in range(8):
        x=-1.522+.18*i
        r=.066+(i%3)*.006
        for j in range(1+(i%3==1)):
            p=V((x+.003*j,.755,1.058+j*.154))
            v=V((.015*sin(i),.425+.106*cos(i),-.006))
            m.rod(('BallHide','RedHide','DyedHide')[i%3],p,p+v,r,14)
            m.rod('Cord',p+v*.339,p+v*.381,r+.005,14)
            m.rod('Cord',p+v*.77,p+v*.812,r+.005,14)
            m.ring('Ochre',p+v,r*.731,.007,11,Y)
            m.rod('Charred',p+v,p+v+Y*.003,r*.464,11)
    m.box('DrumSkin',(.363,1.095,.988),(.561,.405,.019),.115)
    for i in range(3):
        pa=V((.158+.124*i,.995,1.026))
        pb=pa+V((.078,.132,.0))
        m.rod('Elm',pa,pb,.021,9,.032)
        m.rod('Iron',pb,pb+V((.052,.091,0)),.014,7,.003)
    for x,y in ((1.386,.887),(.926,1.046),(1.453,1.218),(1.266,1.131)):
        m.post('Iron',x,y,.976,.033,.107,18)
        m.ring('Bamboo',(x,y,1.004),.092,.013,18)
    return m

def author():
    return [service(),saddler()]
