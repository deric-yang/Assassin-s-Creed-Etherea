"""Check on-stage listening positions against authored geometry, in metres.

Movement hulls miss decorative posts, water troughs, curtains and thin screens.
Intersect the placed GLBs before taking the in-engine pictures. The probe spans
two avatar footprints, the active listener's face, chest, and the conversation
camera's full lateral drift. It ignores animated people, FX and time-varying
deformation; transparent triangles count as solid. Keep a visual review.
"""
import argparse
import csv
from collections import defaultdict, Counter
import json
from pathlib import Path
from math import sin, cos, radians
import numpy as np
import trimesh
from scipy.spatial import cKDTree

from loft_lens import ROOT, RayMeshIntersector
from shelter import Layout, EFFECTS, pose, glb

UP = np.array([0.,0.,1.])


def read(name):
    return json.loads((ROOT/name).read_text(encoding='utf-8-sig'))


def readings():
    for t in read("Content/River/Data/Reeds.json")["tales"]:
        for p in t['points']:
            yield t['id']+'_'+p['id'], p['at'], 'person'
    yield 'Exchange', [117.28,-65.27,0.,90.,1.48], 'person'
    for p in read("Content/River/Data/Parcels.json")['caches']:
        yield 'Find_'+p['item'], p['stop'], 'box' if p['chest'] else 'gift'


def station(at):
    x,y,z,theta,span = at[:5]
    f = np.array([cos(radians(theta)),sin(radians(theta)),0.])
    r = np.cross(UP,f)
    a = np.array([x,y,z],float)
    return a, f, r, a+f*span


def local_tree(centres, reach=3.1):
    """Gather nearby faces only. Use full visible geometry, not simple proxies."""
    kit = read('SourceAssets/Architecture/kit.json')
    batches=defaultdict(list)
    for record in read('Design/city.json')['objects']:
        if record['mesh'] not in EFFECTS:
            batches[record['mesh']].append(pose(**record))
    for p in Layout().boxes:
        if p['dress']:
            batches['_slab'].append(pose(scale=p['size'], **p))
    # RiverPlaybills.cpp adds shallow relief and silk over two of those
    # walls. Bound all the variations including lamps, returned slips,
    # beads and ties, not just the initial state of the two notices.
    for at, yaw in [((35.42, -88.67, 1.48), 0.), ((53.47, -24.17, 1.48), 90.)]:
        batches['_slab'].append(pose(at, yaw, scale=(4.60, .06, 1.40)))
    centres=np.asarray(centres)
    parts,names,cutoffs=[],[],[]
    count=0
    box=trimesh.creation.box()
    for asset,blocks in batches.items():
        slab=asset=='_slab'
        lo,hi=([-0.5]*3,[0.5]*3) if slab else (kit[asset]['min'],kit[asset]['max'])
        lo,hi=np.array(lo),np.array(hi)
        transforms=np.frombuffer(b''.join(blocks),dtype='f4').reshape(-1,4,4).transpose(0,2,1)
        R=transforms[:,:3,:3]
        shift=transforms[:,:3,3]
        origin=R@((lo+hi)*.5)+shift
        radius=np.abs(R)@((hi-lo)*.5)
        close=np.all(abs(origin[:,None,:]-centres)<=radius[:,None,:]+reach,axis=2)
        if not close.any():continue
        v,idx=(np.asarray(box.vertices),np.asarray(box.faces)) if slab else glb(asset,kit[asset])
        idx=idx.reshape(-1,3)
        for i in np.flatnonzero(close.any(1)):
            verts=v@R[i].T+shift[i]
            # A triangle may cross the volume even if all vertices are outside.
            # Compare its actual bounding box to the local listener volume.
            nearby=centres[close[i]]
            if len(idx)>90000 or len(nearby)>1:
                tri=verts[idx]
                low=tri.min(1)
                high=tri.max(1)
                del tri
                mid=(low+high)*.5
                width=(high-low).max(1)*.5
                dist,_=cKDTree(nearby).query(mid,p=np.inf)
                subset=idx[dist<=width+reach]
                if not len(subset):continue
                ids,faces=np.unique(subset.ravel(),return_inverse=True)
                part=trimesh.Trimesh(vertices=verts[ids],faces=faces.reshape(-1,3),process=False)
            else:
                part=trimesh.Trimesh(vertices=verts,faces=idx,process=False)
            parts.append(part)
            count+=len(part.faces)
            cutoffs.append(count)
            names.append(asset)
    tree=RayMeshIntersector(trimesh.util.concatenate(parts))
    print(len(parts), 'neighbouring objects,', count, 'triangles')
    return tree,np.array(cutoffs),names


