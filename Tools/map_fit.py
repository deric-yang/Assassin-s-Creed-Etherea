"""One calibration for the game and the offline guide, in survey metres."""
import math
import re
from pathlib import Path

CODE = Path(__file__).resolve().parents[1] / 'Source/Bianjing'


def registration(path=CODE / "RiverInkRegister.inl"):
    rows = []
    for line in path.read_text('utf8').splitlines():
        data = line.split('//')[0].strip()
        if data:
            if not data.startswith('{') or not data.endswith('},'):
                raise ValueError('Expected one ellipse per line')
            x, y, a, b, u, v = map(float, data[1:-2].split(','))
            if min(a, b) < 1 or not all(map(math.isfinite, (x, y, a, b, u, v))):
                raise ValueError('Invalid ellipse in ink register')
            rows.append((x, y, a, b, u, v))
    return rows


# If the projection changes the guides must change with it. Match the
# orientation of FRiverScroll::Traveller, with the path on the ground.
def painter(*, proof=False):
    centres = [] if proof else registration()
    source = (CODE / 'RiverSurvey.h').read_text('utf8')

    def triple(name):
        value = re.search(rf'\b{name}\(([^()]+)\);', source)
        return [float(v) for v in value[1].split(',')]

    x0, y0, z0 = triple('Origin')
    pitch, yaw, roll = map(math.radians, triple('Heading'))
    height = float(re.search(r'Extent=([0-9.]+)\*Ratio;', source)[1])
    if roll or 'Ratio=16./9.' not in source:
        raise ValueError('Update the path projection for this survey')

    def project(world):
        x, y, z = world[0]-x0, world[1]-y0, world[2]-z0
        across = -x*math.sin(yaw)+y*math.cos(yaw)
        along = x*math.cos(yaw)+y*math.sin(yaw)
        up = z*math.cos(pitch)-along*math.sin(pitch)
        px = 1536+1728*across/height
        py = 864-1728*up/height
        for cx, cy, a, b, u, v in centres:
            t = 1 - ((world[0]-cx)/a)**2 - ((world[1]-cy)/b)**2
            if t > 0:
                px += u*t**3*3072/1672
                py += v*t**3*1728/941
        return (px, py) if proof else [round(px, 2), round(py, 2)]

    return project


def check_registration(points=None):
    """Sample the signed area ratio between the fit and the raw camera."""
    project = painter(proof=True)
    cx, cy = project((0, 0, 0))
    ex, ey = project((1, 0, 0))
    sx, sy = project((0, 1, 0))
    ex, ey = (ex-cx)*1672/3072, (ey-cy)*941/1728
    sx, sy = (sx-cx)*1672/3072, (sy-cy)*941/1728
    base = ex*sy-ey*sx
    if points is None:
        points = registration()
    low = high = 1.
    # Include all correction footprints even when a new site is added.
    x0 = math.floor(min((x-a for x, _, a, *_ in points), default=-190))
    x1 = math.ceil(max((x+a for x, _, a, *_ in points), default=190))
    y0 = math.floor(min((y-b for _, y, _, b, *_ in points), default=-255))
    y1 = math.ceil(max((y+b for _, y, _, b, *_ in points), default=255))
    for x in range(x0, x1+1, 2):
        for y in range(y0, y1+1, 2):
            dx, dy, lx, ly = ex, ey, sx, sy
            for mx, my, a, b, u, v in points:
                t = 1 - ((x-mx)/a)**2 - ((y-my)/b)**2
                if t > 0:
                    s = -6*t*t
                    fx, fy = s*(x-mx)/(a*a), s*(y-my)/(b*b)
                    dx += u*fx
                    dy += v*fx
                    lx += u*fy
                    ly += v*fy
            ratio = (dx*ly-dy*lx)/base
            if not 0.4 <= ratio <= 2.0:
                raise ValueError(f'Inspect map distortion at ({x}, {y}): {ratio:.3f}')
            low, high = min(low, ratio), max(high, ratio)
    print(f'Ink register: {len(points)} ellipses, area scale {low:.3f} to {high:.3f} on 2 m grid.')


if __name__ == '__main__':
    check_registration()
