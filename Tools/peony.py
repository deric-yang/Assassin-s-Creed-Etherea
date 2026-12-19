"""The Peony Shed. Shared dimensions in metres, X east, Y downstream.

An original compact performance court and single-gate cuju ground. Reed Bridge
opens onto a four-metre lane between the two. No gameplay teleports.
"""
CX=35.8
DECK=4.23
STAGE=1.17
FORE=-74.53
BEAM_Y=-73.17
WIRE=6.46
WINGS=(-78.67,-74.53,-70.39,-66.25,-63.3)
RC=37.24
RY=-51.95
PITCH=.064
EYE=4.72
RING=.521
SHOT=(28.08,RY)
RECEIVE=(46.40,RY)
STAIR=(-65.04,-73.60,2.26,23)
SEATS=(-71.47,-69.59,-67.73)
def tiers():
    for side in (-1,1):
        for j,y in enumerate(SEATS):
            yield CX+side*(5.41+j*.037),y,4.42,.476+j*.086
def inside(x,y):
    return 19.62<=x<=52.2 and -87.72<=y<=-38.82
def replaces(label,x,y):
    return label=='Warehouse' and y in (-74,-55) or label=='DyersBank' and x>0 and y<-36.
def blockout(town):
    def slab(name,x1,x2,y1,y2,z,h,mat='Deck',stop=True):
        town.slab('Peony_'+name,x1,x2,y1,y2,z,h,mat,block=stop,dress=False)
    def box(name,x,y,z,w,d,h,mat='Timber',stop=True):
        town.box('Peony_'+name,(x,y,z),(w,d,h),mat,block=stop,dress=False)
    # Raised apron and a service alley under the deep rear eave.
    slab('Boards',CX-8.29,CX+8.29,-84.28,FORE,STAGE,STAGE)
    slab('Backdrop',CX-8.28,CX+8.28,-84.3,-81.48,9.06,8.0,'Vermilion')
    slab('Canopy',CX-9.20,CX+9.20,-85.38,-75.04,11.22,1.96,'Tile',False)
    for side in (-1,1):
        box('Corner',CX+side*7.74,-75.89,5.15,.456,.456,8.04,'Vermilion')
        box('Backpost',CX+side*7.74,-80.8,5.15,.456,.456,8.04,'Vermilion')
        box('Line',CX+side*9.37,BEAM_Y,WIRE/2,.274,.274,WIRE,'Vermilion')
        bx=CX+side*10.89
        sx=CX+side*14.04
        slab('Box',bx-1.52,bx+1.52,-78.79,-66.36,DECK,.399)
        slab('Eaves',bx-2.3,bx+2.3,-79.51,-63.01,8.91,1.19,'Tile',False)
        # The outside stairs reach a projecting landing two bays from the house.
        a,b,w,count=STAIR
        town.ramp('Peony_Gallery',(sx,a),(sx,b),0,DECK,w,.28,dress=False)
        slab('Turn',sx-1.63,sx+1.63,b-2.58,b,DECK,.37)
        for i in (-1,1):
            town.ramp('Peony_Handrail',(sx+i*(w/2-.024),a),(sx+i*(w/2-.024),b),
                      .911,DECK+.911,.133,.945,'Timber',dress=False)
            for y in WINGS:
                box('Post',bx+i*1.42,y,3.88,.216,.216,7.76,'Vermilion')
        box('Landing',sx+side*1.04,b-1.29,DECK+.47,.139,2.58,.94)
        box('Landing',sx,b-2.48,DECK+.47,2.08,.16,.94)
        box('Railing',bx-side*1.41,(-78.7-66.25)/2,DECK+.485,.134,12.45,.97)
        for lo,hi in [(-78.7,-76.16),(-73.60,-63.31)]:
            box('Railing',bx+side*1.41,(lo+hi)/2,DECK+.485,.134,hi-lo,.97)
        box('EndWing',bx,-78.64,DECK+1.35,2.82,.171,2.7)
    slab('Gallery',CX-12.41,CX+12.41,-66.36,-63.18,DECK,.399)
    slab('Eaves',CX-12.45,CX+12.45,-67.09,-62.39,8.7,1.12,'Tile',False)
    for y in (-66.25,-63.3):
        for x in (-5.85,-2.16,2.16,5.85):
            box('Post',CX+x,y,3.88,.225,.225,7.76,'Vermilion')
        box('Railing',CX,y,DECK+.485,18.91 if y<-65 else 23.89,.15,.97)
    for x,y,w,h in tiers():box('Bench',x,y,h/2,w,.536,h)
    # Leave both flanks open. A compact practice field with two bamboo uprights.
    slab('Court',RC-12.14,RC+12.14,RY-6.47,RY+6.47,PITCH,.088,'Street')
    for k in (-1,1):
        box('Upright',RC,RY+k*1.745,3.36,.213,.213,6.72)
        for j in (-1,1):
            box('Bench',RC+j*4.84,RY+k*6.19,.292,4.11,.552,.478)
            box('Standard',RC+j*10.59,RY+k*5.94,1.951,.174,.174,3.9,'Vermilion')
    box('Cords',RC,RY,3.408,.104,3.45,6.674,'Straw')
    box('Eye',RC,RY,EYE,.182,1.,1.,'Amber',False)
    # Clearance and occlusion test across both sides of the lower walk.
    box('SilkScreen',SHADOW_X,SHADOW_Y,2.166,6.982,2.548,4.332,'Timber')
    box('SilkEave',SHADOW_X,SHADOW_Y,4.818,8.743,3.946,1.292,'Tile',False)
    for x in (TEA_X,HIDE_X):
        box('ShopCounter',x,-41.367,.488,3.892,.794,.976)
        box('Supplies',x,-39.221,.823,3.641,.768,1.646)
        for e in (-1,1):
            for y in (-41.51,-39.238):
                box('TeaPole',x+e*1.872,y,1.489,.146,.146,2.978)
        box('SummerRoof',x,-40.369,3.039,4.723,3.93,.788,'Straw',False)

