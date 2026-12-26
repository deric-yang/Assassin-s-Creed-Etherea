"""Physical plan for the dye house and mill leat. Metres, +Y downstream.
The same tread catalogue is used by Blender and the grey trial level.
"""
import math
AX=-47.50
HALL=.432
LOFT=4.152
W=-58.12
E=-52.61
NY=14.83
N=38.65
S=43.35
MID=(N+S)/2
HUB=(-57.236,26.84,.06)
BOARD_PIN=(-56.579,30.467,.768)
PULL=(-53.45,29.559,1.645)
RADIUS=2.391
RILL=-1.85
TREE=(-54.211,44.071,.0)
TREE_SCALE=.874
EYE=(-54.149,43.108,.194)
BARGE=(-51.66,41.237,RILL)
LANE=-34.17
# x, start, finish, first z, last z, clear width, number of risers
FLIGHTS=dict(
    Threshold=(AX,4.953,6.171,0.,HALL,5.19,3),
    Garden=(AX,32.671,31.49,0.,HALL,6.192,3),
    Rack=(-43.68,25.169,17.529,HALL,LOFT,2.30,20),
    Eaves=(-54.204,6.23,13.861,0.,LOFT,2.31,22),
    Shuttle=(-51.233,18.90,21.12,HALL,1.304,2.664,5),
    Wheel=(-51.233,25.94,23.72,HALL,1.304,2.664,5),
    Landing=(-53.734,35.87,30.91,-1.44,.432,2.225,11))
def steps(key):
    x,a,b,u,v,w,n=FLIGHTS[key]
    size=abs(b-a)/n
    for i in range(n):
        t=(i+.5)/n
        yield x,a*(1.-t)+b*t,u+(v-u)*(i+1)/n,w,size,(v-u)/n
PASSES=[
    ('Willow',AX,35.20,46.80,4.29,1.166,24),
    ('Drying',LANE,36.65,45.35,2.61,.573,16)]
def arch(low,high,h,at):return max(0.,h*(1.-((2*at-low-high)/(high-low))**2))
def crossing(key):
    name,x,a,b,w,h,n=PASSES[key]
    for i in range(n):
        y1=a+(b-a)*i/n
        y2=a+(b-a)*(i+1)/n
        yield x,y1,y2,arch(a,b,h,y1),arch(a,b,h,y2),w

def quay(town):
    # Cut the side channel all the way to the river. Its forks share a bed.
    slab=town.slab
    from underway import divided,WELL
    for i,(x1,x2,lo,hi) in enumerate(divided((-185,W,-250,250),WELL)):
        slab('Quay_Stair'+str(i),x1,x2,lo,hi,0.,5.5,'Street')
    for x1,x2,lo,hi in [(W,-13,-250,NY),(E,-13,NY,N),(W,-13,S,250)]:
        slab('Quay_Foundation',x1,x2,lo,hi,0.,5.5,'Street')
    for x1,x2,lo,hi in [(W,E,NY,N),(W,-13,N,S)]:
        slab('Dyers_Leat',x1,x2,lo,hi,RILL,.16,'Water',block=False,dress=False)
        slab('Dyers_Silt',x1,x2,lo,hi,-4.8,.5,'Stone')
    # Keep the main tow path flush.
    slab('Dyers_Tow',-22.41,-12.805,N-.028,S+.028,0,.42,'Stone',dress=False)

