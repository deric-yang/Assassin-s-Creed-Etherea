"""Check nonblocking court planting against the actual kit (authoring tree).
Local dependencies are the same as shelter.py. The cooked game does not
read GLBs. Root and triangle measurements are at rest, in metres.
"""
from collections import Counter
from functools import lru_cache
from itertools import combinations
import json
import math
import re

import numpy as np

from placement import ROOT
from shelter import glb, KIT, pose
from ward_roofs import FRONT, SIDE, SETS


def rows(path):
    for line in path.read_text(encoding='utf-8').splitlines():
        match = re.fullmatch(r'\s*\{([^,]+),([^,]+),TEXT\("(\w+)"\),([^}]+)\},', line)
        if not match:
            raise ValueError(line)
        x0, y0, key, transform = match.groups()
        x, y, angle, sx, sy, sz, radius = map(float, transform.split(','))
        assert min(sx, sy, sz, radius) > 0
        yield (float(x0), float(y0)), dict(mesh=key, p=(x, y, 0), yaw=angle,
                                           scale=(sx, sy, sz), radius=radius)


from noodle_lane import PLOTS


def gaps(tree, q, cells, buildings):
    # A triangle has to be entirely on the clear side of at least one
    # oriented edge. All tests against pitched roofs use XY only.
    reach = float(np.linalg.norm(q[:, :2] - tree['p'][:2], axis=1).max())
    for item in buildings:
        x, y = item['p'][:2]
        if item['mesh'] in PLOTS:
            d,w=PLOTS[item['mesh']][2:4]
            a,b=d*.5+.075,w*.5+.075
        else:
            a, b = FRONT*item['scale'][0], SIDE*item['scale'][1]
        if math.dist(tree['p'][:2], (x, y)) > reach + math.hypot(a, b) + 2:
            continue
        turn = math.radians(item['yaw'])
        u, v = math.cos(turn), math.sin(turn)
        frame = np.array([[u, -v], [v, u]])
        local = (q[:, :2] - [x, y]) @ frame
        triangles = local[cells]
        dist = np.maximum(triangles.min(axis=1), -triangles.max(axis=1)) - [a, b]
        margin = float(dist.max(axis=1).min())
        collar = abs((np.array(tree['p'][:2]) - [x, y]) @ frame) - [a, b]
        yield margin, float(collar.max() - tree['radius'] - .07), item['mesh']


def measure(things, plantings, catalog):
    @lru_cache(None)
    def mesh(key):
        points, indices = glb(key, catalog[key])
        return points, indices.reshape(-1, 3)

    def geometry(o):
        model, cells = mesh(o['mesh'])
        frame = np.frombuffer(pose(**o), '<f4').reshape(4, 4)
        return model @ frame[:3, :3] + frame[3, :3], cells

    kitchens = [o for o in things if o['mesh'] in PLOTS]
    assert Counter(o['mesh'] for o in kitchens) == Counter(PLOTS.keys())
    courts = [o for o in things if o['mesh'] in SETS.values()] + kitchens
    playable = [o for o in courts if o['folder'] in ('Courts', 'Beyond the walls', 'Copyists/Kitchens')]
    hedges = [o for o in things if o['mesh'] in ('Grove0', 'Grove1')]
    assert len(playable) == 117
    selected = {origin for origin, _ in plantings}
    assert len(selected) == 7 and len(plantings) == 32
    retained = 0
    depth = []
    for hedge in hedges:
        if not any(math.dist(o['p'][:2], hedge['p'][:2]) < 36 for o in playable):
            continue
        matches = [x for x in selected if max(abs(a-b) for a, b in zip(hedge['p'], x)) <= .015]
        q, cells = geometry(hedge)
        tests = list(gaps(dict(hedge, radius=0), q, cells, playable))
        if matches:
            assert len(matches) == 1 and tests
            depth.append((matches[0], min(m for m, _, _ in tests)))
        else:
            assert all(m > 0 for m, _, _ in tests), (hedge['p'], tests)
            retained += 1
    assert len(depth) == len(selected) and {s for s, _ in depth} == selected
    assert all(m < 0 for _, m in depth)
    low = dict(crown=99., planter=99., root=99., rim=99., wall=99., spacing=99.)
    triangles = 0
    for origin, o in plantings:
        q, cells = geometry(o)
        triangles += len(cells)
        for crown, ring, name in gaps(o, q, cells, courts):
            assert crown >= .1 and ring >= .1, (o, name, crown, ring)
            low['crown'] = min(low['crown'], crown)
            low['planter'] = min(low['planter'], ring)
        center = o['p'][:2]
        r = o['radius']
        # Test the foot of every stem against the inner rim of the
        # brick collar. A triangle can span the full depth of the bed.
        box = q[cells]
        height = .096 if o['mesh'] == 'Thicket' else .166
        base = box[box[:, :, 2].min(axis=1) < height]
        assert len(base)
        inner = r - .03
        rr = np.linalg.norm(base[:, :, :2] - center, axis=2)
        below = np.where(base[:, :, 2] <= height, rr, 0).max()
        # The outer distance varies convexly on every clipped edge.
        for i in range(3):
            j = (i+1) % 3
            za, zb = base[:, i, 2], base[:, j, 2]
            cross = (za <= height) != (zb <= height)
            if cross.any():
                f = (height - za[cross]) / (zb[cross] - za[cross])
                cut = base[cross, i, :2]*(1-f[:, None]) + base[cross, j, :2]*f[:, None]
                below = max(below, np.linalg.norm(cut - center, axis=1).max())
        root = inner - float(below)
        assert root > .03, (o, root)
        low['root'] = min(low['root'], root)
        for j, wall, half in ((0, 145, .5), (1, 82, .3)):
            if abs(center[j]-wall) > 10:
                continue
            side = 1 if center[j] >= wall else -1
            close = box[box[:, :, 2].min(axis=1) <= 4.38]
            distance = float(((close[:, :, j]-wall)*side).min()) - .645
            rim = abs(center[j]-wall)-half-r-.07
            assert distance > .08 and rim > .08, (o, distance, rim)
            low['wall'] = min(low['wall'], distance)
            low['rim'] = min(low['rim'], rim)
    for (_, a), (_, b) in combinations(plantings, 2):
        gap = math.dist(a['p'], b['p']) - a['radius'] - b['radius'] - .14
        assert gap >= .06, (a, b, gap)
        low['spacing'] = min(low['spacing'], gap)
    print(f'Checked {len(playable)} pitched courts and {len(courts)-len(playable)} distant courts')
    print(f'Original groups near pitched courts {retained+len(depth)}, pruned {len(depth)}')
    print(f'{len(plantings)} clumps, {triangles} placed triangles, minimum clearances in metres')
    print(' '.join(f'{k} {v:.3f}' for k, v in low.items()))


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Run without -O to keep geometric checks enabled')
    table = ROOT / 'Source/Bianjing/RiverMargins.inl'
    city = json.loads((ROOT/'Design/city.json').read_text(encoding='utf-8'))
    measure(city['objects'], list(rows(table)),
            json.loads((KIT/'kit.json').read_text(encoding='utf8')))
