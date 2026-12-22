"""Replay the back panel while climbing the lintel on cragRoofDelay.

Read the actual simulated surface. This narrow check does not establish
sleeve clearance or detect clipping of the coat into the legs.
"""
import argparse
import csv
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
# RiverRobe.cpp Cuts[0] has 16 quads across and 17 along the warp.
ACROSS, DOWN = 17, 18
# Below the tenth interior joint the hem is free to turn in the wind.
ROWS = 10


def check(folder):
    info = json.loads((folder/"report.json").read_text("utf-8-sig"))
    count = info["seam_samples"]
    fields = info["seam_floats"]
    if (not info["pass"] or info["case"] != folder.name or
            info["robe_points"] != 1108 or fields != 7 + info["robe_points"] * 3):
        raise ValueError("Expected the long coat and current RiverSeams layout")
    stream = np.fromfile(folder/"Seams.bin", "<f4").reshape(count, fields)
    with (folder/"Skeleton.csv").open(encoding="utf-8-sig") as f:
        actor = [r for r in csv.DictReader(f) if r["id"] == "0"]
    if (len(actor) != count or not np.isfinite(stream).all() or not np.all(stream[:, 3] > .5)
            or not np.allclose(stream[:, 1], [float(r["time"]) for r in actor], atol=.0001)):
        raise ValueError("Missing, hidden or unsynchronised coat")
    panel = stream[:, 7:7+ACROSS*DOWN*3].astype(float).reshape(count, DOWN, ACROSS, 3)
    line = np.diff(panel[:, :ROWS+2], axis=1)
    length = np.linalg.norm(line, axis=3, keepdims=True)
    if not np.all(length > .01):
        raise ValueError("Collapsed yarn")
    heading = line / length
    dot = np.sum(heading[:, 1:] * heading[:, :-1], axis=3)
    bend = np.degrees(np.arccos(dot.clip(-1., 1.)))
    clips = np.array([r["clip"] for r in actor])
    result = {}
    ok = True
    for label in ("Ascend", "Traverse", "Underbeam", "Crown"):
        select = clips == label
        samples = bend[select]
        if not samples.size:
            raise ValueError(f"No {label} along the lintel")
        p95 = float(np.percentile(samples, 95))
        peak = float(np.max(samples))
        lifted = int(np.count_nonzero(line[select, :, :, 2] >= 0))
        result[label] = dict(frames=int(select.sum()), lifted=lifted, p95=round(p95, 2),
                             peak=round(peak, 2), joints=samples.size)
        # Applied only to this unbroken, upright approach and mantle.
        ok &= not lifted and peak < 60. and p95 < 25.
    print(folder.name, json.dumps(result))
    return ok


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--installed")
    parser.add_argument("case")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    root = ROOT/"QA/Standalone"/args.installed if args.installed else ROOT
    if not check(root/"Saved/Checks"/args.case) and args.check:
        raise SystemExit("Inspect the upper back panel along the lintel")
