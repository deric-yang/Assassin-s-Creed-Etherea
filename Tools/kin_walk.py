"""Walk the households through the same metres as town.Layout.
A shared circular tangent gives the inside and outside walkers their
own pace through a bend. A released hand leaves each walker free.
"""
from town import ROOT,Layout
from kin_clasp import PAIRS
import json,math
import numpy as np
from scipy.interpolate import CubicHermiteSpline
from PIL import Image,ImageDraw,ImageFont
from math import sin,cos,radians,degrees,pi
HZ=30
def ease(t):
    t=np.clip(t,0.,1.)
    return (3.-2.*t)*t*t
def delta(t):return (t+180.)%360.-180.
def unit(a):return np.array([cos(radians(a)),sin(radians(a))])
def span(t,duration,edge=0.):
    # Integrated smooth start and stop with a constant-speed centre.
    edge=min(edge,duration*.49)
    if edge==0:return t
    e=edge/duration
    def ramp(t):return ((2.-t/e)*.5)*(t/e)**3*e
    return np.where(t<e,ramp(t),np.where(t>1.-e,1.-e-ramp(1.-t),t-e*.5))/(1.-e)
def unwrap(a):return np.degrees(np.unwrap(np.radians(a)))
def itinerary(start,keys,n,t,face=None,ready=False):
    # Turn toward the new path before shuffling the feet.
    if not keys:
        out=np.tile(start,(n,1))
    else:
        p=np.array([start[:2]]+[k[:2] for k in keys])
        u=np.r_[0,np.cumsum(np.linalg.norm(p[1:]-p[:-1],axis=1))]
        assert np.min(np.diff(u))>.01
        D=np.gradient(p,u,axis=0)
        curve=CubicHermiteSpline(u,p,D)
        walk=np.linspace(0,u[-1],301)
        space=np.r_[0,np.cumsum(np.linalg.norm(np.diff(curve(walk),axis=0),axis=1))]
        f=np.interp(t,space/space[-1],walk)
        pos=curve(f)
        d=curve(f,1)
        yaw=unwrap(np.degrees(np.arctan2(d[:,1],d[:,0])))
        out=np.c_[pos,yaw]
    # Walkers follow the tangent through turns. Dialogue can turn the head
    # without locking the body to an actor on the other side of the lane.
    turn=min(round(HZ*(.81 if not keys else .56)),max(1,n if not keys else n//2))
    a=start[2]
    y=out[:,2]
    y[:turn]+=delta(a-y[0])*(1.-ease(np.arange(1,turn+1)/turn))
    if ready and face!=None and not keys:
        # Finish the pivot in place before offering a hand. Waiting
        # for the end of the pause forced the torso to snap into line.
        y+=delta(face-y[-1])*ease(np.arange(1,n+1)/max(1.,n-HZ*.44))
    elif face!=None:
        y[-turn:]+=delta(face-y[-1])*ease(np.arange(1,turn+1)/turn)
    return out
class Road:
    def __init__(self,p,origin):
        self.width=PAIRS[p][2]/100.
        self.start=np.array(origin)
        self.origin=self.start
        self.next=np.r_[self.start[:2]+unit(origin[2]+90)*self.width,origin[2]]
        self.rows=[];self.hand=1.
        self.notes={}
    def here(self,name):self.notes[name]=round(len(self.rows)/HZ,4)
    def push(self,n,A,B,acts,grip):
        n=int(n)
        self.rows.extend(np.c_[A,np.full(n,acts[0]),B,np.full(n,acts[1]),grip])
        self.origin=A[-1].copy();self.next=B[-1].copy()
        self.hand=float(grip[-1])
    def bound(self,dist=0,angle=0,radius=1,speed=1.16,edge=0,steps=1):
        a=self.origin[2]
        length=abs(dist) if dist else abs(radians(angle))*radius
        n=round((length/speed+edge)*HZ)
        t=span(np.arange(1,n+1)/n,n/HZ,edge)
        phi=a+t*angle
        S=np.stack([unit(x+90) for x in phi])
        if dist:C=self.origin[:2]+np.outer(dist*t,unit(a))
        else:C=self.origin[:2]+math.copysign(radius,angle)*(unit(a+90)-S)
        self.push(n,np.c_[C,phi],np.c_[C+self.width*S,phi],(1,steps),np.ones(n))
    def stop(self,seconds,acts=(0,0),look=(None,None),hand=None):
        self.free(seconds,[],[],acts,look,hand)
    def free(self,seconds,us,kid,acts=(1,2),look=(None,None),hand=None):
        n=round(seconds*HZ)
        t=span(np.arange(1,n+1)/n,seconds,.393)
        alpha=self.hand if hand==None else hand
        if alpha<self.hand:w=ease(np.arange(1,n+1)/(HZ*.49))
        else:w=1.-ease(np.arange(n-1,-1,-1)/(HZ*.45))
        grip=self.hand+(alpha-self.hand)*w
        self.push(n,itinerary(self.origin,us,n,t,look[0],alpha>self.hand),itinerary(self.next,kid,n,t,look[1],alpha>self.hand),acts,grip)
    def close(self):
        a=self.rows[0]
        assert np.linalg.norm(a[:2]-self.origin[:2])<.12,(self.origin,a)
        assert np.linalg.norm(a[4:6]-self.next[:2])<.12,(self.next,a)
        m=np.array(self.rows)
        # Low-pass the tangent under the feet when a pause reverses a
        # walker's attention. Keep the exact common tangent when linked.
        from scipy.ndimage import gaussian_filter1d
        for col in [2,6]:
            n=unwrap(m[:,col])
            for _ in range(2):
                n+=(gaussian_filter1d(n,sigma=4.9)-n)*(1.-ease(m[:,8]*1.6))
            m[:,col]=delta(n)
        # Finish the turn before the grip closes. Both partners must
        # share a heading after their hands have settled in the linked pose.
        together=ease((m[:,8]-.18)/.72)
        for col in [2,6]:
            locked=np.rad2deg(np.arctan2(m[:,5]-m[:,1],m[:,4]-m[:,0]))-90.
            m[:,col]=delta(m[:,col]+delta(locked-m[:,col])*together)
        return m
# Rest,Walk,Jog,Skitter,Cheer,Nod,Point,Wave,Call,Talk,Pause
def pinwheel():
    r=Road(0,(-27.04,-.32,180.))
    r.here('Start')
    r.bound(1.59,speed=1.052,edge=.33)
    r.here('Look')
    r.stop(1.01,(0,6),(208,251),0.)
    r.free(2.05,[(-30.26,-.77),(-30.94,-2.64)],[(-28.77,-1.97),(-29.03,-3.34),(-29.16,-4.18)],(1,3),(-73,-126))
    r.here('Seller')
    r.stop(3.27,(9,0))
    r.stop(2.42,(5,7),(-51,141))
    r.stop(2.94,(0,9),(-71,-122))
    r.stop(.84,(0,10),(-177,-188))
    r.free(3.43,[(-31.44,-2.03),(-31.9,-.59),(-32.92,-.32)],
          [(-30.57,-3.63),(-32.38,-2.63),(-32.92,-.99)],(1,4),(180,180))
    r.stop(.62,(5,0),hand=1.)
    r.here('Turn')
    r.bound(angle=-180,radius=.615,speed=.727,steps=3)
    r.bound(11.2,speed=1.075)
    r.here('Bridge')
    r.bound(angle=-180,radius=.615,speed=.723,steps=3)
    r.bound(5.32,speed=1.071)
    return r
def ferryman():
    r=Road(1,(16.65,-21.31,-90.))
    r.here('Start')
    r.bound(9.49,speed=.844)
    r.bound(angle=-90,radius=1.03,speed=.721)
    r.here('Water')
    r.stop(2.624,(6,0))
    r.stop(.61,(6,5),hand=0.)
    r.free(1.18,[],[(14.54,-32.4)],(0,4),(-159,-151))
    r.here('Count')
    r.stop(3.38,(5,6),(-158,-161))
    r.stop(3.89,(0,7),(-188,32))
    r.stop(2.65,(6,0),(-150,-172))
    r.stop(1.37,(0,5),(-157,12))
    # Turn back to the boatman after the last travelling step.
    # Turning 180 degrees in the approach made the child walk backwards.
    r.free(1.71,[],[(15.62,-32.50)],(0,1),(-180,-45))
    r.stop(1.23,(9,5),(-180,-180),1.)
    r.bound(angle=-90,radius=1.03,speed=.718)
    r.here('Back')
    r.bound(10.14,speed=.845)
    r.bound(angle=-180,radius=1.03,speed=.706)
    r.bound(.65,speed=.823)
    return r
def school():
    r=Road(2,(18.26,-34.91,0.))
    r.here('Start')
    r.bound(1.84,speed=1.162,edge=.37)
    r.stop(2.84,(6,5),(-61,-38),0.)
    r.here('Dash')
    r.free(2.94,[(20.15,-35.84),(21.17,-37.47)],[(21.31,-35.74),(21.69,-37.84),(23.68,-38.47)],(1,2),(-45,8))
    r.stop(2.71,(10,8),(32,41))
    r.free(4.77,[],[(25.19,-38.24),(27.56,-37.51),(28.14,-35.24),(27.5,-33.22)],(0,2),(27,157))
    r.here('Sideline')
    r.stop(4.4,(0,6),(44,194))
    r.free(4.34,[],[(25.375,-32.48),(22.35,-32.68),(21.37,-33.45)],(5,3),(73,212))
    r.stop(2.085,(6,8),(150,220))
    r.free(2.04,[(20.25,-37.45),(19.8,-36.05)],[(20.30,-33.69),(19.5,-34.23)],(1,4),(106,255))
    r.stop(2.08,(9,0))
    r.free(1.97,[(18.37,-36.04),(17.95,-35.38)],[(18.26,-34.20)],(1,1),(56,89))
    # Return shoulder to shoulder before the parent offers an open palm.
    # During the last step the child's nod and adult gait can cross.
    r.free(.93,[(18.26,-34.91)],[],(1,5),(0,0))
    r.stop(.71,(0,0),hand=1.)
    return r
def drums():
    r=Road(3,(92.38,-4.73,-90.))
    r.here('Start')
    r.bound(1.34,speed=.747,edge=.34)
    r.stop(1.2,(9,0),hand=0.)
    r.free(2.35,[(92.46,-7.87)],[(93.78,-7.31),(93.31,-8.76)],(1,4),(-69,-81))
    r.here('Listen')
    r.stop(4.18,(9,0),(-32,-19))
    r.stop(2.94,(5,7),(-29,-32))
    r.stop(4.88,(0,9),(-46,127))
    r.stop(7.28,(0,0),(-39,-41))
    r.stop(4.04,(5,6))
    r.stop(4.91,(0,10))
    r.stop(2.631,(9,5),(54,88))
    r.free(2.89,[(92.63,-6.93),(92.51,-5.58)],[(93.99,-7.51),(93.91,-5.83)],(1,1),(93,101))
    r.here('Return')
    r.free(2.64,[(92.22,-4.77),(91.28,-3.62)],[(93.63,-4.11),(92.37,-3.32)],(1,4),(127,141))
    r.free(2.49,[(90.20,-3.08),(89.54,-2.12)],[(91.20,-2.71),(90.25,-1.53)],(1,1),(87,87))
    r.free(3.78,[(90.50,-1.11),(91.92,-1.3),(92.38,-2.46)],[(91.38,-.31),(92.9,-.96),(93.09,-2.46)],(1,4),(-90,-90))
    r.stop(.92,(0,5),hand=1.)
    r.bound(2.27,speed=.809)
    return r
def validate_track(town,m,tag):
    if min(np.linalg.norm(m[:,:2]-m[:,4:6],axis=1))<.631:raise ValueError((tag,'partners'))
    for i in (0,4):
        for b in town.boxes:
            if not b['block']:continue
            x,y,z=b['p'];h,t,w=b['size']
            if z+w*.5<.219 or z-w*.5>1.8:continue
            if abs(x-m[0,0])>22+h+t or abs(y-m[0,1])>24+h+t:continue
            pos=m[:,i:i+2]-[x,y]
            edge=np.maximum(abs(pos@unit(b['yaw']))-h*.5,abs(pos@unit(b['yaw']+90))-t*.5)
            if min(edge)<.38:raise ValueError((tag,b['name'],i,edge.min(),edge.argmin()/HZ))
def build():
    town=Layout()
    book=dict(rate=HZ,programmes=[])
    for number,factory in enumerate((pinwheel,ferryman,school,drums)):
        r=factory()
        m=r.close()
        validate_track(town,m,factory.__name__)
        d=np.roll(m,-1,axis=0)-m
        g=m[:,8]>.99
        safe=np.linalg.norm(m[:,:2]-m[:,4:6],axis=1)
        where=np.where(g)[0]
        separation=np.max(abs(safe[g]-r.width))
        k=max(abs(delta(m[g,2]-m[g,6])))
        speed=np.stack([np.linalg.norm(d[:,i:i+2],axis=1) for i in (0,4)],1)*HZ
        motion=np.abs(delta(d[:,[2,6]]))*HZ
        delta_aim=abs(delta(m[:,[2,6]]-np.degrees(np.arctan2(d[:,[1,5]],d[:,[0,4]]))))
        crossing=delta_aim[speed>.5].max()
        assert crossing<50. and k<.015 and motion.max()<290.,(factory.__name__,crossing,k)
        print(factory.__name__,'tangent',round(crossing,2),round(len(m)/HZ,2),'gap',safe.min().round(3),separation.round(3),round(k,1),'speed',speed.max(axis=0).round(2),'turn',motion.max(axis=0).round(1))
        book['programmes'].append(dict(first=223+number*2,family=factory.__name__,notes=r.notes,frames=m.round(5).tolist()))
    path=ROOT/'Content/River/Data/Households.json'
    path.write_text(json.dumps(book,separators=(',',':')))
if __name__=='__main__':build()
