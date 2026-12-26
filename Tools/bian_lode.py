"""The ragged clerestory, exposed rock and milky clefts above the moon river.
The upper window faces the white pagoda across the cut in the west hills.
"""
from bian_dusk import *
from shadow_lane import NOOK,lodges
from math import radians
from pale_yards import PORTS,lengths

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
        if p[1]==q[1]==63.:
            # The rear seam is faced on the far side by the undertakers.
            # The old buttress extended almost a metre past each cut.
            for a,b in lengths(q[0],p[0],PORTS):
                lining(m,(b,63.,BED-1.78),(a,63.,BED-1.78),15.91,15.91,1.31)
                m.box('CliffBand',((a+b)/2,63.3,BED+6.12),(b-a+.19,.58,16.01))
            for j,(a,b) in enumerate(PORTS):
                z=(BED if j else NOOK)+4.605
                m.box('CliffBand',((a+b)*.5,62.95,(z-11.28)*.5),(b-a+.39,1.033,-11.28-z))
                lining(m,(b,62.44,z),(a,62.44,z),-11.28-z,-11.28-z,.588)
            continue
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
    # The secondary cracks at either end reveal backlit water. No light
    # sheet, opaque plane or uncut soil lies between the bridge and tower.
    m.box('BreathLight',(-220.,46.21,-11.279),(24.,36.45,.123))
    m.box('BreathLight',(-220.,-7.31,-11.279),(24.,10.23,.123))
    def lip(x,y):
        # Crescent of light seen end-on from all three bridges.
        shape=.49+.357*cos(.207*(y-3.6))+.17*sin(.493*y)
        width=.49+5.603*shape+.616*sin(y*2.473+.691)
        core=-219.85+2.196*sin(1.32+y*.134)+.926*cos(.417*y)
        edge=abs(x-core)-width
        return max(edge,min(y+3.,28.31-y))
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
    from moon_well import trim
    trim(m)
    return set_pivot(m,(-225,26.,-12.5))

def ravine():
    """A continuous interior with a buried heel, a daylight rim folded
    back over the hillside and sloping ribs veined like weathered tufa."""
    from moon_well import rim,contact
    from foothill import earth
    m=Kit('DuskRavine')
    u=m.rng.uniform
    m.part='Raincut'
    n=216
    def fan(i):return tau*i/n
    top=[contact(fan(i))for i in range(n)]
    def surface(i,t,h=0.):
        k=i%n
        a=fan(k)
        z=-13.885+(top[k]+13.885)*t
        v=V((*rim(a,z),z))
        salt=.263*cos(19*a+z*.253)+.193*sin(z*.836+31*a)+.095*sin(62*a+z*.337)
        return v+ray(a)*(h-.618+salt)
    rows=[]
    # Each row has a single UV path. The overlap at the foot folds under
    # the ceiling and passes the actual cut, including its widest facets.
    for j in range(51):
        t=j/50.
        row=[]
        for i in range(n):
            k=t+u(-.0041,.0041) if 0<j<50 else t
            h=u(-.142,.163)
            if not j:h=2.48
            if j==1:h=.17
            row.append(surface(i,k,h))
        rows.append(row+[row[0]])
    for h,grade in [(-.29,.649),(.071,.533),(.853,.118),(2.31,-1.76)]:
        row=[]
        for i in range(n):
            p=surface(i,1,h)+ray(fan(i))*.686
            p.z=max(earth(p.x,p.y)+grade,top[i]+grade-.15) if h<.1 else earth(p.x,p.y)+grade
            p.z+=u(-.142,.142)
            row.append(p)
        rows.append(row+[row[0]])
    m.patch('CliffBand',rows,False,True)
    m.part='Bedding'
    # Groups climb along the same seam. Asymmetric fragments catch
    # light from above and break up the projected straight cuts.
    for j in range(152):
        i=m.rng.randrange(n)
        a=fan(i)
        d=ray(a)
        f=Z.cross(d)
        foot=u(.0,.85)
        length=u(.1,.52)
        end=min(1.015,foot+length)
        r=u(.29,1.541)
        long=u(1.,2.23)*r
        pitch=u(-.838,.837)
        rings=[]
        for t,w in [(0,.18),(.173,.587),(.466,.982),(.695,1.),(.823,.968),(1.,.16)]:
            centre=surface(i,foot+(end-foot)*t,.704)+f*((t-.42)*pitch)+Z*(r*.11)
            ring=[]
            for k in range(7):
                angle=tau*k/7.+.36
                v=centre+w*u(.716,1.216)*(d*r*cos(angle)+f*long*sin(angle))
                ring.append(v+Z*(w*u(-.331,.354)))
            rings.append(ring)
        m.profile('CliffBand' if j%3 else 'MossySpur',rings,True,False)
    m.part='Lower lip'
    for i in range(n):
        if i%3==2:continue
        p=surface(i,.021,u(-.367,.266))+Z*.896
        tooth(m,p,u(.516,1.384),u(.71,2.65),'MossySpur' if i%3 else 'CliffBand')
    return set_pivot(m,(-211.,9.,-2.))

