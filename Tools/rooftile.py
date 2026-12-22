"""Rebuild the clay and stone finish without touching foliage or the level."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from spring import *
for key in ('Tile','Glaze'):slate(key)
if '-TileOnly' not in u.SystemLibrary.get_command_line():slate('Grey')
u.EditorLoadingAndSavingUtils.save_dirty_packages(True,True)
