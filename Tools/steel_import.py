"""Bring in the linked sword forms; retain the shared rig."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from booth_import import bring
bring('FerryRunner','Steel',False)