def pavilion():
    """The small lodges are fixed into the cliff, above the public lanes.
    The open rail, timber knee braces and lit frames read from both banks.
    """
    from bian_twilight import join,slit
    m=Kit('DuskPavilion')
    m.part='Crows nest'
    m.box('OldLacquer',(0,0,-.29),(4.78,7.91,.461))
    m.box('Elm',(.04,0,0),(4.77,7.98,.118))
    for z,h,k in [(-.061,.16,'Vermilion'),(-.236,.091,'Burnished'),(-.431,.166,'OldLacquer')]:
        m.box(k,(2.421,0,z),(.157,8.032,h))
    for i in range(4):
        y=(i-1.5)*2.448
        m.box('Timber',(-.293,y,-.638),(5.69,.323,.309))
        m.beam('Oak',(-1.84,y,-3.216),(2.05,y,-.662),.249,.29)
        m.beam('Timber',(.792,y,-.63),(-.71,y,-2.472),.166)
        m.box('Vermilion',(2.578,y,-.635),(.161,.36,.326))
        for x in [-1.97,2.054]:
            join(m,x,y,3.48,r=.131)
            brackets(m,x,y,2.871,1 if x>0 else -1,.846,False)
        m.box('Vermilion',(.056,y,3.411),(5.019,.178,.237))
        hanging(m,2.551,y,3.31,.619 if i in (0,3) else .476,'WickRed')
    m.box('Charred',(-1.278,0,1.783),(2.256,7.851,3.52))
    for i in range(3):
        y=(i-1)*2.448
        slit(m,-.061,y,1.733,2.398,2.659,'HoneySilk' if i!=1 else 'FlameSilk',repeat=7)
        drape(m,(2.442,y-1.219,3.31),(2.442,y+1.219,3.31),.336,.162,turn=i+.41,fold=.23)
    for s in (-1,1):
        m.box('OldLacquer',(1.12,3.79*s,2.313),(1.893,.136,1.971))
        m.box('HoneySilk',(1.13,3.885*s,2.136),(1.83,.08,1.452))
        for j in range(8):
            m.box('Elm',(.23+j*.252,3.957*s,2.136),(.075,.079,1.553))
        railing(m,(-.013,3.889*s,.05),(2.22,3.889*s,.05),n=2)
    railing(m,(2.281,-3.879,.048),(2.281,3.879,.048),n=7)
    for z,h,dye in [(2.951,.136,'Timber'),(3.137,.102,'Burnished'),(3.491,.237,'OldLacquer')]:
        m.box(dye,(2.194,0,z),(.146,7.936,h))
    roof(m,3.59,9.929,6.066,1.463,.471,rich=False)
    return m

def basin():
    # A receiver under the thin stream bed and below the flagged paving.
    # The flanks rise into the cave walls. It is not a second walk surface.
    m=Kit('DuskBed')
    m.part='Black mud'
    u=m.rng.uniform
    field=[]
    for x in arc(-49.,49.,28):
        row=[]
        for y in arc(-52.,52.,31):
            h=.263*cos(x*1.41-y*.73)+.15*sin(y*.77)+u(-.146,.31)
            row.append(V((x,y,h)))
        field.append(row)
    m.patch('CliffBand',field,False,True)
    return m

def spring():
    from bian_scarp import streams
    m=Kit('DuskSpring')
    streams(m,[(0.,0.,0.,-22.396,1.318,3.68)])
    return m

def rays():
    # A fan of shafts seen in silhouette. Cross sections widen as they
    # descend. The near and far ends vanish before touching the roof or
    # the deck, and each sheet fades when viewed along its plane.
    m=Kit('DuskShaft')
    m.part='Overcast'
    u=m.rng.uniform
    for j in range(11):
        top=V((u(-3.961,4.715),u(-4.336,5.194),u(8.2,13.1)))
        low=top+V((-14.213+u(-1.7,.31),2.631+u(-.42,1.12),-31.41+u(-1.6,.82)))
        w=3.528 if j==0 else u(.567,2.31)
        d=(low-top).normalized()
        a=d.cross(ray(-.32+u(-.735,.542))).normalized()
        b=d.cross(a).normalized()
        for r in (a,b):
            ix=m.ids([top-r*w,top+r*w,low+r*(w*1.61),low-r*(w*1.61)])
            m.face('ShaftLight',ix,[(j+.004,.001),(j+.996,.001),(j+.996,.999),(j+.004,.999)])
    return m

