"""Steps from the back of the lantern mountain to the crest.
Metres. Keep the guild, lantern landings and wall ends as surveyed.
Cross streets in front of each stair link the three runs, and a return
walk along each outer edge looks back down over the neighbouring level.
"""
from dataclasses import dataclass
from math import hypot
from wine_lane import ends,Drawing

EDGE=186.
APRON=14.
SILL=8.
TOP=14.04
RIM=184.29
WIDE=7.44
SLIM=4.32

@dataclass(frozen=True)
class Level:
    index:int
    x:float
    half:int
    base:float
    n:int
    streets:tuple
    @property
    def h(self):return .18*self.n
    @property
    def high(self):return round(self.h+self.base,4)
    @property
    def run(self):return .38*self.n
    @property
    def toe(self):return round(self.x-self.run,4)
    def gaps(self):
        return ends(-self.half+.12,self.half-.12,
                    *((y-w*.493,y+w*.493) for y,w in self.streets))
    def flight(self,y,w,offset=0.,plan=None):
        g=plan or Drawing()
        g.flight((offset-self.run,y,self.base),(offset,y,self.high),w,self.n,'marble')
        if plan is None:return list(g.objects.values())[0]
    def rampart(self,x=0.,plan=None):
        g=plan or Drawing()
        a=x+.131
        for u,v in self.gaps():
            g.rail((a,u,self.high),(a,v,self.high),'stone')
        for s in [-1,1]:
            y=(self.half-.12)*s
            g.rail((a,y,self.high),(x+(RIM-self.x),y,self.high),'stone')
        for u,v in [(-self.half+.12,-self.half+8.12),(self.half-8.12,self.half-.12)] if self.index<2 else [(-39.88,39.88)]:
            g.rail((x+(RIM-self.x),u,self.high),(x+(RIM-self.x),v,self.high),'gallery')
        if plan is None:return list(g.objects.values())[0]

LANES=[
    Level(0,144.,56,0.,26,((-47.,SLIM),(-26.,WIDE),(-14.,SLIM),(16.,SLIM),(36.,WIDE),(51.,SLIM))),
    Level(1,158.,48,4.68,24,((-39.,SLIM),(-21.5,SLIM),(.8,WIDE),(23.,WIDE),(41.,SLIM))),
    Level(2,172.,40,9.,28,((-32.,SLIM),(-11.36,SLIM),(10.52,SLIM),(31.65,WIDE))),
]
assert all(q.high==p.base and p.toe-q.x>3.3 for q,p in zip(LANES,LANES[1:]))
assert LANES[-1].high==TOP
def flight_name(t,w):return 'Blaze'+('Axis' if w==WIDE else 'Lane')+str(t.index)

def shoulder(w):
    for i,t in enumerate(LANES):
        # A pavement unit spans one 14 x 8 m bay. Only instantiate visible
        # top surfaces. The uninterrupted solids stay active across cells.
        w.floor(t.x,EDGE,-t.half,t.half,t.high,t.h,True,'BeamWalk')
        for j in range(i,3):
            a=LANES[j].x
            for y in range(-t.half+4,t.half,8):
                if j>i and abs(y)<t.half-8:continue
                w.bay('BlazeField'+str((i+j+y//8)%2),(a,y,t.high),r=227)
            for s in [-1,1]:
                for l in (3.5,10.5):
                    w.bay('BlazeSide'+str(i),(a+l,s*t.half,t.base),-90*s,r=246)
        for y in range(-t.half+4,t.half,8):
            w.bay('BlazeFace'+str(i),(t.x,y,t.base),r=260)
        g=Drawing(w)
        for y,width in t.streets:
            t.flight(y,width,t.x,g)
            w.bay(flight_name(t,width),(t.x,y,t.base),r=239)
        t.rampart(t.x,g)
        w.bay('BlazeRail'+str(i),(t.x,0.,t.high),r=201)
