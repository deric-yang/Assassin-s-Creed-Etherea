"""Verify source receipts and import missing surface maps without rebuilding other shaders."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from surface_lib import *
import_tex()
u.EditorLoadingAndSavingUtils.save_dirty_packages(True,True)
u.log('BIAN scanned surfaces checked')
