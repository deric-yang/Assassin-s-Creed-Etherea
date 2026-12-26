"""Survey the built stair treads, landings, bridges and lower floors in the western hills.

This runs in the production Python, independently of Blender. Each sampled
surface comes from a built GLB in metres. A stair centre is not enough:
the soil can cover a corner even when the centre is a full step above it.
"""
import argparse
from collections import Counter
from math import cos, radians, sin, atan2, degrees
from pathlib import Path
import json
import numpy as np

from foothill import terraces_for_display
from west_scatter import surfaces, ROOT, planting_id

PLAN = ROOT / 'Design/Terraces/Western.json'
SIZE = (330, 538)


def terrain():
    name, p, f = next(surfaces('OrchardRidge',survey=True))
    assert name == 'Laurel' and len(p) == np.prod(SIZE)
    p = p.astype('f8').reshape(*SIZE, 3)
    assert np.allclose(p[:, :, 0], p[:, :1, 0]) and np.allclose(p[:, :, 1], p[:1, :, 1])
    return p, f.astype('i8').reshape(SIZE[0]-1, SIZE[1]-1, 2, 3)


def houses():
    town = json.loads((ROOT/'Design/city.json').read_bytes())['objects']
    from terrace_copse import footprint
    plots = [footprint(o) for o in town if o['folder'] == 'Horizon/High town']
    for i, (x, y, z, w, d, k, s, turn, h) in enumerate(terraces_for_display()):
        if not k.endswith('Court'):
            continue
        found = [o for o in plots if np.linalg.norm(np.array(o['p']) - [x,y,z]) < .0005]
        if not found:
            continue
        assert len(found) == 1 and found[0]['mesh'] == k
        assert abs(found[0]['yaw']-turn) < .001 and abs(found[0]['scale'][0]-s) < .0001
        a = radians(turn)
        yield i, np.array([x,y,z]), np.array([[cos(a),sin(a)],[-sin(a),cos(a)]]), s


def planks():
    """Find both triangles of each horizontal upper face, ignoring vertical post caps."""
    for key, p, f in surfaces('ScreeCourt'):
        if key not in ('Oak','Elm','BeddedStone','Timber','Stone','Gritstone'):
            continue
        tri = p[f].astype('f8')
        flat = tri[np.ptp(tri[:, :, 2], axis=1) < 1e-5]
        # Axis conversion in surfaces() reverses the winding.
        n = np.cross(flat[:, 1]-flat[:, 0], flat[:, 2]-flat[:, 0])[:, 2]
        t = flat[n < -.07]
        edge = np.roll(t, -1, axis=1) - t
        sizes = np.linalg.norm(edge, axis=2)
        order = np.argsort(sizes)
        lengths = np.sort(sizes)
        w, l, diag = lengths.T
        valid = (l > .6) & (w > .145) & (abs(diag**2 - w**2 - l**2) < .0005)
        ids = np.arange(len(t))
        mid = t[ids,order[:,2]] + .5*edge[ids,order[:,2]]
        vec = edge[ids,order[:,0]] / w[:,None]
        done = set()
        for j in ids[valid]:
            box = (*np.round(mid[j], 4), round(w[j], 4), round(l[j], 4))
            if box in done:
                continue
            done.add(box)
            along = vec[j,:2]
            axes = np.array([along, [-along[1],along[0]]])
            yield key, mid[j], axes, np.array([w[j],l[j]]) * .5


def catalogue():
    estate = list(houses())
    assert len(estate) == 35
    for key, p, axes, half in planks():
        role = None
        plot = -1
        if key == 'Gritstone' and .15 < half[0] < .25 and .92 < half[1] < 1.65:
            for i, origin, local, s in estate:
                u, v = local @ (p-origin)[:2] / s
                if 5.2 < u < 6.6 and abs(v) < .007 and abs(local[0] @ axes[0]) > .999:
                    plot = i
                    role = 'front'
                    axes = local
                    break
        if not role:
            if key == 'Stone' and half[0] > 4.4:
                # Keep the bank behind the house. Only the front walk and
                # the step down to the stair must be graded here.
                plot,origin,local,s = min(estate,key=lambda a: np.linalg.norm(a[1]-p))
                assert np.linalg.norm((p-origin)[:2] - .43*s*local[0]) < .002
                role = 'shelf'
                axes = local
                p[:2] = origin[:2]+s*4.65*local[0]
                half = np.array([.66,1.63])*s
            elif key in ('Elm','Oak') and half[1] > 1.28 and min(abs(half[1]/half[0]-2.558/u) for u in (.339,.1695))<.01: role = 'landing'
            elif key in ('Timber','Elm') and abs(half[1]-.661)<.0003: role = 'span'
            elif key in ('BeddedStone','Gritstone') and abs(half[1]-.642)<.0003 and half[0]>.11: role = 'side'
            else: continue
        yield role, plot, p, axes, half

