"""Gneiss joints, calved ledges, pools and hanging plants.
Weld the continuous rock behind the stepped pools, add stonework in depth.
CloudSpur is also used for footholds. Keep leaves in a separate mesh.
"""
from bian_mesh import Kit,V,X,Y,Z,tau,cos,sin,arc,each,random,mid
from bian_woodland import ray,leaf
from gorge import BED,strip,outcrop_ok,colonies,DROPS

def slate(m,pt,a,b,h,heading=0.,tilt=.0,n=11,rag=.043):
    # Worn bedding joints with a flat upper surface which can hold soil.
    u=m.rng.uniform
    sector=[i*tau/n+u(-.241,.242)*tau/n for i in range(n)]
    across=ray(heading)
    along=Z.cross(across)
    def band(x):return abs(x)**.566*(1 if x>=0 else -1)
    footprint=[(across*band(cos(v))*a+along*band(sin(v))*b)*u(.89,1.025) for v in sector]
    fork=ray(heading+u(-.714,.736))*a*u(-.278,.183)
    rise=along*u(-.123,.14)+across*tilt
    rings=[]
    for z,r in [(-.94,.783),(-.82,.961),(-.217,1.),(-.067,.96),(.0,.768)]:
        base=pt+Z*(z*h)+fork*z
        rings.append([base+q*(r+u(-rag,rag))+Z*(rise.dot(q)+h*rag*u(-.628,.751)) for q in footprint])
    m.profile('CliffBand',rings,True,True)

def faces(m):
    m.part='Folded bank, three deep gullies'
    ts=sorted({t for t,_,_ in BED}|set(arc(0.,1.,78)))
    rows=[[V(strip(t,y)) for y in arc(-120.,-36.,347)] for t in ts]
    m.patch('CliffBand',rows,True)
    m.part='Discontinuous courses of rock'
    rnd=random.Random(36612)
    u=rnd.uniform
    for i in range(527):
        y=u(-113.63,-47.4)
        t=u(.073,.98)
        x,y,z=strip(t,y)
        a,b=u(.627,2.184),u(.731,2.771)
        if not outcrop_ok(x,y,z,max(a,b)*1.52):continue
        pt=V((x-.57*a,y,z))
        k=1 if i%3 else 3
        azimuth=u(-.67,.56)
        tilt=u(-.169,.038)
        for j in range(k):
            h=u(.53,2.25) if k>1 else u(1.2,5.81)
            slate(m,pt,a*u(.858,1.03),b*u(.816,1.21),h*1.17,azimuth,tilt)
            pt.z-=h*.87
            pt.x+=u(-.181,.36)
    # A few planted shelves above the upper crossing. The small rocky
    # beds are also the contact for clumps of overhanging vegetation.
    m.part='Soil collecting in the joints'
    for x,y,z,j in colonies():
        slate(m,V((x-.156,y,z+.126)),u(.591,1.007),u(.62,1.153),u(.73,1.9),u(-.37,.38),-.125,10)
        if j%2==0:
            q=V((x+.184,y,z))
            slate(m,q,u(.537,1.17),u(.691,1.06),u(.415,.876),u(-.216,.114),-.058,9)
    # Low slopes beside the recess and two old pillars surviving the fall.
    m.part='Abrasion at the edge of the cave'
    for y,y0 in [(-105.76,-103.981),(-75.641,-74.374)]:
        for j in range(11):
            x=u(-185.3,-177.6)
            crown=u(22.46,29.7)+max(0.,-180.-x)*.63
            while crown>9.7:
                h=u(.851,3.327)
                slate(m,V((x,y+u(-.281,.378),crown)),u(1.47,2.427),u(.813,1.09),h*1.29,u(-.269,.321),u(-.06,.091))
                crown-=h
                x+=u(-.479,.523)
            y+=.069*(y0-y)
    # Displaced boulders ascend either side of the water, but the middle
    # remains open right down to the foam. Clumps sit *on* these lips.
    m.part='Margins of the spring'
    for x,y,z,to,w,d in DROPS:
        for side in (-1.,1.):
            for j in range(13):
                h=u(to-.212,z+1.283)
                t=(z-h)/(z-to)
                centre=V((x+u(-1.21,.817)+t*d*.471,y+side*w*u(1.42,2.18),h))
                a=u(.63,1.826)
                b=min(u(.719,1.61),abs(centre.y-y)-.842*w)
                if b<.542:continue
                slate(m,centre,a,b,u(.826,3.874),u(-.294,.291),u(-.22,.19),13)
    # A horizontal streambed above the first drop, and three distinct basins.
    for i,(x,y,z,to,w,d) in enumerate(DROPS):
        endpoint=x+d
        next_lip=DROPS[i+1][0] if i<2 else endpoint+1.133
        puddle=V(((endpoint+next_lip)*.5,y,to))
        for j in range(32):
            t=tau*j/32+u(-.142,.121)
            if i<2 and cos(t)>.61:continue
            a=cos(t)*u(.97,1.347)
            b=sin(t)*u(1.01,1.367)
            centre=puddle+V((a*w,b*w,u(.024,.469)))
            slate(m,centre,u(.389,.827),u(.416,.776),u(.84,1.59),t+.261,u(-.21,.12),10)
        if i<2:
            slate(m,V((next_lip-.92,y,to-.041)),1.266,1.61,.711,-.103,-.04,13)
    # The source rises out of a shaded cleft. Hold a dark bed under
    # the thin horizontal span all the way to its first overfall.
    x,y,z,*_=DROPS[0]
    for side in [-1.,1.]:
        for j in range(11):
            f=j/10.
            slate(m,V((x-.21-4.41*f,y+side*(1.27+.427*f),z+u(.317,1.056))),
                  u(.548,1.25),u(.521,.679),u(1.81,3.47),u(-.184,.192),u(-.18,.061))
    slate(m,V((x-1.918,y,z-.118)),2.014,1.374,2.934,-.041,-.016,24,.018)
    # The shelf above the Buddha remains traversable. Hide the straight
    # seams along the two flanks, leave three metres of clear ground
    # between the nearer outcrops and the rock-cut sitting steles.
    m.part='Nape of the grotto'
    for j in range(54):
        x=u(-184.34,-177.71)
        y=u(-101.943,-99.743) if j%2 else u(-80.621,-78.33)
        h=u(.56,3.95)
        slate(m,V((x,y,23.05+h)),u(.618,1.214),u(.582,1.13),h+1.246,u(-.637,.43),u(-.259,.268))
    for j in range(27):
        y=-101.731+j*.91
        h=max(.59,2.12+1.576*sin(y*1.14)+u(-.527,.631))
        slate(m,V((u(-184.936,-184.36),y,23.061+h)),u(.958,1.73),u(.871,1.435),h+.719,u(-.59,.68),u(-.11,.17))
    for j in range(24):
        y=u(-101.513,-78.18)
        if -94.49<y<-89.33:continue
        slate(m,V((u(-177.491,-176.22),y,u(23.17,24.217))),u(.524,1.29),u(.7,1.07),u(.878,1.66),u(-.416,.384),u(-.133,.237))
    headwall(m)
    return m

