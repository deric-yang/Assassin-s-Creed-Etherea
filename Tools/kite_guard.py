"""Check the two palm pads against the actual moving kite in post-update samples.

Replay the skinned gloves including finger curls. Sweep tests here are discrete
pose samples, not continuous collision detection. The blade and rests are
enclosed in boxes, so borderline results warrant reviewing the frame.
"""
import argparse
import csv
import json

import numpy as np
from scipy.spatial.transform import Rotation

from stride_replay import ROOT, UE, replay
from stride_rig import mag


def prop(rows, prefix):
    def column(chars):
        return np.array([[float(row[prefix+'.'+k]) for k in chars] for row in rows])
    return column('xyz'), Rotation.from_quat(column('ijkw')).as_matrix()


# Centres and half-extents in cm in the sword's own frame. Include hilt,
# point, both open catches and the leather strip between them (RiverBlade).
BLADE = np.array([
    [0., 0., 55., 1.89, .42, 44.2],
    [0., 0., 8.84, 7.04, 2.8, 3.],
    [0., 0., -6.7, 3.1, 2.3, 13.1],
    [0., 1.69, 32.81, 2.93, .71, 19.61],
    [0., 3.42, 17.21, 5.94, 5.31, 3.65],
    [0., 3.42, 43.91, 5.94, 5.31, 3.65],
])


def crosses(tri, bounds):
    """Triangle / axis aligned box using all 13 separating axes."""
    low, high = tri.min(axis=1), tri.max(axis=1)
    for j, box in enumerate(bounds):
        center, half = box[:3], box[3:]
        keep = ((low <= center+half) & (high >= center-half)).all(axis=1)
        if not keep.any():
            continue
        shifted = tri[keep]-center
        edges = np.roll(shifted, -1, axis=1)-shifted
        normal = np.cross(edges[:, 0], edges[:, 1])
        axes = np.concatenate([normal[:, None], *[np.cross(edges, v) for v in np.eye(3)]], axis=1)
        projections = axes @ shifted.transpose(0, 2, 1)
        span = np.abs(axes) @ half
        if ((projections.min(axis=2) <= span) & (projections.max(axis=2) >= -span)).all(axis=1).any():
            return j
    return None


def arm_skin(rig, m, side, ids, frames):
    """Linear blend skinning after the same morphs as the in-game hand."""
    mesh = rig.g.doc['meshes'][0]
    bind = rig.v[ids]
    shape = np.broadcast_to(bind, (len(frames), len(ids), 3)).copy()
    for kind in ('Relax', 'Close'):
        key = kind+side.upper()
        morph = mesh['primitives'][0]['targets'][mesh['extras']['targetNames'].index(key)]
        shape += getattr(m, key)[frames, None, None]*rig.g.accessor(morph['POSITION'])[ids]
    hand = np.zeros_like(shape)
    for bone in np.unique(rig.j[ids]):
        name = rig.names[bone]
        weight = np.where(rig.j[ids] == bone, rig.w[ids], 0.).sum(axis=1)
        at = np.flatnonzero(weight > 0.)
        if len(at):
            vec = shape[:, at]-rig.base[bone, :3, 3]
            world = vec @ m.Q[name][frames].transpose(0, 2, 1)+m.P[name][frames, None]
            hand[:, at] += weight[at, None]*world
    return (hand*100.) @ UE