def hits(scene,p,q):
    tree,cutoffs,names=scene
    p,q=map(np.asarray,(p,q))
    delta=q-p
    length=np.linalg.norm(delta,axis=1)
    selected=np.flatnonzero(length>.0001)
    if not len(selected):return
    xyz,ids,tri=tree.intersects_location(p[selected],delta[selected]/length[selected,None],multiple_hits=False)
    ids=selected[ids]
    for k in np.flatnonzero(np.linalg.norm(xyz-p[ids],axis=1)<length[ids]-.0001):
        yield ids[k],names[cutoffs.searchsorted(tri[k],side='right')],xyz[k]

def profile(s,role):
    a,f,r,b=station(s)
    person=role=='person'
    for target,name in [(a,'arrival'),(b,'speaker')][:2 if person else 1]:
        for z in (.17,.49,.81,1.14,1.45,1.63):
            # Check the column occupied by the body, then the two arms.
            width=.23 if .8<z<1.4 else .13
            for side in (-1,0,1):
                loc=target+UP*z+side*width*r
                yield name,loc-.18*f,loc+.18*f
            centre=target+UP*z
            yield name,centre-width*r,centre+width*r
        yield name,target+UP*.08,target+UP*1.76
    # Prospective eye volume for the smallest and tallest adult casting.
    # Use the rendered eye trace for final judgement and seated postures.
    for scale,drift in ((.863,-.02),(1.,0.),(1.035,.02)):
        eye=(b-1.26*f*scale+r*(.635*scale+drift)+UP*(1.58*scale+.1) if person else
             a+f*.16+r*(.78+drift)+UP*1.03)
        levels=[('face',z) for z in (1.33,1.46,1.54,1.61,1.69,1.75)]
        levels+=[('hands',z) for z in (.94,1.10,1.20)]
        if not person:
            levels=[('find',s[5]+(.30 if role=='box' else .37))]
        for name,z in levels:
            width=.24 if name=='hands' else .126
            for dx in (-width,-width*.5,0.,width*.5,width):
                yield name,eye,b+UP*z+r*dx


def audit(scene, places, brief=False):
    starts,ends,keys=[],[],[]
    for who,at,role in places:
        for region,a,b in profile(at,role):
            starts.append(a);ends.append(b);keys.append((who,region))
    problems=defaultdict(list)
    heights={who:s[2] for who,s,_ in places}
    low=0
    for i,asset,xyz in hits(scene,starts,ends):
        # The puppet is hidden in marsh grass. Grass brushing the boots
        # is intentional; keep any hit at the camera or above ankle level.
        if asset=='FenGrass' and keys[i][1]=='arrival' and xyz[2]-heights[keys[i][0]]<.225:
            low+=1
            continue
        problems[keys[i]].append((asset,xyz))
    if not brief:
        for (name,region),pairs in sorted(problems.items()):
            print(name,region,dict(Counter(p[0] for p in pairs)),np.round(pairs[0][1],3))
        print(len(places),'stands,',len(starts),'probes,',len(problems),'blocked regions,',low,'contacts with low grass')
    return problems


# Fixed guest footprints from RiverPilgrims.cpp. The traveller's mark may
# face slightly off-axis, so use the person's own position. Last value is
# the height of the ray origin, measured from the floor.
RESIDENTS = {
    'Lecturer': (-72., -131.37, 1.25, 1.53),
    'Poem': (-78.1, -124.816, 1.25, 1.47),
    'Page': (-65.9, -124.816, 1.25, 1.47),
    'Reader': (-89.45, -132.13, 1.25, 1.56),
    'Fisherman': (-109.63, -52.49, 3., 1.55),
    'Mother': (-112.87, -42.71, 3., 1.49),
    'Bride': (-124.17, -61.62, 3., 1.53),
    'Sister': (-117.83, -89.45, 9.2, 1.59),
    'Mender': (14.33, 188.21, .18, 1.49),
    'Minnow': (25.67, 157.34, .137, 1.22),
    'Reaper': (-18.26, -181.62, 0., 1.57),
}


