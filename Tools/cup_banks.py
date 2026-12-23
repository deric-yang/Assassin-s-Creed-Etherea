"""Stations, elevations and contact volumes for the spring beside the academy.
The plank and players use exactly the same surveyed line in metres.
"""
from math import sin,cos,atan2,degrees,dist
S=.015
# Height of the surface, in metres.
def run(t):
    return (-60.976-7.621*t,
            -111.232+.907*sin(8.944*t+.433)+.119*cos(14.*t+.116),
            .792-.146*t)
def width(t):
    return .387+.044*sin(t*11.+1.7)+.133*(.5+.5*cos(t*12.566))**4
def channel():
    return [run(i/96) for i in range(97)]
def facing(t):
    a,b=run(t-.0001),run(t+.0001)
    return degrees(atan2(b[1]-a[1],b[0]-a[0]))
BAFFLE=(-64.088,-113.847,S)
WINE=(-61.046,-113.271,S)
ROCK=(-59.887,-111.556,S)
BANK=(-68.892,-111.647,S)
BRANCH=(-78.538,-107.865,S)
LAMP=(-63.736,-108.698,S)
SEATS=[(-62.525,-112.319,S),(-64.493,-110.21,S),(-66.723,-112.567,S)]
FEET=(-60.835,-109.333,S)
def screen(i):
    return BAFFLE[0]+.724*(i-1.5),BAFFLE[1]+(.0 if i in [1,2] else .156),(-13.,-9.,9.,13.)[i]
def ground(s):
    def box(key,x,y,w,d,h,yaw=0.,mat='Stone'):
        s.box('Verses_'+key,(x,y,S+h*.5),(w,d,h),mat,yaw=yaw,dress=False)
    for i in range(24):
        t=(i+.5)/24
        x,y,z=run(t)
        w=width(t)*2
        box('Gutter',x,y,dist(run(i/24),run((i+1)/24))+.143,w+.316,z+.045,facing(t))
    for i in range(4):
        x,y,yaw=screen(i)
        box('Egrets',x,y,.764,.103,2.361,yaw,'Timber')
    box('Wine',*WINE[:2],2.146,.879,.792,0.,'Timber')
    box('Urn',*ROCK[:2],1.085,1.316,2.196)
    for a in [0.,45.,90.,135.]:
        box('Beds',*BANK[:2],1.861,.751,.71,a)
        box('SpringHead',*run(0)[:2],1.441,.565,.838,a)
    box('Bed',*BRANCH[:2],2.367,1.724,.54)
    box('Blossom',*BRANCH[:2],.721,.82,3.8)
    box('Lamp',*LAMP[:2],.763,.763,1.997)
    for x,y,_ in SEATS:
        box('Lower',x,y,.747,.679,.438,0.,'Timber')

def place(s):
    for key,limit in [('CupStream',76.),('CupStudio',69.),('Apricots',116.),('WaterJudge',76.)]:
        s.put(key,(0.,0.,0.),folder='North academy/Verses',limit=limit)
    x,y,_=LAMP
    s.glow((x,y+.199,1.627),277,3.93,2533)
    s.glow((-61.81,-113.197,1.038),48,1.724,1958)
    s.glow((-64.056,-112.453,1.747),218,3.51,3247)
    s.glow((-68.19,-111.736,1.161),184,3.413,2496)
    s.glow((-78.97,-107.31,2.859),252,3.14,2889)

if __name__=='__main__':
    for c in [*SEATS,BAFFLE,WINE,BANK,ROCK,FEET,LAMP]:
        a,b=min((dist(q[:2],c[:2])-width(i/96)-.167,i/96) for i,q in enumerate(channel()))
        print(c[:2],round(a,2),round(b,2))
