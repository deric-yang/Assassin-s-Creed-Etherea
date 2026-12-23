"""Refresh both player cloth graphs without reimporting the rig or the textures."""
import json
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import heron_import as coat
from heron_fabric import robe

if __name__=='__main__':
    marks=json.loads((coat.ROOT/'Design/HeronEyes.json').read_text(encoding='utf8'))
    coat.doublet(marks,installed=True)
    robe()
    coat.u.log("BIAN woven colour channels ready")
