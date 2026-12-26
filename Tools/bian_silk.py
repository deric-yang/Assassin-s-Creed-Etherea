"""Rafter drapes, a small sprung stage and the bronze-pinned silk tables.
Each prop carried in the scene has a separate pivot in the hand workshop.
Named sockets are in the performer frame in silk_tracks, not on world axes.
"""
from bian_mesh import *
from math import degrees
from bian_precincts import plaque,lantern
from bian_studio import cup,saucer,curtains,tassel
from bian_dusk import drape
from silk_cast import PODIUM,TOP,SCREENS
from bian_wine_tables import screen

def peony(m,x,y,z,d,turn=0.,key='Burnished'):
    # Two intercut cinquefoil rings. Keep the inlaid border above its seat.
    for k in range(5):
        for angle,r,w,span,tint in [(turn+tau*k/5,.67,.159,.366,key),
                (turn+tau*(k+.5)/5,.433,.175,.319,'GoldCord')]:
            v=V((cos(angle),sin(angle),0))
            c=V((x,y,z))+v*d*r
            m.box(tint,c,(d*span,d*w,.0013),degrees(angle)+28.)
    m.post('Brass',x,y,z,.0021,d*.118,8)

def stage():
    m=Kit('SilkFootlights')
    m.part='Maple boards'
    h=PODIUM
    m.box('OldLacquer',(0,0,h*.481),(3.967,8.577,h*.901))
    for i in range(31):
        m.box('Elm' if i%4!=1 else 'Oak',(0,(i-15)*.276,h-.022),(3.966,.274,.044))
    for z,k in [(.041,'Timber'),(.094,'Vermilion'),(.14,'Burnished')]:
        m.box(k,(1.99,0,z),(.022,8.578,.022 if z>.12 else .052))
    m.part='Wine carpet'
    m.box('MountedMadder',(.413,0,h+.003),(2.856,7.962,.009))
    for k,wd in enumerate([.0,.045,.162,.186]):
        dye='GoldCord' if k<2 else 'Burnished'
        for s in [-1,1]:
            m.box(dye,(.413+(1.416-wd)*s,0,h+.008),(.011,7.923-2*wd,.003))
            m.box(dye,(.413,(3.961-wd)*s,h+.008),(2.827-2*wd,.011,.003))
    for s in [-1.,1.]:
        for v in arc(-3.625,3.625,25):
            peony(m,.413+s*1.313,v,h+.009,.073,.715*v)
        for v in arc(-1.13,1.13,9):peony(m,.413+v,3.854*s,h+.009,.086,v*2)
    for t in [-1.541,1.541]:
        c=V((.796,t,h+.009))
        for k in range(12):
            a=tau*k/12.
            peony(m,c.x+.6*cos(a),c.y+.6*sin(a),c.z,.096,a)
        for r in [.481,.69,.716]:m.ring('Burnished',c,r,.0041,64)
        peony(m,*c,.346,turn=t)
    m.part='Silk arch'
    for s in (-1.,1.):
        t=s*4.225
        m.post('Vermilion',1.874,t,h,3.814,.104)
        m.post('Elm',-1.856,t,h,3.834,.118)
        for z in [.43,2.931,3.354]:
            m.ring('Burnished',(1.874,t,z),.113,.026)
        m.box('Timber',(0,t,3.91),(4.217,.199,.22))
        curtains(m,(.007,t,3.66),X,3.781,3.359,'Madder',.36)
        m.beam('Elm',(1.866,t,3.097),(1.866,t-s*.814,3.863),.124)
    m.box('OldLacquer',(1.879,0,3.813),(.227,8.715,.311))
    m.box('Burnished',(1.879,0,3.917),(.231,8.733,.038))
    for j in range(3):
        a,b=-4.228+j*2.818,-4.228+(j+1)*2.818
        drape(m,(2.001,a,3.71),(2.001,b,3.71),.418,.364,'MountedMadder',j,.134)
        for k in range(7):
            t=(k+.5)/7
            p=V((1.839,a+(b-a)*t,3.098-.4*4*t*(1.-t)))
            m.rod('Burnished',(1.839,p.y,3.697),p,.007,5)
            tassel(m,p,.244 if k%2==0 else .171,'Vermilion',.019)
    for s in [-1,1]:
        lantern(m,(-1.311,s*2.394,3.825),.96,.639,'HoneySilk')
        m.rod('Burnished',(1.911,s*1.93,3.521),(1.911,s*1.93,4.06),.022,6)
    plaque(m,'小春台',(2.116,0.,3.579),0.,.394,'GoldCord','OldLacquer')
    return m

