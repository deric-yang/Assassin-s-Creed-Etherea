"""Cut the exposed western spur. Coordinates here are Blender metres.
+X looks down the valley. Keep the pilgrim steps, roofs and supports
in place. The collision surface and rendered surface are the same.
"""

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from stone_shelter import split, hemisphere


def ramp(x, a, b):
    f = np.clip((x - a) / (b - a), 0.0, 1.0)
    return f * f * (3.0 - 2.0 * f)


def zones(p):
    x, y, z = p.T
    top = ramp(z, 24.637, 28.315)
    # All three pools remain at their measured levels. The tall cut
    # has its own head spring just below 35 m.
    spring = ramp(np.abs(y - 70.12), 2.793, 4.869)
    head = top * np.maximum(spring, ramp(z, 36.43, 39.0))
    flanks = (
        ramp(z, 14.036, 22.8)
        * spring
        * (1.0 - ramp(y, 74.882, 75.647))
        * (1.0 - ramp(x, -176.292, -173.0))
    )
    rear = 1.0 - ramp(-x, 194.371, 196.402)
    return np.maximum(head, flanks) * rear


def triangulate(m):
    mesh = bpy.data.meshes.new("Banks before weathering")
    mesh.from_pydata(m.v, [], m.f)
    mesh.calc_loop_triangles()
    faces = [tuple(p.vertices) for p in mesh.loop_triangles]
    bpy.data.meshes.remove(mesh)
    return [Vector(p) for p in m.v], faces


def visibility(p, f):
    field = BVHTree.FromPolygons(p, f, all_triangles=True)
    look = [
        Vector(d).normalized()
        for d in [
            (1.0, 0.23, 0.11),
            (0.63, -0.39, -0.14),
            (0.689, 0.563, 0.613),
            (-0.17, -0.24, 1.0),
        ]
    ]
    score = []
    for v in p:
        got = 0
        if v.z > 14.0:
            for d in look:
                # Start just beyond the same vertex. A neighbouring face
                # of the same rock does not necessarily hide a crease.
                hit = field.ray_cast(v + d * 0.046, d, 2.16)[3]
                if hit is None or hit > 0.936:
                    got += 1
        score.append(0.49 if not got else 1.0)
    return np.array(score)


def neighbour_mean(p, f):
    a, b, c = f.T
    out = np.zeros_like(p)
    weights = np.zeros(len(p))
    for i, j in ((a, b), (b, c), (c, a)):
        w = 1.0 / (0.092 + np.linalg.norm(p[i] - p[j], axis=1))
        for h, k in ((i, j), (j, i)):
            weights += np.bincount(h, weights=w, minlength=len(p))
            for t in range(3):
                out[:, t] += np.bincount(h, weights=p[k, t] * w, minlength=len(p))
    out /= np.maximum(weights[:, None], 0.00001)
    return out


def facets(p, f):
    a, b, c = f.T
    return np.cross(p[b] - p[a], p[c] - p[a])


def normals(p, f):
    t = facets(p, f)
    a = np.zeros_like(p)
    for j in range(3):
        for index in f.T:
            a[:, j] += np.bincount(index, weights=t[:, j], minlength=len(p))
    return a / np.maximum(0.000001, np.linalg.norm(a, axis=1)[:, None])


