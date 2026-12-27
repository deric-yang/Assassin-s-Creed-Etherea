"""Three houses read from the two stair landings. Optional room dividers
are one or two bays, so that shutters can close without changing a floor.
The only characters here are carved using the game's existing typefaces.
"""
from bian_mesh import *
from bian_silk import peony,furniture
from bian_precincts import plaque,lantern
from bian_studio import curtains,tassel,cup,saucer
from bian_dusk import drape
from math import degrees

def marker(key,label,hue,lining,ornament='HoneySilk',width=.34):
    m=Kit(key)
    m.part='Sliding bronze catches'
    span=(len(label)*1.09+.57)*width
    for d in (-1,1):
        y=d*span*.369
        m.post('Brass',0.,y,.063,.57,.012,7)
        m.ring('Brass',(0.,y,.036),.042,.011,10,X)
    plaque(m,label,(.036,0.,-.195),0,width,hue,lining)
    plaque(m,label,(-.036,0.,-.195),180,width,hue,lining)
    for s in [-1,1]:
        y=s*(.5*span+.022)
        m.rod('OldLacquer',(0.,y,-.19-width*.66),(0.,y,-.19+width*.66),.024,8)
        tassel(m,V((0.,y,-.19-width*.66)),.231,ornament,.021)
    return m

def guide():
    m=Kit('HouseDirectory')
    m.part='Stairway wayfinding'
    for s in [-1,1]:
        m.post('OldLacquer',0,.426*s,.03,2.251,.064,8)
        m.box('Timber',(0.,s*.426,.042),(.481,.156,.084))
        m.lathe('Burnished',(0,.426*s,2.064),[(0.,.061),(.039,.087),(.095,.064),(.184,.028)],10)
    for i,(hue,back,key) in enumerate([('SeaFoam','DeepCeladon','四层汤浴'),('GoldCord','MountedMadder','三层花楼'),
                                       ('HideLight','Reserve','二层歌舞'),('Hemp','OldLacquer','一层酒席')]):
        z=1.815-i*.456
        for d in [-1,1]:plaque(m,key,(d*.043,0,z),0 if d>0 else 180,.181,hue,back)
    return m

def stripe(m,key,z,w,x,gap=.271):
    n=max(1,round(w/gap))
    for j in range(n):
        y0=w*j/n-.5*w
        m.beam(key,(x,y0,z),(x,y0+w/(2*n),z+.106),.018)
        m.beam(key,(x,y0+w/(2*n),z+.106),(x,y0+w/n,z),.018)

def entry(name,label,w,colour,text,light,couplets,curtain=None,bead=False):
    m=Kit(name)
    lintel='OldLacquer'
    for sg in (-1,1):
        m.part='Fluted stiles'
        y=sg*(.5*w-.124)
        m.post(colour,0.,y,.137,3.755,.12,12)
        m.lathe(lintel,(0.,y,0),[(0,.198),(.066,.198),(.116,.179),(.139,.121),(.297,.13)],12)
        for v in [.312,.394,2.976,3.526]:
            m.ring('Burnished',(0.,y,v),.131,.016)
        m.beam(colour,(0.,y,2.866),(0.,y-.716*sg,3.66),.142)
        m.beam('Brass',(.093,y,2.866),(.093,y-.716*sg,3.66),.024)
        lantern(m,(.235,y-sg*.28,3.697),1.002,.634,light)
        lantern(m,(-.213,y-sg*.207,3.677),.814,.481,'HoneySilk')
        if couplets:plaque(m,couplets[sg>0],(.141,y,1.844),0,.251,text,lintel,True)
    m.part='Gold chevron frieze'
    for z,t,d,k in [(3.639,.186,.241,lintel),(3.761,.061,.299,'Burnished'),
                    (3.847,.183,.243,colour),(3.951,.044,.263,'GoldCord')]:
        m.box(k,(0.,0.,z),(d,w+.041,t))
    stripe(m,'Brass',3.796,w,.147)
    if curtain:
        curtains(m,(-.025,0.,3.517),Y,w-.346,3.377,curtain,.302,False)
        drape(m,(.116,-w*.481,3.558),(.116,w*.481,3.558),.382,.294,
              'MountedMadder' if curtain=='Madder' else 'MountedHemp',0.,.058)
    if bead:
        m.part='Graded jade and glass drops'
        for j,t in enumerate(arc(-1.,1.,27)):
            n=int(7.+19.*t*t+2.18*cos(j*1.72))
            start=V((-.079,.431*w*t,3.423))
            end=start-Z*.047*n
            m.rod('Brass',start,end,.0053,4)
            for k in range(n):
                m.melon('GoldCord' if k%5==3 else 'Porcelain',start-Z*(k+.5)*.047,.016,.016,.021,5,3)
            tassel(m,end,.131 if j%2 else .193,'MountedMadder',.014)
    plaque(m,label,(.201,0.,3.42),0.,.371,text,lintel)
    plaque(m,'回廊',(-.191,0.,3.49),180.,.276,'Burnished',lintel)
    return m

