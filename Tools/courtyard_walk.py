"""Sample physical pitches independently from dress-time collision creation.
Run from the project root. Each gauge fires on the player's blocking channel.
A second run crosses one roof of every type in both directions.
"""
import argparse
import json
from math import radians, cos, sin
from collections import Counter
from pathlib import Path
from ward_roofs import SETS

root = Path(__file__).resolve().parents[1]

# As-built elevations in local metres. Ignore decorative ridge tips.
def profiles(name):
    if name == 'MealCourt':
        return ((-2.299, 2.155, 4.0215, 3.92, 1.123, 0.),
                ( 2.299, 2.155, 4.0215, 3.92, 1.361, 0.))
    return (dict(BrewCourt=(0, 4.622, 4.0155, 3.788, 1.362, 0.),
                 InkCourt=(0, 4.596, 4.024, 6.399, 1.765, 0.),
                 FeltCourt=(0, 4.596, 4.024, 6.719, 1.890, .571),
                 FlaxCourt=(0, 4.6195, 4.0305, 3.752, 2.095, .413),
                 KilnCourt=(0, 4.6195, 4.0305, 3.752, 1.832, 0.))[name],)


def point(o, profile, slope, end):
    x, y, z = o['p']
    dx, dy, dz = o['scale']
    turn = radians(o['yaw'])
    centre, run, span, base, rise, hip = profile
    loose = 1 - abs(slope)
    mid = 1 - hip*min(run/span, .87)
    dist = (1-abs(end))*span/min(run, .87*span)
    t = min(loose, dist) if abs(end) > mid else loose
    lift = max((abs(end)-.64)/.36, 0)
    sheet = base + rise*t*(.47+.53*t) + .235*lift**2*(1-t)**1.8
    crest = .207 + .069*abs(end)**6 if not slope and abs(end) <= mid else 0.
    contact = sheet + .074 + crest
    u, v = dx*(centre + run*slope), dy*span*end
    return (x + cos(turn)*u - sin(turn)*v,
            y + sin(turn)*u + cos(turn)*v, z + dz*contact)


def fields(where):
    return ' '.join('%0.5f' % v for v in where)


def plan(rows, cross=False, ward=''):
    plots = [o for o in rows if o['mesh'] in SETS.values() and
             o['folder'] in ('Courts', 'Beyond the walls')]
    assert set(SETS.values()) == {o['mesh'] for o in plots}
    scripts = []
    if ward:
        for house in plots:
            if (house['folder'] == 'Courts') != (ward == 'inner'):
                continue
            name = house['mesh']
            e = .332 if name == 'BrewCourt' else .141
            course = profiles(name)
            a = fields(point(house, course[0], -.764, e))
            b = fields(point(house, course[-1], .764, e))
            for start, finish, yaw in ((a, b, house['yaw']), (b, a, house['yaw']+180)):
                scripts.extend([f'place - {start} {yaw} -19', 'wait - .5',
                                f'run - {finish} .31 .33 5 -19 {yaw} 0 {name}', 'wait - .45'])
        assert scripts and len(scripts) < 2048
        scripts.append(f'crossings - {len(scripts)//4}')
        return scripts
    if cross:
        for name in SETS.values():
            choices = [o for o in plots if o['mesh'] == name]
            house = min(choices, key=lambda o: sum(map(abs, o['p'])))
            # Walk clear of the cupola and its kitchen chimney.
            e = .332 if name == 'BrewCourt' else .141
            course = profiles(name)
            y = house['yaw']
            a = fields(point(house, course[0], -.764, e))
            b = fields(point(house, course[-1], .764, e))
            scripts.extend([f'place - {a} {y} -19', f'wait {name}Start .58',
                            f'run {name}Far {b} .31 .33 6 -19 {y}', 'wait - .45',
                            f'look {name}Top .84 {y+180} -22 5',
                            f'go {name}Return {a} .31 .33 7 -20 {y+180}', 'wait - .32'])
        return scripts

    # Centre, two pitches, verge on both sides, one turned corner, one
    # off-axis point. The double roof carries an independent set on each run.
    for o in plots:
        name = o['mesh']
        course = profiles(name)
        for prof in course:
            e = .332 if name == 'BrewCourt' else .141
            for s, v in ((0., e), (.282, e), (-.646, e), (.936, e), (-.944, e),
                         (-.797, -.861), (.721, .812), (.476, -.181)):
                scripts.append(f'pitch - {fields(point(o, prof, s, v))} {name}')
            if len(course) == 1:
                for s, v in ((.473, .253),(.647, -.624),(-.233, .799),(.12, .39)):
                    scripts.append(f'pitch - {fields(point(o, prof, s, v))} {name}')
    assert 0 < len(scripts) < 2048
    scripts.append(f'gauge - {len(scripts)}')
    return scripts


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('output', type=Path)
    p.add_argument('--cross', action='store_true')
    p.add_argument('--ward', choices=('inner', 'outer'))
    args = p.parse_args()
    world = json.loads((root/'Design/city.json').read_text(encoding='utf8'))
    script = plan(world['objects'], args.cross, args.ward)
    with args.output.open('x', encoding='utf-8', newline='\n') as stream:
        stream.write('\n'.join(script)+'\n')
    print('Bianjing', Counter(q.split()[0] for q in script))
