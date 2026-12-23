"""Distant pine and cedar woods. Work directly against the outer height
field before it goes to Blender. Each group starts on a shoulder, turns
around the steepest faces and thins at the crests. No billboards.
"""

from math import cos, sin, tau, atan2
from random import Random

from mathutils.bvhtree import BVHTree
from mathutils.noise import noise

from bian_mesh import Z
from bian_woodland import ray


def outwards(rows, tier):
    """Break up the long smooth gradients above and behind the town.
    An uplift along the strike is cut by smaller, steeper tributaries.
    Do not touch the two inner ranges or the low river opening.
    """
    if tier < 2:
        return
    import numpy as np

    e = np.asarray(rows, dtype=float)
    x, y, z = np.moveaxis(e[:, :-1], -1, 0)
    rise = np.clip((z - 11.0) / 31.0, 0.0, 1.0)
    fall = np.clip((z - 43.0) / 39.0, 0.0, 1.0)
    r = np.hypot(x, y)
    strike = x * 0.061 - y * 0.037 + np.sin(0.048 * y + 0.013 * x) * 0.81
    strike += np.sin(0.218 * x + 0.022 * y - 0.017 * z) * 0.137
    lane = y * 0.041 + x * 0.044 + 0.331 * np.cos(0.117 * y + 0.083 * x)
    rib = 1.0 - np.abs(np.sin(strike + 0.32 * np.sin(lane * 1.373)))
    dry = np.tanh((np.cos(2.56 * lane - 0.323 * strike) - 0.41) * 2.33)
    frost = 0.617 * np.sin(strike * 4.7 + 0.25 * lane) + 0.717 * np.sin(
        lane * 3.012 + 2.331 * strike
    )
    roots = np.sin(0.31 * r + 0.724 * strike + 1.91 * lane) + 0.3 * np.sin(
        0.47 * y + 0.13 * x
    )
    # The large slices change direction across valleys, without displacing
    # a vertex along the horizontal. That keeps the surface single-valued.
    z += rise * (
        (rib - 0.437) * (6.741 + 6.079 * fall) + 1.822 * dry + frost + 1.22 * roots
    )
    e[:, -1] = e[:, 0]
    for row, values in zip(rows, e):
        for p, new in zip(row, values):
            p.z = float(new[2])