def port():
    m=Kit('SilkDoors')
    m.part='Hanging gates'
    for side in (-1,1):
        t=1.846*side
        m.post('Vermilion',0,t,.05,3.971,.113)
        m.lathe('OldLacquer',(0,t,0),[(.01,.193),(.073,.168),(.126,.167),(.16,.124),(.32,.121)],12)
        for h in [.244,.32,2.347,3.532]:
            m.ring('Burnished',(0,t,h),.127,.017)
        m.beam('Vermilion',(0,t,2.962),(0,t-.764*side,3.77),.113)
        m.beam('GoldCord',(.071,t,3.),(.071,t-.683*side,3.77),.027)
        lantern(m,(.319,t*.869,3.699),.962,.588,'WickRed')
        lantern(m,(-.288,t*.869,3.691),.78,.482,'HoneySilk')
        plaque(m,'一曲新词' if side<0 else '一杯新酿',(.121,t,1.844),0.,.248,'GoldCord','Ink',True)
    for z,h,key in [(3.657,.134,'Timber'),(3.806,.191,'Vermilion'),(3.773,.031,'Burnished')]:
        m.box(key,(0.,0.,z),(.326 if h<.045 else .293,4.023,h))
    curtains(m,(0.,0.,3.566),Y,3.568,3.476,'Madder',.278,False)
    for k,y in enumerate(arc(-1.713,1.713,30)):
        beads=int(6.37+16.4*abs(y/1.73)**1.678+2.1*cos(k*1.281))
        p=V((.078,y,3.499))
        m.rod('Brass',p,p-Z*beads*.061,.008,4)
        for j in range(beads):
            t=p-Z*.061*(j+.65)
            m.melon('Porcelain' if j%4 else 'Celadon',t,.022,.022,.03,6,4)
        tassel(m,p-Z*(beads*.061),.195,'Vermilion' if k%2 else 'GoldCord',.017)
    plaque(m,'花厅',(.236,0,3.536),0,.536,'GoldCord','OldLacquer')
    plaque(m,'留春',(-.236,0,3.536),180.,.436,'GoldCord','Ink')
    return m

def furniture(key,w,d,h):
    m=Kit(key)
    m.part='Elm tenons'
    for delta,extra,tint,height in [(.111,.057,'OldLacquer',.088),(.071,.062,'Burnished',.018),
             (.048,.001,'Vermilion',.034),(.014,0.,'Timber',.028)]:
        m.box(tint,(0,0,h-delta),(w-extra,d-extra,height))
    for s in [-1,1]:
        x=(w*.5-.091)*s
        for t in [-1,1]:
            y=(d*.5-.091)*t
            m.post('OldLacquer',x,y,.012,h-.13,.049,10,.056)
            for z in [.044,h-.257]:
                m.post('Burnished',x,y,z,.028,.059,10,.058)
                m.ring('Vermilion',(x,y,z+.029),.051,.014,10)
            m.beam('Timber',(x,y,h-.347),(x-s*.223,y,h-.128),.051)
            m.beam('OldLacquer',(x,y,h-.347),(x,y-t*.188,h-.127),.046)
            peony(m,x,y,h+.001,.052)
        m.box('OldLacquer',(x,0,.184),(.056,d-.172,.068))
        m.box('Burnished',(0,(d*.5-.04)*s,h+.001),(w-.08,.007,.003))
        m.box('Burnished',((w*.5-.04)*s,0,h+.001),(.007,d-.08,.003))
    m.box('OldLacquer',(0,0,.217),(w-.174,.054,.067))
    return m
