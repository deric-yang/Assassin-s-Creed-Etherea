"""Rebuild only the local look-development materials. Also invoked by surfaces.py."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from spring import *
import_tex()
all_rain()
u.EditorLoadingAndSavingUtils.save_dirty_packages(True,True)
u.log('BIAN wet market materials ready')
