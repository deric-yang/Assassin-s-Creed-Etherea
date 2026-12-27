"""Section drawing for the five houses of Fengle on the upper Bian.

u increases inland, v towards the city, a metre between grid ticks. The
two stair towers climb in opposite directions. Changing the drawing moves
both the abutment and the collider, including the gallery cut-outs.
"""
from collections import defaultdict, Counter
from math import hypot,atan2,degrees,cos,sin,radians
from pathlib import Path
from dataclasses import dataclass
import sys
ROOT=Path(__file__).resolve().parents[1]
Y=-134.60
PLINTH=2.52
HIGH=3*PLINTH
RISE=4.32
SPAN=3.78
FRONT,BACK,INNER,EDGE=72.,106.,5.61,11.2
WINGS=15.0,25.43
STAIR=13.1
STAIRS={-1:(76.2,84.84),1:(101.8,93.16)}
# Main stair sills follow the inner and outer mounting courts.
TIERS=[(25.57,31.57,125.42,28.71),(37.51,43.51,124.17,27.91),(50.29,56.29,122.92,27.11)]
ANNEXES=[('Cloud',61.,77.,-1,3),('Flute',61.,77.,1,2),
        ('Crane',99.,115.,-1,2),('Pearl',99.,115.,1,3)]
TAVERN='丰乐楼'
AXIS=0.
def level(n=0):return round(HIGH+n*RISE,4)
def site(x,t,h=0.):return (x,round(Y+t,5),round(h,5))
def heading(a,b):return degrees(atan2(b[1]-a[1],b[0]-a[0]))
def through(a,b):return hypot(b[0]-a[0],b[1]-a[1])
def lerp(a,b,t):return tuple(x+(y-x)*t for x,y in zip(a,b))
def ends(a,b,*gaps):
    # Subtract a list of clear openings from one wall or balustrade.
    x=a
    for lo,hi in sorted(gaps):
        if lo>x+.11:yield x,min(lo,b)
        x=max(x,hi)
        if x>=b:break
    if x<b-.11:yield x,b

@dataclass(frozen=True)
class Part:
    name:str
    kind:str
    a:tuple
    b:tuple
    size:tuple
    style:str

class Drawing:
    def __init__(self,ward=None):
        self.w=ward
        self.objects=defaultdict(list)
        self.kit={}
        self.lights=[]
        self.piece('Entry')
    def piece(self,name):self.key='Song'+name
    def add(self,kind,a,b,size,style):
        self.objects[self.key].append(Part(self.key,kind,a,b,size,style))
    def deck(self,x0,x1,t0,t1,h,depth=.29,style='boards',cam=True):
        assert x0<x1 and t0<t1
        a=site(x0,t0,h);b=site(x1,t1,h)
        self.add('deck',a,b,(depth,),style)
        if self.w:self.w.floor(a[0],b[0],a[1],b[1],h,depth,cam,'BowerDeck')
    def flight(self,a,b,w,n,style='step',sides=(-1,1)):
        assert b[2]>a[2] and abs((b[2]-a[2])/n-.18)<.002
        assert through(a,b)>n*.335
        self.add('flight',a,b,(w,n),style)
        if self.w:self.w.slope(a,b,w,.31,'BowerStair',False)
        u,v=(b[0]-a[0])/through(a,b),(b[1]-a[1])/through(a,b)
        for s in sides:
            def rim(p):return p[0]-.493*w*v*s,p[1]+.493*w*u*s,p[2]
            low,high=rim(a),rim(b)
            self.rail(low,high,'stone' if style=='marble' else 'gallery')
    def rail(self,a,b,style='gallery',height=.99):
        assert through(a,b)>.09
        self.add('rail',a,b,(height,),style)
        if self.w:
            dx,dy,L=b[0]-a[0],b[1]-a[1],through(a,b)
            dz=b[2]-a[2]
            c=lerp(a,b,.5)
            self.w.solid((c[0],c[1],c[2]+height*.49),(hypot(L,dz),.138,height*.936),
                         heading(a,b),degrees(atan2(dz,L)),False,'BowerRail')
    def partition(self,a,b,height,style='screen',depth=.16,cam=True):
        self.add('wall',a,b,(height,depth),style)
        if self.w:
            c=lerp(a,b,.5)
            self.w.solid((c[0],c[1],c[2]+.5*height),(through(a,b),depth,height),
                         heading(a,b),view=cam,name='BowerWall')
    def post(self,x,t,z,h,r=.19,style='heart'):
        self.add('post',site(x,t,z),site(x,t,z+h),(r,),style)
        if self.w:self.w.solid(site(x,t,z+.5*h),(r*1.84,r*1.84,h),view=style!='veranda' and abs(t)<6.,name='BowerColumn')
    def lit(self,x,t,z,lm=174.,d=5.3,hue=(1.,.426,.179)):
        self.lights.append((site(x,t,z),hue,lm,d))
        if self.w:self.w.lamp(site(x,t,z),hue,lm,d)
    def counter(self,x,t,z,width,depth,h,a=0.,style='wine',solid=True):
        p=site(x,t,z)
        self.add('bar',p,p,(width,depth,h,a),style)
        if self.w and solid:self.w.solid(site(x,t,z+h*.49),(width,depth,h),a,view=False,name='BowerTable')

