"""Fluted rock faces and pines on the shoulder above the playable valley.

These crags are anchored to the native land by vertical intersection.
Dimensions in metres. Keep the river cutting and the entire dyke collision
rectangle clear. U = -12 - sky visibility for rock, -4 - height for pine.
"""

from math import atan2, sin, cos, tau
from random import Random
from bian_mesh import Z
from bian_woodland import ray


def outside(p, pad):
    # Local origin is 31 m east of the dyke coordinate frame.
    return abs(p.x + 31.0) > 187.0 + pad or abs(p.y) > 251.0 + pad


def ridge(m, land, rows, tier, colour, stem):
    rng = Random(9331 + 731 * tier)
    u = rng.uniform
    nrows = len(rows)
    width = len(rows[0]) - 1
    lod = tier == 1
    m.part = "Pines and ribs at the head of the valley"
    knobs = []
    trees = 0

    def fin(base, side, wind, radius, height, first, tilted):
        nonlocal trees
        # Columns lean together but break at different heights. The heel
        # narrows below the contact. The toe and the brow curl in opposite
        # directions, keeping the rock readable through the valley haze.
        b = side.cross(Z)
        n = 13 if first else 9
        direction = side * u(-0.317, 0.416) + b * u(-0.38, 0.24)
        r = u(0.37, 0.82)
        phase = u(0, tau)
        flutes = []
        for k in range(n):
            a = (k + u(-0.19, 0.19)) * tau / n
            # Broad flats separated by a few narrow ribs.
            x = cos(a)
            y = sin(a)
            f = (side * x + b * r * y) * u(0.69, 1.23)
            flutes.append((f, 0.117 * cos(3 * a + phase) + 0.083 * sin(2 * a + phase)))
        # side x b points down. Reverse the section to keep outward faces.
        flutes.reverse()
        # Lower surfaces enter the neighbouring terrain. Break the long
        # faces with small shelves but give each group its own angle of fall.
        power = u(0.461, 1.31)
        angle = u(0.12, 0.48)
        slope = u(-0.198, 0.246)
        seq = [
            -0.62,
            -0.11,
            0.021,
            0.085,
            0.184,
            0.347,
            0.419,
            0.55,
            0.657,
            0.797,
            0.879,
            0.944,
            1.0,
        ]
        if not first:
            seq = [seq[k] for k in (0, 1, 3, 4, 5, 8, 9, 10, 12)]
        beds = []
        for j, h in enumerate(seq):
            width = 0.167 + angle * 0.243 + 1.37 * max(0.0, 1.0 - max(0.0, h)) ** power
            width *= u(0.85, 1.079)
            if j == 0:
                width *= 0.436
            beds.append((h, width))
        bend = u(-0.11, 0.135)
        start = len(m.v)
        indices = []
        tex = []
        mid = []
        for i, (h, rad) in enumerate(beds):
            drift = wind * (h * 0.644 + 0.117 * sin(4.0 * h)) + direction * (h - 0.15)
            ripple = b * (bend * sin(8.14 * h + tilted)) + side * (
                0.131 * cos(5.613 * h + phase)
            )
            centre = base + Z * height * h + (drift + ripple) * radius
            mid.append(centre)
            level = (
                0.529 + 0.068 * cos(12.0 * h + phase) + 0.31 * h + 0.097 * (rad - 0.611)
            )
            contour = []
            uv = []
            for k, (groove, rim) in enumerate(flutes):
                tilt = (groove.dot(side) * slope + groove.dot(b) * 0.117) * rad * 0.776
                cut = groove * radius * rad * (1.0 + rim + u(-0.074, 0.064))
                brow = 0.083 if i < len(beds) - 2 else 0.044
                p = centre + cut + Z * height * (tilt + u(-brow, brow) * 0.49)
                contour.append(p)
                sky = min(0.95, max(0.045, level + 0.139 * rim + u(-0.162, 0.18)))
                uv.append((-12.0 - sky, k / n))
            tex.extend(uv)
            indices.append(m.ids(contour))

        def face(*edge):
            m.face(colour, edge, [tex[k - start] for k in edge], True)

        for a, c in zip(indices, indices[1:]):
            for i in range(n):
                j = (i + 1) % n
                face(a[i], a[j], c[j])
                face(a[i], c[j], c[i])
        cap, root = m.ids([mid[-1] + Z * 0.023 * height, mid[0]])
        tex.extend([(-12.92, 0.43), (-12.05, 0.36)])
        upper = indices[-1]
        for i in range(n):
            j = (i + 1) % n
            face(upper[i], upper[j], cap)
            face(indices[0][j], indices[0][i], root)
        if rng.random() < 0.86:
            # Each little windbreak starts on an actual cap vertex.
            edge = rng.randrange(n)
            k = rng.randint(3, 11 if first else 7)
            profile = min(3.92, 0.272 * radius + u(0.717, 1.44))
            for i in range(k):
                ring = indices[(-1 - rng.choice((0, 0, 0, 1, 1, 2, 3, 4)))]
                vi = ring[(edge + i) % n]
                if vi == upper[edge] and i:
                    break
                x, y, z = m.v[vi]
                q = mid[-1].copy()
                q.xyz = x, -y, z
                stem(q, side, profile * u(0.314, 0.987), first and i == 0)
                trees += 1

    # Pick a few brows, not the highest point on every radial slice.
    # Local maxima tend to be high even where the absolute elevation is
    # small. Leave open saddles between masses.
    scale = [0.0, 0.65, 1.0, 1.33][tier]
    floor = [0.0, 14.0, 39.0, 81.0][tier]
    step = 9 if lod else 10
    for i in range(rng.randint(0, step - 1), width, step):
        a = i + rng.randint(-3, 3)
        col = a % width
        top = max(range(3, nrows - 3), key=lambda k: rows[k][col].z)
        p = rows[top][col]
        if p.z < floor:
            continue
        t = atan2(p.y, p.x)
        density = (
            0.364 + 0.218 * sin(6.327 * t + 1.9 * tier) + 0.155 * cos(17.093 * t - 2.0)
        )
        if rng.random() > density:
            continue
        offset = rng.choice((0, 1, 2, 3, 4, 4, 6, 7, 8, 10))
        j = max(2, top - offset)
        center = rows[j][col]
        if center.z < floor * 0.673 or not outside(center, 33.0):
            continue
        if abs(center.x + 31.0) < 41.0 and abs(center.y) < 367.0:
            continue
        if any((center - q).length < 17.8 * scale for q in knobs):
            continue
        knobs.append(center)
        b = ray(t + u(-0.469, 0.469))
        along = Z.cross(b)
        tilt = u(-1.41, 1.03)
        seed = u(0.64, 1.17)
        radius = scale * u(4.62, 11.91) * seed
        height = radius * u(1.19, 2.65)
        wind = b * u(-0.52, 0.23) + along * u(-0.54, 0.641)
        for w in [0, -1, 1, -2, 2, 3][: rng.randint(2, 6)]:
            c = (
                center
                + along * (w * radius * u(0.59, 1.16))
                - b * (abs(w) * radius * u(0.01, 0.682))
            )
            hit, normal, _, _ = land.ray_cast(c + Z * 47.0, -Z, 129.0)
            if hit is None or hit.z < floor * 0.416:
                continue
            factor = 1.0 if not w else u(0.689, 1.09) * (1.0 - 0.137 * abs(w))
            if not outside(hit, 3.06 * radius * factor + 1.0):
                continue
            fin(hit, along, wind, radius * factor, height * factor, w == 0, tilt)
    print("Cloud ribs", tier, len(knobs), "groups", trees, "summit pines", flush=True)
