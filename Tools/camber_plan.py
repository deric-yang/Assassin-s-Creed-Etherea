"""Surveyed lantern houses at the new bend. Local x goes up the bank.
Posts enter the river, the front verandas project beyond the towpath,
and the paired upper floors share a footbridge. All heights are metres.
"""
from bow_quay import x_at,along,SEATS,START,END
from math import radians,cos,sin,hypot
from dataclasses import dataclass

WHARF=.166
TIER=3.637
ROOM=(-1.189,1.647)
RIM=-3.267
BOARD=1.878
A=2.916
LINK=-(1.189+3.267)*.5
STAIRX=2.856
STAIRWIDTH=1.741
LAND=1.308
TOE=-4.644
CAPS={
'WakeShopTop':(7.874,7.344,2.197,.508,5.832,4.917),
'WakeHouseTop':(8.126,7.613,2.417,.281,5.832,4.917),
'WakeLoftTop':(7.952,7.814,2.784,.791,5.832,4.917),
}
@dataclass(frozen=True)
class House:
    s:int
    y:float
    kind:str
    floors:int
    stair:int=0
    offset:float=.0
    extra:float=.0
    @property
    def yaw(self):return along(self.s,self.y)+(180 if self.s<0 else 0.)+self.extra
    def pt(self,x,t,z=0.):
        a=radians(self.yaw)
        return x_at(self.s,self.y)+(x+self.offset)*cos(a)-t*sin(a),self.y+t*cos(a)+(x+self.offset)*sin(a),z
    def top(self):return ('WakeShopTop','WakeHouseTop','WakeLoftTop')[self.floors-1]
    def link(self):return self.kind in ('Glass','Poppy')
HOUSES=[
    House(1,-161.796,'Tide',2,0,-.018),
    House(1,-112.046,'Glass',3,1,-.092),
    House(1,-103.419,'Poppy',2,-1,-.102),
    House(-1,-160.219,'Reel',2,0,-.174,4.735),
    House(-1,-137.462,'Shell',3,1,.028),
    House(-1,-103.284,'Pear',1,0,.051),
]
def walk():
    first,second=HOUSES[1:3]
    # Splay both ends to meet the two different sections of the river.
    return [[first.pt(u,A,WHARF+TIER),second.pt(u,-A,WHARF+TIER)] for u in [RIM+.035,-1.286]]
def strips():
    # Split at the beginning of each graded shore, never at its centre.
    for s,name in [(-1,'Wick'),(1,'Knot')]:
        i,j=sorted(c for side,c in SEATS if s==side)
        for n,(a,b) in enumerate([(START,i-6.019),(i+6.019,j-6.019),(j+6.019,END)]):
            count=max(4,round((b-a)/1.138))
            pts=[(x_at(s,y),y) for y in [a+(b-a)*k/count for k in range(count+1)]]
            if s==-1:pts.reverse()
            yield 'Wake'+name+str(n),pts,(x_at(s,(a+b)*.5),(a+b)*.5,.0)

if __name__=='__main__':
    for h in HOUSES:
        print(h.kind,round(h.yaw,3),[(round(x,2),round(t,2))for x,t,z in
            (h.pt(u,v) for u in [RIM,BOARD]for v in [-A,A])])
        if h.stair:print('stair',h.pt(STAIRX,h.stair*TOE),h.pt(STAIRX,h.stair*LAND))
    print(walk())
