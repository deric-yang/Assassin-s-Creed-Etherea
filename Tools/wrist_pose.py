"""Replay the glove with the two captured morph weights. In every frame
the tapered edge is enclosed by a rectangular prism, conservatively wide at
the tip. A positive separating-axis gap means even the enclosing prism is
clear of every tested glove triangle. Units are centimetres."""
import argparse
import csv
import json
import numpy as np
from stride_replay import ROOT, UE, replay
from stride_rig import unit, mag
from stride_audit import Note, measure


def prism_gap(triangles, extent):
    a, b, c = triangles.min(axis=1).T
    u, v, w = triangles.max(axis=1).T
    return np.maximum.reduce((-u, a-extent, b-1.19, -v-1.19, c-.418, -w-.418)).min()


def trunk_gap(r, m, visible, near, rail, travel):
    # The folded hand comes to rest near the outer thigh. Check the coat
    # body, hip and leg as well. The separate simulated silk is tested in UE.
    arm = r.weight(["hand_l", "lowerarm_l", "upperarm_l", "clavicle_l"])
    region = (r.v[:, 1] > .31) & (r.v[:, 1] < 1.48) & (r.v[:, 0] > -.17) & (arm < .23)
    tri = r.tri[region[r.tri].all(axis=1)]
    ids, remap = np.unique(tri, return_inverse=True)
    remap = remap.reshape((-1, 3))
    sample = Note(n=len(visible), Q={k:v[visible] for k,v in m.Q.items()},
                  P={k:v[visible] for k,v in m.P.items()})
    points = (r.skin(sample, ids)*100 - near[visible, None, :]) @ rail[visible]
    gap = min(prism_gap(v[remap], travel[i]*22.13) for v, i in zip(points, visible))
    return len(tri), round(float(gap), 4)


