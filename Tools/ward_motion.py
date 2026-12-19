"""Import the fitted spear movements."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from booth_import import bring
bring('GateClerk','OnDuty',False)
