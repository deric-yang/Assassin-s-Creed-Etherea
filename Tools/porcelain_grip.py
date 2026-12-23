"""Fit test for two pieces of celadon, using UE gameplay wrist poses and
the baked Night Heron hand shapes. No editor or network required to read a
capture. Values are signed centimetres from a proxy surface, not an exact
distance to a rendered pixel. Only vertices with a single dominant influence
are included. The wire ornament, gold ridges and paint do not define the grip.
"""

import argparse
from pathlib import Path
import csv
from functools import lru_cache
from scipy.spatial.transform import Rotation
from stride_rig import Rig
import numpy as np
from collections import defaultdict

# Outer branches of the surfaces of revolution in RiverCeladon.cpp. This
# includes the volume inside the bowl, which should stay free of fingers.
profile = {
    "PlumVase": [
        (0.0, 4.87),
        (0.431, 5.013),
        (0.99, 4.729),
        (2.016, 4.483),
        (3.723, 4.751),
        (6.026, 5.773),
        (9.141, 7.201),
        (12.217, 7.731),
        (14.06, 7.58),
        (15.491, 7.226),
        (16.542, 6.638),
        (17.61, 5.382),
        (18.971, 2.141),
        (19.88, 1.384),
        (21.481, 1.187),
        (22.989, 1.583),
        (23.671, 2.062),
    ],
    "CraneCup": [
        (0.0, 4.631),
        (1.218, 4.423),
        (1.706, 5.751),
        (3.017, 7.89),
        (5.271, 9.541),
        (7.77, 10.427),
        (9.626, 10.571),
        (9.746, 10.52),
        (9.881, 10.371),
    ],
}


@lru_cache(None)
def rig():
    return Rig("NightHeron", "Flow")


@lru_cache(None)
def glove(i):
    s = "lr"[i]
    k = "hand_" + s
    r = rig()
    pick = r.weight([k]) > 0.999
    names = r.g.doc["meshes"][0]["extras"]["targetNames"]

    def target(word):
        effect = r.prim["targets"][names.index(word + s.upper())]
        return r.g.accessor(effect["POSITION"]).astype(float)

    return np.stack(
        [
            a[pick][:, [0, 2, 1]] * 100.0
            for a in (r.v - r.P[k], target("Close"), target("Relax"), target("Corner"))
        ]
    )


def contact(key, q):
    if key in profile:
        x, y, z = np.moveaxis(q, -1, 0)
        p, r = np.array(profile[key]).T
        d = np.maximum.reduce(
            [np.hypot(x, y) - np.interp(z, p, r), p[0] - z, z - p[-1]]
        )
        if key == "CraneCup":
            a = 1e3
            pts = [
                [8.711, 0, 4.124],
                [11.837, 0, 5.31],
                [13.461, 0, 9.964],
                [12.73, 0, 11.531],
                [10.473, 0, 12.447],
            ]
            for u, v in zip(pts, pts[1:]):
                w = q - u
                j = np.subtract(v, u)
                a = np.minimum(
                    a,
                    np.linalg.norm(
                        w - j * np.clip((w @ j) / (j @ j), 0.0, 1.0)[..., None], axis=-1
                    )
                    - 0.693,
                )
            d = np.minimum(d, a)
            d = np.minimum(
                d,
                (
                    np.linalg.norm(
                        (q - [10.717, 0, 12.566]) / [1.73, 1.21, 1.01], axis=-1
                    )
                    - 1.0
                ),
            )
        return d


def rows(path):
    table = defaultdict(list)
    for v in csv.DictReader(path.open(encoding="utf-8-sig")):
        key = v.pop("key")
        i = int(v.pop("hand"))
        table[(key, i)].append({k: float(s) for k, s in v.items()})
    for (key, i), rr in table.items():

        def take(keys):
            return np.array([[r[k] for k in keys] for r in rr])

        rot = Rotation.from_quat(take(["qx", "qy", "qz", "qw"])).as_matrix()
        origin = take(["bx", "by", "bz"])
        scale = take(["scale"])
        weights = take(["curl", "relax", "pinch"])
        M = rot / scale[:, None, :]
        v = glove(i)
        hand = v[0] + (weights @ v[1:].reshape(3, -1)).reshape((-1, *v.shape[1:]))
        pos = hand @ M.transpose(0, 2, 1) + origin[:, None, :]
        yield key, i, take(["t"]).ravel(), pos, M, origin, weights


def check(path):
    seen = set()
    for key, i, t, pos, M, origin, weights in rows(path):
        if key not in profile:
            continue
        if (
            (key, i) in seen
            or t.size < 12
            or t.min() > 0.55
            or t.max() < 1.21
            or np.any(np.diff(t) <= 0)
        ):
            raise ValueError(f"Incomplete catch for {key} {i}")
        seen.add((key, i))
        d = contact(key, pos)
        # At least one point must stay in contact. Do not allow any
        # point through the wall or across the handle.
        near = d.min(1)
        print(
            f"{key:11} {'LR'[i]}  {len(t):3d} x {pos.shape[1]} contacts   "
            f"{near.min():+.3f} to {near.max():+.3f} cm"
        )
        if not np.isfinite(near).all() or near.min() < -0.136 or near.max() > 0.142:
            raise ValueError("Cadence or skin contact changed, inspect " + key)
    if len(seen) != 4:
        raise ValueError("Missing one of the four grips")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument(
        "file", type=Path, help="Grasp.csv from a rendered ReedsGiftsCatch probe"
    )
    check(cli.parse_args().file)
