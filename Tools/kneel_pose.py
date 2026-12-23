"""Replay the final skinned stance on the three kneeling interaction routes.

The probe separately checks the floor in the running level. This pass checks
the original skin, hinge directions, weight transfer, and the first free step.
"""
import argparse
import csv
import json
import numpy as np
from stride_audit import measure
from stride_replay import ROOT, replay


def inspect(folder):
    report = json.loads((folder / "report.json").read_text(encoding="utf-8-sig"))
    case = report["case"]
    clip = "Release" if case.startswith("riverwalk") else "Gather"
    with (folder / "Skeleton.csv").open(encoding="utf-8-sig") as data:
        rows = [row for row in csv.DictReader(data) if int(row["id"]) == 0]
    ix = np.flatnonzero([row["clip"] == clip for row in rows])
    groups = np.split(ix, np.where(np.diff(ix) > 1)[0] + 1)
    multiple = clip == "Release" and not case.startswith(("riverwalkOne", "riverwalkFlight"))
    expected = 4 if multiple else 1
    landings = []
    if case.startswith("heronEavesVisitHandsAll"):
        # One kneel behind the lotus seat, then the authored parcels in
        # site order. Verify that we really visited each separate footing.
        parcels = ROOT / "Content/River/Data/Parcels.json"
        landings.append(("Casket", np.array([-11600., -9917.])))
        for box in json.loads(parcels.read_text(encoding="utf-8-sig"))["caches"]:
            x, y, _, yaw, distance, _ = box["stop"]
            a = np.deg2rad(yaw)
            reach = 71.5 if box["chest"] else 60.
            foot = np.array([x, y])*100. + (100.*distance-reach)*np.array([np.cos(a), np.sin(a)])
            if box["item"] == "Mallard":
                foot += [-5.6, -29.5]  # The last pace clears the bamboo.
            landings.append((box["item"], foot))
        expected = len(landings)
    if len(groups) != expected or not len(ix) or ix[0] == 0 or ix[-1] + 1 >= len(rows):
        raise ValueError(f"{case} needs {expected} complete kneels with both transitions")
    for group, (name, foot) in zip(groups, landings):
        row = rows[group[len(group)//2]]
        arrived = np.array([float(row["x"]), float(row["y"])])
        if not np.isfinite(arrived).all() or np.linalg.norm(arrived-foot) > 1.:
            raise ValueError(f"Wrong approach at {name}: {arrived} versus {foot}")
    samples = [stance(rows, group, report, clip) for group in groups]
    if sum(part["loaded"] for part in samples) != report.get("kneel_pairs", 0):
        raise ValueError("The replay and game did not sample the same loaded frames")
    return samples


def stance(rows, ix, report, clip):
    case = report["case"]
    rig, m = replay(case, samples=rows[ix[0]-1:ix[-1]+2])
    base = 100 * m.P[rig.names[0]][:, 1]
    loaded = (m.labels == clip) & (100 * m.P["pelvis"][:, 1] - base < 61.)
    floor = base + report.get("kneel_plane_cm", 0.)
    dt = np.diff(m.time)
    if not loaded.any() or np.any(dt <= 0.):
        raise ValueError("Missing load or non-monotonic capture")
    result = {"case":case, "frames":len(ix), "loaded":int(loaded.sum()),
              "pass":report["pass"], "start_s":round(float(m.time[1]), 3)}
    for side in ("l", "r"):
        foot = m.P["foot_"+side]
        check = measure(rig, m, side, False)
        low = 100 * rig.skin(m, rig.sock[side])[:, :, 1].min(axis=1) - floor
        rates = np.linalg.norm(np.diff(foot, axis=0), axis=1) / dt
        result[side] = dict(reversed=check["bad"], skew=check["skew"],
            max_bend_deg=round(check["high"], 2), max_ankle_deg=round(check["tip"], 2),
            min_cm=round(float(low[loaded].min()), 3), max_cm=round(float(low[loaded].max()), 3),
            peak_mps=round(float(rates.max()), 3), exit_mps=round(float(rates[-1]), 3))
    # Check the vertices either side of the knee joint as well as both boots.
    # Use the planar support height found by the level traces during the hold.
    guard = np.flatnonzero((rig.weight(["thigh_r", "calf_r"]) > .53) &
                           (np.abs(rig.v[:,1] - rig.P["calf_r"][1]) < .099))
    gap = 100 * rig.skin(m, guard)[:, :, 1].min(axis=1) - floor
    result["knee_min_cm"] = round(float(gap[loaded].min()), 3)
    result["knee_median_cm"] = round(float(np.median(gap[loaded])), 3)
    # Front boot should remain set while the player reaches for the object.
    sole = m.P["foot_l"][loaded]
    result["drift_cm"] = round(float(100*np.linalg.norm(sole-sole[0], axis=1).max()), 3)
    return result


def verify(result):
    if not result["pass"] or result["loaded"] < 32:
        raise ValueError("Missing kneeling support checks")
    if result["knee_min_cm"] < -.15 or result["knee_median_cm"] > 1.25:
        raise ValueError("Inspect rear knee and greave clearance")
    for side in ("l", "r"):
        d = result[side]
        if d["reversed"] or d["skew"] or d["max_bend_deg"] > 151.5 or d["max_ankle_deg"] > 77:
            raise ValueError("Check lower limb orientation")
        if d["min_cm"] < -.5 or d["max_cm"] > 1.35 or result["drift_cm"] > .55:
            raise ValueError("Check support or slide during the hold")
        if d["peak_mps"] > 5.6 or d["exit_mps"] > 2.:
            raise ValueError("Check entry and the first step after release")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("cases", nargs="+")
    cli.add_argument("--installed")
    cli.add_argument("--check", action="store_true")
    args = cli.parse_args()
    root = ROOT / "QA" / "Standalone" / args.installed if args.installed else ROOT
    for case in args.cases:
        for data in inspect(root / "Saved" / "Checks" / case):
            print(json.dumps(data, separators=(",", ":")))
            if args.check:
                verify(data)
