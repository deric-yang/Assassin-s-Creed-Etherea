"""Dress the steep banks *between* the western tiered houses.

Use the original finished GLBs in the authoring tree. Each bearing is taken
from the triangles of OrchardRidge. There is no additional proxy terrain.
Coordinates in the generated table are metres in the game's horizontal axes.
"""
import argparse
from collections import Counter
from functools import lru_cache
import hashlib
import json
import math
from pathlib import Path
import random
import struct

import numpy as np
from scipy.spatial import cKDTree

from shelter import KIT, glb, pose
from placement import ROOT
from ward_roofs import SETS, FRONT, SIDE

OUTPUT = ROOT / 'Source/Bianjing/RiverTalus.inl'
CATALOGUE = json.loads((KIT / 'kit.json').read_text(encoding='utf8'))
KIT_NAMES = ('ScreeStone', 'Limestone', 'PloverPine', 'Shale', 'RockFern')


GRADED = {
    'OrchardRidge':'a39bff944df3d4d8ec3ab3a13bd0a862f5b5a98927ef958dd84660ad084f99f1',
    'Headwaters':'e7d54eae5f0b98929042a375b2f57647c5edf34921b2f563f3bb736971f4de13',
}
BEFORE_WELL = {
    'Headwaters':'d63f1832016609a03d2ea0757bf3424084c95773e3da1f123a8aca751c53d19a',
    'OrchardRidge':'c9cef654ca87c32de28fd44c2fe15008aa3809f35b2bb1a87cd501b50ce5f9e8',
    'ScreeWest':'109a417338083985e8f8461dac953d7452ccf443dd369dfb205dc9cfae858f1f',
    'WesternEscarpment':'18f3dfe07c9a60e2b9f77e2ccea0edce0bfa402bf38ae3f7b5a6ea19487e9eb8',
}

def surfaces(key,survey=False):
    """As in shelter.glb, but keep the material groups for stone and carpentry."""
    baseline = survey and key in BEFORE_WELL
    prior = GRADED if key in GRADED else BEFORE_WELL
    folder = 'Graded' if key in GRADED else 'Alluvium'
    mesh = (ROOT / 'QA/Eaves' / folder if baseline else KIT) / ('SM_' + key + '.glb')
    if baseline and not mesh.exists():
        raise FileNotFoundError('Run Blender 4.5.17 with -b -P Tools/bed_survey.py before the placement survey')
    source = mesh.read_bytes()
    stamp = prior[key] if baseline else CATALOGUE[key]['sha256']
    assert hashlib.sha256(source).hexdigest() == stamp, (key, 'survey' if baseline else 'terrain')
    size, = struct.unpack_from('<I', source, 12)
    meta = json.loads(source[20:20+size])
    assert len(meta['nodes']) == 1
    assert not {'rotation', 'translation', 'matrix', 'scale'}.intersection(meta['nodes'][0])

    def arr(i):
        a = meta['accessors'][i]
        view = meta['bufferViews'][a['bufferView']]
        assert not view.get('byteStride')
        code = {5126: '<f4', 5125: '<u4', 5123: '<u2', 5121: 'u1'}[a['componentType']]
        n = dict(SCALAR=1, VEC3=3)[a['type']]
        at = 28 + size + a.get('byteOffset', 0) + view.get('byteOffset', 0)
        return np.frombuffer(source, code, a['count'] * n, at).reshape(-1, 3)

    for obj in meta['meshes'][0]['primitives']:
        name = meta['materials'][obj['material']]['name'].removeprefix('Mat_')
        yield name, arr(obj['attributes']['POSITION'])[:, [0, 2, 1]], arr(obj['indices'])