def edge_cut(poly, axis, bound, toward):
    if not poly:
        return []
    keep = []
    a = poly[-1]
    u = (a[axis]-bound)*toward
    for b in poly:
        v = (b[axis]-bound)*toward
        if (u<0) != (v<0):
            keep.append(a+(b-a)*(u/(u-v)))
        if v >= 0:
            keep.append(b)
        a, u = b, v
    return keep


def constraints(grid, tris, work):
    """Clip each soil triangle to the walking rectangle and keep the barycentrics.

    A linear height difference attains its maximum at a clipped polygon
    vertex. Include intersections between edges, even on the last step.
    """
    radial = tris.ndim == 2
    x, y = -grid[:,0,0], grid[0,:,1]
    pts = grid.reshape(-1,3)
    if radial:
        lower = pts[tris,:2].min(1)
        upper = pts[tris,:2].max(1)
    out = []
    for role, plot, centre, axes, half in work:
        # Stay inside the cut stone and timbers, including the nosings.
        reach = half - .018
        delta = reach @ abs(axes)
        if radial:
            idx = tris[((lower<=centre[:2]+delta)&(upper>=centre[:2]-delta)).all(1)]
            if not len(idx):continue
        else:
            ix = np.searchsorted(x,-centre[0]+np.array([-1,1])*delta[0])
            iy = np.searchsorted(y,centre[1]+np.array([-1,1])*delta[1])
            idx = tris[ix[0]-1:ix[1],iy[0]-1:iy[1]].reshape(-1,3)
        uv = (pts[idx,:2]-centre[:2]) @ axes.T
        nearby = ((uv.min(1)<=reach) & (uv.max(1)>=-reach)).all(1)
        patch = []
        for tri, corners in zip(idx[nearby],uv[nearby]):
            rect = list(np.column_stack((corners,np.eye(3))))
            for j,r in enumerate(reach):
                rect = edge_cut(edge_cut(rect,j,r,-1.),j,-r,1.)
            for vertex in rect:
                patch.append((tri,vertex[2:]))
        if radial and not patch:continue
        assert patch, (plot,role,centre)
        ids, coefficients = map(np.asarray,zip(*patch))
        out.append((role,plot,centre[2],ids,coefficients))
    return out


def check_works(land, check, detail=False):
    z = land[:,:,2].ravel()
    over = []
    for role,plot,floor,idx,w in check:
        over.append((role,plot,round(float(np.max((z[idx]*w).sum(1))-floor),5)))
    for role in sorted(set(t[0] for t in over)):
        group = [t for t in over if t[0]==role]
        bad = [t for t in group if t[2] > .001]
        print(role,len(group),'covered',len(bad),'highest',max(t[2] for t in group),
              'plots' if role in ('front','shelf') else '',
              sorted(set(t[1]for t in bad)) if detail else '')
    return over

def shave(terrain_grid, test, room=.081):
    """Remove soil only. Leave the original rock and every bridge bearing fixed.

    At a buried polygon vertex, lower its three supporting samples in
    proportion to the weight each carries. Enforce a small smooth shoulder
    to avoid sawtooth cuts. No modification can increase another height.
    """
    points = terrain_grid.copy()
    base = terrain_grid[:,:,2].flatten()
    z = base.copy()
    for role, plot, floor, idx, w in test:
        depth = (z[idx]*w).sum(axis=1) - floor + room
        if depth.max() <= 0:
            continue
        for j in np.argsort(-depth):
            if depth[j] <= 0:
                break
            d = np.dot(z[idx[j]], w[j])-floor+room
            if d>0:
                z[idx[j]]-=d*w[j]/np.dot(w[j],w[j])
    from scipy.ndimage import gaussian_filter
    delta = (base-z).reshape(terrain_grid.shape[:2])
    for _ in range(3 if delta.shape == SIZE else 1):
        delta = np.maximum(delta,gaussian_filter(delta,.86))
    delta[delta<.008] = 0.
    delta = np.ceil(delta*1000.)*.001
    points[:,:,2] -= delta
    return points