SHADOW_X,SHADOW_Y=35.478,-40.282
TEA_X,HIDE_X=26.711,43.429

def place(P):
    displaced={'Willow1','Willow0','Thicket','Grove0','Leaves','Store','Bales'}
    P.things=[o for o in P.things if not (inside(*o['p'][:2]) and o['mesh'] in displaced)]
    P.solids=[o for o in P.solids if not (inside(*o['p'][:2]) and o['name'] in ('Goods','Tree'))]
    shed='Peony Shed'
    play=shed+'/Theatre'
    sport=shed+'/Ball court'
    for i,(x,y) in enumerate([(22.181,-42.657),(47.462,-42.853)]):
        P.put('Willow'+str(i),(x,y,0),-167+153*i,.967,shed+'/Willows')
        P.put('Leaves',(x,y,.02),-167+153*i,1,'Rain/Leaves',19,shadow=False)
        P.block('Tree',(x,y,1.74),(.645,.645,3.47))
        for a,b in [(-.94,.45),(.735,-.109),(-.42,1.132)]:
            # A cut-back clump beside the western passage to the shadow seats.
            small=(i==0 and a>0)
            P.put('Thicket',(x+a,y+(.421 if small else b),-.06),i*47+103*b,.324 if small else .853,shed+'/Willows',71)
    for k in range(9):
        if 4<=k<=7:continue
        P.put('Thicket',(54.147-.644*(k%2),-81.38+4.022*k,-.036),-47*k,1.184-.139*(k%3),shed+'/Willows',70)
    for part in ['PeonyApron','PeonyHouse','PeonySilks','PeonyRelief']:
        P.put(part,(CX,-78.,0),folder=play)
    P.put('PeonyCrown',(CX,-79.92,0),90,folder=play)
    P.put('PeonyCross',(CX,-64.78,0),folder=play)
    P.put('GalleryShed',(CX,-64.78,0),90,folder=play)
    for side in (-1,1):
        x=CX+side*10.89
        P.put('PeonyWing'+('East' if side>0 else 'West'),(x,-72.5,0),folder=play)
        P.put('LowerShed',(x,-71.05,0),folder=play)
        P.put('HighTraverse',(CX+side*9.37,BEAM_Y,0),folder=play)
        P.glow((x-side*1.12,-72.459,2.646),172,4.14,2130)
        P.glow((x-side*1.18,-68.288,6.293),120,3.83,1950)
        P.glow((x+side*1.583,-76.62,6.115),163,4.51,2560)
        P.glow((CX+side*6.176,-78.022,5.514),294,5.1,1730,(1.,.376,.194))
        P.glow((CX+side*7.693,-75.113,5.96),238,4.93,1840,(1.,.353,.174))
        P.glow((CX+side*5.29,-74.509,1.747),196,3.48,2540)
        P.glow((CX+side*4.03,-66.183,2.871),199,4.49,2460)
        P.glow((CX+side*1.52,-63.136,2.835),134,4.77,2260)
        P.glow((CX+side*1.52,-66.463,6.105),68,3.13,2130)
    P.glow((CX,-80.318,5.442),172,4.61,1940)
    for x,y,w,h in tiers():
        rise=1.076*(h-.467)
        if rise>.027:P.put('BoxStep',(x,y,0),s=(w,1,rise),folder=shed+'/Stalls')
        P.put('AudienceSeat',(x,y,rise),s=(w,1,.467),folder=shed+'/Stalls')
    for k in (-1,1):
        for j in (-1,1):
            P.put('AudienceSeat',(RC+j*4.84,RY+k*6.19,PITCH),s=(4.11,1,.467),folder=sport)
            P.put('RosePennon' if j<0 else 'ReedPennon',(RC+j*10.59,RY+k*5.94,PITCH),
                  yaw=(12.4 if j<0 else 168.)*(-k),folder=sport)
    P.put('CujuGround',(RC,RY,PITCH),folder=sport)
    P.put('SilkEye',(RC,RY,PITCH),folder=sport)
    P.put('TallyBower',(RC-4.84,RY-6.49,PITCH),folder=sport)

    fish_wall(P)
    south_walk(P)
    for x,shop,yaw in [(24.905,'Broadside',-1.26),(46.673,'ChestnutStand',2.137)]:
        p=(x,-63.267,0)
        P.put(shop,p,yaw,folder=shed+'/Trades')
        P.block('Stall',(x,p[1]+.02,.501),(1.973,.789,1.002),yaw)
        P.glow((x-.026,-62.981,1.832),89,2.895,3250)
        P.glow((x-.011,-63.611,2.06),112,2.654,3720)
        if shop=='ChestnutStand':
            P.glow((x-.43,-62.931,1.092),12,1.641,1710)
            P.put('Vapour',(x-.468,-63.298,1.317),0,.364,shed+'/Steam',19,shadow=False)

