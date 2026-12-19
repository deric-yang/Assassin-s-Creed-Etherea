"""Two Kingfishers. Convert a loaded swing to a free trapeze and a ballistic flight.
Boat frame +X toward the prow (+Y on the river), +Y toward the west bank, metres.
All authored time is in seconds. At t = 0 the rider lets go. The public show
uses two shifted copies of the rig, one with a different landing.
"""
from math import sin,cos,pi,radians,degrees,sqrt,hypot
from functools import lru_cache
import json,struct
from pathlib import Path
import numpy as np
from scipy.integrate import solve_ivp
from scipy.special import ellipk,ellipj
from scipy.interpolate import CubicHermiteSpline,CubicSpline,PchipInterpolator

ROOT=Path(__file__).resolve().parents[1]
from halcyon_site import *
G=9.81
BALANCE=.954
L=RADIUS-BALANCE
CROWN=77.6
CAST=(14.85,21.4)
SPAN=38.
HZ=120
SHOOT=46.2
ROW=17

def ramp(t,a,b):
    t=max(0.,min(1.,(t-a)/(b-a)))
    return t*t*(3-2*t)

def world(i,p):
    x,y=KEELS[i]
    return np.asarray((x-p[1],y+p[0],WATER+p[2]))

def theta0(i):
    return radians(SHOOT+i*4.6)
def v0(i):
    return sqrt(2*G/L*(cos(theta0(i))-cos(radians(CROWN+2*i))))
def airborne(i,t):
    a=theta0(i)
    v=L*v0(i)
    return np.array([L*sin(a)+v*cos(a)*t,0.,HINGE-L*cos(a)+t*(v*sin(a)-G*t*.5)])
def entry(i):
    z=airborne(i,0.)[2]
    vz=L*v0(i)*sin(theta0(i))
    return (vz+sqrt(vz*vz+2*G*z))/G
def rotate(a,x,y,z):
    return np.array([x*cos(a)-z*sin(a),y,z*cos(a)+x*sin(a)])
def stay(a,z=0.,x=0.,y=0.):
    return rotate(a,x,y,z-RADIUS)+np.array([0.,0.,HINGE])

@lru_cache(None)
def angle_track(i):
    # Work backwards from a release with measured potential and kinetic energy.
    # The last rising quarter is free. Before that, smoothly pump up from rest.
    begin=-12.5
    T=np.linspace(0.,begin,int(-begin*480)+1)
    A=radians(CROWN+2*i)
    base=np.sqrt(G/L)
    amp=np.array([A*ramp(t,begin,-1.84)**.88 for t in T])
    k=np.sin(amp*.5)
    q=2*ellipk(k*k)/pi
    # Elliptic phase at release.
    from scipy.special import ellipkinc
    phi=ellipkinc(np.arcsin(sin(theta0(i)*.5)/k[0]),k[0]**2)/q[0]
    speed=base/q
    time=phi+np.r_[0.,np.cumsum(.5*(speed[1:]+speed[:-1])*np.diff(T))]
    angle=2*np.arcsin(k*ellipj(time*q,k*k)[0])
    assert abs(angle[0]-theta0(i))<1e-10
    # A low-drag empty first return, then a progressively braking drum.
    def flow(t,state):
        a,w=state
        friction=.168+1.986*ramp(t,1.18,5.36)
        return (w,-G*sin(a)/CABLE-friction*w)
    R=np.linspace(0.,10.,4801)
    empty=solve_ivp(flow,(0.,10.),(theta0(i),v0(i)),t_eval=R,atol=1.e-11,rtol=1.e-11)
    weight=np.array([1.-ramp(x,6.,8.15) for x in R])
    angles=np.r_[angle[::-1],(empty.y[0]*weight)[1:]]
    times=np.r_[T[::-1],R[1:]]
    # The released trapeze has a different moment of inertia. Do not smooth
    # acceleration across the catch, which would bias its launch tangent.
    slopes=CubicSpline(times,angles,bc_type='clamped')(times,1)
    slopes[len(T)-1]=v0(i)
    return CubicHermiteSpline(times,angles,slopes)
def angle(i,t):
    return float(angle_track(i)(t)) if -12.5<t<8.15 else 0.
def turns(i,t):
    # Leave the board co-rotating. Tuck through the middle of the arc.
    # The west flyer continues head down. Entry uses the extended line.
    finish=radians(364.+i*196.)
    r=entry(i)
    end=r-(.14 if i else .105)
    u=min(1.,max(0.,t)/end)
    s=u*u*(3.-2.*u)
    return theta0(i)+(finish-theta0(i))*s+v0(i)*end*u*(1.-u)**2