def guard(rig, m, side, base, steel):
    # Broad phase for the elbow-wrist segment plus the fingers past the wrist.
    # Heron's open glove extends 16 cm from the wrist. Test the full skin for
    # frames close enough to touch even the guard.
    def local(bone):
        p = m.P[bone+'_'+side]*100. @ UE-base
        return np.einsum('bi,bij->bj', p, steel)[:, :2]
    elbow, hand = local('lowerarm'), local('hand')
    segment = hand-elbow
    u = -(elbow*segment).sum(axis=1)/np.maximum(1.e-9, (segment**2).sum(axis=1))
    near = (mag(elbow+segment*np.clip(u, 0., 1.)[:, None]) < 18.) | (mag(hand) < 26.)
    active = np.flatnonzero(near)
    weight = rig.weight(['hand_'+side, 'lowerarm_'+side])
    surface = rig.tri[(weight[rig.tri] > .35).any(axis=1)]
    ids, order = np.unique(surface, return_inverse=True)
    order = order.reshape(-1, 3)
    touches = []
    for start in range(0, len(active), 32):
        frames = active[start:start+32]
        glove = arm_skin(rig, m, side, ids, frames)
        loc = (glove-base[frames, None]) @ steel[frames]
        # Avoid gathering all triangles in distant samples.
        low = loc.min(axis=1)[:, None, :]
        high = loc.max(axis=1)[:, None, :]
        maybe = ((low <= BLADE[:, :3]+BLADE[:, 3:]) & (high >= BLADE[:, :3]-BLADE[:, 3:])).all(axis=2)
        for i in np.flatnonzero(maybe.any(axis=1)):
            piece = crosses(loc[i, order], BLADE)
            if piece is not None:
                index = frames[i]
                touches.append([int(index), str(m.labels[index]), round(float(m.age[index]), 3), piece])
    return dict(near=len(active), hits=len(touches), examples=touches[:4])


def measure(folder):
    with (folder/'Skeleton.csv').open(encoding='utf-8-sig') as f:
        rows = [row for row in csv.DictReader(f) if row['id'] == '0']
    rig, m = replay(folder.name, 0, 'NightHeron', version='Flow', samples=rows)
    pos, wing = prop(rows, 'wing')
    base, steel = prop(rows, 'jian')
    out = {'case': folder.name, 'frames': len(rows), 'grips': {}, 'touches': {}}
    for side, sign in [('l', 1.), ('r', -1.)]:
        bone = 'hand_'+side
        pad = (m.P[bone]*100.+m.Q[bone] @ np.array([9.35*sign, -2.89, .38])) @ UE
        pin = pos + wing @ np.array([13.8, 12.4*sign, 6.7])
        err = mag(pad-pin)
        for clip, a, b, label in [
            ('Gather', 1.23, 2.84, 'lift'),
            ('Pass', 2.093, 2.642, 'offer'),
            ('Gather', 3.82, 4.26, 'hang'),
            ('Pass', .36, .804, 'release')
        ]:
            if side == 'l' and label in ('hang', 'release'):
                continue
            active = np.flatnonzero((m.labels == clip) & (m.age >= a) & (m.age <= b))
            if not len(active):
                raise ValueError(f'No contact samples for {clip}/{label}')
            out['grips'][label+'_'+side] = dict(n=len(active), max_cm=round(float(err[active].max()), 4))
        out['touches'][side] = guard(rig, m, side, base, steel)
    # At the transfer from the spine socket to the two-arm take, also
    # check the moving ends of the wings. A centre check misses rotation.
    first = np.flatnonzero(m.labels == 'Pass')[0]
    shift = []
    for side in (-1., 1.):
        tip = pos + wing @ np.array([1.77, 42.5*side, 32.1])
        shift.append(mag(tip[first]-tip[first-1]))
    out['transfer_cm'] = round(float(max(shift)), 4)
    return out


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--installed')
    p.add_argument('cases', nargs='+')
    p.add_argument('--check', action='store_true')
    args = p.parse_args()
    where = (ROOT/'QA'/'Standalone'/args.installed if args.installed else ROOT)/'Saved'/'Checks'
    for case in args.cases:
        report = measure(where/case)
        print(json.dumps(report, separators=(',', ':')))
        if args.check:
            for label, data in report['grips'].items():
                assert data['max_cm'] < .5, (label, data)
            assert report['transfer_cm'] < 4., report['transfer_cm']
            for label, data in report['touches'].items():
                assert data['near'] and data['hits'] == 0, (label, data)
