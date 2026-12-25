"""Check actual exported faces of the two gallery stairs, quay and reading tower.
Use Local/py from the project. Distances in metres, projected areas in m².
"""
import json
from math import ceil, hypot

import numpy as np

from bank_mitre import bounds, cleaned, signed, split
from forks import ACCESS, STAIRS, RETURN_RAIL_X, landing_deck, loft_edges
from precincts import school_edges
from shelter import KIT, glb
from town import Layout, ROOT


def mesh(name):
    record = json.loads((KIT/'kit.json').read_bytes())[name]
    v, idx = glb(name, record)
    return v[idx.reshape(-1, 3)].astype('f8')


def horizontal(faces, height):
    # The Y reflection in shelter.glb reverses winding.
    t = faces[(np.abs(faces[:, :, 2]-height) < .00015).all(axis=1)]
    return t[np.cross(t[:, 1]-t[:, 0], t[:, 2]-t[:, 0])[:, 2] < -1e-6]


def overlap(faces):
    # Sweep left-to-right, then intersect the actual convex faces. Shared
    # edges and the gap between two floorboards do not contribute area.
    events = []
    for tri in faces:
        p = cleaned([tuple(v[:2]) for v in tri])
        if p:
            events.append((bounds(p), p))
    active = []
    area = 0.
    for (x, y, X, Y), p in sorted(events, key=lambda e:e[0][0]):
        active = [k for k in active if k[0] > x]
        for _, b, t, q in active:
            if b >= Y or y >= t:
                continue
            patch = p
            for u, v in zip(q, q[1:]+q[:1]):
                patch, _ = split(patch, u, v)
                if not patch:
                    break
            area += abs(signed(patch))
        active.append((X, y, Y, p))
    return area


def owners(faces, xy):
    # Sample in the XY plane. Count both triangles on their common seam.
    count = np.zeros(len(xy), dtype=int)
    for tri in faces:
        t = tri[:, :2]
        u = np.roll(t, -1, axis=0)-t
        q = xy[:, None, :]-t
        count += np.all(q[:, :, 1]*u[:, 0]-q[:, :, 0]*u[:, 1] <= 1e-9, axis=1)
    return count


def rail(faces, a, b, height, half_depth):
    a, b = np.array(a), np.array(b)
    d = b-a
    run = hypot(*d[:2])
    slope = d[:2]*d[2]/run**2
    # Beam depth is perpendicular to the slope, not world Z.
    top = height+half_depth*np.linalg.norm(d)/run
    t = faces[(faces[:, :, :2].max(1) >= np.minimum(a[:2], b[:2])-.12).all(1)
              & (faces[:, :, :2].min(1) <= np.maximum(a[:2], b[:2])+.12).all(1)]
    dz = t[:, :, 2]-a[2]-(t[:, :, :2]-a[:2])@slope
    t = t[(np.abs(dz-top) < .00012).all(1)]
    stations = a+np.linspace(.01, .99, ceil(run/.035))[:, None]*d
    if not np.all(owners(t, stations[:, :2])):
        raise ValueError(f'Missing or displaced rail between {a} and {b}')
    return len(stations)


def joinery_signature():
    """Hash the material, position and winding of every triangle outside the two
    seats. Include triangles straddling a boundary. Vertex ordering in the
    export can change when boards are added.
    """
    import hashlib
    from west_scatter import surfaces
    digest = hashlib.sha256()
    seen = 0
    for mat, vertices, indices in surfaces('ManeGallery'):
        t = vertices[indices]
        near = np.zeros(len(t), dtype=bool)
        # Independent fixed limits. Neither roof, court nor either flight
        # outside the last newel is part of this surface repair.
        for lo,hi in [((92.20,133.91,3.80),(94.21,136.97,5.36)),
                      ((114.79,155.03,3.80),(116.80,158.09,5.36))]:
            near |= ((t >= lo) & (t <= hi)).all(axis=(1, 2))
        rest = t[~near].astype('<f4')
        seen += len(rest)
        if not len(rest):
            continue
        digest.update(mat.encode('utf8')+b'\0')
        root = np.lexsort((rest[:,:,2], rest[:,:,1], rest[:,:,0]))[:,0]
        ordered = rest[np.arange(len(rest))[:,None], (root[:,None]+np.arange(3))%3]
        token = np.ascontiguousarray(ordered).reshape(len(rest),9).view('V36').reshape(-1)
        digest.update(np.sort(token).tobytes())
    return seen, digest.hexdigest()


def check():
    stage = json.loads((ROOT/'Design/layout.json').read_bytes())
    if stage['boxes'] != json.loads(json.dumps(Layout().boxes)):
        raise ValueError('Rebuild and verify the current collision plan')
    instances = json.loads((ROOT/'Design/city.json').read_bytes())['objects']
    lion, wharf, school = 'ManeGallery', 'SailBridges', 'TerraceWays'
    for key in (lion, wharf, school, 'QuayBlocks', 'PuntWalk'):
        places = [r for r in instances if r['mesh'] == key]
        if len(places) != 1 or any(places[0]['p']) or any(places[0][a] for a in ('yaw','pitch','roll')) or places[0]['scale'] != [1]*3:
            raise ValueError('Expected original world-space instance for '+key)
    deck = mesh(lion)
    loft = mesh(wharf)
    court = mesh(school)
    top = horizontal(deck, 4.1)
    # Ignore the thin moss trim sitting on top of the pavers.
    from west_scatter import surfaces
    surface = np.concatenate([p[i].astype('f8') for mat,p,i in surfaces('PuntWalk')
                              if mat in ('Grey', 'Stone')])
    if min(len(top),len(surface))<100:
        raise ValueError('Missing treads or paving')
    checks = {'gallery': overlap(top), 'returns': overlap(horizontal(deck, 4.972)),
              'paving': overlap(surface),
              'loft': overlap(horizontal(loft, 3.6895)),
              'coping': overlap(horizontal(mesh('QuayBlocks'), .0355))}
    print('Double surface area', {k:round(float(v), 7) for k, v in checks.items()})
    if any(v > .0001 for v in checks.values()):
        raise ValueError('Multiple upper faces at the same height')
    tested = 0
    for i, (a, b) in enumerate(STAIRS):
        lo, hi, rim, far = landing_deck(i)
        rows = np.arange(rim+.012, far-.012, .012)
        grid = np.array([(x,y) for y in rows for x in (lo+.008,(lo+hi)/2.,hi-.008)])
        hit = owners(top, grid).reshape(-1,3) > 0
        if hit.mean() < .97 or not (hit[1:] | hit[:-1]).all():
            raise ValueError('Open seam in '+str(b))
        s = 1-2*i
        joint = (RETURN_RAIL_X[i]+s*.058,b[1]+s*1.11,4.1)
        cap = (b[0],b[1]+s*1.07,4.1)
        tested += rail(deck, joint, cap, .84, .032)
        tested += rail(deck, (a[0],a[1]+s*1.07,.02), cap, .832, .032)
    for a,b in ACCESS:
        for y in (-.86,.86):
            tested += rail(loft, (a[0],a[1]+y,a[2]), (b[0],b[1]+y,b[2]), .832, .032)
    for a,b in loft_edges():
        tested += rail(loft, a, b, .832, .032)
    for a,b in school_edges():
        tested += rail(court, a, b, .94, .053)
    print('Rail samples', tested, 'boxes', len(stage['boxes']))


if __name__ == '__main__':
    check()