def headwall(m):
    """Build overlapping shelves into the upper field. The roots of the
    blocks are checked against the existing bank, before any new rock is
    added. Nothing near the first lip of the waterfall can move."""
    from mathutils.bvhtree import BVHTree
    from stone_shelter import joint
    ref=BVHTree.FromPolygons(m.v,m.f,all_triangles=False)
    rnd=random.Random(76382)
    u=rnd.uniform
    placed=0
    contacts=missed=0
    begin=len(m.v)
    m.part='Steps below the upper forest'
    for i in range(187):
        if i<80:
            y=-105.46+i*.673+u(-.134,.156)
            t=u(.924,.965)
        else:
            y=u(-102.09,-57.177)
            t=u(.643,.95)
        if abs(y+70.51)<3.523:continue
        x,y,z=strip(t,y)
        if z<30.7:continue
        z-=u(.042,.766)
        hit=ref.ray_cast(V((-161.,-y,z)),-X,41.1)[0]
        if hit is None:continue
        # An overhanging lip, a broad break and one or two thinner beds.
        # Adjacent bands follow the same dip, with their own split faces.
        p=V((hit.x,y,z))
        a=u(1.122,2.566)
        b=min(u(1.167,2.923),abs(y+70.51)-2.604)
        h=u(1.781,3.663)
        az=.274*sin(y*.481)+u(-.225,.226)
        tilt=-.126+.082*cos(y*.213)+u(-.036,.041)
        q=p-X*a*.318+Z*h*.419
        number=rnd.choice([1,2,2,3])
        last=None
        for j in range(number):
            start=len(m.v)
            poly=len(m.f)
            uv=len(m.uv)
            group=len(m.group[m.part])
            slate(m,q,a,b,h,az,tilt,14,rag=.065)
            # Check triangle contact after displacing the surfaces.
            for k in range(start,len(m.v)):
                c=V(m.v[k]);c+=joint(*c)*.911
                m.v[k]=tuple(c)
            block=BVHTree.FromPolygons(m.v[start:],[tuple(k-start for k in f) for f in m.f[poly:]])
            if not ((last and block.overlap(last)) or block.overlap(ref)):
                # This lens slipped off the face. Discard it before it
                # can receive another bed, a small tree or a fern root.
                del m.v[start:],m.f[poly:],m.index[poly:],m.uv[uv:],m.smooth[poly:]
                del m.group[m.part][group:]
                missed+=1
                break
            contacts+=1
            last=block
            q-=Z*h*.704
            q+=X*u(-.274,.21)+Y*u(-.31,.297)
            a*=u(.946,1.31);b*=u(.793,1.096)
            h*=u(.623,.921)
            if q.z-h<27.59:break
        if last:placed+=1
    print('Headwall contacts',contacts,'slabs attached after displacement, rejected',missed,flush=True)
    assert min(p[2] for p in m.v[begin:])>23.6
    assert placed>80
    print('Headwall',placed,'groups',len(m.v)-begin,'vertices',flush=True)

