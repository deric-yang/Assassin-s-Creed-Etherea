"""Check a 16:9 watchGalleryLineReady recording made with -RiverBones.

The bell, cable posts and eaves can obstruct an otherwise smooth camera path.
Check the settled bell, platform and line from the final approach to
the wharf. Moving actors, the trolley, weather and fabric are not tested.
"""
import argparse
import csv
import json
from pathlib import Path
import numpy as np
from loft_lens import ROOT, RayMeshIntersector, rays, trimesh
from watch import ANCHOR


def tower():
    origins = {key: ANCHOR[key] for key in ("WatchChamber", "WatchEaves", "WatchFlights", "WatchCable")}
    origins["WatchBell"] = (34.5, -30.84, 16.858)
    pieces = []
    for asset, offset in origins.items():
        mesh = trimesh.load(ROOT / f"SourceAssets/Architecture/SM_{asset}.glb", force="mesh")
        mesh.vertices = mesh.vertices[:, [0, 2, 1]] + np.array(offset)
        pieces.append(mesh)
    return RayMeshIntersector(trimesh.util.concatenate(pieces))


def measure(folder, tree, panorama=False):
    with (folder / "Picture.csv").open() as f:
        picture = list(csv.DictReader(f))
    with (folder / "Skeleton.csv").open() as f:
        # The capture clock counts world ticks. The skeleton's frame field is
        # a probe-local counter and can stay at zero during a long walk.
        actor = [v for v in csv.DictReader(f) if v["id"] == "0"]
    ride = [i for i, row in enumerate(actor) if row["clip"] == "Roller"]
    if not ride:
        raise ValueError("Missing slide samples. Capture with -RiverBones.")
    hz = round(1. / float(actor[ride[0]]["dt"]))
    # Ignore the scripted turn towards the trolley after returning control.
    group = [row for row in picture if ride[0] - hz * 1.5 <= int(row["world"]) <= ride[-1] + 2]
    frames = np.array([int(row["world"]) for row in group])
    if (len(group) < hz * 7 or not (np.diff(frames) == 1).all() or
            frames[0] > ride[0] - hz or frames[-1] < ride[-1] + 1):
        raise ValueError("Include the end of the panorama, full slide and return to free movement.")
    rows = [actor[k] for k in frames]
    x, y, z, yaw, pitch, fov = np.array([[float(a[k]) for k in
        ("x", "y", "z", "yaw", "pitch", "fov")] for a in group]).T
    eye = np.column_stack((x, y, z))
    pace = np.linalg.norm(np.diff(eye, axis=0), axis=1) * hz
    pan = np.hypot((np.diff(yaw) + 180.) % 360. - 180., np.diff(pitch)) * hz
    results = {"frames": len(group)}
    for tag, mask in (("board", frames[:-1] < ride[0] + hz),
                      ("fly", (frames[:-1] >= ride[0] + hz) & (frames[:-1] < ride[0] + hz * 4.8)),
                      ("land", frames[:-1] >= ride[0] + hz * 4.8)):
        results[tag + "_deg_per_s"] = round(float(np.max(pan[mask])), 2)
        results[tag + "_m_per_s"] = round(float(np.max(pace[mask])), 2)
    # The bell is at rest again in this interval. Ray test actual triangles
    # rather than simplified pawn volumes, including both sides of each beam.
    base = eye
    results["crossed"] = len(rays(base[:-1], base[1:], tree))
    cs, sn = np.cos(np.radians(yaw)), np.sin(np.radians(yaw))
    tilt = np.radians(pitch)
    front = np.column_stack((cs * np.cos(tilt), sn * np.cos(tilt), np.sin(tilt)))
    right = np.column_stack((-sn, cs, cs * 0.))
    up = np.cross(front, right)
    width = np.tan(np.radians(fov * .5))
    cut = set()
    for u in (-1, 1):
        for v in (-1, 1):
            edge = front + width[:, None] * (u * right + v * (9. / 16.) * up)
            cut.update(rays(base, base + .10 * edge, tree))
    results["near_plane"] = len(cut)
    # During the close-up on the grips, the waist is allowed to drop
    # beyond the 3% lower margin. Both wrists must stay visible.
    on_line = (frames >= ride[0]) & (frames <= ride[-1])
    for k in ("Head", "spine_03", "pelvis", "hand_l", "hand_r"):
        joint = np.array([[float(row[k + "." + a]) for a in "xyz"] for row in rows]) * .01
        active = on_line if k.startswith("hand_") else np.ones(len(rows), dtype=bool)
        results[k] = len(rays(base[active], joint[active], tree))
        rel = joint - eye
        depth = np.sum(front * rel, axis=1)
        # Roll is not exported. Test the central 94% of the frame.
        side = np.abs(np.sum(rel * right, axis=1))
        high = np.abs(np.sum(rel * up, axis=1))
        outside = (side >= .94 * width * depth) | (high >= .94 * width * depth * 9. / 16.)
        results[k + "_out"] = int(np.sum(outside & active))
    quiet = True
    if panorama:
        from lookout_lens import lens
        gaze = [k for k, row in enumerate(actor[:ride[0]]) if row["clip"] == "Gaze"]
        # The bell insert is a cut. Start on its first settled frame.
        # Roll stays at zero until the trolley actually departs.
        if not gaze or not (np.diff(gaze) == 1).all():
            raise ValueError("Missing continuous view from the bell")
        opening = [dict(s, roll=0.) for s in picture if gaze[0]+2 <= int(s["world"]) < gaze[-1]]
        if len(opening) != len(gaze)-3:
            raise ValueError("Begin recording before the strike")
        survey = results["survey"] = lens(opening, tree)
        quiet = (survey["m_s"] < 10. and survey["deg_s"] < 43.
                 and not (survey["crossing"] or survey["near"] or survey["blocked"]))
    print(folder.name, json.dumps(results))
    return (quiet and not any(results[k] for k in ("near_plane", "crossed", "Head", "spine_03", "pelvis",
                                          "Head_out", "spine_03_out", "hand_l", "hand_r",
                                          "hand_l_out", "hand_r_out"))
            and max(pace) < 24.9 and max(pan) < 152.)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("recordings", nargs="+")
    cli.add_argument("--check", action="store_true")
    cli.add_argument("--panorama", action="store_true", help="Include the bell and river panorama before the slide")
    opt = cli.parse_args()
    scene = tower()
    for tag in opt.recordings:
        if Path(tag).name != tag or not tag.startswith("watch"):
            cli.error("Pass a watch recording name in Saved/Checks")
        if not measure(ROOT / "Saved/Checks" / tag, scene, opt.panorama) and opt.check:
            raise SystemExit(f"Review the launch or landing in {tag}")