def points(triangles):
    # Sample all edges, including the long diagonals under the timber decks.
    p = triangles
    while len(p):
        yield p.reshape(-1, 3)
        a, b, c = p.transpose(1, 0, 2)
        order = np.argmax([np.square(u - v).sum(axis=1)
                           for u, v in ((a, b), (b, c), (c, a))], axis=0)
        i = np.arange(len(p))
        a, b, c = (p[i, (order + j) % 3] for j in range(3))
        wide = np.square(a-b).sum(axis=1) > .43**2
        if not wide.any():
            return
        a, b, c = (v[wide] for v in (a, b, c))
        mid = (a + b) * .5
        p = np.concatenate((np.stack([a, mid, c], axis=1), np.stack([mid, b, c], axis=1)))


class Garden:
    def __init__(self):
        land = next(surfaces('OrchardRidge',survey=True))
        assert land[0] == 'Laurel'
        self.grid = land[1].reshape(330, 538, 3).astype('f8')
        self.i = -self.grid[:, 0, 0]
        self.j = self.grid[0, :, 1]
        assert np.all(np.diff(self.i) > 0) and np.all(np.diff(self.j) > 0)
        # The exporter flipped two diagonal edges. Sample the actual
        # triangles, including those two cells, even for inspection rays.
        ia = np.arange(329)[:, None]*538 + np.arange(537)
        dc = land[2].reshape(-1, 6) - ia.reshape(-1, 1)
        ordinary = (dc == [538, 539, 1, 538, 1, 0]).all(axis=1)
        other = (dc == [538, 539, 0, 539, 1, 0]).all(axis=1)
        assert (ordinary | other).all()
        self.other = other.reshape(ia.shape)
        hard = []
        natural = []
        for name, p, q in surfaces('ScreeCourt'):
            if name in ('CliffBand', 'MossySpur', 'FirSpray', 'Kerria', 'Bark', 'ElmSpray'):
                natural.append(p[(p[:, 1] > 18.) & (p[:, 1] < 166.)])
                continue
            t = p[q]
            t = t[(t[:, :, 1].max(axis=1) > 18.) & (t[:, :, 1].min(axis=1) < 166.)]
            if len(t):
                hard.extend(points(t))
        self.built = cKDTree(np.unique(np.concatenate(hard), axis=0))
        self.green = cKDTree(np.concatenate(natural)[::3])
        scene = json.loads((ROOT / 'Design/city.json').read_text(encoding='utf8'))
        self.houses = []
        for item in scene['objects']:
            if item['folder'] != 'Horizon/High town' or item['p'][1] < -5.:
                continue
            x, y = item['p'][:2]
            turn = math.radians(item['yaw'])
            a, b = math.cos(turn), math.sin(turn)
            size = np.array(item['scale'][:2])
            d = size * ([FRONT, SIDE] if item['mesh'] in SETS.values() else [17., 17.])
            self.houses.append((np.array([x, y]), np.array([[a, -b], [b, a]]), d))

    def height(self, x, y):
        i = np.searchsorted(self.i, -x) - 1
        j = np.searchsorted(self.j, y) - 1
        a = (-x - self.i[i]) / (self.i[i+1] - self.i[i])
        b = (y - self.j[j]) / (self.j[j+1] - self.j[j])
        g = self.grid[:, :, 2]
        c = np.where(self.other[i, j], np.minimum(a, b), np.maximum(a+b-1., 0.))
        return ((1.-a-b+c) * g[i, j] + (a-c) * g[i+1, j] +
                (b-c) * g[i, j+1] + c * g[i+1, j+1])

    def site(self, x, y):
        r = .49
        a = (self.height(x-r, y) - self.height(x+r, y)) / (2.*r)
        b = (self.height(x, y-r) - self.height(x, y+r)) / (2.*r)
        return np.array([x, y, self.height(x, y)]), math.hypot(a, b), math.degrees(math.atan2(b, a))

    def clear(self, center, v):
        # Stay fully beyond the bank, even at the tip of the bent leader.
        if v[:, 0].max() > -149.75 or v[:, 1].min() < 25. or v[:, 1].max() > 163.:
            return False
        for origin, turn, bounds in self.houses:
            offset = center[:2] - origin
            gap = np.abs(offset @ turn) - bounds
            if gap.max() < 0:
                return False
            if gap.max() < 7.:
                frame = (v[:, :2] - origin) @ turn
                sep = np.maximum(frame.min(axis=0), -frame.max(axis=0)) - bounds
                if sep.max() < .16:
                    return False
        return True