def terraces(g):
    for k,(a,b,end,width) in enumerate(TIERS):
        z=PLINTH*k;h=z+PLINTH
        g.piece('Platform'+str(k))
        g.deck(b,end,-width,width,h,PLINTH,'pier')
        g.flight(site(a,0,z),site(b,0,h),8.4-k*.42,14,'marble')
        for s in (-1,1):
            g.flight(site(a,s*22.27,z),site(b,s*22.27,h),3.66,14,'marble')
        # Split the handrail to leave a broad path up each flight.
        for i,j in ends(-width,width,(-24.12,-20.42),(-4.19+.21*k,4.19-.21*k),(20.42,24.12)):
            g.rail(site(b+.14,i,h),site(b+.14,j,h),'stone')
    g.piece('OrchardFence')
    x,b,e,width=TIERS[-1]
    for s in (-1,1):
        g.rail(site(b,s*(width-.12),HIGH),site(e,s*(width-.12),HIGH),'stone')
    g.rail(site(e-.13,-width,HIGH),site(e-.13,width,HIGH),'stone')

def main_hall(g):
    for n in range(4):
        z=level(n)
        g.piece('Porch'+str(n))
        # The hall is open from the tables to the painted ceiling. The
        # long side aisles overlook the musicians on the eastern platform.
        if n:
            for s in (-1,1):
                a,b=sorted((s*INNER,s*EDGE))
                g.deck(FRONT,BACK,a,b,z)
                if n==1 and s<0:
                    # A widened listening gallery faces the feather stage.
                    # One survey drives both the floor and the cut balustrade.
                    start,end,tip=93.25,BACK-4.1,-2.62
                    g.deck(start,end,-INNER,tip,z,.32,'stage')
                    g.rail(site(FRONT+4.1,-INNER-.08,z),site(start,-INNER-.08,z))
                    g.rail(site(start,-INNER-.08,z),site(start,tip-.078,z),'key')
                    g.rail(site(start,tip-.078,z),site(end+.08,tip-.078,z),'key')
                else:
                    g.rail(site(FRONT+4.1,s*(INNER+.08),z),site(BACK-4.1,s*(INNER+.08),z))
            g.deck(FRONT,FRONT+4.1,-INNER,INNER,z)
            g.deck(BACK-4.1,BACK,-INNER,INNER,z)
            for x in (FRONT,BACK):
                inner=FRONT+4.02 if x==FRONT else BACK-4.02
                g.rail(site(inner,-INNER,z),site(inner,INNER,z))
                g.rail(site(x,-EDGE,z),site(x,EDGE,z),'key')
        else:
            # A low rostrum with steps wide enough to mount from any seat.
            g.deck(99.61,104.31,-4.932,4.932,z+.54,.54,'stage')
            g.flight(site(98.39,0,z),site(99.61,0,z+.54),6.83,3,'step',())
            for s in (-1,1):
                for x in (FRONT+.16,BACK-.16):
                    g.partition(site(x,s*3.83,z),site(x,s*5.98,z),3.982,'window')
        for s in (-1,1):
            x0,x1=STAIRS[s]
            lo,hi=sorted((x0,x1))
            if n<3:g.flight(site(x0,s*STAIR,z),site(x1,s*STAIR,z+RISE),3.54,24)
            # Each landing is also a porch. Only the end landings at
            # gallery level cross to the side wings.
            for i,j in [(FRONT,lo),(hi,BACK)]:
                if not n:continue
                low,high=sorted((s*EDGE,s*WINGS[0]))
                if n<3:
                    a,b=i,j
                    g.deck(a,b,low,high,z)
                else:
                    # Keep top floor detached from the lower side roofs.
                    a,b=(max(i,x1-3.72),min(j,x1+3.72))
                    if b<=a:continue
                    g.deck(a,b,low,high,z)
                    g.rail(site(a,s*14.86,z),site(b,s*14.86,z))
                    end=a if abs(b-x1)<.05 else b
                    g.rail(site(end,s*EDGE,z),site(end,s*14.86,z))
            if n:
                # Protect the side of the stair well facing the corridor.
                g.rail(site(lo,s*(EDGE-.082),z),site(hi,s*(EDGE-.082),z))
                if n<3:
                    for x in (FRONT+.08,BACK-.08):
                        g.rail(site(x,s*EDGE,z),site(x,s*WINGS[0],z))
                    holes=[(72.46,75.59),(102.41,105.54)]
                    if n==2:
                        # One door goes into the high wing. The opposite
                        # door opens onto a low roof, just above the deck.
                        # A wooden sill leads over its first row of tile.
                        u=104.18 if s<0 else 74.14
                        left,right=sorted((s*13.288,s*14.106))
                        g.deck(u-1.404,u+1.404,left,right,z+.172,.172,'stage')
                    for a,b in ends(FRONT,BACK,*holes,(lo,hi)):
                        g.rail(site(a,s*14.91,z),site(b,s*14.91,z))
                    # Edges perpendicular to the walk. No railing at a
                    # step, but the top has only the exit, never a new run.
                else:
                    for a,b in ends(FRONT,BACK,(min(x1,x1+3.72*(-s)),max(x1,x1+3.72*(-s))),(lo,hi)):
                        g.rail(site(a,s*(EDGE-.082),z),site(b,s*(EDGE-.082),z))
    g.piece('Forest')
    for s in (-1,1):
        for x in (72.28,76.23,80.49,84.75,89.,93.25,97.51,101.77,105.72):
            # Posts supporting the clerestory and the open stair roof.
            for t in (5.885,11.036):
                if x==97.51 and t==5.885 and s<0:
                    # Open the view between the listening gallery and the
                    # dance. A braced beam catches the upper post.
                    g.post(x,-t,HIGH,RISE,.202)
                    g.post(x,-t,level(2),2*RISE,.202,'transfer')
                else:g.post(x,t*s,HIGH,4*RISE,.202 if t<6. else .173)
    for x in (72.28,105.72):
        for t in (-3.28,3.28):g.post(x,t,HIGH,4*RISE,.227)