def blockout(town):
    b=town.box
    def slab(label,x0,x1,y0,y1,z,d,key='Deck'):
        town.slab('Dyers_'+label,x0,x1,y0,y1,z,d,key,dress=False)
    def block(label,x0,x1,y0,y1,z0,z1,key='Timber'):slab(label,x0,x1,y0,y1,z1,z1-z0,key)
    def pier(x,y,h,base=0.,w=.231):
        b('Dyers_Post',(x,y,(base+h)/2),(w,w,h-base),'Vermilion',dress=False)
    for key in FLIGHTS:
        for x,y,z,w,run,h in steps(key):
            b('Dyers_'+key,(x,y,z-.155),(w,run+.004,.31),'Stone' if key in ('Garden','Threshold','Landing') else 'Deck',dress=False)
    slab('Floor',-52.575,-42.459,6.171,31.49,HALL,HALL,'Stone')
    # A double row of posts opens onto the light well. Three linked upper walks.
    for a,c in [(5.51,9.182),(12.527,17.49),(26.58,31.197)]:
        for y in (a,c):
            for x in [-52.528,-49.895,-45.108,-42.601]:
                pier(x,30.036 if y==31.197 else y,LOFT-.235,w=.266)
        block('Lintel',-52.6,-42.508,a-.111,a+.111,3.535,LOFT-.21)
    for x in [-52.528,-49.895]:
        for y in (18.855,25.992):pier(x,y,LOFT-.191)
    for x in (-45.107,-42.6):pier(x,25.08,3.364)
    block('Lintel',-52.59,-42.408,26.46,26.731,3.536,LOFT-.204)
    slab('Over',-52.64,-42.448,5.32,9.182,LOFT,.246)
    # The outer stair rises between the willow and the screen.
    slab('Over',-55.478,-52.612,13.861,17.529,LOFT,.246)
    slab('Over',-52.612,-42.448,12.527,17.529,LOFT,.246)
    slab('Over',-52.64,-42.448,26.58,31.29,LOFT,.246)
    for x0,x1 in [(-52.64,-49.872),(-45.09,-42.448)]:slab('Over',x0,x1,9.182,12.527,LOFT,.246)
    slab('Over',-52.64,-49.872,17.529,26.58,LOFT,.246)
    # Structural walls, opening to the outer stair, work floors and two side alleys.
    block('Side',-52.65,-52.43,5.51,17.50,HALL,3.973)
    block('Side',-42.55,-42.33,5.51,27.13,HALL,3.973)
    block('Side',-42.55,-42.33,5.51,17.529,3.973,7.35)
    block('Side',-52.65,-52.43,5.51,13.872,3.973,7.35)
    block('Store',-42.41,-38.31,7.14,16.67,0.,6.773,'Lime')
    for a,c in ((5.51,9.182),(12.527,17.529),(26.58,31.197)):
        for x in (-52.491,-49.912,-45.108,-42.601):
            for y in (a,c):pier(x,y,7.35,LOFT,.179)
        slab('Roof',-53.31,-41.52,a-.55,c+.55,7.891,.782,'Tile')
    for x0,x1 in [(-53.499,-49.236),(-45.691,-41.55)]:
        slab('Roof',x0,x1,9.18,12.53,7.55,.43,'Tile')
    slab('Roof',-53.53,-49.26,17.529,26.58,7.61,.496,'Tile')
    for x in (-52.491,-49.912):
        for y in (20.624,23.927):pier(x,y,7.29,LOFT,.179)
    # Upper parapets. Leave a clear stair turn 1.9 m wide.
    def rail(x0,x1,y0,y1,z=LOFT):
        block('Rail',x0-.061,x1+.061,y0-.061,y1+.061,z,z+.916)
    for y in (5.394,31.197):rail(-52.43,-42.581,y,y)
    for y in (9.163,12.549,26.63):rail(-49.916,-45.138,y,y)
    rail(-49.916,-45.159,17.492,17.492)
    for x in [-49.916,-45.109]:rail(x,x,9.2,12.52)
    rail(-49.916,-49.916,17.48,26.68)
    rail(-52.51,-52.51,17.52,31.16)
    rail(-42.564,-42.564,26.615,31.16)
    rail(-55.345,-55.345,13.86,17.47)
    rail(-55.36,-52.52,17.49,17.49)
    for name in ('Rack','Eaves'):
        x,a,c,u,v,w,n=FLIGHTS[name]
        for s in [-1,1]:
            if name=='Rack' and s>0:continue
            q=x+w*.5*s
            town.ramp('Dyers_Banister',(q,a),(q,c),u+1.09,v+1.09,.118,.997,'Timber',dress=False)
    # Canal face. The inspection bridge stands above a second bank of wheels.
    for a,c in [(17.46,18.9),(25.96,28.86)]:rail(-52.50,-52.50,a,c,HALL)
    slab('Inspection',-58.259,-49.89,21.12,23.72,1.304,.247)
    for y in (21.20,23.65):rail(-58.18,-52.62,y,y,1.304)
    block('WheelHouse',-66.228,-58.192,21.32,33.178,0.,6.932,'Lime')
    block('WheelHouse',-65.76,-58.192,33.178,44.91,0.,3.919,'Lime')
    block('WestDoor',-58.239,-58.068,21.12,23.72,1.30,3.915)
    # Slopes guide the camera around the looms and between the paired vats.
    for x,y,w,d,h in [(-43.894,7.24,1.902,2.568,1.04),(-51.674,7.77,1.462,3.284,1.184),
                         (-51.69,14.681,1.44,3.647,1.225),(-43.6,14.451,1.583,3.18,.967),
                         (-51.335,28.776,1.566,2.21,1.281),(-43.748,28.775,1.49,2.52,1.06)]:
        b('Dyers_Vats',(x,y,HALL+h/2),(w,d,h),'Timber',dress=False)
    block('Landing',-54.922,-52.474,29.035,30.91,.124,HALL)
    slab('Wash',-55.018,-52.553,35.87,37.941,-1.44,.26)
    rail(-54.922,-54.922,29.136,30.91,HALL)
    rail(-54.94,-52.61,29.08,29.08,HALL)
    town.ramp('Dyers_Banister',(-54.88,30.91),(-54.88,35.87),HALL+.901,-.572,.108,.862,'Timber',dress=False)
    # The wheel has no solid gameplay volume above the stair, the pier remains a stop.
    block('Shaft',-58.46,-56.564,25.39,28.29,-2.3,1.97)
    # Keep a clear shortcut east to the dyers' canal road.
    block('Weft',-38.882,-32.57,29.379,34.626,0.,4.428,'Lime')
    for k in range(2):
        for x,y0,y1,a,c,w in crossing(k):
            town.ramp('Dyers_Bridge',(x,y0),(x,y1),a,c,w,.311,'Stone' if k==0 else 'Deck',dress=False)
            for d in [-1,1]:
                q=x+d*(w/2-.056)
                town.ramp('Dyers_Parapet',(q,y0),(q,y1),a+.877,c+.877,.128,.866,'Timber',dress=False)
    # Narrow parapets stop the player on the tow path without blocking the river walk.
    rail(-22.244,-22.244,N,S,0.)
    rail(-13.118,-13.118,N,S,0.)
    for x in (-52.49,-42.56):
        for y in (6.193,29.583):pier(x,y,.85,HALL,.284)

