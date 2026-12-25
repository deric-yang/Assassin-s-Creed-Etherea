"""Shuangcha quay. The cut bank, collision, surface and wet mask share one survey.

All metres. Each measured cross-section is x,north low/high,south low/high.
When the two inside ordinates coincide for a reach there is no central bank.
"""
from math import hypot, degrees, atan2, cos, sin, radians
from pathlib import Path

SOUNDINGS=(
 (13.,141.00,148.25,154.40,159.31),
 (18.,141.41,148.56,154.28,159.04),
 (21.,141.84,148.45,150.65,155.15),
 (24.,141.67,147.19,147.19,152.12),
 (27.,141.15,146.33,146.33,151.76),
 (30.,140.07,146.1,146.1,151.52),
 (34.,138.22,144.09,148.47,153.31),
 (39.,135.79,141.66,152.86,157.68),
 (45.,133.82,139.48,155.81,160.52),
 (51.,133.23,138.62,157.42,162.07),
 (58.,134.16,139.51,157.05,161.99),
 (64.,136.21,141.52,155.16,160.28),
 (69.,138.59,144.21,152.73,158.37),
 (74.,141.14,148.33,148.33,156.52),
 (78.,142.26,148.86,148.86,155.40),
 (82.,142.64,148.39,148.39,153.67),
 (84.,143.47,148.39,148.39,152.44),
)
LO,HI=124.,166.
SHOPS={
 (71.25,-11.5):'BambooInn', (71.25,11.5):'WheatKitchen', (88.,12.6):'Dispensary',
}
LION=(104.,146.)
# The public entrance, one bridge between roofs, four street crossings and
# two straight decks for the old towpath. Height is the walking surface.
# The towpath remains passable by pedestrians and the old southward route.
BRIDGES=[
 ('Beam',(17.3,139.65,.04),(17.3,150.23,.04),4.39,.36),
 ('Beam',(17.3,152.47,.04),(17.3,160.94,.04),4.31,.3),
 ('Willow',(37.,134.62,.08),(41.1,143.82,.08),2.55,.86),
 ('Gull',(53.95,155.46,.08),(52.3,163.63,.08),2.48,.46),
 ('Fox',(69.6,146.8,.08),(85.97,146.6,.08),3.96,1.32),
 ('Alley',(58.28,132.47,.08),(55.38,141.04,.08),2.57,.56),
]
# Centre and yaw of each *front*. Local +X points to the river, or
# into a narrow side lane. Modules are 6.5 deep and 7.2 wide.
HOMES=[
 (25.66,132.7,81,1),(33.68,129.56,67,2),
 (42.96,125.09,84,1),(51.47,125.97,87,2),
 (61.49,126.93,104,2),(70.72,129.92,119,1),(79.5,133.2,107,2),
 (42.98,148.99,-95,1),(51.36,147.68,-94,2),
 (61.23,147.63,-82,2),(67.25,164.46,-108,1),
 (77.89,162.27,-102,2),
]
SHOREHOUSE=[('FishMarket',1),('FerryKitchen',2),('FishNet',1),('TideInn',2),('WeaverGallery',2),('RushWorkshop',1),('QuayAle',2)]
TRADE=[0,1,2,3,4,5,6,5,6,3,0,1]
assert len(HOMES)==len(TRADE) and all(q[-1]==SHOREHOUSE[k][1] for q,k in zip(HOMES,TRADE))
# Cross the back lane at first-floor level. Both stairways have their
# own half-landing so one can also enter the upper gallery from outside.
LOFT=((51.68,130.23,3.69),(51.06,143.49,3.69))
LANDINGS=[((28.,140.5,.08),(29.2,144.13,-.93),1.87),
          ((45.5,139.92,.08),(44.63,136.96,-.97),1.79),
          ((61.92,155.38,.08),(62.85,158.24,-.95),1.52),
          ((80.,154.94,.08),(79.24,150.86,-.99),2.27)]