def vessel(wine):
    # Tip (+.209,0,+.106) and rear handle (-.137,0,+.012).
    m=Kit('SilkEwer' if wine else 'SilkKettle')
    dye='Porcelain' if wine else 'Celadon'
    m.part='Pot'
    size=1. if wine else 1.096
    curve=[(-.103,.007),(-.104,.061),(-.095,.068),(-.083,.064),
           (-.062,.088),(-.021,.102),(.022,.091),(.061,.061),(.089,.047),(.101,.051)]
    m.lathe(dye,(0.,0.,0.),[(a,b*size)for a,b in curve],30)
    m.lathe('Burnished',(0.,0.,0.),[(.098,.053),(.106,.064),(.112,.059),(.114,.053)],24)
    m.lathe(dye,(0.,0.,0.),[(.111,.051),(.118,.036),(.127,.014),(.129,.006)],24)
    m.melon('Jade',(0.,0.,.138),.018,.018,.017,12,7)
    for z,r in [(-.09,.067),(-.061,.089),(.072,.056)]:
        m.ring('Burnished',(0.,0.,z),r*size,.0027,24)
    m.part='Swan neck'
    m.pipe(dye,[V((x,0,z))for x,z in [(.072,-.047),(.11,-.023),(.133,.003),
            (.146,.037),(.157,.073),(.174,.091),(.191,.099),(.207,.106)]],
            [.047,.043,.034,.026,.016,.014,.012,.015],14,Y)
    m.rod('Burnished',(.201,0,.103),(.209,0,.106),.015,14,.016)
    m.rod('Hare',(.206,0,.105),(.210,0,.106),.012,14)
    m.pipe('Burnished',[V((x,0,z))for x,z in [(-.063,-.057),(-.11,-.074),(-.131,-.057),
           (-.137,-.036),(-.137,.059),(-.123,.089),(-.083,.091),(-.046,.069)]],.012,12,Y)
    m.post('OldLacquer',-.137,0.,-.036,.095,.015,12)
    for z in arc(-.035,.059,5):m.ring('Brass',(-.137,0.,z),.0157,.001,12)
    for s in [-1.,1.]:
        for j in range(5):
            a=tau*j/5.
            p=V((.024*cos(a),s*.098*size,-.019+.024*sin(a)))
            m.melon('Cinnabar' if wine else 'Burnished',p,.01,.004,.012,8,4)
    return m

def flute():
    m=Kit('SilkFlute')
    # Mouth hole is the centre of the prop. Body +Y points to the right.
    m.rod('Loquat',(0,-.115,0),(0,.553,0),.014,16,.0125)
    for y in [-.119,-.109,-.064,-.052,.043,.081,.47,.481,.492,.532,.545]:
        m.rod('Burnished' if y<.47 else 'OldLacquer',(0,y,0),(0,y+.007,0),.0149,16)
    for y in [0,.138,.218,.247,.277,.34,.371,.403]:
        m.melon('Ink',(-.006,y,.010),.0063,.006,.0051,9,5)
    tassel(m,(0,.493,0),.195,'Vermilion',.013)
    return m

def fan():
    m=Kit('SilkFan')
    m.rod('Timber',(0,0,-.083),(0,0,.213),.011,12,.006)
    for h in [-.082,-.07,.081,.108]:m.ring('Burnished',(0,0,h),.011,.0024,9)
    tassel(m,(0,0,-.088),.166,'Vermilion',.013)
    c=V((0,0,.218))
    m.ring('Burnished',c,.124,.004,42,X)
    m.ring('Vermilion',c,.117,.002,42,X)
    m.rod('HempPaper',c-X*.001,c+X*.001,.122,42,smooth=False)
    for s in [-1,1]:
        d=c+X*.0023*s
        for y in [-.046,.037]:
            p=d+Y*y-Z*.084
            for i in range(8):
                q=p+Z*.019+Y*m.rng.uniform(-.013,.009)
                m.rod('Elm',p,q,.0016,5)
                p=q
                if i>2:
                    a=q+Y*(.017 if i%2 else -.016)+Z*.008
                    m.rod('Elm',p,a,.0011,5)
                    for j in range(5):
                        m.melon('Cinnabar' if i%3 else 'RoseBrocade',
                           a+Y*.006*cos(tau*j/5)+Z*.006*sin(tau*j/5),.0012,.0047,.0047,6,4)
    return m

def serving():
    m=Kit('SilkCup')
    saucer(m,V((0,0,0)),.096,'Hare')
    cup(m,V((0,0,.014)),.085,'Porcelain')
    return m

def author():
    for i,name in enumerate(SCREENS):
        yield screen(i,name)
    yield stage()
    yield port()
    yield furniture('SilkTable',1.84,.854,TOP)
    yield furniture('SilkTeaStand',.795,.656,.714)
    yield furniture('SilkStand',.581,.566,1.579)
    yield serving()
    yield vessel(False)
    yield vessel(True)
    yield flute()
    yield fan()
