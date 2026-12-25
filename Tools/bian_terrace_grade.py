"""Seat the western terraces on their two overlapping hills, after UV projection."""
from math import radians, cos, sin, ceil
import json
from bian_mesh import ROOT, OUT, V, Z


def cheek(m, x, y, low, top, turn, length, width):
    theta = radians(turn)
    along = V((cos(theta), sin(theta), 0))
    across = Z.cross(along)
    centre = V((x, y, 0))
    # The upper arris is worn down. End caps stop just inside each riser.
    def ring(z, wear):
        a = length * .5 - wear
        b = width * .5 - wear
        r = .018
        return [centre + along * u + across * v + Z * z for u, v in (
            (-a+r, -b), (a-r, -b), (a, -b+r), (a, b-r),
            (a-r, b), (-a+r, b), (-a, b-r), (-a, -b+r))]
    count = ceil((top-low)/.424)
    step = (top-low)/count
    for course in range(count):
        end = low + step
        cap = course+1==count
        material = 'Gritstone' if cap else ('BeddedStone' if course%2==0 else 'CliffBand')
        # Eased edges meet in a shallow joint, without daylight through the bed.
        r = .015 if cap else .005
        m.profile(material, [ring(low, .004), ring(low+.005, 0),
                             ring(end-r, 0), ring(end, r)])
        low = end


def seat(m):
    # The first pass for a new set of buildings is the natural slope.
    plan = ROOT / 'Design/Terraces/Western.json'
    if not plan.exists():
        print('No terrace plan. Exporting natural slope for', m.name)
        return
    data = json.loads(plan.read_bytes())
    catalogue = OUT / 'kit.json'
    if catalogue.exists():
        stairs = json.loads(catalogue.read_bytes()).get('ScreeCourt')
        if stairs and stairs['sha256'] != data['stairs']:
            raise ValueError('Western stairs changed. Re-survey on the natural slope.')
    # The first patch in each source mesh is the grid scanned in stair_grade.
    # z is in the local, not assembled, coordinates of the respective mesh.
    for index, old, cut in data[m.name]:
        x, y, z = m.v[index]
        if abs(old-z) >= .0001 or not 0 < cut <= 4.5:
            raise ValueError((m.name, index, old, z, cut))
        m.v[index] = x, y, z-cut
    if m.name == 'OrchardRidge':
        m.part = 'Worn stair cheeks'
        for course in data['curb']:
            cheek(m, *course)
        for x, y, bottom, top in data['pads']:
            m.post('BeddedStone', x, y, bottom, top-bottom, .21, 8, .18)
    print('Seated', m.name, len(data[m.name]), 'vertices', flush=True)
