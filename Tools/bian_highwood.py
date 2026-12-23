"""Hills seen across the gorges. Foreground anchors and distant silhouettes."""
from bian_mesh import *
from bian_garden import ray


def soften(rows,tier):
    # Average in *both* horizontal axes. End columns coincide at angle 2 pi.
    # The two inner ridgelines and all playable ground keep their heights.
    import numpy as np
    if tier<2:return
    n=np.asarray(rows,dtype=float)
    h=n[:,:-1,2].copy()
    for j in range(2):
        a=(np.roll(h,-1,axis=1)+2.*h+np.roll(h,1,axis=1))*.25
        a[1:-1,:]=.13*a[2:,:]+.74*a[1:-1,:]+.13*a[:-2,:]
        h[1:-1,:]=a[1:-1,:]
    # Warped bedding: narrow sunlit seams with small hollows above them.
    x,y=n[:,:-1,0],n[:,:-1,1]
    k=np.clip((h-12.)*.065,0.,1.)
    p=x*.08+y*.055
    r=np.cos(p+.3*np.sin(.24*x)+.63*np.sin(.106*y))
    h+=k*(1.77*np.sin(.24*h+p*.46+.81*r)+.96*np.tanh(3.3*np.cos(.27*h+p*.62+r)))
    n[:,:-1,2]=h
    n[:,-1,:]=n[:,0,:]
    for j,row in enumerate(rows):
        for i,pt in enumerate(row):
            pt.xyz=V(n[j,i])
    assert all((r[0]-r[-1]).length<.001 for r in rows)


