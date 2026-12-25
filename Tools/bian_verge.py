"""The walk from the sluice to the first fork. Metres in survey space.

Do not touch breakable beds or move layout actors. Small inert
instance clumps on this strip are exchanged for three continuous meshes.
The tracks come from M_Street. Anything upright stops outside the wheels.
This module also runs in plain Python for the unit survey.
"""
from functools import lru_cache
from math import atan2, cos, exp, hypot, pi, sin, sqrt, tau
from pathlib import Path
import random
import forks

ROOT = Path(__file__).resolve().parents[1]
BEDS = (
    ('TowNettles',16.,92.5,84.,101.),
    ('TowSorrel',16.,111.,101.,121.),
    ('TowFlags',19.,131.,121.,142.),
)
EDGES = ('FenGrass','Berm','Plantain')
FORK = forks.BRIDGES[0]
LOAM = (ROOT/'Content/River/Data/Loam.bin').read_bytes()
assert len(LOAM)==2048*2048


def soil(x,y):
    u=(x/384+.5)*2048-.5
    v=(y/320+.5)*2048-.5
    a=int(u);b=int(v);u-=a;v-=b
    j=b*2048+a
    low=LOAM[j]*(1-u)+LOAM[j+1]*u
    high=LOAM[j+2048]*(1-u)+LOAM[j+2049]*u
    return (low*(1-v)+high*v)/255.


def distance(x,y,a,b):
    dx=b[0]-a[0];dy=b[1]-a[1]
    u=x-a[0];v=y-a[1]
    t=min(1,max(0,(u*dx+v*dy)/(dx*dx+dy*dy)))
    return hypot(u-t*dx,v-t*dy)


TILES=[(w*.5,a,b) for w,p in forks.PAVING for a,b in zip(p,p[1:])
       if min(a[0],b[0])<30 and min(a[1],b[1])<144]


def pavement(x,y):
    return min(distance(x,y,a,b)-w for w,a,b in TILES)


def tracks(y):
    # Use the centre of the paired ruts from spring.paving. The player
    # also takes an almost straight line from x16.6 to the bridge.
    return 16.847+.286*sin(y*.32)+.267*sin(y*.14+16.847*.061)


def clear(x,y):
    if y>123.6:
        return pavement(x,y)-.18
    trip=16.4+.036*max(0,y-112.6)
    if y>120.4:return min(abs(x-trip)-1.32,abs(x-17.3)-1.35)
    return min(abs(x-trip)-1.32,abs(x-tracks(y))-1.09)


def dry(x,y,gap):
    return (x>=13.16+gap and not forks.afloat(x,y,gap+.18)
            and distance(x,y,FORK[1],FORK[2])>=FORK[3]*.5+gap+.06)


def viable(x,y,r):
    if not dry(x,y,r) or clear(x,y)<r or pavement(x,y)<r+.08:
        return False
    if 82.8<y<139.86 and x>20.07 and y<135.4:
        # Keep the stock, the open yard and the fronts of the barns clear.
        if x>=22.31-r or (108.<y<112. and x>21.5-r):return False
    if any(hypot(x-a,y-b)<r+.191 for a,b in
           ((13.73,95.87),(13.62,112.51),(21.60,139.97))):return False
    return all(soil(x+u*r,y+v*r)>.729 for u,v in ((0,0),(-1,0),(1,0),(0,1),(0,-1)))


