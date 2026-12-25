"""Prove clearance for the rotating charcoal receipt in the original Kit GLBs.

Run with Local/py/Scripts/python.exe Tools/tally_clearance.py after building
CharcoalTally and TraceOathKeep. Dimensions below are in metres.
"""
import json
import struct
from math import hypot
from pathlib import Path
from check_verge import at, points


ROOT = Path(__file__).resolve().parents[1]
AXLE = (.4895, -.021, 1.206)


def triangles(name):
    path = ROOT / 'SourceAssets/Architecture' / ('SM_' + name + '.glb')
    data = path.read_bytes()
    _, raw, offset = at(data, 12)
    _, buffer, _ = at(data, offset)
    gltf = json.loads(raw)
    vertices = iter(points(path))
    for primitive in gltf['meshes'][0]['primitives']:
        assert primitive.get('mode', 4) == 4
        mat = gltf['materials'][primitive['material']]['name'].removeprefix('Mat_')
        count = gltf['accessors'][primitive['attributes']['POSITION']]['count']
        group = [next(vertices) for _ in range(count)]
        if 'indices' in primitive:
            acc = gltf['accessors'][primitive['indices']]
            fmt = {5121: 'B', 5123: 'H', 5125: 'I'}[acc['componentType']]
            view = gltf['bufferViews'][acc['bufferView']]
            start = view.get('byteOffset', 0) + acc.get('byteOffset', 0)
            assert 'byteStride' not in view
            indices = struct.unpack_from('<' + str(acc['count']) + fmt, buffer, start)
        else:
            indices = list(range(count))
        assert len(indices) % 3 == 0
        for i in range(0, len(indices), 3):
            yield mat, tuple(group[k] for k in indices[i:i + 3])
    assert next(vertices, None) is None


def verify():
    token = list(triangles('CharcoalTally'))
    width = max(hypot(x, y) for _, face in token for x, y, _ in face)
    height = max(abs(z) for _, face in token for _, _, z in face)
    assert .036 < width < .037 and .104 < height < .105
    # Both the title and the print must face out from opposite surfaces.
    for kind, side in (('Ink', 1), ('Cinnabar', -1), ('Russet', -1)):
        ys = [side * y for mat, face in token if mat == kind for _, y, _ in face]
        assert len(ys) >= 75 and min(ys) >= .0079, (kind, len(ys), min(ys, default=0))

    clearance = {'rail': 9., 'sides': 9., 'below': 9.}
    fittings = set()
    # Each static triangle must lie entirely outside one face of the swept
    # cylinder's enclosing box. This includes the spaces between samples
    # and is conservative at oblique angles and near corners.
    for mat, face in triangles('TraceOathKeep'):
        u, v, w = zip(*((x - AXLE[0], y - AXLE[1], z - AXLE[2]) for x, y, z in face))
        dist = [max(min(a), -max(a)) for a in (u, v, w)]
        if mat == 'Iron' and max(map(abs, u + v)) < .0046:
            assert .0839 < dist[2] < .126
            fittings.add(1 if min(w) > 0 else -1)
            continue  # pins through the centre, by design
        across = max(dist[:2]) - width
        above = dist[2] - height
        if above > across:
            key = 'rail' if mat == 'Brass' else 'below'
        else:
            key = 'sides'
        clearance[key] = min(clearance[key], max(across, above))
    assert fittings == {-1, 1}
    assert min(clearance.values()) > .0069, clearance
    assert clearance['sides'] > .016, clearance
    source = (ROOT / 'Source/Bianjing/RiverTraces.cpp').read_text(encoding='utf8')
    assert '48.95,-2.1,120.6' in source.replace(' ', '')
    print(f'Radius {width*1000:.2f} mm, half height {height*1000:.2f} mm.')
    print('Minimum guaranteed clearance (mm)', {k: round(v*1000, 3) for k, v in clearance.items()})


if __name__ == '__main__':
    verify()
