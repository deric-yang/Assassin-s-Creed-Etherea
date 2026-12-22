"""Dress the shoulder of each bridle path. Keep clear of the 3D routes
as well as the 2D furrow map, barns and work clearings.
"""
from math import sin, cos, atan2, radians, degrees, hypot, sqrt, floor, pi
from random import Random
from rural_paths import route_width, patch, line_distance, lanes, segments
from dyke_ground import ground, slope


def decorate(s):
    from cornlands import HUTS, paths, parcels
    rng=Random(581923)
    u=rng.uniform
    signs=(-1,1)
    occupied={}
    plots=[(x,y,w*.5,h*.5,cos(radians(a)),sin(radians(a))) for k,x,y,w,h,a in parcels() if abs(y)>157]
    def field(x,y):
        return min((max(abs((x-a)*c+(y-b)*d)-w,abs((y-b)*c-(x-a)*d)-h)
                    for a,b,w,h,c,d in plots if abs(x-a)<w+7 and abs(y-b)<h+7),default=16.)
    def yard(x,y):
        return min((max(abs(a-x)-5.57,abs(b-y)-5.85) for a,b,_ in HUTS
                    if abs(x-a)<16. and abs(y-b)<16.),default=16.)
    old=[]
    for entry in paths().values():
        for a,b in zip(entry,entry[1:]):
            if abs(a[1])>124. and max(abs(a[0]),abs(b[0]))<57. and a[:2]!=b[:2]:
                old.append((a,b))
    def road(x,y):
        w=route_width(x,y)
        return w if abs(x)>60. else min(w,min((line_distance(x,y,a,b) for a,b in old
             if min(a[1],b[1])-8.<y<max(a[1],b[1])+8.),default=17.))
    def free(x,y):
        i=floor(x*.1)
        j=floor(y*.1)
        return min((hypot(a-x,b-y)-r for k in range(i-1,i+2) for l in range(j-1,j+2)
                    for a,b,r in occupied.get((k,l),())),default=21.)
    def keep(x,y,r):
        occupied.setdefault((floor(x*.1),floor(y*.1)),[]).append((x,y,r))
    def canopy(x,y,hint=None,weight=1.):
        z=ground(x,y)
        if max(abs(x),abs(y))>249.3 or abs(x)>183.:return
        if free(x,y)<1.85 or field(x,y)<.31 or yard(x,y)<.351 or patch(x,y)<.46 or road(x,y)<2.247:return
        rise=hypot(*slope(x,y))
        if rise>1.58:return
        if hint:
            key=hint
        elif z>2.938 or rise>.64:
            key=rng.choices(['PloverPine','SilkwormTree','GiltThorn'],[8,3,1])[0]
        elif u(-.1,.687)<.369+.334*sin(x*.14+y*.12):
            key='SilkwormTree'
        else:key='GiltThorn' if rng.random()<.36 else 'PloverPine'
        scale=u(.623,1.358)*weight
        # Low crowns clear the view from the two timber towers.
        if abs(x)<41.7 and 172.<abs(y)<192.:scale*=.612
        if road(x,y)<3.08:scale*=.814
        yaw=u(-180.,180.)
        s.put(key,(x,y,z-.092),yaw,scale,'Fen/Wood',165)
        s.block('Copse_Trunk',(x,y,z+1.72*scale-.27),(.333*scale,.334*scale,4.15*scale),yaw)
        keep(x,y,2.27*scale)
    def hay(x,y,scale=.96):
        if field(x,y)<.738 or yard(x,y)<.16 or road(x,y)<2.59 or free(x,y)<.93:return
        if abs(x)<34.2 or abs(y)<165. or abs(y)>246.:return
        if ground(x,y)>.034 or hypot(*slope(x,y,1.31))>.036:return
        a=u(-180.,180.)
        s.put('Sheaves',(x,y,0.),a,scale,'Fen/Lane',122)
        s.block('Copse_Hay',(x,y,.755*scale),(1.54*scale,1.54*scale,1.54*scale),a)
        s.block('Copse_Hay',(x,y,1.766*scale),(.83*scale,.83*scale,.548*scale),a)
        keep(x,y,1.13*scale)
    def lantern(x,y,a):
        z=ground(x,y)
        s.put('PassBeacon',(x,y,z-.015),a,1.,'Fen/Lane',133)
        s.block('Copse_Trunk',(x,y,z+1.29),(.23,.23,3.13),a)
        s.glow((x+.76*cos(radians(a)),y+.76*sin(radians(a)),z+2.066),381,4.83,2470)
        keep(x,y,1.08)
    for x,y,a in [
        (-123.03,-177.85,-89.),(-124.57,-182.01,97.),
        (-110.12,210.23,76.),(-111.86,214.37,-103.),
        (-94.6,-188.37,87.),(-71.7,215.67,95.),
        (93.,-199.22,-88.),(118.,233.67,-77.),
        (-150.12,-205.63,120.),(-147.11,198.67,170.),
        (157.71,-188.48,100.),(141.48,221.97,72.)]:
        lantern(x,y,a)
    # Straw and yard trees sit by the gable ends instead of in the crop.
    for x,y,shed in HUTS:
        if abs(y)<166. or abs(x)<34.:continue
        for k in signs:
            h=u(6.04,7.152)
            hay(x+k*h,y+u(-3.68,3.67),u(.734,1.24))
            if shed:hay(x+k*(h+.152),y-3.71,u(.812,1.142))
            canopy(x+u(-4.4,4.35),y+k*u(5.94,7.51),'SilkwormTree',.946)
    for a,b,w,h,c,d in plots:
        if abs(b)<171. or abs(a)<33.:continue
        k=rng.choice(signs)
        # Low broken lines of cane fence. Leave at least a one-body gap
        # between runs and keep open access across the end of a furrow.
        if w>4.2 and u(0.,1.)<.679:
            a0=degrees(atan2(d,c))
            for j in range(int(2.*w/5.74)):
                if rng.random()<.32:continue
                t=(j+.5)*5.74-w
                x=a+c*t-d*k*h*.959
                y=b+d*t+c*k*h*.959
                if any(min(road(x+i*c,y+i*d)-1.267,free(x+i*c,y+i*d)-.31,yard(x+i*c,y+i*d))<0.
                       or ground(x+i*c,y+i*d)>.064 for i in (-2.5,0.,2.5)):continue
                high=u(.722,.955)
                s.put('ReedFence',(x,y,-.05),a0,(1.,1.,high),'Fen/Border',91)
                s.block('Copse_Fence',(x,y,.402*high),(4.91,.106,.918*high),a0)
                for i in (-2.,0.,2.):keep(x+i*c,y+i*d,.54)
        for j in range(3):
            x=a+c*(w+1.26)*k-d*u(-.71,.71)*h
            y=b+c*u(-.66,.87)*h+d*(w+1.26)*k
            if j:canopy(x,y,weight=.814)
            else:hay(x,y,u(.75,1.03))
    # Reveal the colour of the track in short grass. Draw a looser,
    # higher bank on the outside of a bend.
    for a,b in segments():
        if min(abs(a[0]),abs(b[0]))<28.:continue
        dx,dy=b[0]-a[0],b[1]-a[1]
        l=hypot(dx,dy)
        c,d=dx/l,dy/l
        for k in signs:
            t=u(.23,1.753)
            while t<l:
                r=u(1.46,2.196)*k
                x,y=a[0]+t*c-r*d,a[1]+t*d+r*c
                t+=u(.673,2.114)
                if abs(x)<35. or patch(x,y)<-.48 or yard(x,y)<.08 or road(x,y)<1.378 or field(x,y)<-.66:continue
                gx,gy=slope(x,y,.46)
                if hypot(gx,gy)>.571:continue
                z=ground(x,y)
                if rng.random()<.336:
                    s.put('Plantain',(x,y,z-.022),u(-180.,180.),u(.561,1.187),'Fen/Weeds',41,shadow=False)
                else:
                    yaw=degrees(atan2(d,c))+90.
                    pitch=degrees(atan2(gy*c-gx*d,1.))
                    roll=degrees(atan2(gx*c+gy*d,1.))
                    s.put('FenGrass',(x,y,z-.012),yaw,(u(.472,.683),u(.466,.821),u(.532,1.36)),
                          'Fen/Weeds',65,pitch=pitch,roll=roll,shadow=False)
                if u(0.,1.)<.092:canopy(x-d*k*1.57,y+c*k*1.57,weight=.837)
    # Windbreaks come in families. Keep small grassy gaps between them,
    # and let bands of grey rock appear at the steeper parts of a spur.
    for sx in signs:
        for sy in signs:
            for i in range(991):
                x=sx*u(41.,183.)
                y=sy*u(167.15,247.)
                z=ground(x,y)
                if z<.073 and rng.random()>.27:continue
                gx,gy=slope(x,y)
                gradient=hypot(gx,gy)
                if gradient<.32 and z>2.5 and rng.random()<.64:continue
                if gradient>2.12:continue
                key='Limestone' if gradient>.705 or rng.random()<.33 else 'Shale'
                size=u(.61,1.72) if z>1. else u(.312,.742)
                r=size*(1.65 if key=='Limestone' else 2.61)
                if field(x,y)<r*.68 or free(x,y)<r*.51 or patch(x,y)<r or road(x,y)<r+1.21 or yard(x,y)<r:continue
                a=degrees(atan2(gy,gx))-90+u(-14.,14.)
                # A little burial lets the bottom bedding plane disappear
                # into the hillside even where the ground falls away.
                high=max(u(.834,1.146)*size,size*gradient*.667)
                s.put(key,(x,y,z-high*u(.18,.44)),a,(size,size,high),'Fen/Border')
                keep(x,y,r*.654)
                if rng.random()<.467:canopy(x+u(-2.62,2.73),y+u(-1.96,3.66))
            for i in range(81):
                x=sx*u(36.,182.3)
                y=sy*u(167.,246.)
                for j in range(rng.randint(2,7)):
                    t=u(0.,pi*2.)
                    d=u(.42,7.3) if j else 0.
                    a=x+d*cos(t);b=y+d*sin(t)
                    if abs(a)<35. or abs(b)<165.:continue
                    canopy(a,b)
            for j in range(1176):
                x=sx*u(34.11,183.)
                y=sy*u(166.17,248.)
                if field(x,y)<-.133 or yard(x,y)<-.016 or patch(x,y)<-.711 or road(x,y)<1.76:continue
                z=ground(x,y)
                gx,gy=slope(x,y,.581)
                g=hypot(gx,gy)
                if g>1.78:continue
                a=degrees(atan2(gy,gx))
                if g>.257 or u(0.,1.)<.314:
                    q=u(.241,.671)
                    s.put('Thicket',(x,y,z-.32*q),u(-173.,174.),(q,q,q*u(.524,1.063)),'Fen/Wood',88)
                elif rng.random()<.642:
                    s.put('FenGrass',(x,y,z-.024),a,(u(.57,1.09),u(.565,.941),u(.47,1.19)),
                        'Fen/Weeds',65,pitch=degrees(atan2(g,1.)),shadow=False)
                else:
                    s.put('Berm',(x,y,z-.029),a,u(.69,1.34),'Fen/Weeds',49,pitch=degrees(atan2(g,1.)))