def chips(p, f):
    """A continuous displacement field shared by intersecting pieces.
    Cut the weaker bed more than the resistant lenses. Two different
    sets of near-vertical joints keep a stack from reading as a cylinder.
    """
    x, y, z = p.T
    a = 0.427 * x + 0.812 * y - 0.161 * z + 0.234 * np.sin(1.03 * y + 0.573 * z)
    b = 0.903 * x - 0.367 * y + 0.105 * z + 0.128 * np.sin(2.369 * z + 0.532 * x)
    h = z + 0.167 * x + 0.117 * y + 0.25 * np.sin(x * 0.72 - y * 0.56)
    v = np.sin(0.71 * y + 0.162 * h + 0.86 * np.sin(0.767 * x - 0.451 * h))
    tiles = np.cos(1.46 * b + 0.161 * h) * np.sin(0.761 * a - 0.624 * h)
    deep = (
        np.maximum(0.0, np.cos(2.306 * a - 0.391 * b + 0.461 * np.sin(h * 0.938))) ** 6
    )
    thin = np.maximum(0.0, np.cos(3.113 * b - 0.719 * h + 0.314 * v)) ** 4
    strip = 2.174 * h + 0.917 * v + 0.52 * tiles + 0.183 * np.sin(3.617 * a)
    groove = np.maximum(0.0, np.cos(2.087 * strip + 0.921 * tiles - 0.612 * v)) ** 6
    scratch = np.tanh(3.93 * np.sin(strip + 0.52 * tiles))
    fresh = 0.077 * np.cos(3.652 * a + 0.935 * z) - 0.058 * np.sin(3.41 * b - 1.63 * x)
    # Round the manufactured corners and chip the weatherward faces.
    smooth = np.clip(neighbour_mean(p, f) - p, -0.37, 0.37)
    lift = (0.104 * scratch - 0.121 * groove - 0.126 * deep) + 0.073 * tiles
    step = np.stack(
        (
            lift - 0.108 * thin + 0.147 * v + fresh,
            0.81 * lift - 0.129 * thin - 0.131 * v - 0.55 * fresh,
            -0.088 * deep
            + 0.111 * tiles
            + 0.071 * v
            + np.sin(4.62 * a + 1.329 * b) * 0.042,
        ),
        axis=-1,
    )
    scale = zones(p)
    displacement = (0.517 * smooth + step) * scale[:, None]
    out = p + displacement
    # Restrict detail around narrow lips. Prevent local inversions in a
    # deformed triangle strip, including the triangles across a boundary.
    raw = facets(p, f)
    area = np.sum(raw * raw, axis=1)
    # Propagate a correction through the complete fan of affected edges.
    # A very thin fan may need more steps than one on a broad stone.
    todo = np.arange(len(f))
    active = np.zeros(len(p), dtype=bool)
    for it in range(160):
        test = facets(out, f[todo])
        bad = todo[np.sum(test * raw[todo], axis=1) < 0.174 * area[todo]]
        if len(bad) == 0:
            break
        active.fill(False)
        active[f[bad].ravel()] = True
        alpha = 0.491 if it < 28 else 0.0
        out[active] = p[active] + (out[active] - p[active]) * alpha
        todo = np.flatnonzero(active[f[:, 0]] | active[f[:, 1]] | active[f[:, 2]])
    bad = np.sum(facets(out, f) * raw, axis=1) < 0.174 * area
    print("Final fan", it, len(todo), "remaining", np.count_nonzero(bad), flush=True)
    assert not np.any(bad)
    dst = np.linalg.norm(out - p, axis=1)
    assert dst[scale == 0.0].max() == 0.0 and dst.max() < 0.973
    print(
        "Cut faces",
        len(f),
        "vertices",
        len(p),
        "weathered",
        np.count_nonzero(dst > 0.002),
        "peak",
        round(dst.max(), 4),
        "inversions",
        np.count_nonzero(bad),
        flush=True,
    )
    return out, deep * 0.377 + groove * 0.437 + thin * 0.381


def shelter(p, f, joints):
    # Bake the open hemisphere against the SAME surface from which
    # the plants and collision triangles will be taken. UV.x is openness,
    # and UV.y encodes fractures. No unwrapping or baked light on the roof.
    field = BVHTree.FromPolygons(p, f, all_triangles=True)
    dirs = tuple(hemisphere())[::2]
    faces = normals(p, f)
    hemi = []
    for xyz, vec in zip(p, faces):
        n = Vector(vec)
        if n.length_squared < 0.1:
            hemi.append(0.61)
            continue
        start = Vector(xyz) + n * 0.019
        q = n.to_track_quat("Z", "Y")
        visible = 0.0
        for d in dirs:
            s = field.ray_cast(start, q @ d, 2.431)[3]
            visible += 1.0 if s is None else 0.035 + 0.965 * (s / 2.431) ** 0.577
        hemi.append(visible / len(dirs))
    smooth = neighbour_mean(np.array(hemi)[:, None] * np.ones((1, 3)), f)[:, 0]
    v = 0.68 * np.array(hemi) + 0.32 * smooth
    uv = np.column_stack((np.maximum(v, 0.04), np.clip(joints * 0.864, 0.0, 1.0)))
    print("Exposure", np.percentile(v, [5, 50, 95]).round(3), flush=True)
    return uv


def carve(m):
    pts, faces = triangulate(m)
    detail = list(visibility(pts, faces) * zones(np.asarray(pts)))
    for limit in (3.34, 1.71, 0.92, 0.567, 0.415):
        faces = split(pts, faces, limit, detail)
        print("Split", limit, len(pts), len(faces), flush=True)
        assert len(faces) < 1560000
    p = np.asarray(pts, dtype=np.float64)
    f = np.asarray(faces, dtype=np.int32)
    p, joints = chips(p, f)
    uv = shelter(p, f, joints)
    assert len(m.slots) == 1
    m.slots[0] = "MossySpur"
    m.part = "Second fall"
    m.v = p.tolist()
    m.f = faces
    m.uv = uv[f.ravel()].tolist()
    m.smooth = [True] * len(f)
    m.group.clear()
    m.index = [0] * len(f)
    return m