def hanging_street():
    # This is the high, inaccessible part of the setting. Fit its feet
    # against the actual spandrels. The player's crossing is much lower.
    m=Kit('DuskLodges')
    u=m.rng.uniform
    def span(p,q,wide,steps,landing=False):
        p=V(p);q=V(q)
        d=(q-p).normalized()
        side=Z.cross(d).normalized()
        angle=atan2(d.y,d.x)
        for s in [-1.,1.]:
            off=side*(s*wide*.41)
            m.beam('Charred',p+off-Z*.241,q+off-Z*.241,.187,.293)
            for dh,key,wide0 in [(.953,'Burnished',.041),(.903,'Vermilion',.082),(.394,'OldLacquer',.079)]:
                m.beam(key,p+off+Z*dh,q+off+Z*dh,wide0)
        n=max(1,round((q-p).length/1.12))
        for j in range(n+1):
            v=p.lerp(q,j/n)
            for s in [-1.,1.]:
                o=v+side*(s*wide*.41)
                m.rod('Vermilion',o-Z*.425,o+Z*.986,.069,8)
                m.melon('Burnished',o+Z*.999,.089,.088,.114,6,4)
            if j%2==0:
                m.beam('Timber',v-side*wide*.657-Z*.392,v+side*wide*.657-Z*.392,.167)
                m.beam('Elm',v+side*wide*.432-Z*.398,v-side*2.277-Z*2.411,.13)
                if landing:hanging(m,*(v+side*wide*.627-Z*.421),.459,'WickRed')
                elif 0<j<n:
                    m.beam('Charred',v-side*2.21-Z*2.306,v-side*4.611-Z*3.482,.216)
                    if j%4==2:hanging(m,*(v+side*wide*.537-Z*.421),.563,'WickRed')
        length=(q-p).xy.length/steps
        for j in range(steps):
            r=p.lerp(q,(j+.5)/steps)
            m.box('Elm',r-Z*.073,(length+.018,wide,.154),degrees(angle))
    m.part='Turnpike'
    span((-201.63,4.43,-10.437),(-201.63,16.934,-10.437),1.166,43,True)
    span((-201.39,21.85,-10.447),(-208.31,22.941,-8.086),1.172,22)
    span((-213.44,22.79,-8.096),(-225.021,20.692,-4.081),1.21,38)
    m.part='Festival'
    def chain(a,b,sag,n):
        a=V(a);b=V(b)
        def point(t):
            return a.lerp(b,t)-Z*(4*sag*t*(1.-t))
        m.pipe('Cord',[point(t)for t in arc(0.,1.,n*3)],.031,5)
        for j in range(1,n):
            p=point(j/n)
            r=.158+.067*cos(2.421*j)
            m.rod('OldLacquer',p,p-Z*.23,.023,6)
            p-=Z*.309
            m.melon('WickRed' if j%4!=1 else 'Amber',p,r,r,r*1.327,12,9)
            for s in (-1,1):m.rod('OldLacquer',p+Z*s*(r+.006),p+Z*s*(r+.047),r*.637,8)
            m.rod('GoldCord',p-Z*r,p-Z*(r+.323),.027,6,.038)
    chain((-201.37,4.813,-7.19),(-201.57,17.081,-7.622),1.252,15)
    chain((-201.,22.378,-7.645),(-208.71,22.11,-4.776),1.251,8)
    chain((-213.,21.83,-4.785),(-224.7,19.8,-1.443),1.614,13)
    drape(m,(-201.32,4.84,-7.315),(-201.63,16.792,-7.686),1.991,.347,turn=.71,fold=.48)
    # Buttresses on the inner edge. Vary both courses and sill widths.
    m.part='Footing'
    for x,y,z,a,s in lodges():
        r=ray(radians(a));f=Z.cross(r)
        base=V((x,y,z))
        for h,b,d in [(.541,.682,.6),(1.24,.823,1.),(2.09,1.043,1.24),(3.39,1.684,1.56)]:
            for j in range(-3,4):
                p=base+s*(f*(j*1.167)+r*(.376-.432*h+u(-.313,.132))-Z*h)
                length=3.26+u(-.17,.13)
                block(m,'MossySpur' if (j+3)%3 else 'CliffBand',p,length*s,1.198*s,(b+.16)*s,.096*s,radians(a))
        if z>-6.:continue
        for j in (-1,0,1):
            p=base+f*j*3.273*s+r*.816
            m.rod('Timber',p-Z*.339,p-Z*3.233,.176*s,9)
            m.beam('Charred',p-Z*2.37,p+r*1.377-Z*.562,.181)
    return set_pivot(m,(-209.,8.,-8.66))

def author():
    yield hanging_street()
    yield pavilion()
    yield basin()
    yield spring()
    yield rays()
    yield ravine()
    yield cave()
    yield rift()
    for j in range(3):yield cluster(j)
    yield ledge()
