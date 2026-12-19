"""Four active landings. The dressed map and the traversal map share these solids."""


BOW=23.405
STERN=30.218
CENTRE=7.653
WALK=24.49
PORTER=24.925
BOTTOM=-.845
LOW=7.87
HIGH=9.26
TOP=-.338
BOARD=1.656
DECK=-.36
TRADES={
    194:('InkMaster',11.227,23.205,165.,'Point'),
    195:('Embroiderer',-10.793,16.842,0.,'Nod'),
    196:('Fisher',-10.551,19.544,-92.,'Pick'),
    197:('Matron',10.779,-41.782,180.,'Call'),
    199:('SilkDyer',-10.759,-41.324,0.,'Nod'),
    200:('Runner',-10.324,-35.719,172.,'Point')
}
def arrange(at,go,actors,preferred):
    go(193,[(7.449,PORTER),(10.912,PORTER)],'Pick',slow=True)
    a=actors[193]
    a.update(grade=dict(axis=0,knots=[[LOW,BOTTOM],[HIGH,TOP],[HIGH+.09,DECK]]))
    preferred[193]='Hauler'
    for i,(body,x,y,yaw,idle) in TRADES.items():
        preferred[i]=body
        at(i,x,y,yaw,idle)
    go(198,[(10.746,-35.145),(10.746,-32.704)],'Nod',slow=True)
    preferred[198]='Woodworker'
    for i in range(194,201):actors[i].update(grade=dict(axis=0,knots=[[0.,DECK]]))

def blockout(w):
    b=w.box
    more=dict(dress=False)
    w.slab('Lighter_Deck',6.686,8.61,BOW+.337,STERN-.39,BOTTOM,.579,'Deck',**more)
    w.ramp('Gangway_Deck',(LOW,WALK),(HIGH,WALK),BOTTOM,TOP,BOARD,.147,'Deck',**more)
    # A pair of low beams flank the single movable plank.
    for k in (-1,1):
        y=WALK+k*(BOARD*.5-.033)
        w.ramp('Plank_Rim',(LOW,y),(HIGH,y),BOTTOM+.054,TOP+.054,.071,.064,'Deck',**more)
    b('Lighter_Rail',(6.71,25.12,BOTTOM+.142),(.161,2.617,.347),'Timber',**more)
    b('Lighter_Fore',(CENTRE,23.74,BOTTOM+.116),(1.621,.226,.289),'Deck',**more)
    b('Lighter_Rail',(8.583,25.873,BOTTOM+.135),(.164,1.02,.34),'Deck',**more)
    for name,x,y,dx,dy,h in [
        ('Sheaves',7.76,25.858,1.43,.827,.758), ('Hold',7.65,27.838,1.902,2.866,1.563),
        ('Stern',7.65,29.516,1.43,.352,.36),
        ('Porter_Rest',11.423,24.939,.654,1.181,.601), ('Bow_Box',6.992,24.929,.544,.868,.481), ('Grain_Book',10.555,23.278,.455,.803,.84),
        ('Winder',-10.132,16.842,.659,1.12,1.273),('Cocoons',-10.539,18.783,1.112,.612,.713),
        ('Silk_Shelter',-11.171,24.5,.891,2.301,2.713),
        ('Cocoons',-10.399,14.669,1.064,.487,.424),
        ('Mill_Jars',10.09,-41.782,.565,1.263,.92),('Oil_Chest',11.415,-44.503,.91,2.304,1.376),
        ('Oil_Rest',10.705,-35.973,.974,.531,.736),('Oil_Rest',10.727,-31.917,.922,.487,.739),
        ('Dye_Bath',-10.177,-41.324,.619,1.217,.802),('Cloth_Rolls',-11.152,-35.711,.733,1.424,1.162),
        ('Drying_Frame',-11.576,-43.034,.308,5.428,2.457),
        ('Deep_Vat',-10.672,-44.238,.956,.97,.945),('Light_Vat',-10.342,-45.283,.708,.737,.765),
        ('Dye_Chest',-10.562,-42.711,.781,.857,.736),('Dye_Rest',-9.794,-43.618,.542,.54,.663)
    ]:
        z=BOTTOM if 0<x<9 else DECK
        b('Quay_'+name,(x,y,z+h*.5),(dx,dy,h),'Deck',**more)

def place(w):
    mid=(BOW+STERN)*.5
    w.put('GrainLighter',(CENTRE,mid,BOTTOM),0,1,'Wharf/Rice')
    w.put('GrainTally',(10.,24.,DECK),0,1,'Wharf/Rice',76)
    w.glow((10.316,25.47,1.639),237,3.711,2498)
    w.glow((6.968,29.371,.31),139,3.121,2258)
    w.glow((7.331,23.668,.652),188,2.831,2415)

    w.put('MulberryRack',(-10.,16.,DECK),0,1,'Wharf/Silk',82)
    w.put('SilkHouse',(-10.,24.5,DECK),0,1,'Wharf/Silk',107)
    w.glow((-10.247,24.5,2.61),322,3.83,2624)
    w.put('WindLengths',(-10.,-42.,DECK),0,1,'Wharf/Dye',109)
    w.glow((-10.42,-44.41,1.706),291,3.77,2336)
    w.put('SampleTable',(-10.,-35.711,DECK),0,1,'Wharf/Dye',70)
    w.put('OilMerchants',(10.,-42.,DECK),0,1,'Wharf/Oil',130)
    w.put('JarQueue',(10.,-34.,DECK),0,1,'Wharf/Oil',74)
    w.glow((10.773,-44.503,2.33),596,4.55,2132)
    w.glow((10.009,-41.904,.646),105,2.25,1958)
