"""Fit the corner plots once, after streets, streams and towers have reserved their land.
Only infill houses receive a return. All dimensions here include the turned verge
and both ridge finials. The footing, roof mesh and blocking use one transform.
"""
from itertools import combinations

SETS={'Brewery':'BrewCourt','Weavers':'FlaxCourt','StoreCourt':'MealCourt',
      'GuildCourt':'FeltCourt','ScreenCourt':'InkCourt','FarGable':'KilnCourt'}
FRONT=4.92
SIDE=4.278

def extents(o):
    a,b=FRONT*o['scale'][0],SIDE*o['scale'][1]
    assert o['yaw']%90==0
    return (a,b) if o['yaw']%180==0 else (b,a)

def intervals(a,b):
    left=extents(a)
    right=extents(b)
    return tuple((abs(a['p'][j]-b['p'][j])-.082)/(left[j]+right[j]) for j in [0,1])

def arrange(s):
    rows=[o for o in s.things if o['folder'] in ('Courts','Beyond the walls') and o['mesh'] in SETS]
    # At each street end two generators used to occupy the same plot.
    # Maintain the through row running north to south at the corner.
    repeats=set()
    for a,b in combinations(rows,2):
        if max(intervals(a,b))<.75:
            assert (a['yaw']-b['yaw'])%180==90,(a,b)
            repeats.add(id(a if a['yaw']%180 else b))
    rows=[o for o in rows if id(o) not in repeats]
    s.things[:]=[o for o in s.things if id(o) not in repeats]
    for a,b in combinations(rows,2):
        gaps=intervals(a,b)
        if max(gaps)>=1:continue
        j=int(gaps[1]>gaps[0])
        for o in (a,b):
            axis=j if o['yaw']%180==0 else 1-j
            scale=list(o['scale'])
            scale[axis]*=gaps[j]
            assert scale[axis]>.78,(o,scale)
            o['scale']=tuple(scale)
    shops=[o for o in s.things if o['folder'].startswith('Shops/')]
    for o in rows:fronts(o,shops)
    assert all(max(intervals(a,b))>=.99999 for a,b in combinations(rows,2))
    # The active city plan provides one solid per base, including the
    # houses on the formerly walk-through lane behind the wall.
    s.solids[:]=[r for r in s.solids if r['name']!='Courtyard']
    for o in rows:
        x,y,z=o['p'];d,w,h=o['scale']
        o['mesh']=SETS[o['mesh']]
        floor=3.414
        s.block('Courtyard',(x,y,z+.5*h*floor),(d*8.144,w*7.967,floor*h),o['yaw'])
    distant(s,rows,shops)


def fronts(o,shops):
    # Shrink the infill side of each contested lane. The earlier plots
    # need their rain chains, front verandas and through aisles intact.
    e=extents(o)
    limits=[[a-b,a+b] for a,b in zip(o['p'],e)]
    for q in shops:
        a,b,c=q['scale']
        r=(5.61*a,4.74*b)
        assert q['yaw']%90==0
        if q['yaw']%180:r=r[::-1]
        gap=[abs(x-y)-u-v for x,y,u,v in zip(o['p'],q['p'],e,r)]
        j=int(gap[1]>gap[0])
        if gap[j]>=.091:continue
        if o['p'][j]<q['p'][j]:
            limits[j][1]=min(limits[j][1],q['p'][j]-r[j]-.091)
        else:
            limits[j][0]=max(limits[j][0],q['p'][j]+r[j]+.091)
    scale=list(o['scale'])
    centre=list(o['p'])
    for j,(lo,hi) in enumerate(limits):
        if hi-lo>=2*e[j]-1e-6:continue
        k=j if o['yaw']%180==0 else 1-j
        scale[k]*=.5*(hi-lo)/e[j]
        assert scale[k]>.71,(o,limits)
        centre[j]=.5*(hi+lo)
    # Vertically stretched plots made the coping too steep for short
    # steps. The twin pitch has a shorter run, so it gets its own ratio.
    scale[2]=min(scale[2],scale[0]*(1.103 if o['mesh']=='StoreCourt' else 1.332))
    o.update(p=tuple(centre),scale=tuple(scale))


def reserve(o,size):
    from math import cos,sin,radians
    t=radians(o['yaw'])
    return (o['p'][:2],((cos(t),sin(t)),(-sin(t),cos(t))),
            (o['scale'][0]*size[0],o['scale'][1]*size[1]))


def apart(a,b):
    # Four separating axes. Market rows follow the road at a slight slant.
    pa,aa,ra=a
    pb,ab,rb=b
    x,y=pa[0]-pb[0],pa[1]-pb[1]
    if x*x+y*y>(sum(ra)+sum(rb)+.3)**2:return True
    for u,v in aa+ab:
        d=abs(x*u+y*v)
        if d>.2+sum(abs(i*u+j*v)*w for (i,j),w in zip(aa+ab,ra+rb)):return True
    return False


def distant(plan,rows,shops):
    from math import hypot
    reserved=[reserve(o,(FRONT,SIDE)) for o in rows]
    reserved.extend(reserve(o,(5.61,4.74)) for o in shops)
    for o in plan.things:
        if o['mesh']=='WatchHall':reserved.append(reserve(o,(9.,11.)))
        if o['folder']=='Horizon/High town' and o['mesh'] in SETS.values():
            reserved.append(reserve(o,(FRONT,SIDE)))
    # Decorative market silhouettes stand beyond the playable ward. Keep
    # the skew of the lane and fit around larger neighbours on both sides.
    for o in plan.things:
        if o['folder']!='Horizon/Market':continue
        d,w,h=o['scale']
        x,y,z=o['p']
        scale=min(1.,1.98/h) if SETS[o['mesh']] in ('FeltCourt','InkCourt') else 1.
        h*=scale
        near=[r for r in reserved if hypot(r[0][0]-x,r[0][1]-y)<49.]
        choices=[]
        for u in (0.,2.85,-2.85,5.7,-5.7,8.55,-8.55,11.4,-11.4):
            for v in (0.,2.94,-2.94,5.88,-5.88,8.82,-8.82):
                # Avoid bringing the outer row in front of a landmark.
                if max(abs(x+u)/145.,abs(y+v)/89.) < min(1.,max(abs(x)/145.,abs(y)/89.)):continue
                for a in (1.,.94,.86,.78,.70,.62):
                    choices.append(((1.-a)*15.+hypot(u,v),u,v,a))
        for _,u,v,a in sorted(choices):
            trial=dict(o,p=(x+u,y+v,z),scale=(d*a,w*a,min(h,a*1.45*d)))
            footprint=reserve(trial,(FRONT,SIDE))
            if all(apart(footprint,r)for r in near):
                o.update(p=trial['p'],scale=trial['scale'],mesh=SETS[o['mesh']])
                reserved.append(footprint)
                break
        else:
            raise ValueError('No space behind the lane for '+str(o))