SKIRT = (23,1089)
OFFSET = np.array([31.,0.,-.30])


def skirt():
    key,p,f = next(surfaces('Headwaters',survey=True))
    assert key=='Laurel'
    n = np.prod(SKIRT)
    v = p[:n].astype('f8') + OFFSET
    tri = f[:22*1088*2].astype('i8')
    assert np.max(tri)==n-1
    return v.reshape(*SKIRT,3), tri.reshape(22,1088,2,3)


def generated_tris(shape):
    # The exporter can choose the opposite diagonal on a modified cell.
    # Fit both diagonals, then check only the actual exported triangles.
    i,j = shape
    a = (np.arange(i-1)[:,None]*j + np.arange(j-1))
    sq = a[:,:,None] + np.array([0,1,j+1,j])
    return sq[:,:,[ [0,1,2],[0,2,3],[0,1,3],[1,2,3] ]]


def layer(grid, faces, work):
    """Use only the western sector. The second hill follows a radial grid."""
    pts = grid.reshape(-1,3)
    x,y,z = pts.T
    inside = (x<-129)&(x>-270)&(y<188)&(y>-187)&(z>-.5)
    tri = faces.reshape(-1,3)
    return constraints(grid,tri[inside[tri].any(1)],work)

class Bearing:
    """Find the higher of the two cut banks underneath each stone shoe."""

    def __init__(self,*layers):
        from scipy.spatial import cKDTree
        faces=[]
        for p,f in layers:
            west=p.reshape(-1,3)
            ids=f.reshape(-1,3)
            use=(west[:,0] < -125.)&(west[:,0] > -275.)&(abs(west[:,1])<190.)
            faces.append(west[ids[use[ids].any(1)]])
        self.tri=np.concatenate(faces)
        centres=self.tri[:,:,:2].mean(1)
        self.reach=np.linalg.norm(self.tri[:,:,:2]-centres[:,None,:],axis=2).max()+.002
        self.tree=cKDTree(centres)

    def height(self,x,y):
        a,b,c=self.tri[self.tree.query_ball_point([x,y],self.reach)].transpose(1,0,2)
        def cross(s,t):return s[:,0]*t[:,1]-s[:,1]*t[:,0]
        p=np.array([x,y])-a[:,:2]
        den=cross(b-a,c-a)
        with np.errstate(invalid='ignore',divide='ignore'):
            u=cross(p,c-a)/den
            v=cross(b-a,p)/den
            good=(u>=-1e-6)&(v>=-1e-6)&(u+v<=1.000001)
            assert np.any(good)
            return ((1-u-v)*a[:,2]+u*b[:,2]+v*c[:,2])[good].max()


def masonry(g, work):
    """Dress both sides of the front flights and fill the newly exposed seams."""
    seats = []
    def block(point, axes, width, length, breadth, extra):
        # Stone shoes tuck under a tread. The outer courses are the cheek.
        for edge in (-1,1):
            c = point[:2] + axes[1]*edge*width
            z = point[2] + extra
            # Bury the foot at the lower of the four corners.
            corners = [c+a*axes[0]*length*.5+b*axes[1]*breadth*.5
                       for a in (-1,1) for b in (-1,1)]
            bottom = min(g.height(*q) for q in corners) - .105
            bottom = min(bottom,z-.183)
            if z-bottom>2.61:
                # Leave tall decks to the original timber posts.
                bottom = z-.364
            angle = degrees(atan2(axes[0,1],axes[0,0]))
            seats.append([round(float(u),5) for u in
                          (*c,bottom,z,angle,length,breadth)])
    for role,_,p,axes,(width,span) in work:
        if role == 'front':
            # A little overlap under the nosing, a fine joint between neighbours.
            block(p, axes, span+.076, 2*width*.817, .238, .057)
    # Stone plinths under every raised timber shoe of the existing bridge.
    pads = []
    for name, v, idx in surfaces('ScreeCourt'):
        if name!='Gritstone':
            continue
        tri = v[idx].astype('f8')
        flat = tri[np.ptp(tri[:,:,2],axis=1)<.00001]
        # Piers are built with a .16 m base. Infer the centre of each
        # horizontal octagon from its ring. Triangulation is not ordered.
        from scipy.spatial import cKDTree
        cloud = np.unique(flat.reshape(-1,3).round(5),axis=0)
        tree = cKDTree(cloud)
        for i,p in enumerate(cloud):
            near = tree.query_ball_point(p,.322)
            ids = [j for j in near if abs(cloud[j,2]-p[2])<.00003]
            if min(ids)!=i or len(ids)!=8:
                continue
            ring = cloud[ids,:2]
            x,y = ring.mean(0)
            if np.max(abs(np.linalg.norm(ring-[x,y],axis=1)-.16))>.00005:
                continue
            z = p[2]
            ground = g.height(x,y)
            if z>ground-.075:
                pads.append([round(float(k),5) for k in (x,y,ground-.24,z+.052)])
    return sorted(seats), sorted(pads)

