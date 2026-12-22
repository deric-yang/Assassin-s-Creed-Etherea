"""Blender preflight for the courtyards. Run before importing a new layout."""
import math
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from bian_garden import author
from town import Layout
from placement import Scheme
from precincts import HALLS, WILLOWS


def intersect(placement, model):
    x, y, z = placement['p']
    yaw = math.radians(placement['yaw'])
    sx, sy, sz = placement['scale']
    c, s = math.cos(yaw), math.sin(yaw)
    radius = max(math.hypot(i*sx, j*sy) for i,j,_ in model.v)
    # Kit.ids reverses y for Blender. Restore it before using Unreal yaw.
    for name, (u,v,h,width,depth,height) in HALLS.items():
        a, b = width/2+.35, depth/2+.35
        if abs(x-u)>a+radius or abs(y-v)>b+radius:
            continue
        count = sum(1 for i,j,k in model.v
                    if h < z+k*sz < h+height+1
                    and abs(x-u+c*sx*i+s*sy*j) < a and abs(y-v+s*sx*i-c*sy*j) < b)
        if count:
            yield name, count


def main():
    instances = [q for q in Scheme(Layout()).things if q['folder']=='North and west/Willows']
    if not instances or len(instances)!=2*len(WILLOWS):
        raise ValueError('Expected a crown and understory for each willow')
    kits = {m.name:m for m in author() if m.name in {q['mesh'] for q in instances}}
    failures = []
    for q in instances:
        for hall,count in intersect(q, kits[q['mesh']]):
            failures.append((q['mesh'], q['p'], hall, count))
    if failures:
        raise ValueError(f'Branches overlap hall envelopes: {failures}')
    print('BIAN courtyard checks passed', len(instances), 'placements,', len(HALLS), 'hall envelopes')


if __name__ == '__main__':
    main()