def seats(neighbours=False):
    names={'Exchange'}
    for tale in read("Content/River/Data/Reeds.json")["tales"]:
        for page in tale['scenes']:
            for a in tale['people']:
                post=page['moves'].get(a['id'],a['id'])
                names.add('_'.join([tale['id'],a['id'],post]))
    if neighbours:
        names.update('Guest_'+label for label in RESIDENTS)
    return names


def sitting(scene,folder):
    """Use projected animated eye locations and the camera that rendered the frame."""
    with (folder/'Sittings.csv').open('r',newline='',encoding='utf-8-sig') as f:
        rows=list(csv.DictReader(f))
    report=json.loads((folder/'report.json').read_text(encoding='utf-8-sig'))
    names={r['shot'] for r in rows}
    if (not report['pass'] or report['null_rhi'] or report['resets'] or report['centres']!=len(rows)
        or report['sittings']!=len(names) or names!=seats('Neighbours' in folder.name) or report['case']!=folder.name):
        raise ValueError('Need a complete rendered portrait inspection')
    for name in names:
        if not (folder/(name+'.png')).exists():raise FileNotFoundError(name)
    table=np.array([[float(row[k]) for k in (
        'eye_x','eye_y','eye_z','x','y','z','front_x','front_y','front_z','screen_x','screen_y'
    )] for row in rows])
    if not np.isfinite(table).all():raise ValueError('Invalid camera sample')
    print('views',len(names),'frames',len(rows),'pupils',table[:,9:].min(0),table[:,9:].max(0))
    eye,face,normal=table[:,:3],table[:,3:6],table[:,6:9]
    side=np.cross(UP,normal)
    side/=np.linalg.norm(side,axis=1)[:,None]
    up=np.cross(normal,side)
    # 25 points cover the facial features, with 5 additional shoulder rays.
    grid=np.concatenate([face+side*dx+up*dz for dx in np.linspace(-.092,.092,5)
                         for dz in (-.24,-.115,-.065,-.015,.045,.085)])
    blocked=Counter()
    for i,asset,_ in hits(scene,np.tile(eye,(30,1)),grid):
        blocked[(rows[i%len(rows)]['shot'],asset)]+=1
    print(len(grid),'destination rays,',sum(blocked.values()),'obstructed',blocked.most_common(8))
    return bool(blocked)


def approaches(folder, centres):
    """Test the shoulder, the move in and the return before accepting a portrait.

    The head sample measures clearance from the centre of the hood. Separate
    images cover the actual silhouette of the shoulder, sword and other people.
    """
    report = json.loads((folder/'report.json').read_text(encoding='utf-8-sig'))
    if (not report['pass'] or report['null_rhi'] or report['resets'] or
            report['case'] != folder.name or not report.get('approach_samples')):
        raise ValueError('Need a full, rendered SittingsArrivals run')
    data = (ROOT/'QA'/f'play_{folder.name}.log').read_bytes()
    codec = 'utf-16' if data.startswith((b'\xff\xfe', b'\xfe\xff')) else 'utf-8-sig'
    lines = data.decode(codec, errors='replace').splitlines()
    rows = [line.split('BIAN approach ', 1)[1].split() for line in lines if 'BIAN approach ' in line]
    if len(rows) != report['approach_samples'] or any(len(row) != 13 for row in rows):
        raise ValueError('Missing or malformed approach samples')
    hilt = [line.split('BIAN sight ', 1)[1].split() for line in lines if 'BIAN sight ' in line]
    if (len(hilt) != len(rows) or
            any(len(val) != 4 or val[:3] != row[:3] for val, row in zip(hilt, rows))):
        raise ValueError('Missing or mismatched travel sword checks')
    clearance = np.array([float(item[-1]) for item in hilt])
    if not np.isfinite(clearance).all() or clearance.max() >= 999.:
        raise ValueError('Invalid projection of travel sword')
    metrics = np.array([list(map(float, row[2:])) for row in rows])
    if not np.isfinite(metrics).all():
        raise ValueError('Invalid projection of speaker')
    groups = defaultdict(list)
    for (name, phase, *_), values in zip(rows, metrics):
        groups[name, phase].append(values)
    stops = seats('Neighbours' in folder.name)
    expected = {(name, phase) for name in stops for phase in ('Before', 'Enter', 'Leave')}
    if set(groups) != expected:
        raise ValueError('Incomplete transitions: ' + str(set(groups) ^ expected))
    for (name, phase), series in groups.items():
        t = np.array(series)
        if (len(t) < 3 or np.any(np.diff(t[:,0]) <= 0.) or
                np.count_nonzero(t[:,4]) != 1 or t[:,4].sum() != 1.):
            raise ValueError(f'Incomplete approach capture: {name} {phase}')
        if not (folder/f'{name}_{phase}.png').is_file():
            raise FileNotFoundError(f'Missing {name} {phase} screenshot')
    a = metrics[:,5:8]*.01
    b = metrics[:,8:11]*.01
    # Bound the full ray, including the first metre behind the player.
    # A nearby site must enclose both ends in its search box.
    tree = cKDTree(centres)
    midpoints = (a+b)*.5
    _, ids = tree.query(midpoints, p=np.inf)
    radius = max(abs(a-tree.data[ids]).max(), abs(b-tree.data[ids]).max())
    if radius > 7.:
        raise ValueError('Distant camera or wrong stop')
    return rows, metrics, a, b, clearance, max(3.1, radius+.1)


