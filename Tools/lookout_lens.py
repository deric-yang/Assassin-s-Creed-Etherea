"""Measure real camera travel through gallery timber and tile, in metres.

This uses the placed GLBs, not the movement collision or desired camera pose.
Balconies include the chart run, opposite headings and three aborts. Each
tower visit records both the knot and a return to the tied bell.
"""
import argparse
import csv
import json

import numpy as np
import trimesh

from cart_envelope import ROOT, data, transform
from loft_lens import RayMeshIntersector, rays


def architecture(names):
    meshes = []
    for place in data('Design/city.json')['objects']:
        name = place['mesh']
        if name not in names or (name == 'Merlon' and abs(place['p'][1]) > 10.):
            continue
        local = ROOT/'SourceAssets'/'Architecture'/f'SM_{name}.glb'
        mesh = trimesh.load(local, force='mesh')
        mesh.vertices = mesh.vertices[:, [0, 2, 1]] @ transform(place).T+place['p']
        meshes.append(mesh)
    if not meshes:
        raise ValueError(names)
    return RayMeshIntersector(trimesh.util.concatenate(meshes))


def lens(series, tree):
    def read(*fields):
        return np.array([[float(s[k]) for k in fields] for s in series])

    seconds = read('clock').ravel()
    step = np.diff(seconds)
    if np.min(step) <= 0.:
        raise ValueError('Out-of-order camera frames')
    eye = read('x', 'y', 'z')
    pitch, yaw, roll = np.radians(read('pitch', 'yaw', 'roll').T)
    slope = np.tan(np.radians(read('fov'))*.5)
    aim = np.column_stack([np.cos(yaw)*np.cos(pitch), np.sin(yaw)*np.cos(pitch), np.sin(pitch)])
    flat = np.column_stack([-np.sin(yaw), np.cos(yaw), np.zeros_like(yaw)])
    side = flat*np.cos(roll[:, None])-np.cross(aim, flat)*np.sin(roll[:, None])
    up = np.cross(aim, side)
    # Forward alone cannot detect a barrel roll, or the pole where yaw and
    # roll both change by 180 degrees. Test the actual camera basis too.
    bank = np.degrees(np.arctan2(np.sin(roll), np.cos(roll)))
    speed = np.linalg.norm(np.diff(eye, axis=0), axis=1)/step
    turn = np.degrees(np.arccos(np.clip((aim[:-1]*aim[1:]).sum(1), -1., 1.)))/step
    direct = rays(eye, eye+aim*.75, tree)
    cuts = rays(eye[:-1], eye[1:], tree)
    near = set()
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            direction = aim+(dx*side+dy*up*(9./16.))*slope
            near.update(rays(eye, eye+direction*.15, tree))
    return dict(frames=len(series), crossing=len(cuts), near=len(near), blocked=len(direct),
                m_s=round(float(speed.max()), 3), deg_s=round(float(turn.max()), 3),
                at=round(float(seconds[turn.argmax()]), 3),
                travel_at=round(float(seconds[speed.argmax()]), 3),
                min_up=round(float(up[:, 2].min()), 5), max_bank=round(float(abs(bank).max()), 4),
                inverted=int(np.count_nonzero(up[:, 2] <= 0)))


def measure(folder, check):
    with (folder/'Window.csv').open(encoding='utf-8-sig') as f:
        rows = list(csv.DictReader(f))
    gate = 'GateTurn' in folder.name
    spire = 'SpireSilk' in folder.name
    if spire:
        from tower_forms import PREFIX
        tree = architecture({'SutraTurn'} | {p+s for p in PREFIX for s in ('Crown','Ring5')})
    else:
        tree = architecture({'Gate', 'Lookout', 'Merlon'} if gate else {'PrecinctBooks'})
    results = {}
    for k in sorted({int(row['index']) for row in rows}):
        series = [row for row in rows if int(row['index']) == k]
        results[k] = lens(series, tree)
    print(json.dumps(dict(case=folder.name, trials=results), separators=(',', ':')))
    if check:
        assert set(results) == set(range(4 if spire else 8))
        for key, shot in results.items():
            # The gate samples now continue past the skip until control returns.
            if gate:
                seq = [int(row['active']) for row in rows if int(row['index']) == key]
                if 'MouseLimits' in folder.name:
                    pitch = float(next(row['pitch'] for row in rows if int(row['index']) == key))
                    assert abs(pitch - (51 if key%2 == 0 else -67)) < .2, (key,pitch)
                    height = min(float(r['z']) for r in rows if int(r['index']) == key)
                    assert height >= 10.91, (key,height)
                assert seq[0] == seq[-1] == 0 and seq.count(1) > 0, (key, shot)
                assert sum(a != b for a,b in zip(seq,seq[1:])) == 2, key
                assert not shot['inverted'] and shot['min_up'] > .3 and shot['max_bank'] < .05, (key, shot)
            minimum = 880 if spire else (25 if gate and key == 5 else 50)
            assert shot['frames'] > minimum, key
            assert not (shot['crossing'] or shot['near'] or shot['blocked']), (key, shot)
            assert shot['deg_s'] < 43. and shot['m_s'] < 5.7, (key, shot)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--installed')
    parser.add_argument('cases', nargs='+')
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    root = ROOT/'QA'/'Standalone'/args.installed if args.installed else ROOT
    for name in args.cases:
        measure(root/'Saved'/'Checks'/name, args.check)