# x,y, top z, tread radius. Gently rising and returning pairs on the
# visitor side. The centre rank takes the two performers in sequence.
PILES=[(98.4+1.61*i,145.45,z,.573) for i,z in enumerate((.56,.92,1.45,2.,2.36,1.93,1.46,1.01,.62))]
PILES+=[(98.4+1.61*i,146.87,z,.573) for i,z in enumerate((.56,.92,1.45,2.,2.36,1.93,1.46,1.01,.62))]
PILES+=[(106.65+1.21*i,151.6+.65*cos(i*1.78),z,.483) for i,z in enumerate((.28,.57,.9,1.28,1.72,1.38,.97,.62))]
PILES+=[(96.46+1.41*i,139.26+.51*sin(i*1.7),z,.489) for i,z in enumerate((.34,.74,1.26,1.72,2.03,1.83,1.33,.95,.55))]
# plan rectangles of the raised spectator circuit, top +4.10
GALLERY=[(88.,121.,129.5,134.),(88.,121.,158.,162.5),(88.,92.5,134.,158.),(116.5,121.,134.,158.)]
STAIRS=[((102.,135.42),(94.,135.42)),((107.,156.58),(115.,156.58))]
POSTS=[(x,y) for x in (88.5,92.11,96.16,100.3,104.5,108.7,112.84,116.89,120.5)
       for y in (129.92,133.72,158.28,162.08)]
POSTS+=[(x,y) for x in (88.5,92.11,116.89,120.5)
        for y in (137.43,141.2,143.75,148.25,150.8,154.57)]
# The top plank bears on the existing two gallery beams. Collision
# includes the tenons. Only the exposed rectangle receives floorboards.
RETURN_RAIL_X=(92.36,116.64)

def landing_seat(i):
    x,y=STAIRS[i][1]
    side=1-2*i
    lo,hi=sorted((x-1.684*side,x+.047*side))
    return lo,hi,y-1.455,y+1.455

def landing_deck(i):
    lo,hi,a,b=landing_seat(i)
    across=GALLERY[i]
    along=GALLERY[2+i]
    if i==0:
        lo,a=along[1],across[3]
    else:
        hi,b=along[0],across[2]
    assert hi-lo>1.45 and b-a>2.8
    return lo,hi,a,b

# Guard gaps at the heads of the two stairs. Each tuple is a horizontal
# screen, waist rail, or plaster wall, with a bottom and a top.
def parapets():
    for y in (129.74,162.26):
        yield (88.42,y),(120.58,y),0.,3.93,'wall'
        yield (88.42,y),(120.58,y),4.1,5.02,'rail'
    for x in (88.3,120.7):
        for a,b in ((129.78,143.75),(148.25,162.22)):
            yield (x,a),(x,b),0.,3.97,'wall'
        yield (x,129.89),(x,162.11),4.1,5.02,'rail'
    for x in RETURN_RAIL_X:yield (x,134.06),(x,157.94),4.1,4.94,'rail'
    for y,a,b in ((133.87,96.15,116.52),(158.13,92.47,112.85)):
        yield (a,y),(b,y),4.1,4.94,'rail'
    # A through door to the rear garden. Its outer wall is pierced facing
    # the cane fields. The court can be reached from either direction.
    for y in (130.,162.):yield (120.75,y),(134.45,y),0.,2.98,'garden'
    for a,b in ((130.,146.58),(149.68,162.)):yield (134.46,a),(134.46,b),0.,2.98,'garden'

