import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from canopy import *
for key in ('Tile','Glaze','Grey'):slate(key)
for key in ('Willow','Bud','Laurel','Moss','Reed','Green'):leaf(key)
u.EditorLoadingAndSavingUtils.save_dirty_packages(True,True)
u.log('BIAN ceramic highlights and leaf transmission')
