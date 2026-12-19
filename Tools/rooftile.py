"""Rebuild the clay and stone finish without touching foliage or the level."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from spring import *
for key in ('Tile','Glaze','Grey'):slate(key)
u.EditorLoadingAndSavingUtils.save_dirty_packages(True,True)
