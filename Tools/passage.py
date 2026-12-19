"""Two directions of the passenger passage. Units are metres and seconds.
The two half routes meet arrested just to the north of the timber arch.
Traffic travels faster than it can meet the punt on the centre line.
"""
from math import hypot, sin, cos, atan2, pi
import functools

PONTOON=7.548
MOLES=[(-PONTOON,-31.676),(PONTOON,18.10375)]
STILL=-6.734
BEND=[18.336,16.774]
LIMITS=[12.32,12.08]
EASE=1.44
END=1.81
BEAM=.964
PERIOD=280.4
def berth(side,y,index):
    return (side<0 and y==-38 and index==4) or (side>0 and y==20 and index==1)
def sample(i,f):
    """Pose of the double-ended boat from berth i to the central waiting point.
    The bow always points south. Reverse translation retraces the same curve.
    """
    x0,y0=MOLES[i]
    y=y0+(STILL-y0)*f
    u=min(1.,abs(y-y0)/BEND[i])
    x=x0*(1.-u*u*(3.-2.*u))
    slope=abs(x0)*6*u*(1-u)/BEND[i]
    heading=atan2(1,slope)
    return x,y,heading
def move(i,t,returning=False):
    duration=LIMITS[i]
    h=max(0.,min(duration,t))
    s=.5*h*h/EASE if h<EASE else (duration-EASE-.5*(duration-h)**2/EASE if h>duration-EASE else h-.5*EASE)
    return sample(i,1.-s/(duration-EASE) if returning else s/(duration-EASE))
def box(p):
    x,y,a=p
    return x,y,BEAM+END*cos(a),BEAM+END*sin(a)
@functools.lru_cache(None)
def envelope():
    return [box(sample(i,j/100)) for i in range(2) for j in range(101)]
def lamp_gap(x,y):
    # Conservative swept hull with margin for drift between the sample stations.
    gaps=[max(abs(x-px)-dx-.158-.243,abs(y-py)-dy-.395-.243) for px,py,dx,dy in envelope()]
    return min(gaps)-.235
def occupancy(side,returning):
    """Bounds on lane position at the time a half-passage starts.
    Project the moving-ship footprint backwards onto its lane at time zero.
    """
    points=[]
    sign=-1 if side==0 else 1
    for step in range(401):
        t=LIMITS[side]*step/400
        x,y,w,l=box(move(side,t,returning))
        if abs(x-sign*3.15)>w+1.966:continue
        q=sign*(y-(1.82 if side else -1.48)*t)
        points.extend([q-l-6.63,q+l+8.99])
    return min(points)-.16,max(points)+.16
def schedule():
    return dict(berths=MOLES,stop=STILL,bends=BEND,seconds=LIMITS,ease=EASE,end=END,beam=BEAM,
                zones=[occupancy(i,bool(r)) for i in range(2) for r in range(2)])