def describe(grid,cut,offset):
    lower = (grid[:,:,2]-cut[:,:,2]).ravel()
    # Record the actual undressed height so a future regeneration on
    # different terrain fails closed rather than carving the wrong house.
    indices = np.flatnonzero(lower>.001)
    return [[int(i), round(float(grid.reshape(-1,3)[i,2]-offset),5), round(float(lower[i]),3)]
            for i in indices]


def review(grids, work, verbose=False):
    tests=[]
    for n,(p,f) in enumerate(grids):
        inspect = constraints if n==0 else layer
        test = inspect(p,f,work)
        tests.extend(check_works(p,test,verbose))
    touched = {k for role,k,d in tests if d>.001 and role=='front'}
    print('Houses with soil over the front stairs',len(touched))
    return tests


def make(grids,work):
    from west_scatter import CATALOGUE
    cut=[]
    for (p,f),shape,fit in zip(grids,(SIZE,SKIRT),(constraints,layer)):
        profile=fit(p,generated_tris(shape),work)
        cut.append((shave(p,profile),f))
    assert all(d<-.04 for _,_,d in review(cut,work))
    curb,pads=masonry(Bearing(*cut),work)
    assert len(curb)==350
    return dict(stairs=CATALOGUE['ScreeCourt']['sha256'],planting=planting_id(),
                OrchardRidge=describe(grids[0][0],cut[0][0],0.),
                Headwaters=describe(grids[1][0],cut[1][0],-.30),
                curb=curb,pads=pads)


def check_bank():
    """Check the separate walkable contact mesh in game/world coordinates."""
    from dyke_ground import bank_faces
    world = np.asarray(list(bank_faces()))
    key, points, faces = next(surfaces('FenContact'))
    assert key == 'Gritstone'
    exported = points[faces[:, [0, 2, 1]]]
    assert world.shape == exported.shape
    error = np.minimum.reduce([abs(world - np.roll(exported,k,axis=1)).max(axis=(1,2))
                               for k in range(3)]).max()
    print('Shoreline collision',len(world),'triangles, maximum discrepancy',round(error*1000,5),'mm')
    assert error < .00002, 'Rebuild FenContact after exporting both hills'


def check_caps(plan):
    from scipy.spatial import cKDTree
    stone = next(p for material,p,_ in surfaces('OrchardRidge') if material == 'Gritstone')
    tree = cKDTree(stone)
    assert len(plan['curb']) == 350
    for x,y,low,top,angle,a,b in plan['curb']:
        # Every top ring has a pair of 18 mm corners on all four sides.
        co, si = cos(radians(angle)), sin(radians(angle))
        for i in (-1,1):
            for j in (-1,1):
                for wear in (.018,0.):
                    u = i*(a*.5-.015-wear)
                    v = j*(b*.5-.015-.018+wear)
                    assert tree.query((x+co*u-si*v,y+si*u+co*v,top))[0] < .0001
    print('Located',len(plan['curb']),'stair cheek caps in the exported mesh')


