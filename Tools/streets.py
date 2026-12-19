"""Small UE look-development pass for street materials only."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from spring import paving
import rain_cover
rain_cover.prepare()
paving()
