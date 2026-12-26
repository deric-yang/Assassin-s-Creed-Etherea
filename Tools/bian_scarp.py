"""Structure of the gorge. The pine and the shrubs are small instance
groups. The three falls share ballistic travel time and independent origins.
"""
from bian_mesh import *
from bian_woodland import ray,crown,leaf
from bian_grotto import knuckle
from math import exp
import precincts as pl
from foothill import earth
from gorge import DROPS
from bian_ravine import faces,drape

def umbrella():
    m=Kit('TemplePine')
    r=m.rng.uniform
    m.part='Bole and buttresses'
    spine=[V((x,y,z)) for x,y,z in [(0.,0.,-1.436),(.07,.14,.19),(.21,-.06,1.21),
       (.149,-.272,1.87),(-.628,-.574,2.82),(-.91,-.451,3.649),(-.81,.07,4.457),
       (-1.09,.37,5.379),(-.658,.532,6.07),(-.889,.742,6.829)]]
    m.pipe('Bark',spine,[.49,.448,.31,.278,.24,.226,.172,.15,.091,.069],11)
    for a in range(9):
        d=ray(a*2.394)
        m.pipe('Bark',[spine[2],d*.369+Z*r(.12,.593),d*.789-Z*.096,d*r(1.1,1.77)-Z*r(.43,1.79)],
               [.197,.147,.102,.053],7)
    m.part='Flat clouds of needles'
    for j in range(13):
        d=ray(j*2.4+.48)
        q=Z.cross(d)
        scale=1.-.044*j
        p=spine[min(9,3+j//2)]
        a=p+Z*r(.14,.528)+d*.632*scale
        b=a+d*r(1.71,2.11)*scale+q*r(-.55,.44)-Z*r(0,.53)
        c=b+d*scale*.448+Z*r(.22,.64)
        m.pipe('Bark',[p,a,b,c],[.154*scale,.103*scale,.063*scale,.038],8)
        for i in range(5):
            org=mid(a,c,.24+i*.19)
            t=org+d*.312+q*scale*(r(.451,1.29) if i%2 else -r(.561,1.49))+Z*r(.148,.354)
            m.pipe('Bark',[org,t-Z*.24,t],[.044,.032,.02],6)
            for k in range(2):
                pt=t+d*(k*.482-.234)+Z*r(.034,.197)
                m.rod('Bark',t,pt,.025,5,.014)
                crown(m,99617+17*j+2*i+k,pt,.931*r(.729,1.16),'FirSpray',7,True,True)
        crown(m,441+j,c,1.132,'FirSpray',11,True,True)
    return m

def spray(flowers=False):
    m=Kit('WildAzalea' if flowers else 'RockFern')
    m.part='Sombre banks'
    u=m.rng.uniform
    for j in range(5 if flowers else 9):
        r=ray(j*2.42)
        o=r*(u(.256,1.21) if j else 0)-Z*.106
        if not flowers:
            k=u(.624,1.246)
            m.rod('Willow',o-Z*.512,o+Z*.167*k,.044,6,.031)
            for i in range(21):
                d=ray(i*2.4+j*.57)
                t=u(.342,.676)*k
                st=o+Z*.146*k
                b=st+d*t*.368+Z*t*.643
                c=b+d*t*.557+Z*t*u(-.339,.332)
                m.pipe('Willow',[st,b,c],[.013,.007,.003],4)
                # Continuous pinnate leaves, bent at the midrib in both
                # directions, with the correct UV for the spray shader.
                q=Z.cross(d)*u(.212,.473)*t
                rings=[];ts=arc(0.,1.,6)
                for v in ts:
                    p=mid(mid(st,b,v),mid(b,c,v),v)
                    rings.append(m.ids([p-q-Z*.034,p,p+q-Z*.025]))
                for l,(a,b) in enumerate(each(rings)):
                    for t in range(2):
                        m.face('FirSpray' if i%4==0 else 'ElmSpray',[a[t],b[t],b[t+1],a[t+1]],
                               [(ts[l],t*.5),(ts[l+1],t*.5),(ts[l+1],(t+1)*.5),(ts[l],(t+1)*.5)],True)
        else:
            b=o+Z*u(.388,.707)+r*.157
            m.rod('Bark',o-Z*.752,b,.066,6,.037)
            for k in range(9):
                v=ray(k*2.4+1.29*j)
                c=b+v*u(.136,.621)+Z*u(.14,.502)
                m.rod('Bark',b,c,.029,5,.012)
                for l in range(9):
                    a=c+v*.049
                    d=ray(l*2.4+k)*u(.126,.31)+Z*u(-.079,.128)
                    leaf(m,'ElmSpray',a,d,u(-.525,.838),u(.073,.126))
                if k%3==1:continue
                for a in range(3):
                    t=c+Z*u(.018,.159)+ray(a*2.1)*.049
                    m.rod('Moss',c,t,.009,4)
                    for i in range(5):
                        d=ray(tau*i/5)
                        p=Z.cross(d)*.022
                        cap=t+d*.061+Z*.04
                        m.profile('Madder' if (k+j)%3 else 'Peach',[
                            [t-p*.24,t+d*.018,t+p*.24,t+Z*.009],
                            [cap-p,cap+d*.013,cap+p,cap+Z*.013],
                            [cap-p*.489+d*.01,cap+d*.039,cap+p*.489+d*.01,cap+d*.019+Z*.011]],True,True)
                    m.melon('Ochre',t+Z*.031,.017,.017,.011,5,3)
    return m

def moss(small=False):
    m=Kit('ScreeFan' if small else 'ScreeStone')
    u=m.rng.uniform
    if small:
        m.part='Fallen stones'
        for j in range(21):
            d=ray(j*2.441)
            r=u(.131,.449)
            q=d*u(.061,1.512)-Z*.122
            knuckle(m,q,r,r*u(.52,.95),r*1.69,count=8)
    else:
        m.part='Principal joint'
        knuckle(m,(0.,0.,-.436),1.,.864,2.238)
        for j in range(4):
            q=ray(j*2.393)*u(.596,.779)-Z*u(.327,.658)
            knuckle(m,q,u(.437,.577),u(.269,.539),u(1.122,1.628),count=11)
        m.part='Rock cap'
        for k in range(4):
            q=ray(k*1.68)*u(.38,.79)+Z*u(.064,.257)
            for j in range(11):
                d=ray(j*2.384+k*1.318)*u(.279,.52)+Z*u(.05,.327)
                leaf(m,'ElmSpray',q,d,u(-.54,.83),u(.053,.118))
    return m

def shoulder():
    m=Kit('CloudSpur')
    u=m.rng.uniform
    m.part='Recesses in the western overhang'
    # The brow above the three arches. Across the playable roof it breaks
    # down into a low lip and a parapet one can stand on.
    for j in range(32):
        y=-101.98+.778*j
        outside=not (-94.473<y<-89.374)
        q=V((u(-176.976,-176.741),y,21.923 if outside else 22.637))
        k=2.844 if outside else 1.49
        knuckle(m,q,u(.986,1.387),u(.677,1.13),k)
    from broken_beds import carve
    return carve(faces(m))

def streams(m,drops):
    rng=m.rng
    for x,y,z,to,w,reach in drops:
        # The three sheets fan out a little in flight. The longitudinal
        # UV is elapsed flight time rather than distance from the sheet lip.
        # Five arcs carry the main veil. The finer arcs shed trailing
        # ribbons at different speeds. Their transverse UV stays strictly
        # inside one unit so the shader can feather and tear both edges.
        for j in range(23):
            centre=((j-2)*.181 if j<5 else rng.uniform(-.594,.596))
            p=V((x+rng.uniform(-.249,.092),y+centre*w,z+.092))
            d=V((reach*rng.uniform(.865,1.134),rng.uniform(-.238,.249)+centre*.618,0))
            width=rng.uniform(.183,.266)*w if j<5 else rng.uniform(.029,.081)*w
            fall=p.z-to+.086
            phase=rng.random()
            mesh=[]
            times=arc(-.207,1.013,39)
            duration=sqrt(2.*fall/9.81)
            for t in times:
                q=p+d*t-Z*(max(t,0.)**2*fall)
                q.y+=.037*sin(19.*t+tau*phase)
                b=width*(.729+.429*t+.082*cos(18.*t+j))
                mesh.append(m.ids([q-Y*b,q+X*min(b*.41,.084),q+Y*b]))
            for l,(a,b) in enumerate(each(mesh)):
                for i in range(2):
                    m.face('SilkFall',[a[i],b[i],b[i+1],a[i+1]],
                           [(j+.061+s*.439,t*duration) for t,s in
                             [(times[l],i),(times[l+1],i),(times[l+1],i+1),(times[l],i+1)]],True)
        o=V((x+reach,y,to))
        # Use both small ballistic droplets and broad, slowly drifting
        # wisps. Repeated seed tiles are spatially staggered at source.
        for j in range(316):
            plume=j>=272
            c=o+ray(rng.random()*tau)*w*rng.random()*.59+Z*(.318 if plume else .101)
            a=ray(rng.random()*tau)
            b=Z
            e=rng.uniform(.396,1.131) if plume else rng.uniform(.024,.07)
            seed=(j%39)+(48 if plume else 0)
            quad=m.ids([c+(a*i+b*k)*e for i,k in [(-1.,-.713),(1.,-.713),(1.,.713),(-1.,.713)]])
            m.face('FallSpray',quad,[(seed+.13,.13),(seed+.87,.13),(seed+.87,.87),(seed+.13,.87)])
def torrents():
    m=Kit('FallsSpring')
    m.part='Brocade stream'
    streams(m,DROPS)
    # Pools have no exposed sides. The water occupies a thin shell over
    # the real floor. The centre accretes whitewater at the impact point.
    pools=[(-187.568,-70.41,34.59,-183.496,1.03)]
    for i,(x,y,z,to,w,d) in enumerate(DROPS):
        out=DROPS[i+1][0] if i<2 else x+d+1.174
        pools.append((x+d-1.432,y,to+.049,out+.071,w))
    for j,(lo,y,z,hi,w) in enumerate(pools):
        strip=[]
        for t in arc(0.,1.,14):
            row=[]
            for h in arc(-1.,1.,19):
                r=.68+.414*sin(t*pi)-.188*t
                x=lo+(hi-lo)*t
                if j==0:x-=.937*t*h*h+.186*sin(h*3.)*t
                if j==3:x-=.71*h*h*t+.137*sin(h*7.164)*t
                row.append(V((x,y+w*h*r,z+.027*sin(7.87*t+h*1.712))))
            strip.append(m.ids(row))
        for k,(a,b) in enumerate(each(strip)):
            for l in range(len(a)-1):
                m.face('SilkFall',[a[l],b[l],b[l+1],a[l+1]],
                       [(29.+j+.063+.872*h/(len(a)-1),.04+.93*t/(len(strip)-1))
                        for h,t in ((l,k),(l,k+1),(l+1,k+1),(l+1,k))],True)
    return m

def author():
    yield umbrella()
    for narrow in (True,False):
        yield spray(narrow)
        yield moss(narrow)
    rock=shoulder()
    yield rock
    yield drape(rock)
    yield torrents()
