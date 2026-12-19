"""Rolling market barrows for the two resident pushers. Axle pivot at ground height.
Profile and stop heights are fitted to the sampled Woodworker and ReedGirl hand tracks.
"""
from bian_mesh import *
from bian_goods import crate,pitcher,weave,bundle,lamp,oil
from bian_carpentry import board
def cart(vendor=False):
    m=Kit('BambooCart' if vendor else 'PorterCart')
    z=1.041 if vendor else 1.058
    w=.394;turn=.322
    m.part='Bed'
    m.rod('Charred',(0,-.536,turn),(0,.536,turn),.056,10)
    for s in (-1,1):
        m.beam('Timber',(-.559,s*.27,.421),(.597,s*.27,.421),.078,.131)
        m.beam('Oak',(-.712,s*.30,z),(-.349,s*.316,.411),.072,.069)
        m.beam('Oak',(-.694,s*.301,z-.04),(.156,s*.326,.546),.049,.048)
        m.beam('Timber',(-.518,s*w,.65),(.588,s*w,.65),.041,.052)
        m.beam('Oak',(-.488,s*w,.558),(.591,s*w,.558),.048,.064)
        for x in (-.484,-.052,.546):
            m.post('Timber',x,s*w,.46,.281,.035,7)
        for x in (-.486,.538):
            for j in range(3):
                m.ring('Straw',(x,s*w,.651+j*.017),.041,.009,9)
        m.rod('Iron',(-.581,s*.312,.795),(-.559,s*.313,.748),.054,9)
    for i in range(7):
        y=(i-3)*.117
        board(m,'Deck',(-.512,y,.521),(.582,y,.521),.116,.054)
    m.part='Yoke'
    m.rod('Oak',(-.71,-.384,z),(-.71,.384,z),.037,12)
    for s in (-1,1):
        for i in range(10):
            m.ring('Cord',(-.71,s*(.137+i*.016),z),.039,.0087,11,Y)
        m.rod('Iron',(-.71,s*.345,z),(-.71,s*.376,z),.043,10)
        m.rod('Bamboo',(-.711,s*.31,z+.02),(-.711,s*.31,z+.191),.024,6)
    m.part='Payload'
    if not vendor:
        crate(m,.242,.071,.528,.545,.561,.476)
        crate(m,.192,.047,1.027,.443,.514,.263)
        bundle(m,-.241,-.176,.528,.774)
        bundle(m,-.31,.151,.533,.595,'ReedOil')
        for x in (.051,.342):
            line=[(x,-.403,.561),(x,-.265,1.254),(x,-.202,1.302),(x,.306,1.302),(x,.408,.569)]
            m.pipe('Straw',line,.014,6)
    else:
        for y in (-.181,.179):
            pitcher(m,-.286,y,.521,.826,'Tea',2)
        weave(m,.214,.0,.523,.903,False)
        for i in range(11):
            a=tau*i/11
            p=V((.214,0,.798))+V((cos(a),sin(a),0))*.136
            q=p+V((cos(a)*.081,sin(a)*.108,m.rng.uniform(.173,.34)))
            m.rod('Pear' if i%3 else 'Green',p,q,.034,7,.024)
            m.rod('Cream',q-Z*.024,q,.026,7,.025)
        m.post('Bamboo',.371,-.38,.524,1.141,.024,7)
        m.rod('Bamboo',(.471,-.38,1.621),(-.061,-.38,1.641),.016,7)
        lamp(m,.079,-.38,1.371,.359,'Amber',True,.364)
    return m
def author():
    yield cart()
    yield cart(True)
