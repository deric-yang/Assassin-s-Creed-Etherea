"""The coloured stages, orchestra furniture and hand props at Fengle.
Metres. +X faces the audience. These drawings share the city timbers,
engraved metalwork, cloth maps and baked lighting surfaces.
"""
from bian_mesh import *
from bian_silk import peony
from bian_precincts import plaque,lantern
from bian_studio import curtains,tassel
from bian_dusk import drape
from math import degrees

def baton():
    m=Kit('SpringBaton')
    m.part='Turned shaft'
    def edge(key,a,b,r,u=None):
        m.rod(key,(a,0.,0.),(b,0.,0.),r,10,u)
    edge('Elm',-.111,.302,.013,.0097)
    edge('MountedMadder',-.061,.089,.015)
    for i in range(6):
        edge('Burnished',-.061+.027*i,-.056+.027*i,.016)
    for a in [-.113,.089,.255,.274]:
        edge('Brass',a,a+.012,.015,.013)
    m.melon('Vermilion',(.311,0,0),.027,.027,.027,16,8)
    m.ring('GoldCord',(.307,0,0),.026,.002,14,X)
    return m

def folio():
    m=Kit('SpringFolio')
    m.part='Poem slip'
    m.box('MountedMadder',(0.,.099,.06),(.011,.228,.265))
    m.box('Hemp',(-.006,.097,.06),(.007,.218,.25))
    m.box('DrySilk',(.006,.097,.06),(.003,.219,.25))
    for x in (-.011,.009):
        for y in [.014,.187]:
            m.box('Brass',(x,y,.06),(.0016,.0018,.227))
        for j in range(6):
            for i in range(9-(j*3)%4):
                m.box('Ink',(x,.029+j*.027,.159-.022*i),(.002,.004+.011*m.rng.random(),.006))
        m.box('Cinnabar',(x,.172,-.03),(.002,.018,.024))
    m.rod('Brass',(0.,.212,-.078),(0.,.212,.202),.007,8)
    return m

def towel():
    m=Kit('SpringTowel')
    m.part='Wring and fold'
    m.box('Porcelain',(.003,0.,-.006),(.034,.337,.09))
    for side in (1.,-1.):
        def point(u,t):
            drop=t*(.125+.026*cos(12*u))
            return V((side*(.025+.006*cos(u*23.+t*2.2)+.015*t),.314*u,.056-drop))
        m.patch('MountedHemp',[[point(u,t)for u in arc(-.5,.5,28)] for t in arc(0.,1.,11)],True,side>0.)
        for t in (.76,.82):
            m.pipe('DeepCeladon',[point(u,t)+X*side*.0014 for u in arc(-.5,.5,28)],.0021,5,up=X)
    return m

def drum():
    m=Kit('SpringDrum')
    m.part='Mortised frame'
    for k in range(3):
        t=tau*k/3.
        p=tr(0.,0.,0.,degrees(t))
        m.beam('OldLacquer',p(.347,0.,.02),p(.23,0.,.431),.094,.095)
        m.box('Burnished',p(.347,0,.037),(.133,.106,.058),degrees(t))
        m.beam('Timber',p(.251,.023,.28),tr(0.,0.,0.,degrees(t)+120)(.251,-.023,.28),.063)
    m.part='Oxhide and brass'
    m.lathe('Vermilion',(0,0,0),[(.327,.261),(.337,.297),(.406,.348),(.523,.384),(.626,.388),(.797,.343),(.841,.316)],36)
    m.lathe('DrumSkin',(0,0,0),[(.795,.345),(.851,.338),(.858,.32)],36)
    for r,z in [(.35,.813),(.394,.607),(.36,.426),(.348,.793)]:m.ring('Brass',(0.,0.,z),r,.009,36)
    for k in range(28):
        a=tau*k/28
        for r,z in [(.342,.829),(.352,.426)]:
            m.melon('Burnished',(r*cos(a),r*sin(a),z),.011,.011,.012,7,4)
        p=tr(0.,0.,0.,degrees(a))
        m.pipe('GoldCord',[p(r,y,h)for r,y,h in [(.369,-.041,.71),(.394,0.,.607),(.376,.046,.469)]],.005,5)
        if k%7==0:
            m.ring('Burnished',p(.393,0,.546),.061,.01,12,V((cos(a),sin(a),0.)))
    for r in [.139,.244,.269]:m.ring('Burnished',(0.,0.,.8586),r,.0016,48)
    peony(m,0,0,.859,.086)
    return m

def floor_rug(m,d,w,top,wood,field,rim):
    m.part='Sprung maple'
    m.box('OldLacquer',(0.,0.,top*.48),(d-.01,w,top*.932))
    for j in range(32):
        step=w/32
        m.box('Oak' if j%4==2 else wood,(0.,(j-15.5)*step,top-.023),(d,step-.002,.032))
    for h,k in [(.035,'Burnished'),(.082,'Vermilion'),(.126,'GoldCord')]:
        m.box(k,(d*.5,0,h),(.021,w+.016,.017 if k!='Vermilion' else .063))
    m.part='Woven stage'
    m.box(field,(0.,0.,top-.0055),(d-.127,w-.266,.008))
    for s in (-1,1):
        for u,g in [(0.,'GoldCord'),(.04,'Burnished'),(.14,rim),(.183,'Burnished')]:
            y,x=w*.5-.156-u,d*.5-.074-u
            m.box(g,(0,s*y,top+.0003),(2*x,.012,.004))
            m.box(g,(s*x,0.,top+.0003),(.012,2*y-.012,.004))
        for f in arc(-1.,1.,12):
            peony(m,s*(d*.5-.166),f*(w*.5-.347),top+.002,.062,f)
    for j in [-1,0,1]:
        y=j*w*.334
        r=.86 if not j else .671
        for v in (r,r-.105,r-.123):
            m.ring('Burnished',(0,y,top+.002),v,.0038,56)
        for a in arc(0,tau,12)[:-1]:
            peony(m,r*.886*cos(a),y+r*.886*sin(a),top+.003,.084,a)
        peony(m,0.,y,top+.001,r*.44,j*1.18)

