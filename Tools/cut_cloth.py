"""Refresh both player cloth graphs without reimporting the rig or the textures."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import heron_import as coat
from heron_fabric import robe

if __name__=='__main__':
    coat.doublet(coat.flow.read(coat.SOURCE/'body.json'),installed=True)
    robe()
    coat.u.log("BIAN woven colour channels ready")
