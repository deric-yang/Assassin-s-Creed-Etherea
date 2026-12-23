"""Compare the rendered glove skin with the moving sutra rail.

Replay the final UE poses on the same Flow glove. The oak is a 12-sided
rod with a 3.2 cm outer radius and a 3.091 cm apothem (bian_primers.py).
The circumscribed cylinder is a conservative no-penetration test. Include
the edges of the hand triangles, so a digit cannot pass through the wood
between two sampled vertices.
"""
import argparse
import csv
import json
import numpy as np
from stride_replay import UE, R, ROOT, replay

PIVOT = np.array([-12156., -12746., 1600.])


def clearance(xyz, faces):
    # Project to the plane normal to this rail. For an exterior axis the
    # minimum radius of a triangle is attained on its edges. Keep the
    # axial coordinate of the closest point to check that it is on wood.
    points = xyz[:, (0, 2)]
    a, b, c = (points[f] for f in faces.T)
    def cross(p, q):
        return p[:, 0]*q[:, 1] - p[:, 1]*q[:, 0]
    p, q, r = cross(a, b), cross(b, c), cross(c, a)
    inside = ((p > 0) & (q > 0) & (r > 0)) | ((p < 0) & (q < 0) & (r < 0))
    if inside.any():
        raise ValueError("Glove intersects rail axis")
    u, v = faces.ravel(), faces[:, (1, 2, 0)].ravel()
    diff = points[v] - points[u]
    t = np.clip(-(points[u]*diff).sum(1) / np.maximum((diff*diff).sum(1), 1.e-12), 0., 1.)
    radius = np.linalg.norm(points[u] + t[:, None]*diff, axis=1)
    i = radius.argmin()
    y = xyz[u[i], 1] + t[i]*(xyz[v[i], 1]-xyz[u[i], 1])
    return radius[i]-3.2, abs(y)


def inspect(folder, case):
    folder /= case
    report = json.loads((folder/'report.json').read_text(encoding='utf-8-sig'))
    if not report['pass'] or report['case'] != case or report['visits'] != 1:
        raise ValueError("Run a single LeafDrumHands visit with -RiverBones")
    wheel = np.genfromtxt(folder/'Rim.csv', names=True, delimiter=',', encoding='utf-8-sig')
    wheel = wheel[wheel['dir'] != 0]
    side = 'l' if 'Reverse' in case else 'r'
    if len(wheel) < 15 or not np.all(wheel['dir'] == (-1 if side == 'l' else 1)):
        raise ValueError("Missing or wrong direction")
    with (folder/'Skeleton.csv').open(encoding='utf-8-sig') as f:
        samples = [row for row in csv.DictReader(f) if row['id'] == '0' and row['mode'] == '24']
    rig, pose = replay(case, 0, 'NightHeron', version='Flow', samples=samples)
    index = np.argmin(abs(wheel['time'][:, None]-pose.time), axis=1)
    if (np.max(abs(pose.time[index]-wheel['time'])) > .0003 or not np.all(np.diff(index) == 1)
            or np.max(np.diff(wheel['t'])) > .055):
        raise ValueError("Incomplete or out of phase bone and rail samples")
    held = wheel['left' if side == 'l' else 'right'] > .9999
    if held.sum() < 2 or not np.all(np.diff(np.where(held)[0]) == 1):
        raise ValueError("Missing or interrupted contact")
    active = rig.weight(['hand_'+side]) > .5
    indices, faces = np.unique(rig.tri[active[rig.tri].any(1)], return_inverse=True)
    faces = faces.reshape(-1, 3)
    vertices = (rig.skin(pose, indices)[index] @ UE)*100. - PIVOT
    turn = R.from_euler('z', wheel['yaw'][:, None], degrees=True).as_matrix()
    local = vertices @ turn - [96.8, 0., 111.5]
    gap, axial = np.array([clearance(frame, faces) for frame in local]).T
    return dict(hand=side, frames=len(index), faces=len(faces), contact=int(held.sum()),
                tight_cm=round(float(gap.min()), 4), loose_cm=round(float(gap[held].max()), 4),
                axial_cm=round(float(axial[gap < .5].max()), 4) if min(gap)<.5 else 100.,
                last_cm=round(float(gap[-1]), 3), turn=round(float(np.ptp(wheel['yaw'][held])), 3))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('case')
    parser.add_argument('--installed')
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    base = ROOT/'QA'/'Standalone'/args.installed if args.installed else ROOT
    result = inspect(base/'Saved/Checks', args.case)
    print(args.case, result)
    if args.check and (result['tight_cm'] < -.03 or result['loose_cm'] > .14 or
                       result['axial_cm'] > 18. or result['last_cm'] < 5. or
                       result['turn'] < (1. if 'Withdraw' in args.case else 10.)):
        raise ValueError("Check finger clearance, wood contact and release")