def stage():
    m=Kit('SpringDais')
    floor_rug(m,2.947,8.125,.165,'Elm','MountedWoad','PaperScreen')
    # Phoenix crown sweeps up from two carved side stations.
    for s in [-1,1]:
        y=s*3.966
        m.part='Peacock wings'
        for x in [-1.28,1.194]:
            m.post('DeepCeladon',x,y,.151,3.777,.101,12)
            m.lathe('OldLacquer',(x,y,.163),[(0,.179),(.07,.177),(.11,.138),(.26,.111)],12)
            for z in [.411,.5,2.863,3.287,3.414]:
                m.ring('Burnished',(x,y,z),.111,.016,16)
        curtains(m,(0.,y,3.749),X,2.603,3.471,'Jade',.44,False)
        m.box('Timber',(.02,y,3.791),(2.918,.246,.243))
        m.beam('DeepCeladon',(1.19,y,2.853),(1.19,s*3.202,3.678),.127)
        m.beam('Burnished',(1.276,y,2.839),(1.276,s*3.176,3.69),.024)
        lantern(m,(1.11,s*3.411,3.567),.894,.574,'HoneySilk')
        # Articulated gilt tail feathers with lapis eyes. Each stem ends
        # below the top bead, away from the performers' wrist paths.
        for j in range(6):
            def p(t):
                return V((-1.292+.021*j+.059*sin(t*pi),s*(3.921-(.372+j*.522)*t),
                           .284+(.951+j*.381)*t+.242*sin(t*pi)))
            m.pipe('Burnished',[p(t) for t in arc(0.,1.,16)],.022,6)
            for k in range(7):
                t=(k+2.)/10.
                for d in [-1,1]:
                    m.beam('DeepCeladon',p(t),p(t+.13)+Z*(d*.116),.062,.039)
            m.melon('Burnished',p(1.),.045,.149,.164,12,6)
            m.melon('LagoonSilk',p(1.)+X*.024,.04,.099,.109,12,6)
    for z,k,h in [(3.743,'DeepCeladon',.21),(3.856,'Burnished',.049),(3.955,'OldLacquer',.134)]:
        m.box(k,(1.195,0,z),(.264,8.42,h))
    m.box('MountedWoad',(-1.411,0.,2.016),(.061,7.998,3.742))
    # Measured gilt-edged silk. Warp the weave and painted birds together
    # on long shallow folds; no cut-out cards or extra dynamic instances.
    m.part='Nightingales'
    nx,nz=128,9
    cloth=[]
    for j in range(nz+1):
        v=j/nz
        row=[]
        for i in range(nx+1):
            u=i/nx
            phase=(u*23.+.056*sin(u*19.+v*3.1))*2*pi
            relief=(.013-.007*v)*(.81*sin(phase)+.169*sin(phase*2.))
            row.append((-1.356+relief,3.926-7.852*u,.215+3.637*v))
        cloth.append(m.ids(row))
    for i in range(nx):
        for j in range(nz):
            cells=[(j,i),(j+1,i),(j+1,i+1),(j,i+1)]
            m.face('Nightingales',[cloth[t][k]for t,k in cells],[(k/nx,t/nz)for t,k in cells],True)
    for z in [.202,3.864]:
        m.box('Burnished',(-1.338,0.,z),(.033,7.871,.027))
    for s in [-1.,1.]:
        a,b=sorted((0.,s*3.961))
        drape(m,(1.256,a,3.793),(1.256,b,3.793),.44,.397,'MountedWoad',s,.087)
        for j in range(15):
            f=(j+.5)/15
            p=V((1.254,a+f*(b-a),3.397-.44*4*f*(1.-f)))
            tassel(m,p,.163+.114*(j%2),'GoldCord',.016)
    plaque(m,'百鸟朝春',(1.449,0.,3.47),0.,.438,'GoldCord','Ink')
    return m

def wings():
    m=Kit('SpringPractice')
    floor_rug(m,3.713,7.721,.165,'Oak','MountedMadder','GoldCord')
    for s in (-1.,1.):
        y=3.71*s
        m.box('Vermilion',(-1.717,y,1.923),(.169,.194,3.779))
        for off in [1.028,2.971]:
            lantern(m,(-1.284,s*off,3.892),.841,.694,'HideMist')
        curtains(m,(-1.652,1.819*s,3.644),Y,3.58,3.302,'Madder',.334,False)
    m.box('MountedMadder',(-1.781,0,3.787),(.221,7.91,.324))
    plaque(m,'排场房',(-1.461,0.,3.51),0.,.421,'GoldCord','MountedMadder')
    return m

def author():
    yield from (baton(),folio(),towel(),drum(),stage(),wings())