# Stone ribbons follow the banks. The south limit of Loam.bin is y=160.
# Beyond that point the short quays have their own raised stone contact.
PAVING=[
 (2.48,((17.3,123.),(17.3,139.91))),
 (2.91,((17.3,149.99),(17.3,152.53))),
 (2.51,((17.15,136.4),(23.85,138.43),(29.1,138.08),(36.47,134.22),(44.19,130.97),(51.5,131.81),(59.,132.5),(67.,135.09),(76.,139.21),(85.19,139.91),(86.85,146.),(91.,146.))),
 (2.16,((30.96,146.35),(34.81,146.23),(39.,147.17),(42.73,151.38),(51.28,153.18),(59.81,152.71),(66.73,149.53),(69.88,146.8))),
 (2.02,((40.98,143.66),(38.87,147.37))),
 (2.02,((53.47,155.73),(53.11,153.11))),
 (1.85,((55.06,141.24),(56.03,143.06),(56.53,147.37),(56.26,153.32))),
 (3.47,((84.18,146.6),(134.21,147.39),(143.,149.79))),
 (2.47,((86.26,146.18),(86.24,131.84),(94.2,124.28),(104.03,120.76))),
 (1.83,((124.45,146.78),(123.61,140.23),(124.39,135.21),(128.26,132.2),(132.25,134.23),(132.12,141.87),(130.9,146.81))),
 (1.87,((125.68,146.78),(127.5,151.25),(125.,155.98),(126.42,159.7))),
]
def load_survey():
    return ('// Generated by Tools/forks.py, centimetres.\n'+
            ''.join('    {'+', '.join(str(round(v*100)) for v in row)+'},\n' for row in SOUNDINGS))
def pile_survey():
    return ('// Generated by Tools/forks.py. Centre, top and tread radius in centimetres.\n'+
            ''.join('    {'+', '.join(f'{v*100:.3f}' for v in row)+'},\n' for row in PILES))
def export():
    folder=Path(__file__).resolve().parents[1]/'Source/Bianjing'
    for name,render in [('RiverForkLines.inl',load_survey),('RiverPileLines.inl',pile_survey)]:
        f=folder/name
        data=render().encode()
        if not f.exists() or f.read_bytes()!=data:f.write_bytes(data)
def banks(x):
    for a,b in zip(SOUNDINGS,SOUNDINGS[1:]):
        if a[0]<=x<=b[0]:
            t=(x-a[0])/(b[0]-a[0])
            return [u+(v-u)*t for u,v in zip(a[1:],b[1:])]
    return None
def afloat(x,y,margin=0.):
    limits=banks(x)
    if not limits:return False
    a,b,c,d=limits
    return a-margin<=y<=b+margin or c-margin<=y<=d+margin

def quay(t):
    end=SOUNDINGS[-1][0]
    for a,b in ((-250.,LO),(HI,250.)):t.slab('Quay_Foundation',13.,185.,a,b,0.,5.5,'Street')
    t.slab('Quay_Foundation',end,185.,LO,HI,0.,5.5,'Street')
    t.slab('Fork_ChannelBed',13.,end,LO,HI,-4.8,.69,'Stone')

def local(x,y,a,u,v,z):
    c=cos(radians(a));s=sin(radians(a))
    return x+c*u-s*v,y+s*u+c*v,z
def ramparts(t,kind,p,q,b,h,w=.146,mat='Timber'):
    dx=q[0]-p[0];dy=q[1]-p[1]
    t.box(kind,((p[0]+q[0])/2,(p[1]+q[1])/2,(b+h)/2),(hypot(dx,dy),w,h-b),mat,degrees(atan2(dy,dx)),dress=False)
def segments(a,b,arch=0.,count=6):
    def at(i):
        u=i/count
        return tuple(q+(r-q)*u+(arch*4*u*(1-u) if j==2 else 0.) for j,(q,r) in enumerate(zip(a,b)))
    for i in range(count):yield at(i),at(i+1)
