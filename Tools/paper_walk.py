"""Paper Street, trial geometry and source of truth for the dressed set.

The paper shops terrace above the west quay. A wooden flying passage crosses
the stair and leads out over the dryers' roofs. Dimensions are in metres.
"""
from math import hypot
LANE=-33.25
COURT=5.43
BROW=7.05
GALLERY=-40.11
RETURN=-55.5

# Low threshold, high threshold, width, count. The collision treads also
# define the sculptor's nosings, guards and landing heights.
STAIRS=[
 ('Dyers',(-28.44,LANE,0),(-31.52,LANE,1.53),6.5,9),
 ('Wreath',(-34.81,LANE,1.53),(-38.46,LANE,3.45),6.5,11),
 ('Pear',(-41.55,LANE,3.45),(-45.18,LANE,COURT),6.5,11),
 ('Cart', (RETURN,-40.21,3.62),(RETURN,-36.5,COURT),4.1,10),
 ('Song', (RETURN,-46.54,1.81),(RETURN,-42.85,3.62),4.1,10),
 ('Ditch',(RETURN,-53.22,0),(RETURN,-49.55,1.81),4.1,10),
 ('Dais',(-45.18,-37.725,COURT),(-42.12,-37.725,BROW),2.45,9),
 ('Rack',(GALLERY,-23.30,5.43),(GALLERY,-26.45,BROW),2.52,9),
 ('Bobbin',(GALLERY,-18.65,4.01),(GALLERY,-21.45,5.43),2.52,8)
]
# id, min x, max x, min y, max y, surface z, is timber
LANDINGS=[
 ('Entry',-34.81,-31.52,-36.5,-30,1.53,False),
 ('Under',-41.55,-38.46,-36.5,-30,3.45,False),
 ('Paper',-57.55,-45.18,-36.50,-30,COURT,False),
 ('Turn',-53.45,-45.18,-38.95,-36.50,COURT,False),
 ('Yard',-57.55,-53.45,-42.85,-40.21,3.62,False),
 ('Salt',-57.55,-53.45,-49.55,-46.54,1.81,False),
 ('Fly',-41.37,-38.85,-38.95,-26.45,BROW,True),
 ('FlyTurn',-42.12,-41.37,-38.95,-36.50,BROW,True),
 ('Loom',-41.37,-38.85,-23.3,-21.45,5.43,True),
 ('Bend',-43.78,-38.85,-18.65,-16.71,4.01,True),
 ('Neck',-43.78,-41.41,-16.71,-15.81,4.01,True),
]
# shop or retaining wall, footprint and height of solid wall above quay
MASSES=[
 ('Cord',-38.85,-31.13,-44.6,-36.5,9.32),
 ('Press',-45.18,-38.85,-44.6,-38.95,11.04),
 ('PressBase',-45.18,-41.37,-38.95,-36.5,5.39),
 ('Dyer',-38.85,-31.13,-22.38,-30,9.11),
 ('Silk',-45.18,-41.37,-30,-22.01,11.07),
 ('Jewel',-53.45,-45.18,-30,-22.05,12.39),
 ('Scroll',-53.45,-45.18,-46.03,-38.95,9.29),
 ('PaperShop',-65.52,-57.55,-38.16,-28.87,12.81),
 ('Rear',-65.52,-57.55,-45.64,-38.16,7.95),
 ('Kite',-57.55,-53.45,-30,-23.61,8.95),
]
# Corrections for entries specified front to back.
MASSES=[(k,x1,x2,min(y1,y2),max(y1,y2),h) for k,x1,x2,y1,y2,h in MASSES]

def treads():
    for k,(x,y,z),(u,v,h),w,n in STAIRS:
        dx,dy=(u-x)/n,(v-y)/n
        for j in range(n):
            X,Y=x+dx*(j+.5),y+dy*(j+.5)
            W,D=(abs(dx),w) if dx else (w,abs(dy))
            yield k,j,X,Y,z+(h-z)*(j+1)/n,W,D