def patches():
    """Wet flags on the low bank, sorrel by the hoofpath, and sedges at the landing."""
    rng=random.Random(467451)
    u=rng.uniform
    # Origins spread along lobes and windrows. Give the largest self-sown
    # clumps bare centres beside them, especially by the willows.
    for bank in (-1,1):
        for idx in range(4100):
            y=u(84.1,134.98)
            edge=13.21 if bank<0 else 21.36
            x=edge-bank*u(.013,2.81 if bank<0 else 3.55)
            peak=.49+.255*sin(y*.376+bank*1.29)+.17*sin(y*1.17+x*1.45)+.1*cos(y*2.1-x*2.5)
            stripe=13.93+.37*sin(1.08*y) if bank<0 else 19.47+.61*sin(.74*y)
            delta=abs(x-stripe)
            wave=peak-.21*delta+.18*cos(5.32*x-1.29*y)
            density=(.739 if bank<0 else .539)*max(.024,wave)
            if rng.random()>density:continue
            h=u(.09,.38)*(.51+max(.05,wave))
            high=bank<0 and x<13.91 and (91.<y<98.7 or 118.3<y<132.5)
            if high:h*=1.78
            t=rng.random()
            k='spike' if high and t<.173 else ('flower' if t<.11 and wave>.37 else (
                'dock' if t<.285 else 'sedge'))
            reach=max(.117,.54*h+.03)
            if viable(x,y,reach):yield k,x,y,h,reach
    # The last three steps before a crossing, and an open patch under
    # the willow by the backwater. Leave room for a view of the piles.
    for a,b,ra,rb,count in ((14.14,137.8,.91,3.,182),(15.,134.,.813,2.734,95),
                            (21.52,139.94,2.23,.87,166),(20.3,134.2,1.5,1.72,72),
                            (24.25,140.64,1.43,1.1,77)):
        for _ in range(count):
            d=u(0,tau);f=sqrt(rng.random())
            x=a+ra*f*cos(d);y=b+rb*f*sin(d)
            h=(1.-.56*f)*u(.158,.638)
            reach=max(.112,.57*h+.032)
            if viable(x,y,reach):
                p=rng.random()
                k='spike' if p<.145 else ('flower' if p<.23 else ('dock' if p<.43 else 'sedge'))
                yield k,x,y,h,reach
    # Low plants on the dry side of the stone shoulder. Their roots
    # stay on soil. Blown leaves and chips are the only things on the road.
    for w,a,b in TILES:
        dx=b[0]-a[0];dy=b[1]-a[1];n=hypot(dx,dy)
        for side in (-1,1):
            for _ in range(round(11*n)):
                t=rng.random()
                q=side*(w+u(.275,.834))/n
                x=a[0]+dx*t-dy*q;y=a[1]+dy*t+dx*q
                if not (x<25.5 and 122.<y<140.45) or not viable(x,y,.13):continue
                if sin(1.091*y+x*.77)+cos(x*1.74-y*.729)<-.52:continue
                yield 'sorrel',x,y,u(.056,.14),.13


@lru_cache(1)
def survey():
    # Offset ragged rafts of younger blades to one side of a taller plant.
    # Do not thicken the open areas uniformly or fill in missing shoulders.
    roots=list(patches())
    out=list(roots)
    rng=random.Random(147811)
    for key,x,y,h,r in roots:
        if key=='sorrel' or rng.random()>(.253 if y<121 else .154):continue
        d=rng.uniform(0,tau)
        for j in range(rng.randrange(3,9)):
            t=d+rng.uniform(-1.45,1.45)
            v=rng.uniform(.044,.263)
            a=x+cos(t)*v;b=y+sin(t)*v*1.26
            if not(84.02<=b<141.92 and viable(a,b,.104)):continue
            out.append(('rush',a,b,min(.177,h*rng.uniform(.24,.69)),.104))
    return tuple(out)

