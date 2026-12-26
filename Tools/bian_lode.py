"""The ragged clerestory, exposed rock and milky clefts above the moon river.
Geometry shares the same level as the gardens. The ceiling has no view of sky.
"""
from bian_dusk import *
from shadow_lane import NOOK

def tooth(m,c,r,h,k):
    u=m.rng.uniform
    c=V(c)
    x=u(-.34,.34)
    y=u(-.29,.29)
    offset=u(0,tau)
    n=m.rng.choice([6,8,9])
    noise=[u(.623,1.22) for i in range(n)]
    rings=[]
    for f,s in [(-1,.034),(-.682,.292),(-.483,.432),(-.296,.76),(-.141,.927),(.253,1.184)]:
        ring=[]
        for i,amp in enumerate(noise):
            a=tau*i/n+offset
            e=amp*s*u(.865,1.15)*r
            ring.append(c+V((e*cos(a)-f*x*r,e*sin(a)-f*y*r,h*(f+.066*sin(i*2.157+f*3.12)))))
        rings.append(ring)
    m.profile(k,rings,True,False)

def cluster(code):
    m=Kit('DuskLode'+str(code))
    u=m.rng.uniform
    for j in range(27):
        a=2.3996*j
        g=1.85*sqrt(j/27.)
        h=(3.1-.863*g)*u(.49,1.23)
        tooth(m,(g*cos(a),g*sin(a),u(-.21,.13)),u(.186,.491),h,'MossySpur' if j%4==0 else 'CliffBand')
    return m

def cave():
    m=Kit('DuskDrift')
    m.part='Walls'
    # Sections ordered so that the interior faces see the camera.
    pts=[(-199.71,-6.273),(-196.398,-6.273),(-196.398,63.),(-256.91,63.),(-256.91,-10.053),
         (-216.49,-10.053),(-216.49,-6.281),(-205.344,-6.281)]
    for i,(p,q) in enumerate(each(pts)):
        a=V((*p,BED-1.78))
        b=V((*q,BED-1.78))
        lining(m,a,b,15.91,15.91,1.481)
        direction=(b-a).normalized()
        r=Z.cross(direction)
        # Enclose corners where fractured faces do not coincide.
        v=Z*7.621-r*.53
        m.beam('CliffBand',a+v-direction*.881,b+v+direction*.881,.52,16.01)
    for y in (-6.631,):
        for x in (-205.773,-199.35):
            m.box('MossySpur',(x,y,-18.11),(.792,.734,14.54))
    m.box('CliffBand',(-216.46,-8.08,-19.453),(.42,4.651,16.21))
    return set_pivot(m,(-224.49,23.15,BED))

def ledge():
    m=Kit('DuskStonework')
    # Upper-bank foundations. The lip is 12 cm outside the upper slab.
    m.box('Brick',(-.31,0,2.09),(.668,6.,4.285))
    for i in range(11):
        top=(i+.5)*.383
        for j,(p,q) in enumerate(bond(m,-3,3,6,.463*(i%2),.186)):
            ashlar(m,'KilnMoss' if i<2 or j==2 else 'Rill',(.041,(p+q)*.5,top),q-p-.017,.372,.026,.158)
    for j in range(6):
        block(m,'Grey',(.016,j-2.5,4.365),.636,.994,.266,.031)
    railing(m,(0,-3,4.277),(0,3,4.277),1,4)
    # Backdrain crossed by linked copper rings.
    for i in range(4):
        m.beam('Charred',(.175,i*1.42-2.13,3.782),(.311,i*1.42-2.13,3.994),.13,.151)
    return m

def rift():
    m=Kit('DuskRift')
    u=m.rng.uniform
    key='CliffBand'
    m.part='Shaft'
    # The backlit channels sit in the 2 m space between this mineral arch
    # and the underside of the overlying fields.
    m.box('BreathLight',(-226.,26.51,-11.279),(65.,78.8,.123))
    def lip(x,y):
        # Crescent of light seen end-on from all three bridges.
        shape=.49+.357*cos(.207*(y-3.6))+.17*sin(.493*y)
        width=.49+5.603*shape+.616*sin(y*2.473+.691)
        core=-219.85+2.196*sin(1.32+y*.134)+.926*cos(.417*y)
        edge=abs(x-core)-width
        return edge
    def height(x,y):
        d=min(14.,max(0,lip(x,y)))
        return -12.124-.056*d+.47*cos(.582*x+.535*y)+.129*sin(.494*x-.229*y)+.131*sin(x+y*2.146)
    m.part='Vault'
    for a in range(-258,-195):
        for b in range(-11,64):
            if lip(a+.5,b+.5)<0:continue
            coords=[]
            for j,k in [(0,0),(0,1),(1,1),(1,0)]:
                p=V((a+j,b+k,height(a+j,b+k)))
                coords.append(p)
            # Intentionally split the cap, avoiding warped quads on steep facets.
            ids=m.ids(coords)
            m.face(key,ids[:3])
            m.face(key,[ids[i] for i in (0,2,3)])
            for j in range(4):
                i=(j+1)%4
                p=coords[j]
                q=coords[i]
                mid=(p+q)*.5
                target=mid+Z.cross(q-p)*.51
                if lip(target.x,target.y)>=0:continue
                m.face(key,m.ids([q,p,V((p.x,p.y,-11.132)),V((q.x,q.y,-11.132))]))
                tooth(m,mid+Z*.327,u(.741,1.649),u(1.041,2.568),key)
                for k in range(3):
                    tooth(m,p.lerp(q,u(-.137,1.147)),u(.31,.752),u(.834,2.05),'MossySpur' if k==0 else key)
    return set_pivot(m,(-225,26.,-12.5))

def author():
    yield cave()
    yield rift()
    for j in range(3):yield cluster(j)
    yield ledge()
