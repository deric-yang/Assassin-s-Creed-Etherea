"""Authoring plan in metres. Share the eave, hip, missing bays and bridge
survey between kit generation, collision, the route probes and the atlas."""
from math import sin,cos,radians,hypot,sqrt,atan2,degrees
from shared_walls import suffix,TYPES
import tea_house
RISE=(1.925,2.148,1.816,1.647,2.218,1.982,2.274,1.681)
A=10.695/2
B=9.033/2
R=min(A,B*.87)
RUNS=(0,.135,.30,.48,.7,.88,1.)
# Open shops indexed by frontage, not by the order of all city placements.
PITS={('TeaRoad',-33.5,1),('BridgeStreet',34.6,1),('DyersBank',-27,-1,-26),
      ('DyersBank',27,1,33.2),('InnerMarket',79.8,-1),('InnerMarket',113.,1),
      ('OilLane',89.,-1,-45.5),('NorthYard',89.,1,46.2),('Farm',-47.,1)}
CUT=(-3.30,-.83,-1.32,1.34)
# Pairs of shop survey points and the end of their visible deck, in local
# plot metres. 0 = plank bearer, 1 = three bound hawser strands.
SPANS=(
    (3,34,1,(4.79,-0.86),(4.72,0.86)),
    (5,36,0,(4.6,0.93),(4.73,-0.93)),
    (6,37,1,(4.71,-1.14),(4.77,1.14)),
    (8,39,0,(4.7,1.04),(4.7,-1.04)),
    (3,51,0,(-4.81,0.2),(-4.81,-0.2)),
    (5,54,1,(-4.51,0.42),(-4.57,-0.36)),
    (7,56,0,(-4.62,-0.37),(-4.72,0.38)),
    (8,57,1,(-4.63,-0.21),(-4.84,0.22)),
    (51,20,1,(4.71,-0.63),(4.71,0.63)),
    (54,23,0,(4.65,0.61),(4.68,-0.61)),
    (57,26,1,(4.73,1.13),(4.66,-1.13)),
    (29,60,1,(4.6,-1.43),(4.71,1.43)),
    (28,59,0,(4.7,0.32),(4.7,-0.32)),
    (18,49,0,(4.68,0.94),(4.62,-0.94)),
    (18,11,1,(-4.51,-2.59),(-1.23,4.07)),
    (1,32,1,(4.838,0.6),(4.71,-0.6)),
    (65,66,0,(2.38,-4.21),(2.38,4.21)),
    (66,67,1,(-2.47,-4.14),(-2.47,4.12)),
    (44,45,0,(3.44,-4.3),(3.44,4)),
    (13,14,1,(2.33,4.24),(2.33,-3.78)),
    (6,5,0,(2.93,4.317),(2.93,-3.8)),
    (36,37,1,(-0.76,3.56),(-0.76,-4.14)),
    (7,8,0,(1.43,0.507),(4.78,4.437)),
    (54,55,0,(4.77,4.43),(1.443,1.61)),
    (27,34,1,(-0.66,1.53),(-4.89,-0.67)),
    (30,37,0,(-4.66,-1.27),(-4.67,0.72)),
    (65,44,0,(3.41,-2.9),(-4.31,0.17)),
    (67,47,0,(3.84,0.38),(-4.61,0.11)),
)
# Raise the two ends above the curled tile courses, then tension the
# span. Extra height at the first and last cleat, sag / horizontal metre.
SEATS={
    4: (0.055, 0.055, 0.015),
    5: (0.097, 0.097, 0.031),
    6: (0.049, 0.049, 0.016),
    14: (0.052, 0.162, 0.036),
    15: (0.145, 0.034, 0.034),
    16: (0.22, 0.22, 0.0095),
    17: (0.145, 0.145, 0.035),
    18: (0.237, 0.112, 0.012),
    19: (0.172, 0.075, 0.031),
    20: (0.23, 0.116, 0.01),
    21: (0.037, 0.17, 0.037),
    22: (0.231, 0.226, 0.009),
    23: (0.233, 0.229, 0.01),
    24: (0.045, 0.138, 0.035),
    25: (0.16, 0.166, 0.009),
    26: (0.149, 0.165, 0.009),
    27: (0.123, 0.12, 0.01),
}
def width(i):
    # The two diagonal flights between different storeys use short planks.
    return 1.066 if i in (22,23) else 1.346
def open_bay(q):
    if q['levels']!=1:return False
    key=q['name'],round(q['x'],1),1 if q['y']>0 else -1
    return key in PITS or (*key,round(q['y'],1)) in PITS
def houses(t):
    for i,q in enumerate(t.shops):
        if not q.get('replaced') and not tea_house.special(q):yield i,q

def site(q,x,y,z):
    a=radians(q['yaw'])
    x*=q['d']/8.4;y*=q['w']/8.4
    return q['x']+x*cos(a)-y*sin(a),q['y']+x*sin(a)+y*cos(a),z
def prior(q):return q['name'] in ('TeaRoad','BridgeStreet') and q['y']<0
def shape(q,allrows=()):
    if open_bay(q):return 3.797,1.962,0.,()
    k=q['kind']%8
    ends=TYPES.get(suffix(q,allrows),()) if allrows else ()
    return 3.6*q['levels']+.197,RISE[k],.374 if k in (1,4,6) else 0.,ends
