"""A grain lighter almost under the north rail. Physical units are metres and seconds.
The lane's other sailings keep their timetables. Smooth velocity changes preserve
the original ship spacing outside this district. No time remapping for the punt.
"""
from math import sin,cos,pi
import canal
CRUISE=1.82
EXTRA=.76
FAST=CRUISE+EXTRA
HOLD=15.
OFF=21.2
IN=10.
UP=OFF+5.
TURN=UP+((-32.9+CRUISE*UP)-(-10.15+2.5*FAST))/EXTRA-3.
ON=TURN+6.
LOOP=280.4/CRUISE
START=3.65
END=46.2
HINGE=(2.581,0.,1.944)
ANGLE=78.85
def smooth(x,a,b):
    t=min(1.,max(0.,(x-a)/(b-a)))
    return t*t*(3.-2.*t)
def run(x,a,b):
    """Integral of the smoothed velocity ramp."""
    if x<=a:return 0.
    if x>=b:return x-(a+b)*.5
    t=(x-a)/(b-a)
    return (b-a)*t**3*(1.-.5*t)
def speed(t):
    return CRUISE*(1-smooth(t,IN,HOLD))+FAST*smooth(t,OFF,UP)-EXTRA*smooth(t,TURN,ON)
def y(t):
    return -32.9+CRUISE*(t-run(t,IN,HOLD))+FAST*run(t,OFF,UP)-EXTRA*run(t,TURN,ON)
def phase(t):
    return (t+48.)%LOOP-48.
def spar(t):
    # The upper bridge needs the foot of the mast aft before the bow crosses.
    # The lighter folds again under the earlier, lower timber crossing.
    by_reed=1.-smooth(abs(y(t)+62.),12.5,23.3)
    by_arch=smooth(t,14.45,19.64)*(1.-smooth(t,33.5,38.2))
    return max(by_reed,by_arch)
def sail(t):
    # Gather the battens at the head before pivoting. Ease them down after.
    by_reed=1.-smooth(abs(y(t)+62.),23.3,29.)
    by_arch=smooth(t,5.48,12.78)*(1.-smooth(t,38.31,44.92))
    return max(by_reed,by_arch)
def tip(t):
    return smooth(t,9.512,15.)*(1.-smooth(t,20.113,23.47))
def warn(t):
    return 4.98<t<29.32
def vessel(t):
    b=canal.vessel(0,t)
    h=phase(t)
    pos=y(h)
    b.update(y=(pos+140.2)%280.4-140.2,velocity=speed(h),fold=spar(h),sail=sail(h),pole=tip(h),call=warn(h),hull='Tidegrain')
    return b
def inverse(d,after=False):
    """Earliest or last phase at a Y value, accounting for the hold under the rail."""
    if abs(d+10.15)<1.e-8:return OFF if after else HOLD
    if d>y(ON) or d<y(IN):return (d+32.9)/CRUISE
    lo=IN;hi=ON
    for j in range(40):
        m=(lo+hi)*.5
        if y(m)<d:lo=m
        else:hi=m
    return (lo+hi)*.5
def reserve(returning):
    """Propagate the moving punt's bounds back in time along this ship's clock."""
    import passage
    n=800
    left=[];right=[]
    for i in range(n+1):
        t=passage.LIMITS[1]*i/n
        x,q,w,l=passage.box(passage.move(1,t,returning))
        if abs(x-3.15)>w+1.966:continue
        left.append(inverse(q-l-8.638)-t)
        right.append(inverse(q+l+8.99,True)-t)
    return min(left)-.105,max(right)+.106
if __name__=='__main__':
    print('Lane',TURN,ON,y(ON),y(ON)-(-32.9+CRUISE*ON))
    for t in (0,5,10,14,15,19.64,21.2,26.2,33.5,38.2,44.92,55,95):
        print(t,*[round(x,3) for x in [y(t),speed(t),spar(t),sail(t)]])
    print('Punt',reserve(False),reserve(True))
