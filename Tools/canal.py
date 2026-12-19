"""Deterministic river and traffic placement shared by the workshop and geometry checks.
Metres, Unreal yaw/pitch/roll conventions. River travel uses lane centre and signed speed.
"""
import math,random
import passage
from math import cos,sin,pi,exp,radians,degrees
def ease(lo,hi,t):
    t=min(1,max(0,(t-lo)/(hi-lo)))
    return t*t*(3-2*t)
def heading(a,b):
    return math.degrees(math.atan2(b[1]-a[1],b[0]-a[0]))
QUAYS=[-75.50,-46.85,-22.40,11.92,35.80,61.50]
WHARF_CRAFT=['Barge','FishingDory','WickerBoat','FishingDory','WickerBoat','Ferry']
VOLUME=280.4
def vessel(i,t):
    side=1 if i%2==0 else -1
    drift=(1.82 if side>0 else -1.48) if i<8 else 0.
    start=-32.9+(i//2)*70.1+(i%2)*23.9 if i<8 else QUAYS[i-8]
    lane=(3.15 if i<8 else 7.75)*side
    y=(start+t*drift+VOLUME*.5)%VOLUME-VOLUME*.5
    x=lane+.09*math.sin(.41*t+i)
    z=-1.84+.04*math.sin(t*1.8+i)
    distance=min(abs(y),abs(y+62))
    fold=1-ease(12.5,25.8,distance)
    yaw=90*side
    pitch=.49*math.sin(1.03*t+i)
    roll=1.3*math.sin(t*1.44+i)
    hull=WHARF_CRAFT[i-8] if i>=8 else ("Ferry" if i%3==1 else "Barge")
    scale=(.82 if i%4==3 else 1.) if i<8 else (.79 if hull in ("Ferry","Barge") else 1.)
    return dict(x=x,y=y,z=z,yaw=yaw,pitch=pitch,roll=roll,s=scale,fold=fold,speed=drift,
                crossing=distance<8.2,call=drift>0 and -20.2<y<5.5,
                hull=hull)
def mooring(i):
    side=1 if i%2==0 else -1
    return (side*8.901,QUAYS[i-8]+side*1.264,-1.85)
def cleat(b):
    return where(b,(1.264,-.674,.533))
def basis(yaw,pitch,roll):
    y,p,r=map(radians,[yaw,pitch,roll])
    a,b,c,d,e,f=cos(y),sin(y),cos(p),sin(p),cos(r),sin(r)
    return (a*c,b*c,d),(f*d*a-e*b,f*d*b+e*a,-f*c),(-e*d*a-f*b,-e*d*b+f*a,e*c)
def where(b,xyz):
    x,y,z=xyz
    M=basis(b['yaw'],b['pitch'],b['roll'])
    return tuple(b[k]+b['s']*(x*M[0][j]+y*M[1][j]+z*M[2][j]) for j,k in enumerate(['x','y','z']))
def mast(b):
    return where(b,(1.19,0,.8)),(b['yaw'],b['pitch']-78*b['fold'],b['roll'])
def crew(b):
    ferry=b['hull']=='Ferry'
    return where(b,(-3.94 if ferry else -4.55,.03,.75 if ferry else .86))
def skiff_asset(i):return 'Ferry' if i%3==1 else 'Barge'
def cart(i,t):
    # Two continuous return bends. The centre line offsets keep the draught team clear of the counters.
    left,right,y,rad,pace,phase=(71.9,115.15,0,.994,1.033,14.) if i==0 else (72,97.1,-36,.732,.827,37.)
    run=right-left
    turn=pi*rad
    full=2*(run+turn)
    # Use a lower speed on the bends, with the draught animal covering a wider arc than the axle.
    elapsed=(t+phase)*pace
    half=run+turn*2.97
    k=elapsed%(2*half)
    back=k>=half
    step=k%half
    s=-1 if back else 1
    driving=step<run
    a=(step-run)/2.97/rad if not driving else 0
    yaw=degrees(a)+(180 if back else 0)
    x=(left+s*step if not back else right+s*step) if driving else (left if back else right)+s*rad*sin(a)
    y=y-s*rad*cos(a)
    at=(3.031 if i==0 else 2.298)
    q=radians(yaw)
    # Angular velocity adds lateral velocity at the harness. Blend it around the starts and ends of turns.
    u=0. if driving else ease(0,.43,a)*(1-ease(pi-.43,pi,a))
    bend=math.atan2(at,rad)*u
    walk=pace if driving else pace*math.sqrt(1+(at/rad)**2)/2.97
    return dict(x=x,y=y,yaw=yaw,front=(x+at*cos(q),y+at*sin(q),0),heading=yaw+degrees(bend)*.46,
                walk=walk,pitch=-degrees(((run+turn if back else 0)+(step if driving else run+rad*a)+math.floor(elapsed/(2*half))*full)/.55)%360)
def clearance_margin(x,y):
    """Distance to fixed or swept solids after including the lamp's own wander.
    Conservative bank boxes, station envelopes and full-width moving lanes.
    """
    side=1 if x>0 else -1
    x=abs(x)
    dx,dy=.236+.158,.236+.395
    gap=min(passage.lamp_gap(side*x,y),x-dx-4.951,11.29-x-dx,abs(y)-5.433-dy,abs(y+62.)-3.487-dy)
    for j,q in enumerate(QUAYS):
        if (-1 if j%2 else 1)!=side:continue
        # Both stern and bow, even when the boat heels.
        lo,hi=sorted((q-6.92*side,q+5.05*side))
        gap=min(gap,max(abs(x-7.75)-dx-1.43,lo-y-dy,y-hi-dy))
    for a,b in [(-83,-73),(-46,-30),(14,26),(41.5,56.5)]:
        gap=min(gap,max(8.953-x-dx,a-y-dy,y-b-dy))
    for c in (-38.,21.5):
        # A clear pocket for the lanterns pushed out by hand.
        gap=min(gap,max(5.22-x-dx,9.74*-1+x-dx,c-.79-y-dy,y-c-3.52-dy))
    return gap
def lamps(count=42):
    result=[];rng=random.Random(112600)
    for i in range(count):
        s=1 if i%2==0 else -1
        for trial in range(2048):
            if i<10:
                x=rng.uniform(8.661,10.547)*s
                y=rng.uniform(-16.2,13.76)
            elif trial<5 and result and i%3:
                a,b,_=rng.choice(result)
                x=a+rng.uniform(-1.981,1.961)
                y=b+rng.uniform(-2.832,3.487)
            else:
                x=rng.uniform(5.58,10.68)*s
                y=rng.uniform(-78.5,71.21)
            if clearance_margin(x,y)<.112:continue
            if any(abs(a-x)<.904 and abs(b-y)<1.407 for a,b,f in result):continue
            result.append((x,y,rng.uniform(0,2*pi)))
            break
        else:raise RuntimeError('Could not place lamp '+str(i))
    from halcyon_site import reserve
    return reserve(result,clearance_margin)
def float_light(base,t):
    x,y,f=base
    return x+.158*sin(t*.21+f),y+.395*sin(t*.13+f),-1.82+.024*sin(t*1.9+f)
