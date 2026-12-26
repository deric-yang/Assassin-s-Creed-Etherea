"""Additional guard poses. Use the current watch skeleton."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from booth_import import bring
bring('GateClerk','OnDuty',False)
bring('GateClerk','Posts',False)
