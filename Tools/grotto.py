"""Shared walkable footprint of the cliff chambers. Units in metres.

All three openings face the belfry, towards +X. The two narrow ones link
the back of the image and the quieter votive chamber to the main terrace.
"""
FLOOR=15.20
LEDGE=(-184.54,-175.905,-102.21,-77.86,FLOOR)
IMAGE=('WaterMoon',-180.49,-87.543,FLOOR,-90.,4.57,4.12)
CROWN=22.74
GATES=((-101.19,-98.64,3.48),(-94.20,-89.8,5.75),(-83.24,-80.12,3.7))
ZONES=((-102.2,-94.22,4.77),(-94.22,-84.35,7.37),(-84.35,-77.86,4.46))
# x, y, width and depth of the solid block. Some ribs frame a turning
# passage with a screen or an arch. Others carry the gilded back panel.
RIBS=((-183.62,-94.40,1.64,.76),(-177.00,-94.40,2.12,.76),
      (-183.99,-84.65,.96,1.96),(-176.63,-84.65,1.39,1.96),
      (-180.49,-85.43,3.92,.65))
# Furniture with enough depth to need a solid collision footprint.
LEDGERS=((-183.74,-90.51,.48,2.70,1.09),(-183.74,-97.41,.51,3.12,1.06),
         (-180.01,-101.29,3.95,.61,.95),(-181.04,-78.87,4.76,.72,1.18),
         (-176.98,-87.11,.52,2.83,1.05))

def cheeks():
    y=LEDGE[2]
    for a,b,h in GATES:
        yield (y,a)
        y=b
    yield (y,LEDGE[3])

def blockout(s):
    x1,x2,y1,y2,z=LEDGE
    def mass(x,y,w,d,low=z,high=CROWN):
        s.box('Cavern_Rock',(x,y,(high+low)*.5),(w,d,high-low),'Stone',dress=False)
    mass(-184.19,(y1+y2)*.5,.71,y2-y1)
    for y in (-101.98,-78.15):mass(-180.18,y,8.59,.58)
    for a,b in cheeks():mass(-176.22,(a+b)*.5,.67,b-a)
    for a,b,head in GATES:mass(-176.22,(a+b)*.5,.67,b-a,z+head)
    for a,b,h in ZONES:mass(-180.12,(a+b)*.5,8.56,b-a,z+h,CROWN+.49)
    for x,y,w,d in RIBS:mass(x,y,w,d)
    for x,y,w,d,h in LEDGERS:mass(x,y,w,d,z,z+h)

def lanes():
    def same(points):return [(x,y,FLOOR) for x,y in points]
    return dict(
        GrottoImage=same([(-163,-92),(-171,-92),(-175,-92),(-180.31,-92),
            (-182.58,-91.34),(-183.01,-87.12),(-182.98,-84.27),(-181.48,-82.37),
            (-179.46,-81.62),(-174.01,-81.62),(-163,-81.62),(-163,-92)]),
        GrottoAlms=same([(-163,-92),(-173.1,-92),(-180.33,-92),(-180.35,-95.33),
            (-179.57,-97.08),(-180.66,-99.78),(-177.82,-99.89),(-172.13,-99.87),
            (-163.,-99.85),(-163,-92)]),
        GrottoReturn=same([(-180.52,-91.63),(-177.99,-90.16),(-177.91,-87.17),
            (-177.96,-84.13),(-180.50,-83.43),(-182.57,-83.54),(-183,-85.28),
            (-182.95,-88.74),(-181.91,-90.62),(-180.52,-91.63)]))
