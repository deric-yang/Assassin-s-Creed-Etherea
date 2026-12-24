"""Publish the same greyscale coverage used for footsteps and the atlas."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from river_fields import prepare
prepare('T_Loam',True)