def motion_limits(names, metrics):
    """Measure only consecutive frames within a single shot.

    The gaps between phases contain deliberate holds and test teleports.
    Use the recorded time differences, not an assumed rendering rate.
    """
    together = np.flatnonzero(np.array(names[1:]) == names[:-1])
    if not len(together):
        raise ValueError('No adjacent frames')
    dt = np.diff(metrics[:,0])[together]
    if (dt <= 0.).any() or (dt > .085).any():
        raise ValueError('Invalid sample interval')
    def speed(cols):
        return np.linalg.norm(np.diff(metrics[:,cols], axis=0)[together], axis=1) / dt
    travel = speed(slice(5,8))
    motion = speed(slice(1,3))
    fast = (travel > 800.) | (motion > 2.5)
    print(len(together), 'consecutive samples, peak cm/s', round(travel.max(), 2),
          'at', names[together[travel.argmax()]], 'peak normalised pupil travel/s',
          round(motion.max(), 3), 'at', names[together[motion.argmax()]])
    print('abrupt', int(fast.sum()), Counter(names[i] for i in together[fast]).most_common(8))
    return fast.any()


def check_approaches(scene, record):
    rows, metrics, starts, faces, clearance, _ = record
    names = ['/'.join(row[:2]) for row in rows]
    views = set(names)
    bad = (metrics[:,1:3] <= 0.).any(1) | (metrics[:,1:3] >= 1.).any(1)
    cropped = (metrics[:,2] < .16) | (metrics[:,2] > .84)
    near = metrics[:,3] < 15.
    blocked = Counter((names[i], model) for i, model, _ in hits(scene, starts, faces))
    print(len(views), 'approach phases,', len(names), 'samples, nearest hood centre cm',
          metrics[:,3].min(), 'at', names[int(metrics[:,3].argmin())])
    print('nearest sword envelope cm',clearance.min(),'at',names[int(clearance.argmin())])
    sudden = motion_limits(names, metrics)
    for title, rows_in_error in [('off screen', bad), ('headroom', cropped),
                                 ('near hood', near), ('near sword', clearance < 3.)]:
        print(title, int(np.count_nonzero(rows_in_error)),
              Counter(names[i] for i in np.flatnonzero(rows_in_error)).most_common(8))
    print('scenery hits', sum(blocked.values()), blocked.most_common(10))
    return bool(bad.any() or cropped.any() or sudden or near.any() or
                (clearance < 3.).any() or blocked)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('tags',nargs='*')
    parser.add_argument('--frames',type=Path,help='Full editor check folder containing Sittings.csv')
    parser.add_argument('--arrivals', action='store_true',
                        help='Also check the moving eye rays in a SittingsArrivals run')
    args=parser.parse_args()
    if args.arrivals and not args.frames:parser.error('Use --frames with --arrivals')
    if args.tags and args.frames:parser.error('Full city required to check all portraits')
    places=[p for p in readings() if not args.tags or p[0] in args.tags]
    if not places:parser.error('No listeners')
    centres=[p[1][:3] for p in places]
    if args.frames and 'Neighbours' in args.frames.name:
        centres.extend(pos[:3] for pos in RESIDENTS.values())
    transitions=approaches(args.frames, centres) if args.arrivals else None
    scene=local_tree(centres, transitions[-1] if transitions else 3.1)
    bad=bool(audit(scene,places))
    if args.frames:bad=sitting(scene,args.frames) or bad
    if transitions:bad=check_approaches(scene,transitions) or bad
    if bad:raise SystemExit(1)
