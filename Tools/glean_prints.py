"""Unreal commandlet. Import the two painted originals and the 17 field views into the UI group."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))

from glean_album import PRINTS, verify
from handscroll import load

data = verify()
for stem, sheet in data['prints'].items():
    if list(load('T_'+stem, PRINTS/(stem+'.png'))) != sheet['size']:
        raise RuntimeError('Reimport '+stem)
for view in data['views']:
    key = view['key']
    if load('T_Glean_'+key, PRINTS/'Finds'/(key+'.png')) != (1280, 720):
        raise RuntimeError('Reimport '+key)