def wall(evening):
    # A solid lower panel, open struts and a backlit rice-paper middle.
    # Centre of the floor span at the origin, front towards +X.
    m=Kit('RougePanel' if evening else 'MistPanel')
    trim='MountedMadder' if evening else 'DeepCeladon'
    field='OldLacquer' if evening else 'Charred'
    paper='HideMist' if evening else 'Porcelain'
    m.part='Folded window'
    m.box(field,(0.,0.,1.999),(.099,3.986,3.998))
    for side in (-1,1):
        for z,h,k in [(.076,.143,trim),(.313,.344,'Timber'),(.54,.094,'Burnished'),
                      (.691,.208,trim),(3.27,.079,'Burnished'),(3.719,.467,trim)]:
            m.box(k,(.059*side,0,z),(.054,3.99,h))
        for v in [-1.965,-1.,0.,1.,1.965]:
            m.box(field,(.07*side,v,1.972),(.091,.074,3.942))
        for v in [-1.477,-.498,.498,1.477]:
            m.box(paper,(.058*side,v,2.015),(.024,.91,2.414))
            m.box(field,(.087*side,v,.317),(.054,.723,.216))
            m.box('Brass',(.122*side,v,.319),(.021,.069,.068),0)
            for t in [-1.,1.]:
                if not evening:
                    for j in range(3):
                        m.box(field,(.082*side,v+t*(.071+j*.143),2.018),(.029,.027,2.417))
                else:
                    m.box(field,(.088*side,v+t*.339,2.032),(.035,.023,2.38))
                for z in [1.133,2.851]:
                    m.box(field,(.082*side,v,z+.114*t),(.049,.891,.03))
                    if evening:
                        m.beam(field,(.088*side,v-.317,z),(.088*side,v+.317,z+.559*t),.027)
                        m.beam(field,(.088*side,v+.317,z),(.088*side,v-.317,z+.559*t),.027)
            if evening:
                m.ring(trim,(.086*side,v,2.021),.315,.023,24,X)
                m.ring('Burnished',(.087*side,v,2.021),.28,.012,24,X)
                for j in range(5):
                    a=j*tau/5
                    p=V((.082*side,v+.106*cos(a),2.021+.106*sin(a)))
                    m.ring(trim,p,.084,.018,8,X)
            else:
                for z in [1.524,1.682,2.32,2.479]:
                    m.box(field,(.085*side,v,z),(.045,.923,.029))
        stripe(m,'Brass',3.336,3.932,.071*side,.215)
    return m

def runner(rose):
    m=Kit('RougeCarpet' if rose else 'MistMat')
    m.part='Braided border'
    if rose:
        m.box('MountedMadder',(0.,0.,.0059),(2.966,3.884,.009))
        for s in (-1.,1.):
            for g,tint in [(.0,'GoldCord'),(.042,'Burnished'),(.123,'Burnished'),(.151,'OldLacquer')]:
                x,y=1.461-g,1.921-g
                m.box(tint,(0.,s*y,.011),(2*x,.012,.0039))
                m.box(tint,(s*x,0.,.011),(.012,2*y-.013,.0039))
            for t in arc(-1.56,1.56,8):peony(m,s*1.157,t,.012,.107,s*t*.374)
        for k in range(8):
            a=tau*k/8
            m.ring('Burnished',(.491*cos(a),.491*sin(a),.011),.339,.0057,24)
        peony(m,0.,0.,.009,.397)
    else:
        for j in range(27):
            m.box('Bamboo',((j-13)*.084,0.,.0059),(.078,3.508,.012))
        for s in (-1.,1.):
            for k in [.092,.762,1.41]:
                m.box('DeepCeladon',(0,s*k,.012),(2.272,.031,.005))
    return m

def couch():
    m=furniture('RougeCouch',.912,2.401,.397)
    m.part='Bolsters'
    m.box('MountedMadder',(0.,0.,.432),(.917,2.408,.071))
    m.box('MountedMadder',(.002,0.,.468),(.896,2.362,.055))
    for s in (-1,1):
        m.rod('MountedHemp',(-.373,1.035*s,.636),(.361,1.035*s,.636),.154,16)
        for x in [-.359,-.282,.271,.356]:
            m.ring('Burnished',(x,s*1.035,.636),.155,.013,16,X)
        m.melon('Burnished',(.367,1.035*s,.641),.021,.049,.049,10)
        m.box('OldLacquer',(-.426,s*1.093,.598),(.087,.08,.658))
    m.box('Vermilion',(-.438,0.,.691),(.06,2.178,.49))
    for j in range(17):
        m.box('Brass',(-.399,(j-8)*.129,.738),(.018,.019,.334))
    return m