# (horizontal endpoint 1, endpoint 2, ground height)
FENCES=[
 ((-41.37,-36.5),(-41.37,-26.45),BROW),
 ((-38.85,-36.5),(-38.85,-26.45),BROW),
 ((GALLERY-1.26,-23.3),(GALLERY-1.26,-21.45),5.43),
 ((GALLERY+1.26,-23.3),(GALLERY+1.26,-21.45),5.43),
 ((-38.85,-18.65),(-38.85,-16.71),4.01),
 ((-41.41,-16.71),(-38.85,-16.71),4.01),
 ((-43.78,-18.65),(-41.37,-18.65),4.01),
 ((-43.78,-18.65),(-43.78,-15.81),4.01),
 ((-53.45,-46.03),(-53.45,-53.22),1.81),
 ((-57.55,-45.64),(-57.55,-53.22),1.81),
 ((-53.45,-38.95),(-53.45,-36.5),COURT),
 ((-42.12,-36.5),(-41.37,-36.5),BROW),
]
def blockout(t):
    def slab(k,l,r,a,b,z,h,mat):
        t.slab('Paper_'+k,l,r,a,b,z,h,mat,dress=False)
    for k,l,r,a,b,z,timber in LANDINGS:
        slab(k,l,r,a,b,z,.235 if timber else z,'Deck' if timber else 'Street')
    for k,j,x,y,z,w,d in treads():
        slab(k,x-.5*w,x+.5*w,y-.5*d,y+.5*d,z,.42 if k in ('Dais','Rack','Bobbin') else z,'Deck' if k in ('Dais','Rack','Bobbin') else 'Street')
    for k,l,r,a,b,z in MASSES:
        slab(k,l,r,a,b,z,z,'Lime')
    for (x,y),(u,v),z in FENCES:
        dz=z+1.06
        # Retain the approach to the two low flights as a continuous cheek wall.
        h=dz if z==1.81 else 1.115
        t.box('Paper_Fence',((x+u)/2,(y+v)/2,dz-h/2),(max(.14,abs(x-u)),max(.14,abs(y-v)),h),'Timber',dress=False)
    t.ramp('Paper_String',(-45.18,-36.5),(-42.12,-36.5),COURT+1.1,BROW+1.1,.14,.93,'Timber',dress=False)
    for k,a,b,w,n in STAIRS[-2:]:
        for s in (-1,1):
            t.ramp('Paper_String',(a[0]+s*w/2,a[1]),(b[0]+s*w/2,b[1]),a[2]+1.1,b[2]+1.1,.14,.93,'Timber',dress=False)
    # Passage soffit. Large boats of paper remain below the handrail.
    slab('BridgeRoof',-41.88,-38.37,-36.85,-29.68,10.82,.76,'Tile')
    slab('WeaverRoof',-42.51,-38.30,-39.64,-36.24,10.99,.91,'Tile')

def building_specs():
    """Set back secondary eaves where stairs need headroom. Local +X faces the public way."""
    data={
       # yaw, sill, gallery height, roof height, rise, extent, bays, lanterns
       'Cord': (90,1.63,5.62,9.42,2.01,1.24,3,[(-.345,4),(.211,2)]),
       'Dyer':(-90,1.63,5.46,9.22,1.71,1.41,3,[(-.136,3),(.377,5)]),
       'Silk':(-90,3.67,7.59,11.19,1.66,1.04,2,[(.334,3)]),
       'Press':(90,6.98,0,11.14,1.46,.81,3,[(.259,2)]),
       'Jewel':(-90,5.43,8.952,12.46,2.29,1.21,3,[(-.37,2),(.37,3)]),
       'Scroll':(90,5.43,0,9.39,1.78,1.27,3,[(-.166,3)]),
       'Kite':(-90,5.43,0,9.01,1.42,1.18,2,[(.253,2)]),
       'PaperShop':(0,5.43,8.77,12.92,2.141,1.49,3,[(-.409,3),(.409,3)]),
       'Rear':(0,2.79,0,8.09,1.56,1.14,2,[(-.263,3)])
    }
    for k,x1,x2,y1,y2,h in MASSES:
        if k not in data:continue
        angle,*style=data[k]
        d,w=(x2-x1,y2-y1) if angle==0 else (y2-y1,x2-x1)
        yield k,((x1+x2)*.5,(y1+y2)*.5,0),angle,d,w,style

def path_data(key):
    """Profiles for a resident's own level. The gallery and street share XY."""
    if key=='main':
        runs=STAIRS[:3];axis=0
    elif key=='rear':
        runs=STAIRS[3:6];axis=1
    else:
        return dict(axis=0,knots=[[0.,BROW if key=='bridge' else COURT]])
    knots=[]
    for name,a,b,w,n in runs:
        pitch=(b[axis]-a[axis])/n
        dz=(b[2]-a[2])/n
        knots.append([a[axis],a[2]])
        # Blend the sole across the lip of the next step.
        for i in range(n):
            knots.append([round(a[axis]+pitch*(i+.289),4),round(a[2]+dz*(i+1),5)])
        knots.append([b[axis],b[2]])
    return dict(axis=axis,knots=sorted(knots))
def grade(profile,x,y):
    a=(x,y)[profile['axis']]
    knots=profile['knots']
    if a<=knots[0][0]:return knots[0][1]
    for (q,z),(r,h) in zip(knots,knots[1:]):
        if a<=r:return z+(h-z)*(a-q)/(r-q)
    return knots[-1][1]
