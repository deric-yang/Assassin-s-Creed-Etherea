"""Import seven album leaves in Unreal, or validate the mapping offline."""
import hashlib
import json
from pathlib import Path
import struct
import sys

TOOLS = Path(__file__).resolve().parent
sys.path.insert(0, str(TOOLS))
import reeds

ROOT = TOOLS.parent
SOURCE = ROOT/'SourceAssets/Prints/Afterword'
REGISTER = ROOT/'Design/Afterword.json'


def inspect():
    sheets = json.loads(REGISTER.read_text(encoding='utf-8'))['pages']
    tales = reeds.build()['tales']
    expected = list(reeds.CODA)
    assert [t['id'] for t in tales] == expected
    assert set(sheets) == set(expected + ['First'])
    used = set()
    for i, story in enumerate(tales):
        name = story['id']
        opening = (name, 3) if i < 3 else ('First', i-3)
        assert opening not in used
        used.add(opening)
        for scene in story['scenes']:
            if not scene['end']:
                continue
            panel = name, scene['panel']
            assert panel not in used
            used.add(panel)
    assert len(used) == 27 and ('First', 3) not in used
    for title, meta in sheets.items():
        file = SOURCE/(title+'.png')
        data = file.read_bytes()
        assert hashlib.sha256(data).hexdigest() == meta['sha256'], file
        assert data[:8] == b'\x89PNG\r\n\x1a\n'
        w,h = struct.unpack('>II', data[16:24])
        assert w >= 1440 and h >= 960 and abs(w/h - 1.5)<.012
        assert len(meta['brief'])>900
    return list(sheets)


def upload():
    from handscroll import load
    for key in inspect():
        size = load('T_Leaf'+key, SOURCE/(key+'.png'))
        assert size[0] >= 1440 and size[1] >= 960


if __name__ == '__main__':
    try:
        import unreal
    except ModuleNotFoundError:
        print('Album proof:', ', '.join(inspect()))
    else:
        upload()
