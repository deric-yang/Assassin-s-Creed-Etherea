"""Check six continuous runs and publish the optional offline route companion.

The current scene in the log supplies state and evidence. Never use the
editor targets as a substitute for the actual movements of the runner.
"""
import argparse
import csv
import json
import math
from pathlib import Path
import re
from typing import NamedTuple

from airbook import typeface, url
from ink_index import ART, ROOT, verify
from map_fit import painter

DATA = ROOT / 'Content/River/Data'


def read_json(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def line_cast(tales):
    """Match the Chinese text and actor for *all* routes, including unchosen endings."""
    from visitor_index import recordings
    rows = [r for r in recordings() if r['key'].startswith('Q')]
    takes = {r['key']: r for r in rows}
    if len(takes) != len(rows):
        raise ValueError('Duplicate speech key')
    for tale in tales:
        cast = {p['id']: p['voice'] for p in tale['people']}
        for scene in tale['scenes']:
            for actor, part in scene['parts'].items():
                take = takes.get(part['vo'])
                if (not take or take['text'] != part['text'] or
                        take['voice'] != cast[actor] or not 0 < take['duration'] < 120):
                    raise ValueError(f"Wrong recording for {tale['id']}/{scene['id']}/{actor}")
    return takes


class Beat(NamedTuple):
    # Each entry represents one rendered scene or a separate witness at the close.
    picture: str
    voice: str = ''
    actor: str = ''
    panel: int = -1
    # The in-game afterword includes the HUD. Verify this additional shot
    # while the listening book still presents the uncropped print itself.
    proof: str = ''


def steps_for(key):
    path = ROOT/'Design/Walks'/f'{key}.txt'
    return [s.split() for line in path.read_text('utf8').splitlines()
            if (s := line.strip()) and not s.startswith('#')]


def readings(tale, lines):
    """Group pictures and speech by stop. The closing voice has no separate photo."""
    key = tale['id']
    pages = {p['id']: p for p in tale['scenes']}
    cast = [p['id'] for p in tale['people']]
    for i, (verb, *args) in enumerate(lines):
        stem = f'{key}_{i}_'
        if verb == 'talk':
            actor, start, *choices = args
            labels = [start] + [choice.split(':')[1] for choice in choices]
            beats = []
            for scene in labels:
                page = pages[scene]
                beats.append(Beat(stem + scene, page['parts'][actor]['vo'], actor))
                if page['end']:
                    other = page['afterword']
                    if actor == other:
                        other = cast[(cast.index(actor) + 1) % len(cast)]
                    if other == actor or scene != labels[-1] or page['panel'] not in range(4):
                        raise ValueError('Invalid closing witness or panel for ' + key)
                    beats.append(Beat('', page['parts'][other]['vo'], other, page['panel'], stem + 'Afterword'))
            yield beats
        elif verb == 'read':
            yield [Beat(stem + 'Trace'), Beat(stem + 'Detail')]
        elif verb == 'take':
            yield [Beat(stem + 'Find'), Beat(stem + 'Gift')]


def check_readings(folder, tale, lines, info, takes):
    # The trek only plays one route. Check what was actually started and
    # rendered, not just that there is an asset with the requested name.
    from PIL import Image

    probe, key = folder.name, tale['id']
    if (not info['fixed_time_step'] or info['null_rhi'] or info['subject_missing']
            or 'KeysHearHUD' not in probe):
        raise ValueError('Need a rendered -ReadAloud run for ' + key)
    beats = [beat for group in readings(tale, lines) for beat in group]
    pictures = [beat.proof or beat.picture for beat in beats]
    if any(not name for name in pictures) or len(set(pictures)) != len(pictures):
        raise ValueError('Missing or repeated picture name in ' + key)
    voices = [beat.voice for beat in beats if beat.voice]
    if sum(beat.panel >= 0 for beat in beats) != 1:
        raise ValueError('Expect one closing page in ' + key)

    # Windows PowerShell redirects native output as UTF-16, PowerShell 7 as UTF-8.
    raw = (ROOT/'QA'/f'play_{probe}.log').read_bytes()
    encoding = 'utf-16' if raw.startswith((b'\xff\xfe', b'\xfe\xff')) else 'utf-8-sig'
    log = raw.decode(encoding, errors='replace')
    events = re.findall(r'BIAN reading (Q\w+) visit \d+ person -?\d+ ([\d.]+) started (\d+)', log)
    if (len(events) != log.count('BIAN reading Q') or [v for v, _, _ in events] != voices or
            any(on != '1' or abs(float(sec) - takes[v]['duration']) > .01 for v, sec, on in events)):
        raise ValueError('Unexpected sequence, duration or missing voice start in ' + probe)
    if (re.findall(r'BIAN shot (\w+) mips ', log) != pictures or
            info['png_saved'] != len(pictures) or info['subject_checks'] < len(pictures) or
            {p.stem for p in folder.glob('*.png')} != set(pictures)):
        raise ValueError('Incomplete scene or item shots in ' + probe)
    for name in pictures:
        with Image.open(folder/(name + '.png')) as pic:
            if pic.format != 'PNG' or min(pic.size) < 480:
                raise ValueError('Invalid picture ' + name)
            pic.verify()
    print(key, len(voices) - 1, 'dialogue starts and a closing voice,', len(pictures), 'shots')


def trail(probe, tale, items, caches, project, takes=None):
    folder = ROOT/'Saved/Checks'/probe
    info = read_json(folder/'report.json')
    if not info['pass'] or info['resets'] or info['case'] != probe or info['max_step_cm'] > 39:
        raise ValueError(f'Need an uninterrupted walk in {probe}')
    key = tale['id']
    path = ROOT/'Design/Walks'/f'{key}.txt'
    lines = steps_for(key)
    with (folder/'Footpath.csv').open(encoding='utf-8-sig', newline='') as handle:
        rows = list(csv.DictReader(handle))
    order = [int(row['index']) for row in rows]
    times = [float(row['seconds']) for row in rows]
    if not (order == sorted(order) and times == sorted(times) and
            len(times) and abs(times[-1]-info['seconds']) < .1 and
            set(order) == set(range(len(lines)))):
        raise ValueError('Changed step list. Replay '+key)
    people = {p['id']:p['name'] for p in tale['people']}
    places = {v['id']:v for v in tale['points']}
    pages = {s['id']:s for s in tale['scenes']}
    text = json.loads((path.parent/'Directions.json').read_text('utf8'))[key]
    actions, carry = [], set()
    turns = waits = timers = chests = 0
    at = 'start'
    points = [(-31., -1.5, 0.)]
    travelled = 0.
    for i, (verb, *args) in enumerate(lines):
        measured = [r for r in rows if int(r['index']) == i]
        # Preserve the measured path through every bend but not the
        # minor foot adjustments during an acted conversation.
        for sample in measured:
            p = tuple(float(sample[axis+'_m']) for axis in 'xyz')
            stride = math.dist(points[-1], p)
            if stride > 2.6:
                raise ValueError(f'Gap of {stride:.3f} m at {key} {i}')
            if stride > .09:
                points.append(p)
        if verb == 'seek':
            if measured[-1]['guide'] != (tale['trace']['body'] if args[0]=='trace' else args[0]):
                raise ValueError('Lost a guide in '+key)
            continue
        if verb not in ('take', 'talk', 'read'):
            target = tuple(map(float,[verb,*args])) + ((0.,) if len(args)==1 else ())
            if math.dist(target, points[-1])>.48:
                raise ValueError(f'Waypoint changed in {key} {i}')
            continue
        page = pages[at]
        voice, picks, actor = '', [], ''
        if verb == 'talk':
            actor, before, *replies = args
            if before!=at:
                raise ValueError('Mismatched scene in '+key)
            where = places[page['moves'].get(actor, actor)]
            title, place = people[actor], where['place']
            if math.dist(where['at'][:3], points[-1]) > .88:
                raise ValueError(f'Witness is not in {place}')
            for link in replies:
                page = pages[at]
                number, target = link.split(':')
                if page['seconds']:
                    timers += 1
                if number=='0':
                    waits += 1
                    if not page['seconds'] or page['default']!=target:
                        raise ValueError('Silence changed outcome')
                    choice = f'等{page["seconds"]:.0f}秒，不作答。'
                else:
                    options = [o for o in page['parts'][actor]['lines'] if not o['test'] or
                               (o['test'].startswith('#') and o['test'][1:] in carry)]
                    if number not in ('1','2','3') or len(options)<int(number):
                        raise ValueError('Unavailable option at '+at)
                    line = options[int(number)-1]
                    if line['next']!=target:
                        raise ValueError(f'Answer order changed in {key}/{at}')
                    choice = number+'　'+line['say']
                picks.append(dict(ask=choice, time=page['seconds'], head=page['parts'][actor]['text']))
                at = target
                turns += 1
                carry.update(pages[at]['items'])
            voice = pages[at]['parts'][actor]['text']
        elif verb=='take':
            item, cache = items[args[0]], caches[args[0]]
            if math.dist(cache['stop'][:3], points[-1])>.48:
                raise ValueError('Missing pickup in '+key)
            chests += int(cache['chest'])
            title, place, voice = item['title'], item['found'], item['about']
            carry.add(args[0])
        else:
            if args[0]!=at or math.dist(tale['trace']['at'][:3],points[-1])>1.75:
                raise ValueError('Found a different trace in '+key)
            title = '重访现场' if page['end'] else '察看现场'
            place = tale['trace']['title']
            trace = tale['trace']['leaves']['start' if not page['end'] else at]
            voice = trace['read']
        if measured[-1]['scene']!=at:
            raise ValueError('A resolved choice differs at '+key)
        length = sum(map(math.dist,points,points[1:]))
        travelled += length
        actions.append(dict(title=title, place=place, verb=verb, who=actor, clue=text[len(actions)],
                            path=list(map(project,points)), distance=round(length), reply=voice, picks=picks))
        points=[points[-1]]
    expected = dict(roles=len(people), read_before=1, read_after=1,
                    talks=sum(a['verb']=='talk' for a in actions),
                    found=sum(a['verb']=='take' for a in actions),
                    leads=sum(line[0]=='seek' for line in lines),
                    waypoints=sum(line[0]!='seek' for line in lines),
                    timeouts=waits, timed_answers=timers-waits,
                    chests=chests, answers_chosen=turns-waits)
    for field, count in expected.items():
        if info.get(field,0)!=count:
            raise ValueError(f'Unexpected {field} in {key} (expected {count})')
    if not (pages[at]['end'] and set(people)=={s['who'] for s in actions if s['who']}
            and info['story_length']==turns+1 and len(text)==len(actions)
            and abs(travelled-info['metres']) < max(7.,.06*travelled)):
        raise ValueError(f'Incomplete record {probe}: {round(travelled)} m')
    if takes is not None:
        check_readings(folder, tale, lines, info, takes)
    print(key, probe, len(people), 'witnesses', len(actions), 'stops', turns, 'decisions',
          at, round(info['metres'],2), 'm')
    return dict(name=tale['title'], summary=tale['premise'], zone=tale['area'], steps=actions,
                distance=round(info['metres']), outcomes=sum(1 for scene in pages.values() if scene['end']),
                final=pages[at]['caption'], notice=pages[at]['notice'])


def gather(tag, overrides, only, readings=False):
    if not re.fullmatch('[A-Za-z0-9]+',tag):
        raise ValueError("Use an alphanumeric tag")
    parcels = read_json(DATA/'Parcels.json')
    items = {it['id']: it for it in parcels['goods']}
    caches = {it['item']: it for it in parcels['caches']}
    project = painter()
    records = []
    tales = read_json(DATA/'Reeds.json')['tales']
    takes = line_cast(tales) if readings else None
    for tale in tales:
        key = tale['id']
        if only and key not in only:
            continue
        suffix = overrides.get(key,tag)
        if not re.fullmatch('[A-Za-z0-9]+',suffix):
            raise ValueError("Invalid route tag")
        probe = f'heronEavesReedsTrek{key}Keys{suffix}'
        records.append(trail(probe,tale,items,caches,project,takes))
    if set(overrides).difference(tale['id'] for tale in tales):
        raise ValueError('Unknown override')
    if not records or (only and len(records)!=len(set(only))):
        raise ValueError('Unknown itinerary')
    return records


def compose(stories, *, insert='', glyphs=''):
    verify()
    if len(stories)!=6 or sum(t['outcomes'] for t in stories)!=21:
        raise ValueError('Use all six stories')
    template = (ROOT/'Tools/reed_walk.html').read_text(encoding='utf-8')
    data = json.dumps(stories, ensure_ascii=False, separators=(',',':')).replace('<','\\u003c')
    template = template.replace('</html>', insert + '</html>')
    font, licence = typeface(template + data + glyphs)
    html = template.replace('@@BOOK@@',data).replace('@@BRUSH@@',font).replace(
        '@@CITY@@',url((ART/'City.png').read_bytes(),'image/png')).replace(
        '@@LICENCE@@',licence.replace('&','&amp;').replace('<','&lt;'))
    return html


def publish(stories):
    html = compose(stories)
    target = ROOT/'Distribution/Films/InkPaths.html'
    target.parent.mkdir(exist_ok=True,parents=True)
    target.write_bytes(html.encode('utf8'))
    print(target, target.stat().st_size)


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('tag', help='Common suffix after Keys, e.g. 112')
    parser.add_argument('--replace', action='append', default=[], metavar='TALE=TAG')
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--readings', action='store_true',
                        help='Verify the spoken lines and shots using the editor logs')
    parser.add_argument('--only', nargs='+', help='Check only these tales, without publishing')
    args = parser.parse_args()
    overrides = {}
    for pair in args.replace:
        name, separator, tag = pair.partition('=')
        if not separator or name in overrides or not re.fullmatch('[A-Za-z0-9]+', tag):
            parser.error('Supply a unique name and alphanumeric tag, e.g. --replace Byline=112')
        overrides[name] = tag
    sheets = gather(args.tag,overrides,args.only,args.readings)
    if not (args.check or args.only):
        publish(sheets)