def height(h,x,y):
    z,r,hip,joins=h
    u=max(0.,1.-abs(x)/A)
    if hip and abs(y)>B-R*hip:u=min(u,max(0.,(B-abs(y))/R))
    fixed=(-1 if y<0 else 1) in joins
    f=0. if fixed else max(0.,min(1.,(abs(y)-.64*B)/(.36*B)))
    return z+r*(.47*u+.53*u*u)+(1-u)**1.8*f*f*.235
def end(q,s):
    from roof_returns import fit
    return site(q,s[0],fit(q,s[1]),height(shape(q),*s)+.091)
def walks(t):
    for i,(j,k,rope,u,v) in enumerate(SPANS):
        left,right=t.shops[j],t.shops[k]
        a=end(left,u);b=end(right,v)
        l=hypot(b[0]-a[0],b[1]-a[1])
        seat_a,seat_b,sag=SEATS.get(i,(0.,0.,.039 if rope else .016))
        dip=min(.75 if rope else .235,sag*l)
        n=max(5,int(l*.91))
        def point(u):
            x,y,z=(a0+(b0-a0)*u for a0,b0 in zip(a,b))
            return x,y,z+(1.-u)*seat_a+u*seat_b-4.*u*(1.-u)*dip
        yield i,rope,[point(n0/n) for n0 in range(n+1)]
def walls(t,q):
    def panel(x,y,z,w,d,h,wood=False):
        t.box('Loft_Sill' if z<.5 else 'Loft_Wall',site(q,x,y,z),(w*q['d']/8.4,d*q['w']/8.4,h),
              'Timber' if wood else 'Lime',q['yaw'],dress=False)
    panel(-.09,0,.154,8.05,8.38,.308,True)
    for s in (-1,1):
        panel(-.08,s*4.02,1.93,8.13,.237,3.56)
        panel(3.531,s*2.72,1.95,.24,2.75,3.57,True)
        panel(-3.96,s*2.58,1.93,.24,3.109,3.57,True)
        panel(4.044,s*1.46,1.82,.22,.22,3.41,True)
        panel(-1.71,s*3.37,.72,3.,.94,.83,True)
    panel(3.56,0,3.24,.32,2.822,.993,True)
    panel(-3.96,0,3.2,.29,2.18,1.047,True)
def blockout(t):
    for _,q in houses(t):
        if open_bay(q):walls(t,q)
    for i,rope,p in walks(t):
        for a,b in zip(p,p[1:]):
            t.ramp('Truss_Cord' if rope else 'Truss_Deck',a[:2],b[:2],a[2],b[2],
                   .455 if rope else width(i),.115 if rope else .188,'Deck',dress=False)
    for k,at,a,sz in covers(t):
        t.box('Truss_Cover',at,sz,'Timber',a,dress=False)
def covers(t):
    for i,q in houses(t):
        if open_bay(q) or prior(q) or i%3!=0:continue
        x,y=-2.95 if i%2 else 2.95,(-1 if i%4 else 1)*2.17
        z=height(shape(q),x,y)
        yield i,site(q,x,y,z+.488),q['yaw'],(.968,1.549,1.292)
def place(s):
    for i,q in houses(s.town):
        if open_bay(q):
            s.glow(site(q,1.33,-2.62,2.08),530,5.03,2390)
            s.glow(site(q,-2.73,2.97,1.22),338,3.54,2060)
    for label in ('StreetCrossings','WestLichen','EastLichen','TrussCaches'):
        s.put(label,(0,0,0),folder='Tiles/Passages')
def survey(t):
    from roof_returns import fit
    rows=[];pits=[]
    for i,q in houses(t):
        h=shape(q,t.shops)
        if prior(q):continue
        if open_bay(q):
            x=(CUT[0]+CUT[1])/2
            # Keep to the free side of the wick merchant and the farm court
            # as one would when leaving through their shared threshold.
            side={22:.966,75:-.826}.get(i,0.)
            pits.append([i,*site(q,x,side,height(h,x,side)+1.),*site(q,5.72,side,0),q['yaw']])
        for x in (-4.89,-2.34,-.53,.55,2.23,4.85):
            for y in (-3.88,-.36,3.8):
                if open_bay(q) and CUT[0]<x<CUT[1] and CUT[2]<y<CUT[3]:continue
                rows.append([i,*site(q,x,fit(q,y),height(h,x,y)+.075)])
    # The older tea and bridge streets have hand-placed ramps. Trace both
    # faces just inside each join in the backing masonry, at three widths.
    gables=[]
    for i,q in enumerate(t.shops):
        if not prior(q):continue
        h=shape(q,t.shops)
        for k in range(1,20):
            for y in (-2.15,0.,2.15):
                x=A*(2.*k/20.-1.)
                gables.append([i,*site(q,x,y,height(h,x,y)+.073)])
    return dict(rows=rows,gables=gables,pits=pits,walks=[dict(rope=bool(r),points=p) for i,r,p in walks(t)])