def peak(i):
    return L*v0(i)*sin(theta0(i))/G

@lru_cache(None)
def return_track(i):
    # Swim back along the same bank. The centre line is well outside traffic.
    t=entry(i)
    here=airborne(i,t)[0]
    speed=airborne(i,1.)[0]-airborne(i,0.)[0]
    sink=G*(t-peak(i))
    above=airborne(i,t-.11)
    a=t+5.386
    step=8.99
    assert a+.3<step
    times=[t-.11,t,t+.10,t+.255,t+.546,t+.836,t+1.14,t+1.56,a-1.156,a-.46,a,
           a+.32,a+.677,step-.664,step-.329,step,step+.362,step+.836,step+1.064,step+1.372,
           step+1.617,step+1.936,step+2.273,step+2.599,step+2.962,step+3.358,step+3.622,step+4.04,step+4.407,step+5.215]
    keys=[[above[0],above[2]],[here,0.],[here+.075*speed,-.071*sink],[here+.117*speed,-1.047-.207*i],
        [here+.254,-1.-.22*i],[here+.052,-.652],[here-.28,-.348],[here-.921,-.216],
        [4.481,-.19],[3.566,-.207],[3.143,-.263],
        [3.012,-.269],[LADDER+.336,-.272],[LADDER+.272,.24],[LADDER+.224,.586],[LADDER+.181,.81],
        [LADDER+.148,1.10],[LADDER+.086,1.476],[LADDER-.086,1.627],[PROW-.146,1.742],
        [PROW-.372,DECK+BALANCE],[PROW-.629,DECK+BALANCE],[1.492,DECK+BALANCE],[1.093,DECK+BALANCE],[.722,DECK+BALANCE],
        [.534,DECK+BALANCE-.046],[.434,DECK+BALANCE],[.188,HEEL+BALANCE-.164],[.0,HEEL+BALANCE],[.0,HEEL+BALANCE]]
    assert min(np.diff(times))>0
    fn=PchipInterpolator(times,np.array(keys))
    slopes=fn.derivative()(times)
    slopes[1]=[speed,-sink]
    return CubicHermiteSpline(times,keys,slopes)
def centre(i,t):
    if t<=0.:return stay(angle(i,t),BALANCE)
    r=entry(i)
    if t<=r:return airborne(i,t)
    if t>=14.2:return stay(0.,BALANCE)
    x,z=return_track(i)(t)
    return np.array([x,0.,z])
def facing(i,t):
    if t<0.:return angle(i,t),0.
    r=entry(i)
    if t<r:return turns(i,t),0.
    a=turns(i,r)
    # Turn underwater, face the prow, crawl. Stand at the steps.
    aim=(2*pi if i==0 else 4*pi)-pi*.5
    return a+(aim-a)*ramp(t,r+.03,r+.868)+pi*.5*ramp(t,r+4.643,r+5.887),pi*(ramp(t,r+.106,r+1.076)-ramp(t,12.462,13.295))

def sample(i,t):
    a=angle(i,t)
    body=centre(i,t)
    pitch,yaw=facing(i,t)
    r=entry(i)
    p=stay(a,GRIP)
    left=stay(a,GRIP,0.,PALM)
    flight=ramp(t,0.,.23)*(1.-ramp(t,r-.496,r-.201))
    swim=ramp(t,r+.328,r+1.101)*(1.-ramp(t,r+4.692,r+5.437))
    return (degrees(a),*p,*body,degrees(pitch),degrees(yaw),*left,flight,swim,t,r,degrees(float(angle_track(i)(t,1))) if -12.5<t<8.15 else 0.)
def publish(folder):
    p=Path(folder);p.mkdir(exist_ok=True,parents=True)
    times=np.arange(int(SPAN*HZ)+1)/HZ
    a=np.asarray([[sample(i,t-CAST[i]) for i in range(2)] for t in times],dtype='<f4')
    assert a.shape==(len(times),2,ROW) and np.isfinite(a).all()
    name=p/'HalcyonPath.bin'
    name.write_bytes(struct.pack('<4siii',b'HAL1',len(times),HZ,ROW)+a.tobytes())
    return a

if __name__=='__main__':
    import sys
    for i in range(2):
        e=entry(i);h=peak(i)
        print(i,'angle',degrees(theta0(i)),'angular speed',v0(i),'entry',e,'apex',airborne(i,h).round(3),
              'impact',world(i,airborne(i,e)).round(3),'at recovery',centre(i,11.7))
    publish(ROOT/('Content/River/Data' if '--write' in sys.argv else 'QA/Halcyon'))