# x, y, height, diameter multiplier, silk, suspension height, spill in lumens
LAMPS=[
    (-49.15,5.384,2.916,.916,'EmberPaper',3.497,102),(-45.853,5.432,2.94,.928,'EmberPaper',3.484,168),
    (-50.48,8.282,2.531,.834,'EmberPaper',3.311,102),(-50.981,7.053,2.575,.657,'EmberPaper',3.311,41),
    (-44.463,8.547,2.466,.87,'DrySilk',3.346,0),
    (-45.718,12.541,2.93,.712,'EmberPaper',3.47,97),
    (-50.775,13.043,2.47,.839,'Amber',3.344,71),
    (-50.842,16.584,2.561,.888,'EmberPaper',3.39,160),
    (-44.605,15.053,2.531,.826,'EmberPaper',3.39,53),
    (-44.303,15.672,2.21,.598,'EmberPaper',3.39,23),
    (-50.953,23.855,3.16,.679,'Amber',3.744,126),
    (-49.428,26.579,2.851,.839,'EmberPaper',3.488,116),
    (-45.721,26.542,2.967,.826,'DrySilk',3.488,0),
    (-44.17,28.991,2.41,.927,'Amber',3.364,74),
    (-49.338,30.036,2.93,.706,'EmberPaper',3.491,83),
    (-49.554,5.427,6.027,.788,'EmberPaper',6.933,131),
    (-45.443,5.454,5.615,.881,'EmberPaper',6.914,176),
    (-51.164,12.5,6.346,.664,'Amber',6.956,116),
    (-45.738,17.461,5.741,.707,'EmberPaper',6.853,130),
    (-50.367,26.596,6.034,.847,'DrySilk',6.814,0),
    (-47.793,31.089,6.079,1.063,'Amber',6.946,182),
    (-40.907,6.657,2.417,.744,'Amber',2.811,128),
    (-57.58,23.196,3.284,.772,'Amber',3.814,104),
    (-57.728,32.491,2.32,.91,'EmberPaper',3.004,181),
    (-57.592,37.618,2.53,1.009,'EmberPaper',3.54,94)]