@lru_cache(None)
def piece(key):
    p, q = glb(key, CATALOGUE[key])
    return p, q.reshape(-1, 3)


def place(row):
    key, x, y, z, turn, *scale = row
    v, triangles = piece(key)
    transform = np.frombuffer(pose((x, y, z), turn, scale=scale), '<f4').reshape(4, 4)
    return v @ transform[:3, :3] + transform[3, :3], triangles


def grounded(g, row, detailed=False):
    center = np.array(row[1:4])
    v, q = place(row)
    if not g.clear(center, v):
        return False
    above = v[:, 2] - g.height(v[:, 0], v[:, 1])
    # A buried heel must remain in the exported slope. Around the foot of
    # tall trees check the bole too, independent of the outline of the crown.
    if above.min() > -.37 or above.max() < .49:
        return False
    if row[0] in ('Shale', 'RockFern'):
        base = piece(row[0])[0][:, 2] < (-3.91 if row[0] == 'Shale' else -.604)
        assert base.any()
        if above[base].max() > -.08 or above.max() > 4.9:
            return False
    if row[0] == 'PloverPine':
        core = v[np.linalg.norm(v[:, :2]-center[:2], axis=1) < .25]
        if not len(core) or core[:, 2].min() > center[2] - .23:
            return False
    for sample in (points(v[q]) if detailed else [v]):
        dist = g.built.query(sample, distance_upper_bound=.79)[0]
        if dist.min() < .71:
            return False
    return True


def planting_id():
    text = OUTPUT.read_text(encoding='utf8')
    return hashlib.sha256(text.encode('utf8')).hexdigest()


def planted(g):
    """Use the reviewed layout. A change to one crown or stair alters the
    next random draw in settle(), otherwise moving stones across the valley.
    The *current* house and slope geometry is still tested for every row.
    """
    path = ROOT / 'Design/Terraces/Western.json'
    if not path.exists():
        return settle(g)
    plan = json.loads(path.read_bytes())
    assert plan['stairs'] == CATALOGUE['ScreeCourt']['sha256']
    assert plan['planting'] == planting_id(), 'Inspect new plantings before updating the plan'
    rows = []
    for line in OUTPUT.read_text(encoding='utf8').splitlines():
        key, *values = line.strip(' {},').split(',')
        assert 0 <= int(key) < len(KIT_NAMES) and len(values) == 7
        row = KIT_NAMES[int(key)], *map(float,values)
        assert min(row[-3:]) > 0. and all(math.isfinite(x) for x in row[1:])
        rows.append(row)
    assert rows and len(set(r[1:3] for r in rows)) == len(rows)
    return rows


