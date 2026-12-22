"""Four lanes, two cuttings through the uneven former backdrop.

The two western paths share their stations with the elevation generator
and collision survey. Coordinates are metres; north is negative Y.
"""
from math import hypot, sin, cos

NORTH=[
    (104.,-186.22,0.),(110.,-185.80,.34),(115.,-183.16,1.97),
    (122.,-180.16,3.67),(126.,-179.52,3.57),(132.,-181.75,1.68),
    (137.,-185.88,.24),(141.,-187.91,0.)]
SOUTH=[
    (89.,217.66,0.),(94.,217.52,.23),(99.,216.56,1.92),
    (104.,213.14,3.83),(108.,212.16,4.62),(114.,212.41,4.56),
    (119.,214.16,3.0),(124.,216.04,1.31),(128.,216.12,.27),
    (132.,215.62,0.)]

def smooth(u):
    u=min(1.,max(0.,u))
    return u*u*(3.-2.*u)

def saddle(x,y,z):
    u=-x
    if u<85 or u>146 or abs(y)<168 or abs(y)>230:return z
    trail=NORTH if y<0 else SOUTH
    for (a,b,h),(c,d,i) in zip(trail,trail[1:]):
        if u<a or u>c:continue
        t=(u-a)/(c-a)
        width=abs(y-b-(d-b)*t)
        if width>=10.:return z
        lift=h+(i-h)*t
        if u<trail[1][0]:lift-=.74*(1.-t)
        if u>trail[-2][0]:lift-=.74*t
        edge=.038*sin(x*1.252-y*1.154)+.11*smooth((width-1.57)/1.797)
        return z+(lift+edge-z)*(1.-smooth((width-3.04)/6.96))
    return z

# The signed approach lengths also feed the fallow and cart-rut mask.
def lanes():
    return {
        'Mulberry': [(-16.34,-186.27),(-20.91,-186.33),(-22.69,-184.79),
                     (-23.11,-182.41),(-24.68,-181.97),(-29.22,-181.74),
                     (-34.92,-181.79),(-36.08,-184.35),(-39.,-186.05),
                     (-53.,-186.36),(-69.,-186.3),(-86.,-186.4)] +
                     [(-x,y) for x,y,h in NORTH]+
                     [(-146.62,-192.88),(-150.4,-202.12),(-154.4,-205.62)],
        'EchoRoad':[(-16.38,217.66),(-25.,217.66),(-37.22,217.49),
                    (-57.,217.68),(-70.,217.41),(-83.51,217.61)] +
                    [(-x,y) for x,y,h in SOUTH]+
                    [(-138.,212.6),(-145.67,206.39),(-151.,197.77)],
        'GrassMarket':[(16.37,-201.3),(26.,-201.21),(43.,-201.06),(53.6,-201.32),
                       (68.,-201.4),(82.,-201.35),(104.,-201.31),(117.,-201.07),
                       (128.4,-201.27),(143.12,-200.81),(151.04,-199.14),
                       (156.98,-192.62),(161.72,-188.12)],
        'Larks':[(16.41,231.89),(25.32,231.83),(43.,231.91),(59.,231.95),
                 (74.,231.98),(89.,231.88),(103.,231.89),(112.,231.76),
                 (122.,230.16),(130.71,226.9),(137.2,224.76),(141.5,226.31)]}

def footpaths():
    from dyke_ground import ground
    return {key:[(x,y,round(ground(x,y),3)) for x,y in path] for key,path in lanes().items()}

# Centres and sizes of the four open clearings; each is offset from the
# player mark. The eastern threshing floor faces away from the high spur.
YARDS={
    'Mulberry':(-157.4,-207.43,6.81,5.97),
    'EchoRoad':(-154.12,194.65,6.22,5.43),
    'GrassMarket':(162.61,-183.66,5.37,4.71),
    'Larks':(144.86,226.91,7.3,5.83)}

