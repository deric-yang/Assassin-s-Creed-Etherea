"""Bake a conservative sight distance around a person, using the displayed city.

The boom already collides with the movement hulls. Shop fronts, leaves, loose
screens and tea-house columns aren't always part of those hulls. Sample rays
from each possible destination, including all the moves through a tale. This
is only a guide for a moving camera. See witness_lens.py for independent checks
against the animated heads and actual viewpoint during both transitions.
"""
import argparse
import struct

import numpy as np
from scipy.ndimage import minimum_filter, gaussian_filter
from witness_lens import ROOT, UP, RESIDENTS, local_tree, readings, station

OUTPUT = ROOT/'Content/River/Data/Portraits.bin'
# Each channel unit spans 3 cm. Yaw wraps, elevation samples include both ends.
COLS, ROWS, STEP, BOTTOM = 180, 41, 2, -24
EXTENT = 7.1


def listeners():
    for label, at, role in readings():
        if role == 'person':
            foot = station(at)[3]
            yield label, foot, 1.51
    for label, (*foot, height) in RESIDENTS.items():
        yield label, np.array(foot), height


def fan():
    pan, tilt = np.meshgrid(np.arange(COLS)*STEP, BOTTOM+np.arange(ROWS)*STEP)
    yaw, pitch = np.radians(pan), np.radians(tilt)
    return np.stack([np.cos(yaw)*np.cos(pitch), np.sin(yaw)*np.cos(pitch),
                     np.sin(pitch)], -1).reshape(-1, 3)


def sphere(scene, direction, centre):
    view = np.full(len(direction), 7.65, dtype=float)
    # Allow for conversation gestures and the height spread of the cast.
    for lift in (-.115, 0., .115):
        origin = np.tile(centre+UP*lift, (len(view), 1))
        xyz, ids, _ = scene[0].intersects_location(origin, direction, multiple_hits=False)
        distance = np.linalg.norm(xyz-origin[ids], axis=1)
        view[ids] = np.minimum(view[ids], np.where(distance < EXTENT, distance, 7.65))
    # Extend edges by one bin for near clip clearance. Limit how quickly a
    # longer distance can appear at the boundary of two adjacent openings.
    ref = view.reshape(ROWS, COLS)
    modes = ('nearest', 'wrap')
    view = minimum_filter(ref, size=3, mode=modes)
    for _ in range(12):
        view = np.minimum(view, minimum_filter(view, size=3, mode=modes)+.235)
    view = np.minimum(view, gaussian_filter(view, .86, mode=modes))
    return np.clip(np.floor((view-.155)/.03), 0, 255).astype('u1')


def bake():
    people = list(listeners())
    centres = [pos+UP*h for _,pos,h in people]
    scene = local_tree(centres, EXTENT+.15)
    header = struct.pack('<4sHHI', b'POR1', COLS, ROWS, len(people))
    data = bytearray(header)
    direction = fan()
    for (label, foot, height), centre in zip(people, centres):
        pos = np.rint(np.append(foot, height)*100.).astype(int)
        view = sphere(scene, direction, centre)
        data.extend(struct.pack('<4i', *pos))
        data.extend(view.tobytes())
        print(label, 'level range cm', *map(int, np.percentile(view[12]*3., [0, 50, 100])))
    return data


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='Recompute without overwriting')
    args = parser.parse_args()
    data = bake()
    if args.check:
        stored = OUTPUT.read_bytes()
        if stored != data:
            raise SystemExit('Conversation sight distances changed. Review new geometry and guest positions.')
    else:
        OUTPUT.write_bytes(data)
    print(len(data), 'bytes', len(list(listeners())), 'destinations')
