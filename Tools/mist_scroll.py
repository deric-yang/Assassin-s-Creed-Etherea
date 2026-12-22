"""Run in Unreal after Tools/survey.ps1. Preserve authored pixel registration."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from handscroll import load, root, locations

source = root/'SourceAssets'/'Handscroll'
if (source/'Locations.png').exists():
    locations()
for name in ('City','Clouds','SwordDance'):
    if name == 'SwordDance' and not (source/'SwordDance.png').exists():
        continue
    w, h = load('T_' + name,source/(name+'.png'))
    assert w >= 1440 and abs(w/h-16/9) < .018, (name,w,h)