def secondary():
    # Along the headlands and round the ends of the cultivated strips.
    return [
        [(16.4,-186.3),(39.77,-186.4),(76.,-186.3),(117.,-186.3),(159.,-186.25)],
        [(16.4,-217.6),(37.,-217.91),(68.,-217.61),(106.,-217.8),(121.,-217.4),(128.,-212.),(128.4,-201.27)],
        [(68.,-217.61),(51.,-217.61),(51.85,-219.3),(51.44,-230.4),(41.68,-231.91),(16.4,-231.82)],
        [(16.4,217.62),(42.45,217.74),(76.,217.49),(103.,217.83),(128.,217.62),
         (133.91,218.93),(137.2,224.76)],
        [(16.43,171.1),(29.,168.77),(42.28,170.31),(68.17,171.16),(98.,171.6),(150.,171.22)],
        [(16.53,201.38),(29.,201.14),(40.,201.08),(46.,203.),(51.67,202.18),(57.,201.14),(108.,201.12),
         (128.6,201.21),(132.17,199.71),(132.75,188.),(137.,187.03),(149.,187.4),(156.,188.4),(164.,190.19)],
        [(-16.47,186.17),(-34.,186.25),(-64.34,186.23),(-89.,186.61),(-95.43,187.08),
         (-97.63,189.56),(-97.35,199.),(-93.2,201.19),(-64.33,201.12),(-47.,201.16),(-16.4,201.47)],
        [(-16.5,-217.74),(-39.,-217.35),(-57.,-217.68),(-67.27,-217.65),(-70.48,-216.45),
         (-73.24,-210.51),(-79.,-203.),(-82.41,-199.6),(-82.16,-191.21),(-86.,-186.4)],
        [(-16.4,-171.6),(-32.91,-173.),(-36.50,-173.),(-41.,-172.67),(-70.,-171.26),
         (-80.,-172.01),(-86.5,-174.),(-99.,-173.),(-102.,-175.),(-104.,-186.22)]]

def threads():
    yield from lanes().values()
    yield from secondary()
    # The main road is already drawn as a twin rut by M_Street.
    for sx in (-1.,1.):
        for sy in (-1.,1.):
            yield [(16.47*sx,89.*sy),(16.55*sx,245.71*sy)]

def segments():
    for path in threads():
        yield from zip(path,path[1:])

def line_distance(x,y,a,b):
    u,v=b[0]-a[0],b[1]-a[1]
    w=min(1.,max(0.,((x-a[0])*u+(y-a[1])*v)/(u*u+v*v)))
    return hypot(x-a[0]-w*u,y-a[1]-w*v)

def route_width(x,y):
    return min((line_distance(x,y,a,b) for a,b in segments()
                if min(a[0],b[0])-8<x<max(a[0],b[0])+8 and min(a[1],b[1])-8<y<max(a[1],b[1])+8),default=20.)

def patch(x,y):
    return min((hypot((x-a)/w,(y-b)/d)-1.)*min(w,d) for a,b,w,d in YARDS.values())

def imprint():
    from pathlib import Path
    import numpy as np
    from PIL import Image
    # Array of measured distances, 0..8 m. Keep one texel under a boot.
    coord=(np.arange(2048,dtype=np.float32)+.5)/2048-.5
    x,y=coord*384.,coord*512.
    distance=np.full((len(y),len(x)),8.,np.float32)
    stamps=list(segments())
    def area(left,right,near,far):
        i=slice(*np.searchsorted(x,[left-8.,right+8.]))
        j=slice(*np.searchsorted(y,[near-8.,far+8.]))
        return x[None,i],y[j,None],distance[j,i]
    for (a,b),(c,d) in stamps:
        u,v,q=area(min(a,c),max(a,c),min(b,d),max(b,d))
        du,dv=c-a,d-b
        t=np.clip(((u-a)*du+(v-b)*dv)/(du*du+dv*dv),0.,1.)
        q[:]=np.minimum(q,np.hypot(u-a-t*du,v-b-t*dv))
    from cornlands import HUTS
    for a,b,w,d in list(YARDS.values())+[(x,y,5.44,4.91) for x,y,o in HUTS]:
        u,v,q=area(a-w,a+w,b-d,b+d)
        q[:]=np.minimum(q,.34+np.maximum(0.,np.hypot((u-a)/w,(v-b)/d)-1.)*min(w,d))
    for path in threads():
        for a,b in path:
            assert distance[round(b*4+1023.5),round(a*2048/384+1023.5)]<.224
    root=Path(__file__).resolve().parents[1]
    data=np.rint(distance*(255./8.)).astype('uint8')
    Image.fromarray(data).save(root/'Design/T_LaneWidth.png')
    print('Rural lanes',len(stamps),'segments,',int(np.count_nonzero(data<40)),'contact samples')

if __name__=='__main__':imprint()