def stair_view(flight,axes,scale):
    target = np.mean(flight,axis=0)
    eye = target.copy()
    # The two short court aprons have a cliff or the next house directly
    # behind the usual camera position. Keep the lens on the near side.
    close = any(np.linalg.norm(target[:2]-p)<.3 for p in ((-181.59,46.07),(-201.02,-152.78)))
    eye[:2] += (1.634 if close else 2.08)*scale*axes[0]
    if np.linalg.norm(target[:2]-(-201.02,-152.78))<.3:
        eye[:2] += (-.37,.56)  # through the gap in the cypresses
    # Look over the upper rail where the last step rises toward the lens.
    grade = np.dot((flight[:,:2]-target[:2])@axes[0],flight[:,2]-target[2])
    eye[2] += (3.54 if grade>0 else 2.83)*scale
    return eye, target


def overhead(work):
    """Measure overhead clearance separately from solid soil underneath.
    Exclude the intentional overlap of each riser with the step behind it.
    Only test vegetation and rocks on the spans and landings with handrails.
    """
    from loft_lens import RayMeshIntersector, rays
    import trimesh
    floor=[]
    raised=[]
    def sample(p,axes,u,v,eye=None):
        at=p.copy()
        at[:2]+=u*axes[0]+v*axes[1]
        at[2]+=.009 if eye is None else .028
        floor.append(at)
        raised.append(at+[0.,0.,1.84] if eye is None else eye)

    stairs=[]
    for parcel,_,axes,s in houses():
        flight=np.array([p for role,n,p,_,_ in work if role=='front' and n==parcel])
        eye,_=stair_view(flight,axes,s)
        for step in flight:
            stairs.append((step,axes,s,eye))
            for u in (-.055,0.,.055):
                for v in (-.87,-.74,-.375,0.,.375,.74,.87):
                    sample(step,axes,u*s,v*s)
    front=len(floor)
    for step,axes,s,eye in stairs:
        for v in (-.91,0.,.91):
            sample(step,axes,0.,v*s,eye)
    views=len(floor)
    for role,_,p,axes,half in work:
        if role not in ('landing','span','side'):continue
        for u in (-.4,0.,.4):
            for v in (-.65,-.35,0.,.35,.65):
                sample(p,axes,half[0]*u,half[1]*v)
    floor,raised=map(np.asarray,(floor,raised))
    assert (front,views-front,len(floor)-views)==(3675,525,11025)
    overlap={'Stone','Oak','Timber','Elm','Charred','Gritstone','BeddedStone'}
    for asset in ('OrchardRidge','ScreeCourt','Headwaters'):
        for mat,p,t in surfaces(asset):
            if asset=='Headwaters':
                if mat not in ('Laurel','Moss'):continue
                p=p+[31.,0.,-.30]
            n=views if asset=='ScreeCourt' and mat in overlap else len(floor)
            low=np.minimum(raised[:n],floor[:n]).min(axis=0)-.01
            high=np.maximum(raised[:n],floor[:n]).max(axis=0)+.01
            tri=p[t]
            keep=((tri.min(axis=1)<high)&(tri.max(axis=1)>low)).all(axis=1)
            if not keep.any(): continue
            tree=RayMeshIntersector(trimesh.Trimesh(p,t[keep],process=False))
            hit=rays(raised[:n],floor[:n],tree)
            assert not len(hit),(asset,mat,len(hit),hit[:3],floor[hit[:3]])
    print('Clear: front',front,'sight lines',views-front,'verge',len(floor)-views)


def verify(grids,work):
    from west_scatter import CATALOGUE
    plan=json.loads(PLAN.read_bytes())
    assert plan['stairs']==CATALOGUE['ScreeCourt']['sha256'] and plan['planting']==planting_id()
    for (p,f),key,offset in zip(grids,('OrchardRidge','Headwaters'),(0.,-.30)):
        ids=set()
        for index,old,cut in plan[key]:
            assert index not in ids and 0<cut<=4.5
            ids.add(index)
            z=p.reshape(-1,3)[index,2]-offset
            assert abs(z-old+cut)<.0001, (key,index,z,old-cut)
    check_caps(plan)
    check_bank()
    overhead(work)
    assert all(d<-.04 for _,_,d in review(grids,work))
    assert not masonry(Bearing(*grids),work)[1], 'Inspect the bridge supports'
    # The cuts for the entrance stair and the shaft destroy the rectangular
    # vertex order. Repeat contact checks against the actual installed
    # meshes, rejecting the distant sectors before the footprint clip.
    cut=[]
    for name,offset in [('OrchardRidge',0.),('Headwaters',OFFSET)]:
        label,v,c=next(surfaces(name))
        assert label=='Laurel'
        p=(v.astype('f8')+offset).reshape((-1,1,3))
        near=(p[:,0,0]<-121.)&(p[:,0,0]>-278.)&(abs(p[:,0,1])<189.)&(p[:,0,2]>-.7)
        tri=c[near[c].any(1)].astype('i8')
        cut.append((p,tri))
        spans=constraints(p,tri,work)
        if name=='OrchardRidge':assert len(spans)==len(work)
        assert all(d<-.04 for _,_,d in check_works(p,spans))
        print('After quarrying',name,len(spans),'covered treads, shelves and ramps')
    assert not masonry(Bearing(*cut),work)[1], 'Inspect cut near an abutment'