def author():
    # The double-sided grass and reeds use the same curl and slot colors
    # as the fenced fields; all gravel is new, partly buried geometry.
    from bian_mesh import Kit, V, Z
    from bian_farmland import shoot

    def turn(a,r):
        return V((r*cos(a),r*sin(a),0.))

    for name,X,Y,lo,hi in BEDS:
        m=Kit(name)
        rng=m.rng
        u=rng.uniform
        pick=rng.choice
        def pos(x,y,z):
            return V((x-X,y-Y,z))

        def petals(key,P,stem,height,wide,fold=0.):
            dx=stem.normalized()
            lateral=V((-dx.y,dx.x,0.))*wide
            mid=P+stem*.43+Z*height*.79
            end=P+stem+Z*height
            j=m.ids([P,mid-lateral,mid+fold*Z,mid+lateral,end])
            for tri in ((0,2,1),(2,4,1),(0,3,2),(3,4,2)):
                m.face(key,[j[i] for i in tri],[(.5,0),(.92,.71),(.5,1.)],True)

        for k,x,y,h,r in survey():
            if not lo<=y<hi:continue
            m.part=k
            C=pos(x,y,-.007)
            tilt=u(-pi,pi)
            if k=='rush':
                young=random.Random(int(x*4343+y*2356))
                tone=young.choice(['Green','Moss','Willow','Reed','Green'])
                for j in range(3):
                    a=tilt+2.17*j
                    shoot(m,tone,C,a,h*young.uniform(.55,1.02),.009,.474,young.uniform(-.61,.95))
                continue
            shade=pick(['Moss','Green','Green','Willow','Bud'])
            if k in ('sorrel','dock'):
                # Water dock has a broad folded blade. The lower sorrel
                # opens flat along the broken edge of a paving stone.
                for j in range(rng.randrange(3,6)):
                    swirl=tilt+2.396*j
                    reach=r*u(.43,.894)
                    petals(shade if j else 'Moss',C,turn(swirl,reach),h*u(.21,.75),
                           u(.21,.31)*reach,.068*reach)
                continue
            fine=k in ('flower','spike')
            for j in range(3 if fine else rng.randrange(4,7)):
                a=tilt+j*2.3845
                q=h*u(.338,.725 if fine else 1.)
                shoot(m,shade if j else 'Green',C,a,q,min(.021,h*u(.029,.087)),u(.264,.49),u(-.67,.76))
            if not fine:continue
            top=C+turn(tilt,h*.149)+Z*h
            side=turn(tilt+1.278,.0054)
            m.face('Green',m.ids([C-side,top-side*.51,top+side*.51,C+side]))
            if k=='spike':
                # Two uneven slopes of silk on a ripening reed head.
                for j in range(4):
                    v=j/4.
                    petals('Cloud' if j==3 else 'Reed',top+Z*(v*.104-.063),turn(tilt+2.397*j,.033),
                           u(.038,.092),.0091,.0027)
            else:
                color='Cloud' if x<16. or sin(y+x*2.)<.42 else 'Kerria'
                for j in range(5):
                    d=tilt+tau*j/5.
                    # Oblique flowers among the leaves. Vary diameter
                    # without bringing the petal centre off the stalk.
                    q=turn(d,u(.019,.031))
                    T=turn(d+pi/2,.012)
                    end=top+q*.76+Z*(.011-.45*q.x)
                    m.face(color,m.ids([top,end-T,end+q*.43,end+T]))

        # Chipped, irregular pieces of slate with one pale bevel per face.
        def shale(key,C,a,b,h,turn0):
            n=rng.randint(5,7)
            low=[];rim=[];top=[]
            slope=u(-.26,.26)
            for j in range(n):
                t=(j+u(-.21,.21))*tau/n
                d=(turn(turn0,cos(t)*a)+turn(turn0+pi/2,sin(t)*b))*u(.821,1.14)
                low.append(C+d*.71-Z*.038)
                rim.append(C+d+Z*(h*(.35+slope*cos(t))))
                top.append(C+d*u(.64,.92)+Z*(h*(.833+slope*cos(t)+u(-.133,.12))))
            L=m.ids(low);R=m.ids(rim);T=m.ids(top)
            for j in range(n):
                k=(j+1)%n
                m.face(key,[L[j],L[k],R[k],R[j]],smooth=True)
                m.face(key,[R[j],R[k],T[k],T[j]],smooth=True)
            m.face(key,T)

        m.part='Silt'
        # Outcrops along the low bank break the straight revetment.
        # The landward bank has a gentler slope with loose flat chips.
        for a,b,size,n in ((13.57,87.12,.59,15),(13.91,95.94,.81,18),(14.3,102.5,.43,10),
                           (19.45,91.3,.581,16),(19.6,99.4,.42,12),(14.1,112.32,.779,21),
                           (18.57,115.2,.47,12),(13.74,118.53,.448,9),(13.68,125.57,.54,17),
                           (19.16,126.43,.312,11),(13.88,133.85,.873,22),(14.26,139.16,.82,26),
                           (21.6,140.23,.845,17),(23.85,136.24,.57,19),(20.61,131.87,.37,16)):
            for i in range(n):
                t=1.-i/n
                x=a+u(-.73,.73);y=b+u(-1.61,1.52)
                if not lo<=y<hi:continue
                w=size*u(.086,.326)*(.421+.762*t)
                if not viable(x,y,w*1.18):continue
                shale(pick(['Gritstone','Grey','MossySpur']),pos(x,y,.003),w,w*u(.421,.891),
                      min(.079,w*u(.243,.717)),u(.421,1.891))

        # Broken fans of exposed paving at the dirt end, and silt in
        # the disjoint seams. Never cover the middle or change collision.
        m.part='Loose shoulder'
        if name=='TowFlags':
            for i in range(27):
                x=u(16.14,18.45);y=u(121.39,122.95)
                w=u(.048,.279)*(.57+.37*(y-121.39))
                shale('Grey' if i%4 else 'Gritstone',pos(x,y,-.003),w,w*u(.38,.73),u(.014,.026),u(-.58,.58))
            for w,a,b in TILES:
                dx=b[0]-a[0];dy=b[1]-a[1];n=hypot(dx,dy)
                for side in (-1,1):
                    for i in range(int(n*3.39)):
                        t=u(.03,.97)
                        q=side*(w+u(.022,.32))/n
                        x=a[0]+dx*t-dy*q;y=a[1]+dy*t+dx*q
                        if not (x<25.6 and 123.<y<140.52 and pavement(x,y)>.01 and dry(x,y,.164)):continue
                        if sin(.9*x+1.67*y)+sin(2.033*x-1.1*y)<-.92:continue
                        color='Grey' if i%3 else 'ClayField'
                        shale(color,pos(x,y,.001),u(.049,.17),u(.037,.079),u(.018,.041),atan2(dy,dx)+u(-.62,.67))

        m.part='Litter'
        # Fine gravel beds, leaf litter and the occasional broken reed
        # washed below each tree. Only a few millimetres above the clay.
        for x,y,s in ((13.83,95.87,.91),(13.63,112.51,1.),(21.61,140.,1.29)):
            for i in range(211):
                a=u(0,tau);r=s*u(.34,2.65)
                p=x+r*cos(a);q=y+r*sin(a)*.807
                if not lo<=q<hi or not dry(p,q,.213) or pavement(p,q)<.217:continue
                color=pick(['Moss','Bud','Reed','Reed','Sedge'])
                petals(color,pos(p,q,u(.006,.01)),turn(a+1.163,u(.045,.19)),u(-.002,.009),u(.009,.023),.004)
        for j in range(100):
            y=u(lo,hi)
            x=tracks(y)+pick([-1,1])*u(1.01,2.71)
            for i in range(rng.randrange(2,9)):
                p=x+u(-.21,.21);q=y+u(-.76,.76)
                if not lo<=q<hi or not dry(p,q,.137) or pavement(p,q)<.057:continue
                t=u(.012,.046)
                d=turn(i*2.691,t);v=Z.cross(d)*u(.42,.83)
                center=pos(p,q,-.005)
                k=m.ids([center-d,center-v,center+d,center+v,center+Z*(.007+t*.389)])
                key=pick(['Gritstone','Grey','ClayField','MossySpur'])
                for l in range(4):
                    m.face(key,[k[l],k[(l+1)%4],k[4]])
        yield m
