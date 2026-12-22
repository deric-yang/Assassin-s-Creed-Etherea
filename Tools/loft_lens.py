"""Replay a chase-camera capture against the actual visible GLBs.

Run with numpy, trimesh and embreex in the authoring environment. Intersection
tests include the broken slats and the undersides omitted from slope collision.
Apply the inverse instance transform separately at each opening. Hood clearance uses a small proxy centred above the head joint. No tests
of the other clothing, particles, light, glass or the surrounding city.
"""
from pathlib import Path
import argparse
import json
import re
import numpy as np
import trimesh
from trimesh.ray.ray_pyembree import RayMeshIntersector

ROOT = Path(__file__).resolve().parents[1]


def shops():
    with open(ROOT / "Design/city.json", encoding="utf-8") as f:
        lofts = [v for v in json.load(f)["objects"] if v["mesh"] in ("CottonLoft", "SundryLoft")]
    with open(ROOT / "Content/River/Data/Lofts.json", encoding="utf-8") as f:
        pits = json.load(f)["pits"]
    result = {}
    for plot, x, y, *_ in pits:
        near = min(lofts, key=lambda m: np.linalg.norm(np.array(m["p"][:2]) - [x, y]))
        assert not near["pitch"] and not near["roll"]
        a = np.radians(near["yaw"])
        c, s = np.cos(a), np.sin(a)
        # Source vertex (x,y,z) was exported as (x,-y,z) in Blender,
        # then as Y-up (x,z,y) glTF. Manipulate rows in city space.
        undo = np.array([[c, -s, 0.], [s, c, 0.], [0., 0., 1.]]) / np.array(near["scale"])
        undo = undo[:, [0, 2, 1]]
        origin = np.asarray(near["p"])
        pin = (np.array([x, y, origin[2]]) - origin) @ undo
        assert -3.3 < pin[0] < -.83 and -1.32 < pin[2] < 1.34, (plot, pin)
        result[plot] = (near["mesh"], origin, undo)
    assert len(result) == len(lofts) == len(pits)
    return result


def vector(rows, key):
    return np.column_stack([rows[f"{key}_{a}"] for a in "xyz"])


def rays(p, q, tree):
    delta = q - p
    length = np.linalg.norm(delta, axis=1)
    ids = np.flatnonzero(length > .0001)
    if not len(ids):
        return ids
    hit, i, _ = tree.intersects_location(p[ids], delta[ids] / length[ids, None], multiple_hits=False)
    i = ids[i]
    return i[np.linalg.norm(hit - p[i], axis=1) < length[i] - .0001]


def measure(folder, geometry, verbose=False):
    rows = np.atleast_1d(np.genfromtxt(folder / "Window.csv", delimiter=",", names=True))
    if len(rows) < 2 or not all(np.isfinite(rows[k]).all() for k in rows.dtype.names):
        raise ValueError(f"Missing or invalid camera samples in {folder}")
    result = dict(samples=len(rows), guided=int(rows["following"].sum()), runs=0, plots=0,
                  head=0, heart=0, pelvis=0, eye_crossed=0, near_plane=0, hood=0)
    planes = shops()
    for plot in np.unique(rows["plot"]).astype(int):
        group = rows[rows["plot"] == plot]
        result["runs"] += len(np.unique(group["side"]))
        result["plots"] += 1
        asset, origin, undo = planes[plot]
        if asset not in geometry:
            glb = ROOT / f"SourceAssets/Architecture/SM_{asset}.glb"
            geometry[asset] = RayMeshIntersector(trimesh.load(glb, force="mesh"))
        tree = geometry[asset]
        eye = vector(group, "eye") * .01
        start = (eye - origin) @ undo

        def check(key, p, q, ids, need_frames=False):
            hits = ids[rays(p[ids], q[ids], tree)]
            result[key] += len(hits)
            if verbose and len(hits):
                print(f"{folder.name} {plot} {asset} {key} x{len(hits)}",
                      " ".join(f"{int(group['side'][j])}/{int(group['frame'][j])}" for j in hits[:10]))
            if need_frames:
                return hits

        every = np.arange(len(group))
        for joint in ("head", "heart", "pelvis"):
            target = (vector(group, joint) * .01 - origin) @ undo
            check(joint, start, target, every)
        valid = np.where((np.diff(group["frame"]) == 1) & (np.diff(group["side"]) == 0))[0]
        check("eye_crossed", start, np.roll(start, -1, axis=0), valid)

        # Corners of the near plane for the 16:9 test field. Count each
        # affected frame once, even if two sight lines meet the same board.
        pitch, yaw = np.radians(group["pitch"]), np.radians(group["yaw"])
        sn, cs = np.sin(yaw), np.cos(yaw)
        front = np.column_stack([cs*np.cos(pitch), sn*np.cos(pitch), np.sin(pitch)])
        right = np.column_stack([-sn, cs, np.zeros(len(cs))])
        up = np.cross(front, right)
        width = .10 * np.tan(np.radians(group["fov"] * .5))
        cuts = set()
        result["edges"] = 0
        for u, v in ((1, 1), (-1, 1), (-1, -1), (1, -1)):
            end = start + (.10*front + width[:, None]*(u*right + (9./16.)*v*up)) @ undo
            cuts.update(check("edges", start, end, every, True))
        result["near_plane"] += len(cuts)
        del result["edges"]

        # The head joint + 8 cm is near the face. Sample the clearance of a
        # 20 cm wide hood and the inter-frame path, including the crown 12 cm
        # above that point. Restrict the tests to the actual falling interval.
        centre = (vector(group, "head")*.01 - origin) @ undo
        height = vector(group, "pelvis")[:, 2]
        through = (group["following"] > 0) & (height > 198.) & (height < 705.)
        gate = np.where(through)[0]
        path = valid[through[valid] | through[valid + 1]]
        grazed = set()
        result["edge_hood"] = 0
        for direction in ((1.,0.,0.), (-1.,0.,0.), (0.,1.,0.), (0.,-1.,0.), (0.,0.,1.2)):
            outside = centre + (.1 * np.array(direction)) @ undo
            grazed.update(check("edge_hood", centre, outside, gate, True))
            grazed.update(check("edge_hood", outside, np.roll(outside,-1,axis=0), path, True))
        result["hood"] += len(grazed)
        del result["edge_hood"]
    (folder / "Visibility.json").write_text(json.dumps(result, indent=2)+"\n", encoding="utf-8")
    print(folder.name, json.dumps(result))
    return result


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("names", nargs="+")
    cli.add_argument("--installed")
    cli.add_argument("--check", action="store_true")
    cli.add_argument("--verbose", action="store_true")
    opts = cli.parse_args()
    for name in [*opts.names, opts.installed or "editor"]:
        if not re.fullmatch(r"[A-Za-z0-9_-]+", name):
            cli.error("Use a test identifier")
    root = ROOT / "QA/Standalone" / opts.installed if opts.installed else ROOT
    geometry = {}
    bad = []
    for name in opts.names:
        result = measure(root / "Saved/Checks" / name, geometry, opts.verbose)
        passing = name.startswith('heronLoftWindowClear')
        if bool(result["guided"]) == passing or any(result[key] for key in ("head", "heart", "near_plane", "eye_crossed", "hood")):
            bad.append(name)
    if opts.check and bad:
        raise SystemExit("Review camera in " + ", ".join(bad))


if __name__ == "__main__":
    main()
