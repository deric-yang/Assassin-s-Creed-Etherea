"""Playable geometry of Willow Court. Metres, front door facing the market (negative Y).
Floor, handholds, door gaps, furnishings and shadow gallery are shared across builds.
"""
from math import atan2,hypot,degrees
W,E=-28.39,-19.649
F,B=6.53,14.25
LOW=.324
HIGH=3.754
STEPS=18
STAIR_X=-27.349
STAIR_Y=7.585
STEP=.282
WIDTH=1.668
STAIR_END=STAIR_Y+STEPS*STEP
FRONT=(-26.438,-24.563)
RIVER=(10.172,12.313)
BACK=(-26.257,-24.862)
HOST=(-22.649,12.645,LOW)
BENCH=(-23.904,11.866,LOW)
TABLE=(-23.904,13.201,LOW)
BOWL=(-23.48,12.527,LOW+.789)
BANK=(-26.965,-22.94,15.766,18.983)
EXTRA=[('Stove',(-20.652,7.281),1.502,1.153,1.154,LOW),
       ('Cellar',(-22.316,7.236),1.503,.871,.921,LOW),
       ('Shelf',(-20.089,9.025),.614,1.794,2.221,LOW),
       ('Seat',BENCH[:2],.679,.424,.394,LOW),
       ('Service',(-23.421,12.617),.278,.486,.781,LOW),
       ('Table',TABLE[:2],1.687,.798,.767,LOW),
       ('Table',(-24.16,10.898),1.56,.831,.757,HIGH),
       ('Seat',(-23.923,11.677),1.257,.376,.409,HIGH),
       ('Seat',(-24.34,10.045),1.257,.376,.409,HIGH),
       ('Shelf',(-20.219,12.657),.729,2.437,2.241,HIGH)]
def special(h):
    return h['name']=='TeaRoad' and h['x']==-24 and h['y']>0

def flights():
    for j in range(1,STEPS+1):
        yield STAIR_X,STAIR_Y+STEP*(j-.5),LOW+(HIGH-LOW)*j/STEPS
def panels():
    # Each oriented panel is start, end, bottom, top, type
    yield (W,F),(W,B),LOW,7.168,'plaster'
    yield (W,F),(FRONT[0],F),LOW,HIGH,'lattice'
    yield (FRONT[1],F),(E,F),LOW,HIGH,'stall'
    yield (FRONT[0],F),(FRONT[1],F),2.944,HIGH,'transom'
    yield (E,F),(E,RIVER[0]),LOW,HIGH,'lattice'
    yield (E,RIVER[1]),(E,B),LOW,HIGH,'screen'
    yield (E,RIVER[0]),(E,RIVER[1]),3.002,HIGH,'transom'
    yield (W,B),(BACK[0],B),LOW,HIGH,'screen'
    yield (BACK[0],B),(BACK[1],B),2.954,HIGH,'transom'
    yield (BACK[1],B),(-21.839,B),LOW,LOW+.697,'rail'
    yield (BACK[1],B),(-21.839,B),3.058,HIGH,'transom'
    yield (-20.031,B),(E,B),LOW,HIGH,'post'
    yield (W+.032,F-.684),(E+.655,F-.684),HIGH,HIGH+.847,'rail'
    yield (E+.655,F-.684),(E+.655,B),HIGH,HIGH+.847,'rail'
    yield (W,B),(E+.655,B),HIGH,HIGH+.847,'rail'
    yield (W,F-.684),(W,F),HIGH,HIGH+.847,'rail'
    yield (-26.327,8.444),(-26.327,12.581),HIGH,HIGH+.849,'rail'
    yield (-28.237,8.349),(-26.337,8.349),HIGH,HIGH+.849,'rail'
    yield (W,14.331),(W,20.464),0.,3.046,'wall'
    yield (W,20.464),(-21.846,20.464),0.,3.046,'wall'
    yield (-21.846,20.464),(-21.846,18.271),0.,2.524,'wall'
def columns():
    for x in (W+.08,-26.436,-24.557,-21.869,E-.083):
        for y in (F,B):yield x,y
    for y in (10.166,12.331):
        yield E-.082,y
    for x in (-24.516,-22.539):
        yield x,8.061

def blockout(l):
    def slab(name,xa,xb,ya,yb,z,h,mat='Timber',block=True):
        l.slab('TeaRoom_'+name,xa,xb,ya,yb,z,h,mat,block=block,dress=False)
    slab('Platform',W,E,F-.134,B+.144,LOW,LOW,'Deck')
    slab('Threshold',FRONT[0],FRONT[1],F-.481,F-.123,.157,.157,'Stone')
    slab('Threshold',E,E+.347,RIVER[0],RIVER[1],.156,.156,'Stone')
    slab('Ceiling',W-.88,E+1.384,F-1.564,B+1.04,7.326,.277,'Tile')
    slab('Gallery',-26.337,E+.674,F-.711,B+.073,HIGH,.237,'Deck')
    slab('Gallery',W,-26.336,F-.711,8.334,HIGH,.236,'Deck')
    slab('Gallery',W,-26.336,STAIR_END-.006,B+.073,HIGH,.236,'Deck')
    for x,y,z in flights():slab('Step',x-WIDTH/2,x+WIDTH/2,y-STEP*.5,y+STEP*.5,z,z-.12,'Deck')
    l.ramp('TeaRoom_Baluster',(STAIR_X+.817,STAIR_Y),(STAIR_X+.817,STAIR_END),LOW+.862,HIGH+.846,.114,.742,'Timber',dress=False)
    for p,q,low,top,kind in panels():
        x,y=p
        dx,dy=q[0]-x,q[1]-y
        thickness=.113 if kind=='rail' else .219
        l.box('TeaRoom_'+kind,(x+dx*.5,y+dy*.5,(low+top)*.5),(hypot(dx,dy),thickness,top-low),
              'Lime' if kind in ('wall','plaster') else 'Timber',degrees(atan2(dy,dx)),dress=False)
    for x,y in columns():
        l.box('TeaRoom_Pier',(x,y,3.591),(.23,.23,7.182),'Timber',dress=False)
    for name,(x,y),w,d,h,z in EXTRA:
        l.box('TeaRoom_'+name,(x,y,z+h*.5),(w,d,h),'Timber',dress=False)
    a,b,c,d=BANK
    slab('Basin',a,b,c,d,.431,.433,'Stone')
    slab('Lily',a+.18,b-.18,c+.18,d-.18,.457,.026,'Water',False)
    for x,y,z,r in [(-27.609,19.59,1.532,.581),(-27.663,18.68,.779,.466),(-22.491,19.733,1.094,.421)]:
        l.box('Garden_Outcrop',(x,y,z/2),(r*2,r*1.71,z),'Stone',dress=False)