def alleys(g):
    for name,x0,x1,s,count in ANNEXES:
        for n in range(count):
            z=level(n);a,b=sorted((s*WINGS[0],s*WINGS[1]))
            g.piece(name+str(n))
            if n:
                g.deck(x0,x1,a,b,z)
                for x in (x0,x1):
                    cut=[(17.54,21.74)] if n==1 and x in (77.,99.) else []
                    for i,j in ends(*WINGS,*cut):
                        g.rail(site(x,i*s,z),site(x,j*s,z),'key')
                g.rail(site(x0,25.33*s,z),site(x1,25.33*s,z),'key')
                gaps=[(72.46,75.59)] if x0<90 else [(102.41,105.54)]
                for i,j in ends(x0,x1,*gaps):
                    g.rail(site(i,15.09*s,z),site(j,15.09*s,z))
            for x in (x0+.224,x0+4.15,x0+8.,x1-4.15,x1-.224):
                for t in (15.23,25.2):g.post(x,s*t,z,RISE,.162,'veranda')
            if n==0:
                # Slatted private screens behind each table with two
                # entries from the garden path.
                for i,j in ends(x0,x1,(x0+1.,x0+3.26),(x1-3.26,x1-1.)):
                    g.partition(site(i,s*25.28,z),site(j,s*25.28,z),4.124,'gauze')
    g.piece('Gallery')
    for s in (-1,1):
        a,b=sorted((s*17.54,s*21.74))
        g.deck(77.,99.,a,b,level(1))
        for t in (17.62,21.66):
            g.rail(site(77.,t*s,level(1)),site(99.,t*s,level(1)),'key')
            for x in (78.6,83.3,88.,92.7,97.4):
                g.post(x,t*s,HIGH,RISE*2.,.142,'veranda')

def pivot(items):
    pts=[v for obj in items for v in (obj.a,obj.b)]
    return tuple(round(.5*(min(pts)+max(pts)),3) for pts in zip(*pts))
def draw(w=None):
    g=Drawing(w)
    terraces(g)
    main_hall(g)
    alleys(g)
    return g

def author(w):
    w.enter(0)
    w.rows.append('# Song')
    g=draw(w)
    for name,items in g.objects.items():
        w.bay(name,pivot(items),r=248 if 'Platform' in name else 214)
    from wine_crowns import roofs
    roofs(w)
    import wine_party
    wine_party.author(w)
    import wine_garden
    wine_garden.author(w)

if __name__=='__main__':
    from quarter_plan import Ward
    w=Ward()
    g=draw(w)
    print('BIAN bower',len(w.rows),{k:len(v) for k,v in g.objects.items()})
