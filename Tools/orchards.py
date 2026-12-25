"""The street of copyists and the open kitchens under the eastern gate.
Solid furniture footprints are shared with the finished woodwork.
"""
from forks import SHOPS,local
from math import radians,sin,cos
# Sectioned portico with three fitted bays outside the south wall.
BAYS=[(-46.65,-85.8,90.,'CopyDesk'),(-54.,-85.8,90.,'PrintRoom'),(-61.35,-85.8,90.,'CutPaper'),
      (-68.7,-85.8,90.,'ParasolMender'),(-26.5,-85.8,90.,'IndexGarden')]
# Trunks and roots are in raised beds, clear of the straight walk
# from the riverside to the south gate, and of its north-south route.
BEDS=[(-70.4,-76.9,1.57),(-54.59,-74.57,1.55),(-41.65,-76.08,1.48),(-30.04,-77.11,1.38),
      (-22.5,-71.36,1.44),(-20.9,-85.49,1.55),(-77.3,-81.7,1.41)]
# u, v, depth, width, height above the finished floor. The bay opens
# along +X and the centre of the passage is always at v=0.
ROOMS={
 'BambooInn':[
    ('RoundTable',1.427,2.47,1.29,1.29,.791),('RoundTable',1.23,-2.62,1.33,1.33,.78),
    ('WineBar',-1.07,-2.34,.689,3.23,1.02),('JarStore',-3.46,-2.26,.68,3.48,2.26),
    ('Screen',-.43,2.96,.17,2.03,2.44),('FamilyTable',-2.33,1.93,1.34,2.62,.84),
    ('Cabinet',-3.56,2.73,.44,2.39,1.62),('WallTable',-3.48,.62,.58,1.45,.921)],
 'WheatKitchen':[
    ('Bar',.45,2.71,4.744,.672,.851),('Stove',-2.45,.96,1.253,2.28,.87),
    ('Knead',-2.46,2.97,1.24,1.55,.85),('NoodleShelf',-3.58,1.76,.44,4.15,2.14),
    ('Dining',1.66,-2.4,1.5,.81,.776),('Dining',-.518,-2.4,1.5,.81,.776),
    ('Flour',-3.45,-2.83,.83,1.97,1.16),('NoodleTree',-2.09,-2.64,.481,2.3,1.99)],
 'Dispensary':[
    ('Drawers',-3.56,0.,.572,7.43,2.94),('Register',-1.52,1.31,.856,4.78,1.069),
    ('Pulse',1.5,2.64,1.075,1.47,.821),('Screen',.03,2.48,.213,2.6,2.42),
    ('Apothecary',-1.14,-3.35,4.72,.633,2.56),('Mortar',2.02,-2.87,.87,1.03,.94),
    ('Herbs',.82,-1.6,.87,.699,.6)],
}
def markets(t):
    for row in t.shops:
        k=SHOPS.get((row['x'],row['y']))
        if k:yield row,k

def shopblock(t,q,key):
    x,y,angle=q['x'],q['y'],q['yaw']
    def put(p,v,z,d,w,h,mat='Timber'):
        t.box('Mercer_Bay',local(x,y,angle,p*q['d']/8.4,v*q['w']/8.4,z),(d*q['d']/8.4,w*q['w']/8.4,h),mat,angle,dress=False)
    # Keep the old upper storey and all roof contacts, including any loot.
    put(-.293,0,.127,7.816,8.374,.399,'Stone')
    put(-.392,0,5.36,7.6,8.209,3.68,'Lime')
    put(-4.004,0,1.931,.188,8.13,3.202,'Lime')
    for sign in (-1,1):
        put(-.277,sign*4.061,1.864,7.65,.141,3.184,'Lime')
        put(3.418,sign*2.842,1.812,.187,2.396,3.07)
        put(4.018,sign*1.549,1.882,.211,.219,3.201)
    put(3.462,0,3.18,.236,3.5,.696)
    for name,p,v,d,w,h in ROOMS[key]:put(p,v,.326+h/2,d,w,h)
def blockout(t):
    import noodle_lane
    noodle_lane.blockout(t)
    for q,key in markets(t):
        x,y,a=q['x'],q['y'],q['yaw']
        cx=x-.45*cos(radians(a));cy=y-.45*sin(radians(a))
        def kept(o):return o['name']!='InnerMarket_Hull' or abs(o['p'][0]-cx)+abs(o['p'][1]-cy)>.025
        assert sum(not kept(o) for o in t.boxes)==1
        t.boxes[:]=[o for o in t.boxes if kept(o)]
        shopblock(t,q,key)
    for x,y,a,key in BAYS:
        t.box('Scribe_Porch',(x,y,.084),(7.28,4.27,.235),'Deck',dress=False)
        for k in (-1,1):
            for i in (-1,1):
                t.box('Scribe_Post',(x+3.41*k,y+1.86*i,1.719),(.224,.224,3.44),'Timber',dress=False)
            t.ramp('Scribe_Roof',(x,y),(x,y+k*2.62),4.867,3.504,7.33,.212,'Tile',dress=False)
            t.box('Scribe_Shelf',(x+2.11*k,y-1.533,1.2),(2.36,.683,2.08),'Timber',dress=False)
        t.box('Scribe_Back',(x,y-1.977,1.82),(6.95,.176,3.32),'Lime',dress=False)
        t.box('Scribe_Desk',(x-.068,y+.726,.644),(3.3,.79,.897),'Timber',dress=False)
    for x,y,r in BEDS:
        t.box('Scribe_Bed',(x,y,.299),(1.717*r,1.717*r,.599),'Stone',45.,dress=False)
        t.box('Scribe_Trunk',(x,y,2.82),(.481,.481,4.794),'Timber',dress=False)

def place(s):
    # Pull the span, both lashings, poles and light together to free
    # the two opposing shop doors. Do not delete the festive cross-light.
    for q in s.things+s.solids+s.lights:
        x,y,z=q['p']
        if 70.73<x<71.21 and (q.get('mesh',q.get('name')) in ('FestivalLine','Tether') or
                'lumens' in q and abs(y)<.35 and abs(z-4.147)<.06):
            q['p']=(x+3.1,y,z)
        shop=SHOPS.get((x,y))
        if q.get('mesh','').startswith('Shop2_') and shop:
            q['mesh']=shop
    from ferry_dress import streets
    streets(s)