def place(s):
    folder='South lane/'
    def obj(key,pos,yaw=0,scale=1,tag='Dye house',shadow=True,limit=0):
        s.put(key,pos,yaw,scale,folder+tag,limit,shadow=shadow)
    obj('Leat',(AX,32.,0),tag='Waterway')
    obj('DyeSlabs',(AX,18.,0.))
    obj('DyerWalks',(AX,19.,1.))
    obj('LeatBridges',(-42.,MID,0.),tag='Waterway')
    obj('WheelFrame',HUB,tag='Mill')
    obj('FallsWheel',(HUB[0],HUB[1],RILL),tag='Mill',shadow=False,limit=49)
    for name,p in [('CornWheel',HUB),('Sill',BOARD_PIN),('GateTies',BOARD_PIN),('Hoist',BOARD_PIN),('Toll',PULL)]:
        obj(name,p,tag='Mill')
    s.glow((-54.449,29.552,1.791),25,3.24,2450)
    obj('MillLeat',(AX,32.,RILL),tag='Waterway',shadow=False)
    obj('Willow1',TREE,-90,TREE_SCALE,tag='Waterway',limit=118)
    obj('WillowKnot',TREE,tag='Waterway',limit=68)
    obj('ClothBoat',BARGE,-6.,tag='Waterway',limit=109)
    obj('SedgeBank',(-49.,41.,RILL),tag='Waterway',limit=78)
    for j,(x,y) in enumerate([(-57.657,39.212),(-57.391,42.93),(-54.967,42.951),
                              (-52.382,43.038),(-51.145,38.996),(-43.981,43.113),
                              (-41.791,43.044),(-38.44,39.156),(-36.565,38.842)]):
        k=[.694,1.121,.511,.817,.557,.637,1.115,.92,.609][j]
        obj('Rushes',(x,y,RILL-.012),0 if j==0 else 73+19*j%38,k,tag='Waterway',limit=61)
    for j,(x,y) in enumerate([(-54.51,43.767),(-53.7,44.149),(-54.611,44.517),
                              (-55.9,43.848),(-56.498,43.672),(-57.681,44.194)]):
        obj('Plantain',(x,y,.01),j*78,(.697 if j%3 else .955),tag='Waterway',limit=43)
    s.glow((-56.773,43.812,2.093),116,4.389,2826)
    s.glow((-49.81,41.369,-.787),56,2.913,2487)
    s.block('Mooring willow',(-54.286,44.15,1.389),(.451,.511,2.908))
    s.block('Wet parcels',(-56.604,44.234,.226),(.924,.716,.465))
    obj('DyersFrame',(AX,18.,2.))
    obj('DyersJoinery',(AX,18.,2.))
    obj('IndigoTrade',(AX,18.,2.),limit=86)
    obj('Lengths',(AX,18.,2.),limit=114)
    obj('ClingingVines',(AX,18.,2.),limit=81)
    obj('LeatDebris',(AX,18.,2.),limit=42)
    obj('FallsDyers',(AX,18.,2.),tag='Roof drip',shadow=False,limit=48)
    obj('DyersLights',(AX,18.,2.),limit=109)
    obj('ClothStore',(-40.35,11.906,0.))
    obj('DyeMill',(-62.21,32.,0.),tag='Mill')
    obj('DyeKitchen',(-35.73,32.,0.))
    for y,wid,fac,h in [(7.31,.918,.961,7.369),(15.02,1.125,1.169,7.439),(28.953,1.09,.954,7.313)]:
        obj('DyeRoof',(AX,y,h),90,(wid,1.,fac),'Roofs')
    obj('DyeSide',(-51.26,22.24,7.288),0,(.963,1.041,.79),'Roofs')
    for x in (-51.187,-43.771):
        obj('DyeSide',(x,10.913,7.16),0,(.891,.433,.69),'Roofs')
    obj('DyeSide',(-40.341,11.907,6.842),0,(1.276,1.033,.965),'Roofs')
    obj('DyeShed',(-62.21,27.271,7.03),0,(1.05,1.014,1.016),'Mill')
    obj('DyeShed',(-62.013,39.177,4.065),0,(.951,1.033,.878),'Mill')
    obj('DyeRoof',(-35.73,32.,4.49),90,(1.29,.626,.84),'Roofs')
    for x,y,z,k,shade,bar,lm in LAMPS:
        if not lm:continue
        s.glow((x,y,z),lm,3.81 if k>.761 else 3.115,2571 if shade=='Amber' else 3420,
               None if shade=='Amber' else [1.,.17,.045])
    for k,(name,x,a,b,w,h,n) in enumerate(PASSES):
        for sign in (-1,1):
            side=sign if k else -sign
            s.glow((x+(w/2+.137-.548)*side,a+.168 if sign<0 else b-.168,2.065),144,4.16)