def bridge(t,a,b,w,arch=0.,rails=True,one=False):
    for i,(p,q) in enumerate(segments(a,b,arch,6 if arch else 1)):
        t.ramp('Fork_Span' if arch else 'Fork_Plank',p[:2],q[:2],p[2],q[2],w,.172,'Deck',dress=False)
        if rails and not (arch and i in (0,5)):
            x,y=q[0]-p[0],q[1]-p[1]
            for side in ((-1,) if one else (-1,1)):
                k=(w/2-.055)*side/hypot(x,y)
                t.ramp('Fork_Baluster',(p[0]-y*k,p[1]+x*k),(q[0]-y*k,q[1]+x*k),p[2]+.836,q[2]+.836,.101,.796,'Timber',dress=False)
def house(t,x,y,yaw,n):
    def panel(u,v,z,d,w,h,mat='Lime'):
        t.box('Fork_House',local(x,y,yaw,u,v,z),(d,w,h),mat,yaw,dress=False)
    panel(0,0,.083,6.71,7.27,.254,'Stone')
    for i in (-1,1):
        panel(0,i*3.49,n*1.744,6.48,.155,n*3.487)
        panel(2.6,i*2.37,1.81,.195,2.18,3.29,'Timber')
        panel(3.14,i*1.29,1.72,.148,.161,3.34,'Timber')
    for z in (.21,3.69)[:n]:
        for u,v,d,w,h in ((-2.421,-.098,.693,3.051,.894),(.133,-2.305,2.12,1.103,.774),(.03,2.43,2.443,1.16,.541)):
            panel(u,v,z+h*.5,d,w,h,'Timber')
    panel(-3.14,0,1.86,.194,7.01,3.38)
    panel(2.6,0,3.13,.222,2.63,.68,'Timber')
    if n==2:
        panel(.48,0,3.568,7.71,7.22,.244,'Deck')
        for i in (-1,1):
            panel(2.44,i*2.29,5.32,.166,2.4,3.25,'Timber')
            panel(4.19,i*2.41,4.11,.103,2.22,.84,'Timber')
        panel(-3.14,0,5.33,.168,7.01,3.28)
    for i in (-1,1):
        for (a,h),(b,g) in zip(ROOFLINE,ROOFLINE[1:]):
            t.ramp('Fork_Slope',local(x,y,yaw,i*a,0,0)[:2],local(x,y,yaw,i*b,0,0)[:2],n*3.45+h,n*3.45+g,8.27 if n==2 else 7.62,.198,'Tile',dress=False)
ROOFLINE=((0.,2.21),(1.48,1.31),(2.8,.71),(3.71,.451),(4.58,.332))

ACCESS=[((43.34,131.53,.052),(50.84,131.53,3.69)),((42.95,142.38,.04),(50.22,142.38,3.69))]
# A few pitches are solid actors in the dressed city. Use the same
# roof traces in both levels, keeping the festival arena open to the sky.
def loft_edges():
    """The two stairways arrive from the west. Rails, not the stair
    treads, must leave a gap on that side of the covered gallery."""
    (x,y,z),(X,Y,_)=LOFT
    radius=1.035*hypot(X-x,Y-y)/(Y-y)
    for west in (True,False):
        low,high=(ACCESS[0][1][1]+.86,ACCESS[1][1][1]-.86) if west else (y+.11,Y-.11)
        def point(v):
            return x+(X-x)*(v-y)/(Y-y)+(-radius if west else radius),v,z
        yield point(low),point(high)

def loft_railposts():
    # Paired columns. Keep the lower parts out of the two stair mouths.
    for i,(a,b) in enumerate(loft_edges()):
        for t in ((0.,.32,.672,1.) if not i else (.022,.286,.504,.735,.978)):
            yield i,t,tuple(p+t*(q-p) for p,q in zip(a,b))

