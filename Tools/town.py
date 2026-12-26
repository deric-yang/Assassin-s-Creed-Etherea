"""Playable footprint of the Bian. Metres, Z up, X through the gate, Y downriver.
The collision model is shared by the grey and dressed maps. All heights are surface heights.
"""
from math import atan2, hypot, degrees, sin, cos, radians
import json
import tea_house
import watch
import paper_walk
import dye_yard,peony
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
START=(-31,-1.5,1.05)
VIEW=(49,0,10.6)
LAND=(39,0,1.35)
BRIDGES=[(0,17,4.55,8.6),(-62,15,3.5,4.8)]
WATER=-1.85
# Deck centre, total span and centreline of the low water stair, all in metres.
WHARVES=[(-38,16,-38.),(20,12,21.5),(49,15,None),(-78,10,None)]
SLIP_X=9.16
SLIP_Z=-1.712
SLIP_R=1.093
STAIR_TOP=11.72
STAIR_FOOT=9.74
def flights():
    start=STAIR_TOP
    for i in range(7):
        end=STAIR_TOP-(i+1)*(STAIR_TOP-STAIR_FOOT)/7
        yield end,start,-.36+(SLIP_Z+.36)*(i+1)/7
        start=end
    yield 8.574,STAIR_FOOT,SLIP_Z
def wharf_sides(y,span,cut):
    if cut is None:return [(y-span*.5,y+span*.5)]
    return [(y-span*.5,cut-SLIP_R),(cut+SLIP_R,y+span*.5)]
def slipways():
    return [(x*SLIP_X,y,SLIP_Z,name) for x,y,name in [
         (-1,21.5,'Mulberry Steps'),(1,21.5,'Granary Steps'),
         (1,-38.,'Oil Steps'),(-1,-38.,'Dyers\' Steps')]]
def crown(x,y=0):
    for mid,rise_length,rise,width in BRIDGES:
        if abs(y-mid)<=width/2 and abs(x)<=rise_length:
            return rise*(1-(x/rise_length)**2)
    return 0
def resident_z(x,y):
    room=tea_house
    if room.W<x<room.E and room.F-.134<y<room.B+.144:return room.LOW
    return crown(x,y)
def ground_z(x,y):
    return max(crown(x,y),-1.85 if abs(x)<13 else 0)