def candle():
    m=Kit('RougeCandle')
    m.part='Wax and reflected bloom'
    m.lathe('Brass',(0.,0.,0.),[(0.,.113),(.026,.127),(.06,.071),(.077,.036),
        (.19,.021),(.217,.084),(.23,.134),(.247,.139),(.25,.041)],20)
    m.post('Cinnabar',0,0,.25,.242,.045,16)
    for j in range(9):
        a=tau*j/9.
        m.melon('RoseBrocade',(.043*cos(a),.043*sin(a),.473),.007,.007,.022+.055*m.rng.random(),6)
    m.post('Charred',0,0,.491,.026,.006,6)
    m.lathe('Amber',(0,0,.508),[(0.,.011),(.03,.022),(.119,.003)],10)
    m.melon('WickCore',(.014,0,.537),.012,.015,.035)
    return m

def invitation():
    # A double-sided placard on the beam across the approach. The
    # peony tassels mark the turn even before one can read the title.
    m=marker('RougeSummons','绛绡院留宿','HempPaper','MountedMadder','GoldCord',.407)
    m.part='Canopy over the lane'
    m.box('OldLacquer',(0,0,.561),(.198,3.623,.136))
    m.box('Burnished',(0,0,.498),(.212,3.651,.023))
    for s in (-1,1):
        y=1.516*s
        m.post('OldLacquer',0,y,.563,.267,.064)
        m.post('Burnished',0,y,.102,.431,.017)
        lantern(m,(0,y,.172),.992,.423,'WickRed')
        m.ring('Burnished',(0,s*1.211,.29),.099,.014,12,X)
        for j in range(2):
            co=[(.111,s*(.01+u*1.616),.442-.237*sin(pi*u)+j*.031) for u in arc(0,1,16)]
            m.pipe('Vermilion' if j else 'GoldCord',co,.021 if j else .013,7)
        for k in range(3):
            tassel(m,V((.114,.281*k*s+.361*s,-.486)),.143-.018*k,'GoldCord',.014)
    return m

def author():
    yield invitation()
    for key,label,hue,bg,edge,w in [
        ('TheatreWay','二层歌舞','PaperScreen','Reserve','GoldCord',.322),
        ('HouseWay','三层绛绡院','HideLight','MountedMadder','RoseBrocade',.323),
        ('CisternWay','四层汤浴','SeaFoam','DeepCeladon','SeaFoam',.328),
        ('RougeStay','留宿处','GoldCord','MountedMadder','Vermilion',.324),
        ('RougePearRoom','梨雪阁','HempPaper','MountedMadder','Vermilion',.291),
        ('RougePlumRoom','绫香阁','HideLight','MountedMadder','Vermilion',.291),
        ('RougeHouse','绛绡院花楼','GoldCord','MountedMadder','Vermilion',.471),
        ('RougeLute','听曲','GoldCord','Ink','Brass',.282),
        ('SpringBell','金石部','PaperScreen','DeepCeladon','Brass',.322),
        ('SpringWardrobe','妆楼','PaperScreen','Reserve','GoldCord',.319),
        ('SpringSeat','听舞席','GoldCord','Reserve','HideGold',.357),
        ('SpringStrings','丝竹部','HideLight','DeepCeladon','Brass',.291),
        ('MistDress','更衣','SeaFoam','DeepCeladon','BambooWhite',.327),
        ('MistHearth','煮水间','HempPaper','Charred','GoldCord',.293),
        ('MistRest','歇脚','SeaFoam','DeepCeladon','BambooWhite',.329),
        ('MistPrivate','兰汤','HempPaper','DeepCeladon','SeaFoam',.308),
        ('MistOpen','热池','SeaFoam','DeepCeladon','BambooWhite',.417)]:
        yield marker(key,label,hue,bg,edge,w)
    yield guide()
    yield entry('RougeGate','绛绡院',3.084,'MountedMadder','GoldCord','WickRed',['相逢是客','今夜留人'],'Madder',True)
    yield entry('RougeVeil','兰房',3.351,'Vermilion','HideLight','HideGold',None,'Madder',True)
    yield entry('SpringGate','听舞席',3.04,'DeepCeladon','HideLight','HoneySilk',None,'Jade')
    yield entry('MistGate','云津汤院',3.224,'DeepCeladon','SeaFoam','LagoonSilk',['洗尽风尘','留香满袖'],'DrySilk')
    yield wall(True)
    yield wall(False)
    yield runner(True)
    yield runner(False)
    yield couch()
    yield candle()
    yield furniture('RougeDesk',.711,2.21,.928)
    yield furniture('RougeTray',.694,2.055,.787)
    yield furniture('RougeStand',.54,.52,.716)