def canopy(m,rows,tier):
    # Steep hollows do not hold soil. Put stands above their small
    # shoulders. Trees at the skyline are only a few pixels high. Each
    # clump gets a variable upper contour and flared feet inside the bank.
    if tier<2:return
    m.part='Woods in mist'
    rng=random.Random(92417+tier)
    u=rng.uniform
    period=len(rows[0])-1
    count=0
    for i in range(0,period,7):
        if rng.random()>.519+.217*cos(i*.0413)+.177*sin(i*.133):continue
        top=max(range(3,len(rows)-3),key=lambda t:rows[t][i].z)
        j0=top-rng.choice((0,0,0,0,1,1,2,3))
        for t in range(rng.randint(14,22)):
            a=(i+t//2+rng.randint(-1,1))%period
            b=max(1,min(len(rows)-2,j0+rng.randint(-1,1)))
            p=rows[b][a]
            if p.z<49. or p.z<.84*rows[top][i].z:continue
            def delta(q):return abs((q-p).normalized().z)
            if min(delta(rows[b-1][a]),delta(rows[b+1][a]))>.85:continue
            if min(delta(rows[b][a-1]),delta(rows[b][a+1]))>.87:continue
            h=u(1.331,2.628)*(1.-.32*knot((p.z-74.)*.018))
            r=h*u(.338,.569)
            direction=ray(u(1.44,2.128))
            leaning=direction*h*u(.03,.236)
            spread=[ray((j+u(-.326,.326))*tau/5)*r*u(.657,1.259) for j in range(5)]
            layers=[]
            for level,k in [(-.674,.241),(.264,1.177),(.477,.593),(.651,.912),(.997,.183)]:
                layers.append([p+(Z*h+leaning)*(level+u(-.116,.148))+d*k for d in spread])
            m.profile('Ink',layers,True,True)
            count+=1
    print('Distant crowns',tier,count,flush=True)


def far_dip(m):
    """Low saddle beyond the carved outer meadows. Its ends disappear
    within the middle ranges, leaving the river defile open."""
    from mathutils.noise import noise
    m.part='Saddles above the lower range'
    rows=[[] for j in range(21)]
    for a in arc(0.,tau,1284):
        d=ray(a)
        outside=knot((abs(d.x)-.398)/.21)
        spine=368.+11.73*cos(6.72*d.x+3.149*d.y)+6.12*sin(20.53*d.x-19.11*d.y)
        area=.637+.23*cos(8.71*d.x-4.1*d.y)+.104*sin(11.3*d.x+23.774*d.y)
        for j,row in enumerate(rows):
            t=j*.05
            r=spine+(t-.5)*76.
            # Even its innermost edge lies beyond the signed paths.
            assert r>311.
            v=d*r
            q=noise((v.x*.032,v.y*.032,14.75),noise_basis='PERLIN_NEW')
            u=noise((v.x*.139,v.y*.139,2.73+q),noise_basis='PERLIN_NEW')
            z=-7.21+outside*(sin(t*pi)**1.589*(area*43.2+16.4*q+3.39*u))
            row.append(v+Z*z)
    m.patch('Laurel',rows,True,True)


def ledges(m):
    """The shrine on the last shelf. Rock feet are required to touch the
    mesh. Shrubs and pine leaders in turn use the final stone profile."""
    from mathutils.bvhtree import BVHTree
    from bian_ravine import slate
    from bian_woodland import crown,leaf
    from stone_shelter import joint
    from foothill import plots
    rng=random.Random(539903)
    u=rng.uniform
    # Restrict queries to these two shelves while keeping the exact vertex
    # layout of the field, including the small interpolated slopes.
    def ground_mesh():
        cells=[f for f in m.f if -245.<m.v[f[0]][0]<-192. and 51.<m.v[f[0]][1]<140.]
        idx=sorted({i for f in cells for i in f})
        local={v:i for i,v in enumerate(idx)}
        return BVHTree.FromPolygons([m.v[i] for i in idx],[tuple(local[v] for v in f) for f in cells])
    def cast(mesh,x,y):
        p=mesh.ray_cast(V((x,-y,86.)),-Z,86.)[0]
        if p is not None:p.y*=-1.
        return p
    fixed=ground_mesh()
    cap=0
    m.part='Rain beds'
    for n,(x,y,h,_,__,key,s) in enumerate(plots[:2]):
        for i in range(142):
            if i<74:
                # Beside the stone balustrade, toward the river.
                a=x+u(9.91,16.91) if n==0 else x+u(7.447,12.165)
                b=y+u(-13.,11.143)
            else:
                a=x+u(-3.,13.41)
                b=y+u(8.368 if n else 10.912,14.96)*(-1. if i%4==0 else 1.)
            p=cast(fixed,a,b)
            if p is None or p.z<h-12.4:continue
            rise=u(.169,.643) if i%3 else u(.693,1.418)
            r=u(.521,1.486) if n else u(.837,2.164)
            start=len(m.v)
            poly=len(m.f)
            off=len(m.uv)
            group=len(m.group[m.part])
            slate(m,p+Z*rise,r,r*u(.518,1.359),rise+u(.946,2.09),u(-.72,.72),u(-.254,-.06),12,.077)
            for k in range(start,len(m.v)):
                v=V(m.v[k])
                m.v[k]=tuple(v+joint(*v)*.574)
            block=BVHTree.FromPolygons(m.v[start:],[tuple(k-start for k in f) for f in m.f[poly:]])
            if block.overlap(fixed):
                cap+=1
            else:
                del m.v[start:],m.f[poly:],m.index[poly:],m.uv[off:],m.smooth[poly:]
                del m.group[m.part][group:]
    assert cap>210,cap
    terrain=ground_mesh()
    print('Court boulders in contact',cap,flush=True)
    m.part='Wind on the brow'
    rooted=0
    for n,(x,y,h,_,__,key,s) in enumerate(plots[:2]):
        for j in range(18):
            a=x+u(9.52 if n else 12.121,13.885 if n else 17.187)
            b=y+u(-15.48,12.153)
            if abs(b-y)<4.29 and n:continue
            p=cast(terrain,a,b)
            if p is None or p.z<h-13.:continue
            height=u(1.371,3.237) if n else u(2.579,5.842)
            angle=u(-pi*.573,pi*.574)
            d=ray(angle)
            shift=Z.cross(d)*u(-.147,.147)*height
            end=p+d*height*.472+Z*height
            trunk=[p-Z*.617,p+Z*.073,p+(d*.311+Z*.377)*height+shift,p+(d*.393+Z*.631)*height,end]
            r=height*.053
            m.pipe('Bark',trunk,[r,r*.89,r*.831,r*.627,r*.166],7)
            for i in range(6):
                v=ray(i*2.408-.81)
                start=trunk[2+i//3]
                e=start+height*(v*u(.164,.361)+Z*u(.084,.267))
                mid=start.lerp(e,.676)-Z*.247
                m.pipe('Bark',[start,mid,e],[r*.475,r*.262,r*.091],5)
                crown(m,5567+n*121+j*6+i,e,height*.228,'FirSpray',6,True,True)
            crown(m,48321+j,end,height*.321,'FirSpray',11,True,True)
            rooted+=1
    herbs=0
    m.part='Wild flowers under the eaves'
    for j in range(1087):
        a=u(-209.66,-198.86)
        b=u(-126.,-93.41)
        if u(-1.,1.)>.157+.391*sin(.791*a-.839*b)+.418*cos(.367*a+.544*b):continue
        p=cast(terrain,a,b)
        if p is None or p.z<27.91:continue
        r=u(.183,.439)
        d=ray(u(0,tau))
        for i in range(rng.randint(6,12)):
            az=d*.279+ray(2.41*i+.76*sin(j))*.77
            v=(az+Z*u(.186,1.263))*r
            leaf(m,'ElmSpray' if j%6 else 'Kerria',p-Z*.034,v,u(-1.31,1.11),v.length*.431)
        herbs+=1
    print('Court pine and herb roots',rooted,herbs,flush=True)