class Layout:
    def __init__(self):
        self.boxes=[]
        self.shops=[]
        self.stands=[]
        self.lights=[]
        self.build()
        self.tilers()
        paper_walk.blockout(self)
        dye_yard.blockout(self)
        peony.blockout(self)
        import landing_plan
        landing_plan.blockout(self)
        watch.blockout(self)
        import mountain
        mountain.blockout(self)
        import sutra_plan
        sutra_plan.blockout(self)
        import trusses
        trusses.blockout(self)
        import precincts
        precincts.blockout(self)
        import cornlands
        cornlands.blockout(self)
        import posts
        posts.blockout(self)
        import forks
        forks.blockout(self)
        import bailey
        bailey.blockout(self)
        import bow_quay
        bow_quay.reform(self)
    def box(self,name,p,size,material='Street',yaw=0,pitch=0,block=True,dress=True):
        assert min(size)>0
        self.boxes.append(dict(name=name,p=p,size=size,mat=material,yaw=yaw,pitch=pitch,block=block,dress=dress))
    def slab(self,name,x1,x2,y1,y2,z,h,*args,**kwargs):
        self.box(name,((x1+x2)/2,(y1+y2)/2,z-h/2),(x2-x1,y2-y1,h),*args,**kwargs)
    def ramp(self,name,a,b,z0,z1,width,thick=.28,material='Deck',**kwargs):
        dx=b[0]-a[0];dy=b[1]-a[1];dz=z1-z0
        L=hypot(dx,dy);R=hypot(L,dz)
        k=dz/R*thick/2/L
        self.box(name,((a[0]+b[0])/2+k*dx,(a[1]+b[1])/2+k*dy,(z0+z1)/2-thick*.5*L/R),
                 (R+.02,width,thick),material,degrees(atan2(dy,dx)),degrees(atan2(dz,L)),**kwargs)
    def house(self,label,x,y,w,d,yaw,levels=1,kind=0):
        # Width runs along the shopfront. Local +X is the open face.
        h=3.6*levels
        kx=cos(radians(yaw));ky=sin(radians(yaw))
        self.shops.append(dict(name=label,x=x,y=y,w=w,d=d,yaw=yaw,levels=levels,kind=kind))
        if watch.replace(label,x,y) or peony.replaces(label,x,y) or (label=='Farm' and y in (-21,-40,23,41)) or (label=='TeaRoad' and x==-43 and y>0):
            self.shops[-1]['replaced']=True
            return
        if tea_house.special(self.shops[-1]):
            tea_house.blockout(self)
            return
        import trusses
        if trusses.open_bay(self.shops[-1]):return
        self.box(label+'_Hull',(x-kx*.45,y-ky*.45,h/2),(d-.9,w-.16,h),'Lime',yaw,dress=False)
        if label in ('TeaRoad','BridgeStreet') and y<0:return
        self.box(label+'_Roof',(x,y,h+.65),(d+1.3,w+.55,1.3),'Tile',yaw,block=False,dress=False)
    def stall(self,x,y,yaw,kind,width=3.1):
        self.stands.append(dict(x=x,y=y,yaw=yaw,kind=kind,w=width))
        z=crown(x,y)
        self.box('Hawker_Bench',(x,y,z+.43),(1.15,width-.3,.86),'Timber',yaw,dress=False)
        self.box('Hawker_Awning',(x,y,z+2.65),(2.35,width,.22),'Vermilion',yaw,block=False,dress=False)
    def build(self):
        b=self.box;s=self.slab;r=self.ramp
        s('Bian_Water',-13.06,13.06,-250,250,WATER,.16,'Water',block=False,dress=False)
        s('Bian_Depths',-13,13,-250,250,-4.8,.5,'Stone')
        for side in (-1,1):
            x1,x2=sorted([side*13,side*185])
            if side<0:dye_yard.quay(self)
            else:
                from forks import quay
                quay(self)
            last=[(4.35,dye_yard.N),(dye_yard.S,84)] if side<0 else [(4.35,84)]
            for low,high in [(-92,-64.45),(-59.55,-4.35)]+last:
                b('Quay_Revettment',(side*13,(low+high)/2,-1.58),(.55,high-low,3.26),'Brick')
            for along,length,cut in WHARVES:
                for a,c in wharf_sides(along,length,cut):
                    b('Wharf_Deck',(side*11.45,(a+c)*.5,-.53),(4.5,c-a,.34),'Deck',dress=False)
                b('Wharf_Step',(side*12.38,along,-.16),(.83,length,.32),'Stone',dress=False)
                if cut is not None:
                    # The last metre below the lowered stair becomes the kneeling platform.
                    for x0,x1,z in flights():
                        b('Wharf_Tread',(side*(x0+x1)*.5,cut,z-.145),(x1-x0,SLIP_R*2,.29),'Deck',dress=False)
                    b('Wharf_Nosing',(12.16*side,cut,-.55),(.88,SLIP_R*2,.38),'Deck',dress=False)
            for wallY in (-89,82):
                b('Limit_Lane',(79 if side>0 else -43,wallY,2),(136 if side>0 else 64,.6,4),'Brick')
        for i,(mid,l,h,w) in enumerate(BRIDGES):
            name='Rainbow' if not i else 'Reed'
            for s1 in (-1,1):
                for s2 in (-1,1):
                    # Tread at the side entrance, flush with the first planks.
                    b(name+'_Toe',(s1*(l-.66),mid+s2*(w*.5+.325),.114),(1.56,.72,.228),'Deck')
            for j in range(24):
                a=-l+j*l/12;c=a+l/12;u=crown(a,mid);v=crown(c,mid)
                r(name+'_Deck',(a,mid),(c,mid),u,v,w,.32,'Deck',dress=False)
                if j in (0,23):continue
                for side in (-1,1):
                    y=mid+side*(w*.5-.065)
                    r(name+'_Rail',(a,y),(c,y),u+.96,v+.96,.14,.93,'Timber',dress=False)
        for xp,side,kind in [(-10,-1,3),(-6,1,0),(1,-1,1),(5.5,1,2),(11,-1,4)]:
            self.stall(xp,side*2.995,-side*90,kind,2.5)
        # The rampart is interrupted by a ceremonial market gate and the wicket to the oil yards.
        for a,c in [(-105,-39),(-33,-5.3),(5.3,105)]:
            s('Wall_RammedCore',53.5,61.5,a,c,10.6,11.2,'Brick')
        for a,c,z in [(-39,-33,4.1),(-5.3,5.3,6.8)]:
            s('Wall_Lintel',53.5,61.5,a,c,10.6,10.6-z,'Brick')
        for a,c in [(-90,-1.3),(1.3,11),(16,85)]:
            s('Wall_Battlement',53.52,54,a,c,11.55,.95,'Brick',dress=False)
        for a,c in [(-90,-25),(-20,85)]:
            s('Wall_Parapet',61,61.48,a,c,11.55,.95,'Brick',dress=False)
        r('Rise_Outer',(51.35,35),(51.35,15.4),0,10.6,4.25,.4,'Stone',dress=False)
        s('Rise_Upper',49.22,53.54,11.1,15.45,10.6,1,'Stone')
        r('Rise_Inner',(63.65,-44),(63.65,-24.4),0,10.6,4.28,.4,'Stone',dress=False)
        s('Rise_Return',61.46,65.8,-24.5,-20.1,10.6,1,'Stone')
        for x,y,z in [(x,y,10.6) for x in (54.9,60.1) for y in (-8,8)]:
            b('Tower_Pier',(x,y,z+2.45),(1.2,1.2,4.9),'Vermilion',dress=False)
        self.gate_climb()
        b('Tower_Crown',(57.5,0,16.85),(13,23,3),'Tile',block=False,dress=False)
        s('Tower_Outlook',48.2,54.1,-1.19,1.19,10.6,.48,'Deck',dress=False)
        s('Harvest_Cart',36.95,41.05,-1.32,1.32,1.35,1.35,'Straw',dress=False)
        # Timber galleries and a climbable line beside the market.
        for i,(start,end,h) in enumerate([(19.7,21.45,1.07),(21.48,23.45,2.2),(23.5,29.4,3.3),
                                         (31.45,37.4,3.3),(39.55,44.65,3.3)]):
            s('Loft_'+str(i),start,end,-8.65,-5.55,h,h if i<2 else .24,'Deck',dress=False)
        for x in (26.7,34.5,42):
            b('Loft_Brace',(x,-8,1.55),(.23,.23,3.1),'Timber')
        # Quayside faces and the broad street. Leave an axial framed view to the gate.
        for sign in (-1,1):
            for i,(low,high) in enumerate([(23.6,30.4),(30.55,38.6),(38.7,45)]):
                self.house('BridgeStreet',(low+high)/2,sign*12.75,high-low,8.4,-90*sign,2 if i!=1 or sign<0 else 1,i+(sign+1)*2)
            for i,(low,high) in enumerate([(67,75.5),(75.8,83.7),(84,92),(99,107.9),(108.3,117.8),(118.1,126)]):
                self.house('InnerMarket',(low+high)/2,sign*(11.5+(i%3)*.55),high-low,9,-90*sign,2 if i%3!=1 else 1,7+i+sign*3)
            for i,(low,high) in enumerate([(-53,-45),(-44.5,-36.5),(-30,-22),(21,29),(29.4,37),(45,53),(54,62),(62.5,70)]):
                self.house('DyersBank',sign*27,(low+high)/2,high-low,8.25,180 if sign>0 else 0,1+(i%3==0),i+sign*4)
            for i in range(3):
                self.house('TeaRoad',-24-i*9.5,sign*(10.35+i*.46),8.85,7.8,-90*sign,1+(i==0 and sign>0),i+7)
            for i in range(7):
                self.house('OilLane',72.5+i*8.25,-36+sign*9.5,8.05,9,-90*sign,1+(i%3==0),i+3)
            for i in range(4):
                self.house('NorthYard',72.5+i*8.25,36+sign*10.2,7.95,9,-90*sign,1+int(i%2==1),i+6)
        for y in [-74,-55,-26,26,49,69]:
            self.house('Warehouse',39.5,y,11,12,180,1,3)
        self.house('Guild',136,0,20,13,180,2,1)
        self.house('Mulberry',-63,-1,15,10,0,1,4)
        for y in (-21,23,-40,41,-68,64):
            self.house('Farm',-47,y,11,10,0,1,7)
        for i,(x,y,angle) in enumerate([(-27,-4.85,90),(-23,4.7,-90),(27,5,-90),(35,5,-90),(43,5,-90),
                                   (18.4,13,0),(18.4,-15,0),(18.4,27,0),(18.4,-27,0),(-18,-26,180),
                                   (-18,18,180),(-18.5,-50,180),(68.5,-5.2,90),(79,5.3,-90),
                                   (88,-5.2,90),(102,4.8,-90),(110,-4.9,90),(120,5.15,-90),(79,-32,-90),
                                   (90,-40,90),(103,-40,90),(81,32,90),(92,40,-90),(105,32,90)]):
            self.stall(x,y,angle,i%7)
        # Bounds are closed by rear courts, vegetation and a market backdrop in the dressed pass.
        for x in [-73,145]:
            b('Limit_Yard',(x,-3,1.9),(1,176,3.8),'Brick')
        for y in (-89,82):
            b('Limit_Wall',(57.5,y,11.8),(11,.4,2.4),'Brick')
        for x,y in [(-19,4.6),(-19,-4.6),(19,4.6),(19,-4.6),(47,5.7),(47,-5.7),(65,5),(65,-5)]:
            b('Lamp_Pole',(x,y,1.95),(.17,.17,3.9),'Timber',dress=False)
            b('Lamp_Glow',(x,y,3.95),(.58,.58,.9),'Amber',block=False,dress=False)
    def gate_climb(self):
        # Match bian_wall's Portal, Gate and Merlon sections. Keep the whole
        # central opening on the ground and on the outlook walk free.
        for row in list(self.boxes):
            if row['name'] not in ('Wall_Battlement','Wall_Parapet'):continue
            row['block']=False
            x,y,_=row['p']
            span=row['size'][1]
            m=round(span/2.4)
            self.slab('Rampart_Course',x-.298,x+.298,y-span/2,y+span/2,11.319,.719,'Brick',dress=False)
            for k in range(m):
                v=y+span*((k+.5)/m-.5)
                d=.86*span/m/2.4
                self.slab('Rampart_Crenel',x-.307,x+.307,v-d,v+d,12.04,.74,'Brick',dress=False)
        for s in (-1,1):
            for v in (-1,1):
                x=57.5+4.032*s
                y=v*5.43
                self.box('Arch_Post',(x,y,3.35),(.623,.616,6.7),'Vermilion',dress=False)
                self.box('Arch_Foot',(x,y,.343),(.813,.807,.686),'Stone',dress=False)
            self.box('Arch_Leaf',(56.523,5.167*s,3.14),(5.40,.365,6.28),'Timber',dress=False)
            self.box('Arch_Beam',(57.5+4.086*s,0,6.682),(.498,12.68,.533),'Timber',dress=False)
            self.box('Arch_Tablet',(57.5+4.305*s,0,8.36),(.208,5.64,1.56),'Timber',dress=False)
            for h in (7.21,9.24,10.33):
                self.box('Arch_Trim',(57.5+4.057*s,0,h),(.348,17.8,.164),'Stone',dress=False)
        self.slab('Gate_Soffit',52.273,62.727,-10.412,10.412,15.652,.384,'Timber',dress=False)
        self.slab('Gate_Floor',53.344,61.656,-7.955,7.955,17.344,1.14,'Brick',dress=False)
        self.slab('Gate_Gallery',53.873,61.127,-7.497,7.497,20.036,2.951,'Lime',dress=False)
        # Climbing loads the timber under the tiles. Match the projecting
        # lintels and the bottom of the cantilever, including their end caps.
        self.slab('Gate_Cantilever',53.002,61.998,-8.214,8.214,20.146,.307,'Timber',dress=False)
        for side in (-1.,1.):
            self.box('Gate_Lintel',(57.5+3.547*side,0,19.389),(.186,15.844,.238),'Timber',dress=False)
            self.box('Gate_Batten',(57.5+4.033*side,0,19.876),(.194,16.617,.274),'Timber',dress=False)
            self.box('Gate_End',(57.5,7.32*side,19.483),(7.171,.326,.184),'Timber',dress=False)
        # The lower and upper roof have distinct pitches and clipped hips.
        for h,b,a,rise,hip in [(15.641,11.77,6.762,1.863,1.),(20.054,9.127,5.3605,2.67,.416)]:
            u0=sorted(set([0,.135,.30,.48,.70,.88,1.,hip]))
            def z(u):return h+.092+rise*(.47*u+.53*u*u)
            for s in (-1,1):
                for u,v in zip(u0,u0[1:]):
                    width=2*(b-a*min(u,hip))
                    self.ramp('Gate_Pitch',(57.5+s*a*(1-u),0),(57.5+s*a*(1-v),0),
                              z(u),z(v),width,.225,'Tile',dress=False)
                    if v<=hip:
                        self.ramp('Gate_Hip',(57.5,s*(b-a*u)),(57.5,s*(b-a*v)),z(u),z(v),
                                  2*a*(1-u),.216,'Tile',dress=False)
                self.box('Gate_Drip',(57.5+s*(a-.018),0,h-.1),(.212,2*b,.364),'Timber',dress=False)
                self.box('Gate_Edge',(57.5,s*(b-.012),h-.12),(2*a,.211,.387),'Timber',dress=False)
            self.slab('Gate_Ridge',57.26,57.74,hip*a-b,b-hip*a,z(1.)+.254,.365,'Tile',dress=False)
    def tilers(self):
        """Tea dealers' roof walk. Band boundaries match bian_roofs.roof.
        A capsule walks a continuous surface, not individual tile overlaps.
        """
        RISE=[1.925,2.148,1.816,1.647,2.218,1.982,2.274,1.681]
        self.slab('Tiler_Low',-35.10,-33.48,-5.56,-4.04,1.13,1.13,'Deck',dress=False)
        self.slab('Tiler_High',-33.45,-31.30,-5.56,-4.04,2.36,2.36,'Deck',dress=False)
        for house in self.shops:
            if house['name'] not in ('TeaRoad','BridgeStreet') or house['y']>=0:continue
            k=house['kind']%8
            x,y=house['x'],house['y']
            a=10.695/2*house['d']/8.4
            b=9.033/2*house['w']/8.4
            hip=.374 if k==1 else 0
            R=min(10.695/2,9.033/2*.87)*house['w']/8.4
            h=3.6*house['levels']+.197
            from roof_returns import fit
            stretch=house['w']/8.4
            def side_x(side,dist):return x-stretch*fit(house,-side*dist/stretch)
            def range_x(dist):
                start,end=side_x(-1,dist),side_x(1,dist)
                return .5*(end+start),end-start
            def z(u):return h+.073+RISE[k]*(.47*u+.53*u*u)
            runs=sorted([0,.135,.30,.48,.7,.88,1.]+([hip] if hip else []))
            for s in (-1,1):
                for u,v in zip(runs,runs[1:]):
                    mid,w=range_x(b-R*min(hip,(u+v)*.5))
                    self.ramp('Tiler_Pitch',(mid,y+s*a*(1-u)),(mid,y+s*a*(1-v)),z(u),z(v),w,.207,'Tile',dress=False)
                    if hip and v<=hip:
                        self.ramp('Tiler_Hip',(side_x(s,b-R*u),y),(side_x(s,b-R*v),y),z(u),z(v),
                                  2*a*(1-(u+v)*.5),.206,'Tile',dress=False)
                mid,w=range_x(b)
                self.box('Tiler_Drip',(mid,y+s*(a+.02),h-.074),(w,.196,.273),'Timber',dress=False)
            w=b-hip*R
            self.slab('Tiler_Coping',side_x(-1,w),side_x(1,w),y-.146,y+.146,z(1.)+.153,.286,'Tile',dress=False)
            # Sample the low edge, never the centre, so the top of the
            # backing wall cannot protrude through a sloping tile. Split the
            # ridge and keep the wall within the depth of the roof boards.
            count=32
            width=2*min(house['w']/2-.08,w-.10)
            for j in range(count):
                u=(j+.5)/count
                top=z(max(0.,1.-abs(2*u-1.)-1./count))-.044
                bottom=h-.227
                self.box('Tiler_Gable',(x,y+2*(u-.5)*a,(top+bottom)/2),
                         (width,2*a/count,top-bottom),'Lime',dress=False)
    def write(self):
        (ROOT/'Design/layout.json').write_text(json.dumps(vars(self),indent=1),encoding='utf-8')
if __name__=='__main__':
    town=Layout()
    town.write()
    print('Boxes',len(town.boxes),'shops',len(town.shops),'stands',len(town.stands))