def settle(g):
    rng = random.Random(10869)
    u = rng.uniform
    sites = []
    for i in range(-237, -150, 2):
        for j in range(28, 162, 2):
            p, slope, direction = g.site(i + u(-.92, .92), j + u(-.92, .92))
            toward = math.cos(math.radians(direction))
            if p[2] < 1.75 or slope < .44 or toward < -.25:
                continue
            if g.built.query(p)[0] < 1.06:
                continue
            space = g.green.query(p)[0]
            if space < .83:
                continue
            rank = (.2+toward*.33+min(slope*.63, 1.25))*min(space, 4.)*u(.808, 1.32)
            sites.append((rank, p, slope, direction, space))
    sites.sort(key=lambda s: -s[0])
    stones, leaders = [], []
    for _, p, slope, heading, room in sites:
        if len(stones) >= 207 or slope < .73 or room < 1.17:
            continue
        if any(math.dist(p, r[1:4]) < 3.12 for r in stones):
            continue
        # A few long ledges in cooler stone, with narrower, overlapping
        # spurs. Do not align the chip on every face with the horizon.
        if u(0, 1) < .17 and slope < 1.95:
            key = 'Limestone'
            turn, sx, sy, sz = heading+u(56., 127.), u(.47, .73), u(.44, .63), u(.46, .85)
            lift = -.47
        else:
            key = 'ScreeStone'
            turn, sx, sy, sz = heading+u(62., 114.), u(1.23, 2.77), u(.75, 1.27), u(1.47, 3.01)
            lift = .334
        for factor in (1., .704, .451):
            values = *p[:2], p[2]+lift*sz*factor, turn, sx*factor, sy*factor, sz*factor
            row = (key, *(round(float(x), 4) for x in values))
            if grounded(g, row) and grounded(g, row, True):
                stones.append(row)
                break
    for _, p, slope, heading, room in sites:
        if len(leaders) >= 13 or not (.46 < slope < 1.12) or room < 1.6:
            continue
        if min(math.dist(p, r[1:4]) for r in stones) < 2.15 or any(math.dist(p, r[1:4]) < 10. for r in leaders):
            continue
        k = u(.318, .516)
        values = *p[:2], p[2] - .32*k, heading+u(-91., 114.), k, k, k*u(.835, 1.214)
        row = ('PloverPine', *(round(float(x), 4) for x in values))
        if grounded(g, row) and grounded(g, row, True):
            leaders.append(row)
    # Use the broken grey seam on steep headlands. Put shorter caps on
    # its ledges. Check each heel even if another stone covers the toe.
    ribs, plants = [], []
    for _, p, slope, heading, room in sites:
        if len(ribs) >= 74 or slope < .74 or room < 1.062:
            continue
        if min(math.dist(p, r[1:4]) for r in leaders) < 1.76:
            continue
        if any(math.dist(p, r[1:4]) < 1.923 for r in stones + ribs):
            continue
        turn = heading+u(79., 101.)
        width, depth = u(.73, 1.16), u(.57, 1.)
        high = max(depth*slope*.807, u(.85, 1.55))
        for factor in (1., .701, .482):
            h = min(high*factor, 1.869)
            v = *p[:2], p[2]-.245*h, turn, width*factor, depth*factor, h
            row = ('Shale', *(round(float(x), 4) for x in v))
            if grounded(g, row) and grounded(g, row, True):
                ribs.append(row)
                break
    for _, p, slope, heading, room in sites:
        if len(plants) >= 4 or slope > 1.06 or room < 1.65:
            continue
        if any(math.dist(p, r[1:4]) < 1.48 for r in stones + leaders + ribs + plants):
            continue
        k = u(.55, .89)
        height = k*max(1.337, slope*1.87)
        for turn in [heading+u(-33.,33.)+i*90. for i in range(4)]:
            v = *p[:2], p[2]-.112*k, turn, k, k, height
            row = ('RockFern', *(round(float(x), 4) for x in v))
            if grounded(g, row) and grounded(g, row, True):
                plants.append(row)
                break
    return stones + leaders + ribs + plants


def serial(rows):
    return ''.join('        {' + str(KIT_NAMES.index(s[0])) + ',' + ','.join(map(str, s[1:])) + '},\n'
                   for s in rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, help='Write an alternative new .inl to be reviewed')
    args = parser.parse_args()
    if not __debug__:
        raise SystemExit('Keep geometry assertions enabled')
    g = Garden()
    rows = settle(g) if args.output else planted(g)
    count = Counter(r[0] for r in rows)
    total = sum(len(piece(key)[1])*n for key, n in count.items())
    print(dict(count), total, 'triangles on the western terraces')
    print('Additional stone within the two brows in the closer view',
          sum(-202. < x < -151. and 75. < y < 123. for _, x, y, *rest in rows))
    assert total < 372000
    assert all(grounded(g, r, True) for r in rows)
    s = serial(rows)
    if args.output:
        with args.output.open('x', encoding='utf8', newline='') as f:
            f.write(s)
    elif OUTPUT.read_text(encoding='utf8') != s:
        raise SystemExit('Check changed bank or kit before accepting scatter')


if __name__ == '__main__':
    main()