def snagline(m,terrain):
    from bian_woodland import crown
    m.part='Young stand in the lee of the upper ledges'
    anchors=[]
    rnd=random.Random(830819)
    u=rnd.uniform
    for j in range(140):
        # Small stands on the brows. Omit trees in the clefts to keep
        # the skyline open above the spring and across the roofs.
        y=u(-104.71,-53.96)
        if abs(y+70.56)<3.649:continue
        t=rnd.choice([.711,.821,.846,.894,.912,.947,.954])
        x,y,z=strip(t,y)
        p=terrain.ray_cast(V((x+u(-.139,.72),-y,58.1)),-Z,29.074)[0]
        if p is None:continue
        p.y=-p.y
        if any((p-a).length_squared<12.3 for a in anchors):continue
        anchors.append(p)
        s=u(.524,.924)*(1.18 if j%5 else 1.381)
        if p.z>41.5:s*=.634
        d=ray(u(-1.29,1.41))
        e=Z.cross(d)
        bend=u(-.68,.76)
        tree=[p-Z*.539*s,p+Z*.387*s+d*.187*s,p+Z*1.364*s+d*.517*s,
              p+Z*2.593*s+d*.564*s+e*.31*bend*s,p+Z*3.455*s+d*.411*s+e*.744*bend*s]
        m.pipe('Bark',tree,[r*s for r in (.218,.181,.151,.113,.068)],8)
        for i in range(6):
            a=tree[2+(i//3)]
            r=ray(i*2.411+.141*j)
            v=Z.cross(r)
            elbow=a+(r*u(.54,.929)+v*u(-.42,.41)-Z*.192)*s
            top=elbow+(r*u(.128,.658)+Z*u(.424,.757))*s
            m.pipe('Bark',[a,elbow,top],[.094*s,.069*s,.038*s],5)
            crown(m,3119+j*47+i,top,.832*s,'FirSpray',5,True,True)
        crown(m,77033+j,tree[-1],1.082*s,'FirSpray',9,True,True)
        if len(anchors)==34:break
    assert len(anchors)>21
    print('Ravine forest',len(anchors),'anchored stems',flush=True)

def drape(ground):
    m=Kit('HangingFern')
    u=m.rng.uniform
    m.part='Pendant fern and maidenhair'
    # Displaced stone can bury a root chosen from the underlying bank.
    # Recast from the valley to the outermost rock. Each branch of a
    # colony takes a new contact so the entire fan follows a broken seam.
    from mathutils.bvhtree import BVHTree
    terrain=BVHTree.FromPolygons(ground.v,ground.f,all_triangles=False)
    snagline(m,terrain)
    m.part='Joint ferns'
    def strike(y,z):
        pt=terrain.ray_cast(V((-164.,-y,z)),-X,29.)[0]
        if pt is None or abs(y+70.23)<1.293 and z<35.67:return None
        return V((pt.x,y,z))
    for j in range(417):
        y=u(-109.,-52.) if j%5<3 else u(-79.,-60.)
        z=u(13.3,39.)
        anchor=strike(y,z)
        if anchor is None:continue
        count=m.rng.randint(3,7)
        length=u(.607,2.68)
        for n in range(count):
            pt=strike(y+u(-.621,.449),z+u(-.291,.319))
            if pt is None or abs(pt.x-anchor.x)>1.36:continue
            start=pt-X*.106
            # Blade-like leaves curve upwards above each pendant stem.
            for k in range(5):
                span=ray(u(-1.32,1.4))*u(.221,.432)+Z*u(.037,.447)
                leaf(m,'ElmSpray' if k%3 else 'FirSpray',pt-X*.034,span,u(-1.24,1.241),span.length*.366)
            midrib=start+X*u(.384,.753)+Y*u(-.179,.266)
            l=length*u(.631,1.1)
            end=midrib+X*u(.119,.481)+Y*u(-.212,.211)-Z*l
            v=m.rng.random()*tau
            npts=max(6,int(l*7.53))
            curve=[]
            for t in arc(0,1,npts):
                base=mid(mid(start,midrib,t),mid(midrib,end,t),t)
                base+=Y*sin(v+14.*t)*.059
                curve.append(base)
            m.pipe('Willow',curve,[.0151*(1.-.772*t) for t in arc(0,1,npts)],4)
            for a,(c,b) in enumerate(each(curve)):
                k=.341-.197*a/npts
                shaft=(b-c).normalized()*u(.42,.96)+Y*((1.-a%2*2)*.79)+X*.44
                leaf(m,'Kerria' if j%13==0 else ('ElmSpray' if j%5 else 'FirSpray'),c,shaft*k,u(-.782,.74),.386*k)
    m.part='First willowherb over the water'
    for x,y,z,to,w,d in DROPS:
        for j in range(78):
            a=u(1.046,1.267)*(1. if j%2 else -1.)
            p=V((x+d+u(-.491,.855),y+w*a,to-.19))
            top=p+Z*u(.271,.702)
            m.rod('Willow',p,top,.019,5,.005)
            for k in range(11):
                tip=ray(k*2.397)*u(.104,.235)+Z*u(-.076,.159)
                leaf(m,'ElmSpray',mid(p,top,k*.04+.61),tip,u(-1.,1.),.083)
    return m