def roads(path):
    """Walk the two playable paths at the north and south ends of the bank."""
    from rural_paths import footpaths
    assert path.name == 'Walk.txt' and not path.exists()
    path.parent.mkdir(parents=True, exist_ok=True)
    lanes = footpaths()
    walk = []
    steps = 0
    for name in ('Mulberry','EchoRoad'):
        lane = [point for point in lanes[name] if point[0] < -82]
        assert len(lane)>=12 and lane[-1][0]<-150
        def xyz(p):
            return ' '.join(f'{x:.3f}' for x in p)
        walk += [f'place - {xyz(lane[0])} 180 -11', f'wait {name}Start .7']
        for leg, stations in (('Out',lane[1:]),('Back',lane[-2::-1])):
            for j, p in enumerate(stations):
                label = f'{name}{leg}{j:02d}' if j%3==0 or j==len(stations)-1 else '-'
                walk.append(f'go {label} {xyz(p)} .46 .32 12')
                steps += 1
            walk.append('wait - .46')
    walk += [f'crossings - {steps}','wait - .55']
    with path.open('x',encoding='utf8',newline='') as f:
        f.write('\n'.join(walk)+'\n')
    print('Road inspection',path,steps,'walked marks')


def inspection(path, estate):
    """Reproduce the nearby roof and hillside views and see every flight in isolation."""
    prior = ROOT / 'Design/Boatwalk/Borders.txt'
    assert path.name == 'Walk.txt' and not path.exists()
    path.parent.mkdir(exist_ok=True,parents=True)
    views = prior.read_text(encoding='utf-8').splitlines()
    for parcel, origin, axes, scale in houses():
        flight = [p for role,n,p,_,_ in estate if role == 'front' and n == parcel]
        assert len(flight) == 5
        eye,target=stair_view(np.asarray(flight),axes,scale)
        view = ' '.join(f'{x:.4f}' for x in (*eye,*target))
        views.append(f'view Steps{parcel:02d} {view} 62 .63')
    views.append('wait - .65')
    with path.open('x', encoding='utf8', newline='') as f:
        f.write('\n'.join(views)+'\n')
    print('Inspection',path, sum(s.startswith('view ') for s in views), 'views')


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Run without -O for geometry checks')
    parser=argparse.ArgumentParser(description=__doc__)
    mode=parser.add_mutually_exclusive_group()
    mode.add_argument('--plan', action='store_true',help='Record cuts from the ungraded source once')
    mode.add_argument('--verify',action='store_true',help='Measure the two exported hills again')
    mode.add_argument('--views',type=Path,metavar='Walk.txt',help='Make the combined inspection list for a Dawn probe')
    mode.add_argument('--roads',type=Path,metavar='Walk.txt',help='Check both approach roads for a Dawn probe')
    options=parser.parse_args()
    if options.roads:
        roads(options.roads)
        raise SystemExit
    estate=list(catalogue())
    assert Counter(w[0] for w in estate)==dict(front=175,landing=160,span=435,side=140,shelf=35)
    layers=[terrain(),skirt()]
    if options.views:
        inspection(options.views,estate)
    elif options.verify:
        verify(layers,estate)
    elif options.plan:
        assert not PLAN.exists()
        prior=review(layers,estate)
        assert max(x[2] for x in prior)>1.
        plan=make(layers,estate)
        PLAN.parent.mkdir(parents=True,exist_ok=True)
        with PLAN.open('x',encoding='utf8',newline='') as fh:
            fh.write(json.dumps(plan,separators=(',',':')).replace('],[','],\n[')+'\n')
        print('Saved',PLAN)
    else:
        review(layers,estate,True)