def forest(m, rows, tier, origin):
    """Bake the shade of the stands into the same field as their roots.

    Headwaters' four surface materials all consume RiverHills. Local UV.x
    encodes height on the crown [-5, -4], interception on the hillside
    [-9, -8]. Occlusion is evaluated on the actual mesh in metres. Fold
    across the seam, never smear one shoulder over another in a valley.
    """
    if not tier:
        return
    import numpy as np
    from pine_crags import outside, ridge

    first, face0, uv0 = origin
    start = len(m.v)
    m.part = "Pines on the distant folds"
    rng = Random(342198 + 765 * tier)
    u = rng.uniform
    rings = len(rows) - 1
    width = len(rows[0])
    base = [p for row in rows for p in row]
    faces = [
        (a, a + 1, a + width + 1, a + width)
        for j in range(rings)
        for a in range(j * width, (j + 1) * width - 1)
    ]
    land = BVHTree.FromPolygons(base, faces)
    sown = set()
    low = 1200.0
    groups = []
    reach = [0.0, 2.88, 2.88, 3.37][tier]
    toe = 8.93 if tier == 1 else 21.0
    stems = []
    colour = ("", "Moss", "Brick", "Haze")[tier]

    def stem(hit, along, size, full):
        # Broken, offset boughs. Root continues inside the cut but never
        # makes a long, dark spike on the far side of a small rib.
        broad = rng.random() < 0.416
        r = size * u(0.399, 0.604) if broad else size * u(0.292, 0.445)
        d = along * size * u(-0.172, 0.116)
        phase = u(0.0, tau)
        n = 5 if full else 4
        tips = [
            ray(phase + tau * (i + u(-0.135, 0.135)) / n) * r * u(0.72, 1.25)
            for i in range(n)
        ]
        p = [hit - Z * size * 0.216]
        if broad:
            turns = [(0.271, 0.927), (0.451, 1.017), (0.707, 0.748), (0.838, 0.454)]
        else:
            turns = [
                (0.181, 0.96),
                (0.382, 0.478),
                (0.456, 0.863),
                (0.647, 0.429),
                (0.691, 0.57),
            ]
        if not full:
            turns = turns[0], turns[2]
        for h, spread in turns:
            p.extend(
                hit
                + side * spread * u(0.835, 1.182)
                + Z * size * (h + u(-0.042, 0.061))
                + d * h
                for side in tips
            )
        p.append(hit + Z * size + d)
        idx = m.ids(p)
        uv = [
            (
                -4.033 - 0.935 * min(1.0, max(0.0, (pt.z - hit.z) / size)),
                0.428 + 0.56 * (pt.x - hit.x) / r + 0.127 * (pt.y - hit.y) / r,
            )
            for pt in p
        ]

        def tri(a, b, c):
            m.face(colour, (idx[a], idx[b], idx[c]), [uv[a], uv[b], uv[c]], True)

        for i in range(n):
            j = (i + 1) % n
            tri(0, 1 + j, 1 + i)
            for k in range(1, len(turns)):
                a = 1 + (k - 1) * n
                tri(a + i, a + j, a + j + n)
                tri(a + i, a + j + n, a + i + n)
            a = 1 + (len(turns) - 1) * n
            tri(a + i, a + j, -1)

    # The wind snags seeds in loose drifts rather than a regular grid.
    # Displace the centre as well as the individual tree.
    for i in range(0, width - 1, 3):
        high = max(range(3, rings - 2), key=lambda j: rows[j][i].z)
        for j in range(2 if tier == 1 else 3, high, 3 if tier == 1 else 4):
            mid = rows[j][i]
            if mid.z < toe or mid.z > 156.0:
                continue
            a = noise((mid.x * 0.021, mid.y * 0.023, 1.617), noise_basis="PERLIN_NEW")
            probability = (
                0.456
                + 0.753 * a
                + 0.135 * cos(j * 0.441 + i * 0.144)
                - 0.106 * (tier - 2)
            )
            if rng.random() >= probability:
                continue
            axis = atan2(mid.y, mid.x)
            outward = ray(axis + u(-0.631, 0.631))
            along = Z.cross(outward)
            heading = u(-0.357, 0.351)
            depth = u(1.6, 6.9)
            run = u(5.6, 21.4)
            amt = rng.randint(21, 63)
            peak = u(0.735, 1.137)
            before = len(sown)
            middle = mid + along * u(-3.8, 3.8) + outward * u(-5.59, 5.59)
            for k in range(amt):
                x, y = u(-1.0, 1.0), u(-1.0, 1.0)
                p = (
                    middle
                    + along * run * x
                    + outward * (depth * y + heading * x * run + 1.557 * sin(x * 5.11))
                )
                hit, n, cell_id, _ = land.ray_cast(p + Z * 48.0, -Z, 100.0)
                if (
                    hit is None
                    or hit.z < toe
                    or abs(n.z) < 0.476
                    or not outside(hit, 6.0)
                ):
                    continue
                cell = (round(hit.x / 1.386), round(hit.y / 1.386))
                if cell in sown:
                    continue
                sown.add(cell)
                height = (
                    reach
                    * (0.41 + 0.779 * abs(n.z))
                    * peak
                    * u(0.784, 1.332)
                    * (1.0 - 0.244 * abs(x))
                )
                stem(hit, along, height, k % 4 == 0 and tier <= 2)
                stems.append((*hit, cell_id, height))
                low = min(low, hit.z)
            if len(sown) > before:
                groups.append(len(sown) - before)
    assert len(sown) > 1074 and low >= toe
    ridge(m, land, rows, tier, colour, stem)
    xyz = np.asarray(rows, dtype=float)
    cover = np.zeros((rings + 1, width - 1))
    for batch in range(0, len(stems), 1024):
        data = np.asarray(stems[batch : batch + 1024])
        y, x = np.divmod(data[:, 3].astype(int), width - 1)
        yy = np.clip(y[:, None, None] + np.arange(-2, 4)[None, :, None], 0, rings)
        xx = (x[:, None, None] + np.arange(-5, 7)) % (width - 1)
        delta = xyz[yy, xx] - data[:, None, None, :3]
        d2 = (delta * delta).sum(axis=-1)
        sigma = 7.4 + data[:, 4] * 3.13
        np.add.at(cover, (yy, xx), np.exp(-d2 / sigma[:, None, None]))
    shade = np.concatenate([cover, cover[:, :1]], axis=1)
    shade = 1.0 - np.exp(-shade * 0.264)
    # A small dither in the coordinate gives flat clearings valid tangents.
    coord = -0.018 * np.sin(0.271 * xyz[:, :, 0] + 0.643 * xyz[:, :, 1])
    t = (0.109 * xyz[:, :, 0] - 0.045 * xyz[:, :, 1] + 0.071 * xyz[:, :, 2]).ravel()
    channels = list(zip((-8.02 - 0.945 * shade + coord).ravel().tolist(), t.tolist()))
    assert len(m.f[face0 : face0 + len(faces)]) == len(faces)
    m.uv[uv0 : uv0 + 4 * len(faces)] = [
        channels[q - first] for f in m.f[face0 : face0 + len(faces)] for q in f
    ]
    print(
        "Distant forest",
        tier,
        len(groups),
        "stands",
        len(sown),
        "crowns",
        len(m.v) - start,
        "vertices",
        round(low, 3),
        "minimum elevation",
        int((shade > 0.29).sum()),
        "covered samples",
        flush=True,
    )