def hall(t):
    for x1,x2,y1,y2 in GALLERY:t.slab('Drum_Gallery',x1,x2,y1,y2,4.1,.287,'Deck',dress=False)
    for p,q,b,h,style in parapets():
        ramparts(t,'Drum_Rail',p,q,b,h,.109 if style=='rail' else .239,'Timber' if style=='rail' else 'Lime')
    for x,y in POSTS:t.box('Drum_Column',(x,y,3.762),(.316,.316,7.526),'Vermilion',dress=False)
    for i,(a,b) in enumerate(STAIRS):
        x,y=b
        bridge(t,(*a,.02),(*b,4.10),2.25,0.,True,True)
        side=1-2*i
        lo,hi,low,high=landing_seat(i)
        t.slab('Drum_Landing',lo,hi,low,high,4.10,.245,'Deck',dress=False)
        ramparts(t,'Drum_Rail',(lo,y+side*1.11),(hi,y+side*1.11),4.1,4.94)
    for x,y,h,r in PILES:
        t.box('Drum_Step',(x,y,h/2),(1.455*r,1.455*r,h),'Vermilion',45.,dress=False)
    for x,y,width,axis in CANOPIES:
        for d in (-1,1):
            for (a,h),(b,g) in zip(EAVE,EAVE[1:]):
                t.ramp('Drum_Eave',local(x,y,axis,d*a,0,0)[:2],local(x,y,axis,d*b,0,0)[:2],h,g,width,.194,'Tile',dress=False)
    # A stone table and surfaces of the piled rockery, leaving two routes around it.
    for x,y,r,h in ROCKS:t.box('Drum_Taihu',(x,y,h*.45),(r*1.49,r*1.25,h*.88),'Stone',19.,dress=False)
CANOPIES=[(104.5,131.75,34.46,90),(104.5,160.25,34.46,90),(90.25,146.,22.61,0),(118.75,146.,22.61,0)]
EAVE=((0.,9.26),(.92,8.59),(1.91,8.03),(2.66,7.76),(3.19,7.61))
ROCKS=[(127.,134.74,1.82,3.75),(128.8,135.63,1.65,3.09),(126.13,136.15,1.11,1.82),
       (129.8,138.,.78,1.28),(131.8,155.2,1.43,4.03),(130.33,156.4,1.18,2.22),
       (128.9,156.4,1.06,1.68),(127.6,155.7,.77,.94)]
def retire(box):
    x,y,_=box['p']
    return (box['name'].startswith('Farm_') and 18.72<x<36.45 and 126.<y<140.6
            and box['name'] not in ('Farm_Landing','Farm_Pile','Farm_Braid','Farm_Brink','Farm_Railing'))
def cleared(q):
    x,y,_=q['p']
    key=q.get('name',q.get('mesh',''))
    # Preserve the fields outside, the older landing and the observatory kit.
    if key in ('Tree','Thicket','Sophora','Leaves') and 94.74<x<96.54 and -12.8<y<-10.9:return True
    if key=='ReedBarn' and (x,y)==(28.4,157.3):return False
    if key in ('ReedLip','FenInlet') and 12.7<x<13.4 and 130.<y<165.99:return True
    if 11.5<x<138.95 and 120.54<y<166.3:return True
    return 82.<x<138.7 and 166.29<y<171.7

def blockout(t):
    t.boxes[:]=[q for q in t.boxes if not retire(q)]
    for _,a,b,w,h in BRIDGES:bridge(t,a,b,w,h)
    for a,b,w in LANDINGS:bridge(t,a,b,w,rails=False)
    bridge(t,*LOFT,2.18,rails=False)
    # One unobstructed side at either end connects to both sets of steps.
    for p,q in loft_edges():
        ramparts(t,'Fork_Rail',p,q,3.69,4.54)
    for a,b in ACCESS:bridge(t,a,b,1.83)
    t.slab("Fork_Step",50.05,51.96,141.33,143.42,3.69,.218,"Deck",dress=False)
    for p in HOMES:house(t,*p)
    hall(t)
    import orchards
    orchards.blockout(t)

def place(s):
    for a in (s.things,s.solids,s.lights):
        a[:]=[q for q in a if not cleared(q)]
    import orchards
    orchards.place(s)
    from ferry_dress import quarter
    quarter(s)
if __name__=='__main__':export()
