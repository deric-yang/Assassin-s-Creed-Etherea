"""Match each treasure in the world to one photographed and one painted page.

With no arguments this checks the source record without requiring an editor.
With a new FolioViews probe, record the verified originals without editing them.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re
import struct

ROOT = Path(__file__).resolve().parents[1]
PRINTS = ROOT/'SourceAssets/Prints'
DESIGN = ROOT/'Design/Gleanings.json'
CODE = ROOT/'Source/Bianjing'


def digest(file):
    return hashlib.sha256(file.read_bytes()).hexdigest()


def png(file):
    with open(file, 'rb') as data:
        head = data.read(24)
    if head[:8] != b'\x89PNG\r\n\x1a\n' or head[12:16] != b'IHDR':
        raise ValueError(file)
    return list(struct.unpack('>II', head[16:24]))


def album():
    sites = {}
    for line in (ROOT/'Design/Reeds/Buried.txt').read_text('utf8').splitlines():
        if not line.strip() or line.lstrip().startswith('//'):
            continue
        key, kind, *point = line.split()
        if key in sites or kind not in ('chest', 'leaf') or len(point) != 6:
            raise ValueError('Bad site '+line)
        sites[key] = dict(item=key, chest=kind == 'chest', stop=list(map(float, point)))
    parcels = ROOT/'Content/River/Data/Parcels.json'
    if list(sites.values()) != json.loads(parcels.read_text('utf-8-sig'))['caches']:
        raise ValueError('First refresh Parcels.json using Tools/trousseau.py')
    lens = CODE/'RiverFieldLens.inl'
    cameras = re.findall(r'\{TEXT\("(\w+)"\),\{[^}]+\},\{[^}]+\},[\d.]+f\}', lens.read_text('utf8'))
    verses = (CODE/'RiverGlean.cpp').read_text('utf8')
    pat = r'\{([0-5])' + r',TEXT\("([^"]+)"\)'*6 + r'\},'
    pages = re.findall(pat, verses)
    if (len(sites) != 17 or [row[1] for row in pages] != cameras or
            set(cameras) != set(sites) or len(cameras) != 17 or
            [row[0] for row in pages] != list('00112223334444555') or
            len({row[2] for row in pages}) != 17 or
            ''.join(row[-1][0] for row in pages) != '若有一日汴河改道把这座城印在我掌心' or
            any(len(line) != 7 for row in pages for line in row[3:5])):
        raise ValueError('Check poems, acrostic, world, region order and views')
    return pages


def record(probe, folder):
    pages = album()
    prints = {}
    for stem in ('Gleanings', 'HandCity'):
        src = PRINTS/(stem+'.png')
        w, h = png(src)
        if not (w >= 1024 and 1.43 <= w/h <= 1.57):
            raise ValueError(f'Check landscape ratio of {stem}, {w} x {h}')
        prints[stem] = dict(sha256=digest(src), size=[w, h], prompt_sha256=digest(src.with_suffix('.txt')))
    images = []
    for area, key, title, *_ in pages:
        path = folder/(key+'.png')
        if png(path) != [1280, 720]:
            raise ValueError(path)
        images.append(dict(key=key, title=title, region=int(area), sha256=digest(path)))
    return dict(version=1, probe=probe,
                paintings='Original images generated for Bianjing with OpenAI image generation. Prompts beside originals.',
                photographs='Original in-engine Bianjing field views. UE 5.8.4, 1280 x 720, without HUD. Unedited PNGs.',
                field_lens=digest(CODE/'RiverFieldLens.inl'), positions=digest(ROOT/'Design/Reeds/Buried.txt'),
                prints=prints, views=images)


def verify():
    data = json.loads(DESIGN.read_text('utf8'))
    check = record(data['probe'], PRINTS/'Finds')
    if data != check or len({view['sha256'] for view in check['views']}) != 17:
        raise ValueError('Stale, duplicate or missing view. Recheck Tools/glean_album.py and the editor import.')
    return data


def capture(probe):
    if not re.fullmatch('heronEavesFolioViews[A-Za-z0-9]+', probe):
        raise ValueError('Use a FolioViews probe')
    folder = ROOT/'Saved/Checks'/probe
    proof = json.loads((folder/'report.json').read_text('utf-8-sig'))
    if (proof['case'] != probe or not proof['pass'] or proof['null_rhi'] or
            proof['png_saved'] < 17 or proof['png_jobs'] != proof['png_saved']):
        raise ValueError('No complete rendered set for '+probe)
    data = record(probe, folder)
    if len({view['sha256'] for view in data['views']}) != 17:
        raise ValueError('Repeated image')
    (PRINTS/'Finds').mkdir(exist_ok=True)
    for view in data['views']:
        name = view['key']+'.png'
        (PRINTS/'Finds'/name).write_bytes((folder/name).read_bytes())
    DESIGN.write_bytes((json.dumps(data, ensure_ascii=False, indent=2)+'\n').encode('utf8'))


if __name__ == '__main__':
    cmd = argparse.ArgumentParser(description=__doc__)
    mode = cmd.add_mutually_exclusive_group()
    mode.add_argument('--capture', metavar='PROBE')
    mode.add_argument('--verify', action='store_true')
    args = cmd.parse_args()
    if args.capture:
        capture(args.capture)
    manifest = verify()
    print(manifest['probe'], '17 verses + 17 photographs + 6 chapter panels + palm print verified')
