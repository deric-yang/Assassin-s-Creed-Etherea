"""Four outlying work yards. Positions, collision and the closed walkable
loops use the same player marks as the approaches. Local X points out
from the hands, Y to the right. All dimensions in metres.
"""
from math import radians, cos, sin
from rural_paths import lanes

STATIONS={
    'Mulberry':('Spindles',210.),
    'EchoRoad':('Bellshed',225.),
    'GrassMarket':('Pitcher',79.),
    'Larks':('Swallow',10.)}

def base(key):
    return (*lanes()[key][-1],STATIONS[key][1])

def planter(key):
    x,y,r=base(key)
    c,d=cos(radians(r)),sin(radians(r))
    return lambda a,b,z=0.:(x+a*c-b*d,y+a*d+b*c,z)

def walks():
    for key,(name,r) in STATIONS.items():
        place=planter(key)
        points=[(-2.94,-.26),(-.931,0),(0.,0.)]
        if key in ('Mulberry','EchoRoad'):
            points.extend([(-.211,-1.41),(1.97,-1.41),(2.01,0.),(2.01,1.48),(-.39,1.48),(-.41,0.)])
        elif key=='GrassMarket':
            points.extend([(1.12,0.),(2.86,.083),(3.56,1.27),(5.14,1.11),(5.29,-1.14),
                           (3.12,-1.24),(2.46,-.66),(1.15,-.97),(-.31,-1.21),(-.56,0.)])
        else:
            points.extend([(2.017,-.17),(4.83,-1.49),(6.03,.62),(3.19,1.35),
                           (1.83,1.31),(.62,.83),(-.5,0.)])
        points.append((-2.302,-.261))
        yield name,[[round(p,3) for p in place(*q)] for q in points]

def stalls(key):
    if key in ('Mulberry','EchoRoad'):
        yield (1.015,0.,0.,4.59,4.463)
    elif key=='GrassMarket':
        yield (2.083,-3.1,90.,1.972,3.234)
    else:
        yield (1.027,3.185,-90.,1.963,3.434)

def frame(t):
    for key,(name,r) in STATIONS.items():
        place=planter(key)
        def box(x,y,z,w,d,h,mat='Timber',angle=0.):
            t.box('Yard_'+name,place(x,y,z),(w,d,h),mat,r+angle,dress=False)
        for a,b,turn,length,width in stalls(key):
            yaw=r+turn
            def local(u,v):
                c=cos(radians(turn));d=sin(radians(turn))
                return place(a+c*u-d*v,b+d*u+c*v)[:2]
            for k in (-1,1):
                for j in (-1,1):
                    t.box('Yard_Post',(*local((length*.5-.09)*k,(width*.5-.09)*j),1.421),
                          (.147,.147,2.995),'Timber',yaw,dress=False)
                t.ramp('Yard_Waxcloth',local(0.,0.),local(k*(length*.5+.29),0.),3.66,2.88,width+.607,.115,'Straw',dress=False)
            # A continuous inner tie beam carries the loose end of the awning.
            t.box('Yard_Header',(*local(length*.5-.09,0.),2.765),(.147,width+.15,.173),
                  'Timber',yaw,dress=False)
        if key in ('Mulberry','EchoRoad'):
            box(.868,0.,.374,.881,1.42,.755,'Timber')
            if key=='Mulberry':
                box(.828,-.184,1.03,.553,.78,.576)
            else:
                for j in (-1,1):box(.991,.63*j,1.181,.108,.093,.845)
            box(3.064,-.023,.952,.39,3.771,1.905)
            for d in (-1,1):
                box(4.142,d*1.748,.502,1.327,1.37,1.009,'Straw')
        elif key=='GrassMarket':
            box(4.288,.0,.381,.394,.378,.79,'Stone')
            box(2.07,-2.708,.476,2.421,.78,.961,'Timber')
            box(4.29,-2.474,1.173,.168,.172,2.392)
            box(4.29,2.474,1.173,.168,.172,2.392)
            box(.92,2.641,.243,2.311,.512,.49,'Timber')
        else:
            box(.963,2.719,.42,2.37,.818,.847,'Timber')
            for p in (-1.,1.):
                q=1.355*p
                box(4.06+q*cos(radians(44.)),-3.721+q*sin(radians(44.)),1.623,.159,.148,3.273,angle=44.)
            box(4.06,-3.721,1.773,2.741,.13,3.113,angle=44.)

def dress(s):
    from dyke_ground import ground
    x,y,r=base('GrassMarket')
    def covered(o):
        if o['mesh'] not in ('Plantain','Thicket','FenGrass'):return False
        a=o['p'][0]-x;b=o['p'][1]-y
        return a*a+b*b<2.8*2.8
    s.things[:]=[o for o in s.things if not covered(o)]
    for key,name in zip(STATIONS,('SilkBower','HollowReed','FeatherPitch','LarkRest')):
        x,y,a=base(key)
        s.put(name,(x,y,0.),a,folder='Hedgerows/Yards')
        f=planter(key)
        for u,v,turn,h,w in stalls(key):
            c=cos(radians(turn));d=sin(radians(turn))
            for k in (-1,1):
                q=-h*.5
                j=k*(w*.5+.241)
                s.glow(f(u+c*q-d*j,v+d*q+c*j,2.281),297,4.27,2530)
        if key=='Mulberry':
            for i,(u,v) in enumerate([(2.,-4.21),(5.1,4.21),(8.14,3.53),
                                        (1.83,5.625),(6.73,-2.716),(7.66,-5.4)]):
                b=f(u,v)
                s.put('SilkwormTree',b,97.*i,.89,'Fen/Wood',165)
                s.block('Copse_Trunk',f(u,v,1.49),(.321,.327,3.79))
        if key=='EchoRoad':
            for i,(u,v) in enumerate([(-1.,-6.02),(2.337,-4.641),(4.91,-5.361),
                                        (7.327,-2.36),(6.213,.278),(7.62,2.57),
                                        (5.348,4.52),(2.138,4.77),(-2.96,5.79)]):
                x0,y0,_=f(u,v)
                d=ground(x0,y0)
                s.put('RiverCane',f(u,v,d-.027),132.5*i,.86+sin(i*1.39)*.173,'Fen/Border',122)
                s.block('Copse_Hedge',f(u,v,d+2.136),(.94,.935,4.62),a)