def review(folder):
    with (folder / "Skeleton.csv").open(encoding="utf-8-sig") as f:
        rows = [row for row in csv.DictReader(f) if int(row['id']) == 0]
    with (folder / "Wrist.csv").open(encoding="utf-8-sig") as f:
        log = list(csv.DictReader(f))
    assert len(rows) == len(log) and all(int(a["frame"])+1 == int(b["frame"]) for a, b in zip(rows, log))
    report = json.loads((folder / "report.json").read_text(encoding="utf-8-sig"))
    assert report["case"] == folder.name and report["pass"]
    r, m = replay(folder.name, 0, "NightHeron", version="Flow", samples=rows)

    def values(*keys):
        return np.array([[float(row[k]) for k in keys] for row in log])
    travel, relax, curl, clicks = values("travel", "relax", "close", "sounds").T
    near = values("x", "y", "z") @ UE.T
    far = values("tipX", "tipY", "tipZ") @ UE.T
    hand = m.P["hand_l"]
    x = unit(hand-m.P["lowerarm_l"])
    skin_up = m.Q["lowerarm_l"][:, :, 1]
    z = unit(skin_up-(skin_up*x).sum(-1, keepdims=True)*x)
    visible = np.flatnonzero(travel > .008)
    root = hand*100 - .42*x - 4.814*z
    # The blade axis slopes away from the sleeve at the elbow. The exit
    # remains in wrist coordinates. Compare the game to that construction.
    a = np.deg2rad(1.43)
    x, z = np.cos(a)*x + np.sin(a)*z, np.cos(a)*z - np.sin(a)*x
    rail = np.stack((x, unit(np.cross(x, z)), z), axis=2)
    end = root + (travel*22.13)[:, None]*x
    dr = mag(root-near)[visible]
    dt = mag(end-far)[visible]
    # The exit remains at the wrist. The heel (unlike the exit) moves
    # with the point and can be almost a forearm's length behind it.
    heel = values("heelX", "heelY", "heelZ") @ UE.T
    length_error = np.abs(mag(far - heel) - 22.13)
    outlet_error = mag(near - (far + travel[:, None]*(heel - far)))
    deviation = mag(heel - (near + (22.13*(travel-1))[:, None]*x))
    # The tang runs for another 12.22 mm behind the heel. At full
    # retraction it must still stop short of the graphite-coloured bed.
    back_gap = np.einsum("ij,ij->i", heel-near, x) + (23.934-.42-1.222)
    # Select all triangles touching the high-weight glove. Keep the other
    # vertices too, including the shared seam at the bottom of the bracer.
    tri = r.tri[(r.weight(["hand_l"])[r.tri] > .5).any(axis=1)]
    # The sheath occupies a second prism back towards the elbow. Include
    # the whole left arm so a broad triangle cannot span the slot unnoticed.
    arm_w = r.weight(["lowerarm_l", "hand_l", "upperarm_l"])
    inside = r.tri[(arm_w[r.tri] > .62).any(axis=1)]
    ix = np.union1d(tri, inside)
    order = np.searchsorted(ix, tri)
    inlet = np.searchsorted(ix, inside)
    mesh = r.g.doc["meshes"][0]

    def delta(key):
        target = mesh["extras"]["targetNames"].index(key)
        return r.g.accessor(mesh["primitives"][0]["targets"][target]["POSITION"])[ix]

    bind = r.v[ix].copy()
    rest = delta("RelaxL")
    clenched = delta("CloseL")
    # Use every joint influencing the selected vertices, including those
    # blended between the forearm and hand.
    joints = r.j[ix]
    influence = r.w[ix]
    bones, remap = np.unique(joints, return_inverse=True)
    remap = remap.reshape(joints.shape)
    offsets = r.base[joints, :3, 3]
    origin = np.stack([m.P[r.names[i]] for i in bones], axis=1)
    rotation = np.stack([m.Q[r.names[i]] for i in bones], axis=1)
    gaps, bed = [], []
    for i in range(m.n):
        v = bind + relax[i]*rest + curl[i]*clenched
        moved = np.einsum("...ij,...j->...i", rotation[i, remap], v[:, None, :]-offsets) + origin[i, remap]
        points = (np.sum(moved*influence[:, :, None], axis=1)*100 - near[i]) @ rail[i]
        if travel[i] > .008:
            gaps.append(prism_gap(points[order], travel[i]*22.13))
        # Include the tenon and the entire rigid blade, regardless of
        # current travel. Only the leather and mounting flange touch.
        points[:, 0] *= -1.
        bed.append(prism_gap(points[inlet], 22.13+1.222))

    gaps = np.asarray(gaps)
    # Compare each direction change, including the ends of rapid taps.
    # A detent must have one audible edge and complete its full travel.
    clicks_at = np.flatnonzero(np.diff(clicks) > .5)+1
    delta = np.diff(travel)
    active = np.flatnonzero(abs(delta) > .0001)
    signs = np.sign(delta[active])
    direction = np.flatnonzero(np.diff(signs, prepend=0) != 0)
    attack = active[direction]+1
    expected = 6 if "Ripple" in folder.name else 2
    assert len(clicks_at) == len(attack) == expected and clicks[-1] == expected
    assert (signs[direction] == np.tile([1, -1], expected//2)).all()
    end_states = travel[np.r_[attack[1:]-1, -1]]
    assert np.allclose(end_states, np.tile([1., 0.], expected//2), atol=.001)
    skew = max(abs(attack-clicks_at))

    # A sword draw is intentionally fast. Check isolated discontinuities
    # separately from the peak of a sustained swing. Work relative to the
    # shoulder so the player's sprint cannot masquerade as arm motion.
    moving = (m.time[:-1] > .5) & (m.time[:-1] < 5.)

    def speed(bone):
        position = m.P[bone]-m.P["clavicle_l"]
        v = np.diff(position, axis=0)/np.diff(m.time)[:, None]
        spike = mag(v[1:-1]-.5*(v[2:]+v[:-2]))[moving[1:-1]]
        return mag(v), round(float(spike.max()), 4)
    wrist, wrist_spike = speed("hand_l")
    elbow, elbow_spike = speed("lowerarm_l")
    peak = int(np.argmax(wrist*moving))
    arm = measure(r, m, 'l', True)
    bulk, gap = trunk_gap(r, m, visible, near, rail, travel)
    return dict(case=folder.name, frames=m.n, samples=len(visible), triangles=len(order),
                min_gap_cm=round(float(gaps.min()), 4), possible_hits=int(np.sum(gaps<=0)),
                worst_frame=int(visible[np.argmin(gaps)]), click_skew_frames=int(skew),
                actuations=len(attack), wrist_m_s=round(float(wrist[peak]), 3),
                peak_s=round(float(m.time[peak]), 4), elbow_m_s=round(float(elbow[moving].max()), 3),
                wrist_spike_m_s=wrist_spike, elbow_spike_m_s=elbow_spike,
                body_triangles=bulk, body_gap_cm=gap, cloth_hits=int(report.get("edge_cuts_coat", 0)),
                hilt_error_cm=round(float(dr.max()),4), tip_error_cm=round(float(dt.max()),4),
                rigid_error_cm=round(float(length_error.max()), 5),
                exit_error_cm=round(float(outlet_error.max()), 5),
                offset_cm=round(float(deviation.max()), 5),
                stop_gap_cm=round(float(back_gap.min()), 5),
                interior_clearance_cm=round(float(min(bed)), 5), arm_triangles=len(inlet),
                bad_elbow=int(arm["bad"]), skew_elbow=int(arm["skew"]),
                velocity_at_spring=round(float(m.speed[visible[0]]),2))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--installed")
    p.add_argument("cases", nargs="+")
    p.add_argument("--check", action="store_true")
    args = p.parse_args()
    where = (ROOT/"QA"/"Standalone"/args.installed if args.installed else ROOT)/"Saved"/"Checks"
    for case in args.cases:
        rec = review(where/case)
        print(json.dumps(rec, separators=(",", ":")))
        if args.check:
            assert not rec["possible_hits"] and rec["min_gap_cm"] > .35
            assert rec["body_gap_cm"] > .35 and not rec["cloth_hits"]
            assert not rec["bad_elbow"] and not rec["skew_elbow"]
            assert rec["samples"] > 30 and rec["click_skew_frames"] <= 1
            assert max(rec["hilt_error_cm"], rec["tip_error_cm"]) < .04
            assert max(rec["rigid_error_cm"], rec["exit_error_cm"], rec["offset_cm"]) < .002
            assert rec["stop_gap_cm"] > .15 and rec["interior_clearance_cm"] > .01
            # A sudden brake once raised the resting arm by 34 cm in
            # two frames. Test the actual hand, independently of the rail.
            if "Exchange" in case or "Soar" in case:
                assert rec["wrist_m_s"] < 10. and rec["wrist_spike_m_s"] < 5.
                assert rec["elbow_m_s"] < 6. and rec["elbow_spike_m_s"] < 3.
            else:
                assert rec["wrist_m_s"] < 7. and rec["elbow_m_s"] < 5.
                assert rec["wrist_spike_m_s"] < 3. and rec["elbow_spike_m_s"] < 2.
            if "Dash" in case or "Brake" in case:
                assert rec["velocity_at_spring"] > 340