def fish_wall(P):
    from math import cos,sin,radians
    folder='Peony Shed/The lamp wall'
    x,y=53.263,-59.171
    for item in ['FishBank','PeonyRill','LadleSpill']:
        P.put(item,(x,y,0),90,1.,folder,55 if item=='LadleSpill' else 0,shadow=item!='LadleSpill')
    P.put('ScaleCrown',(x-.538,y,0),folder=folder)
    P.block('TallWaterBench',(52.962,y,1.01),(.761,11.16,2.02))
    for side,key,pitch,z,scale in [
           (-1,'CopperCarp',15.5,5.382,2.349),(1,'ReedCarp',-10.7,6.033,2.218)]:
        yaw=-90*side
        cx=x-1.391
        cy=y+side*2.558
        P.put(key,(cx,cy,z),yaw,scale,folder,pitch=pitch)
        h=.647*scale
        anchor=(cx,cy+side*h*sin(radians(pitch)),z+h*cos(radians(pitch)))
        P.put('FishHanger',anchor,0,(1.,1.,8.47-anchor[2]),folder)
        P.glow((x-1.988,cy,z-.724),366,4.337,2710 if side<0 else 6840,
               (1.,.365,.183) if side<0 else (.383,1.,.842))
        P.glow((cx-.057,y+side*5.575,4.733),184,4.26,2150,(1.,.309,.144))
        P.glow((cx+.302,y+side*1.664,1.325),71,2.552,3510)
    P.glow((x-1.768,y,5.21),269,3.608,2780)

def south_walk(P):
    stage='Peony Shed/The South Walk'
    p=(SHADOW_X,SHADOW_Y,0)
    for leaf in ['ShadowStand','PaperMountains','PaperBreakers']:
        P.put(leaf,p,180,folder=stage,shadow=leaf=='ShadowStand')
    P.put('PearCloud',p,90,folder=stage)
    for side in [-1,1]:
        P.glow((SHADOW_X+3.54*side,SHADOW_Y-1.617,2.869),128,3.771,2095)
        P.glow((SHADOW_X+2.791*side,SHADOW_Y+1.626,2.721),74,3.374,3180)
    for x,k in [(TEA_X,'TeaCanopy'),(HIDE_X,'CutHide')]:
        P.put(k,(x,-40.369,0),180,folder=stage)
        for side in [-1,1]:
            P.glow((x+side*1.649,-42.079,2.184),101,3.782,3120 if x==TEA_X else 2500)
        P.glow((x,-40.893,2.462),74,3.71,3950)
    P.put('Vapour',(TEA_X+.323,-41.414,1.403),180,.363,stage,19,shadow=False)
    for j,(x,y) in enumerate(((1.386,.887),(.926,1.046),(1.453,1.218),(1.266,1.131))):
        P.put('StitchedBall',(HIDE_X-x,-40.369-y,1.118),-68*j,.961,stage,31,pitch=39*j-51)
