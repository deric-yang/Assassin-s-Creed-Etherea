"""Clear lane for the two painted boats. No NumPy dependency in Blender."""
from math import hypot
# Across, downstream in metres. Swing axis sits just forward of amidships.
KEELS=((7.267,46.744),(-7.267,46.217))
WATER=-1.84
DECK=.840
STERN=-5.300
PROW=2.483
LADDER=PROW+.166
BEAM=1.264
HINGE=6.210
RADIUS=5.082
HALF=.427
HEEL=HINGE-RADIUS
GRIP=1.944
CABLE=RADIUS-GRIP
PALM=.244
WALK=((10.185,50.819,-.36),(-10.185,50.819,-.36))
def site_gap(x,y,pad_x=0.,pad_y=0.):
    # Include small drift, mooring lines, revolving feathers and the swimmer's hands.
    result=1000.
    for a,b in KEELS:
        ex=abs(x-a)-pad_x
        q=y-b
        body=max(ex-BEAM-.237,STERN-.175-q-pad_y,q-PROW-.521-pad_y)
        splash=max(ex-1.204,-q+PROW-.192-pad_y,q-10.294-pad_y)
        result=min(result,splash,body)
    return result

def reserve(points,allowed):
    """Only move lanterns that can actually approach the new water stage.
    Retain their order, time offset, lamp type and bank. Do not alter the PRNG
    that feeds any lighting outside these two berths.
    """
    changed=set()
    out=list(points)
    def clear(a,b):return site_gap(a,b,.408,.646)>.133
    for j,(x,y,phase) in enumerate(points):
        if not clear(x,y):changed.add(j)
    for j in sorted(changed):
        x,y,phase=points[j]
        # Nearby open water outside the mooring, including downstream past the ferry.
        spots=[]
        sign=-1 if x<0 else 1
        for t in range(242):
            delta=.311*(t//2+1)*(1 if t%2==0 else -1)
            b=y+delta
            if not 2.<b<75.:continue
            if spots and abs(delta)>min(x[0] for x in spots):break
            for k in range(28):
                a=sign*(5.638+.181*k)
                if not clear(a,b) or allowed(a,b)<.154:continue
                if any((m<j or m not in changed) and abs(a-u)<.924 and abs(b-v)<1.437
                       for m,(u,v,_) in enumerate(out)):continue
                spots.append((hypot(a-x,delta),a,b))
        assert spots,('No clear lamp water',j)
        _,a,b=min(spots)
        out[j]=(a,b,phase)
    return out
