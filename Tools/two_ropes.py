"""Import the ferry notebook picture. Runtime code draws the ropes and all labels."""
from pathlib import Path
import hashlib
import json
import struct
import sys

TOOLS = Path(__file__).resolve().parent
ROOT = TOOLS.parent
sys.path.insert(0, str(TOOLS))
IMAGE = ROOT / 'SourceAssets/Prints/Afterword/TwoRopes.png'
RECORD = ROOT / 'Design/Reeds/TwoRopes.json'


def verify():
    source = IMAGE.read_bytes()
    spec = json.loads(RECORD.read_text(encoding='utf-8'))
    assert hashlib.sha256(source).hexdigest() == spec['sha256']
    assert source[:8] == b'\x89PNG\r\n\x1a\n'
    size = struct.unpack('>II', source[16:24])
    assert tuple(spec['size']) == size == (1536, 1024)
    return size


if __name__ == '__main__':
    dimensions = verify()
    try:
        import unreal
    except ModuleNotFoundError:
        print('Two ropes, original picture', *dimensions)
    else:
        from handscroll import load
        assert load('T_TwoRopes', IMAGE) == dimensions
