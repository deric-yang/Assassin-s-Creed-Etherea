"""Import fitted, named takes and verify frame counts on the shared rigs."""
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from booth_import import bring,ROOT,SOURCE
for name,moves in json.loads((ROOT/'Content/River/Data/Lanes.json').read_bytes()).items():
    for little,bank in [(False,'Garments'),(True,'LittleLane')]:
        wanted={k for k in moves if (k in ('Spring','Dash'))==little}
        if not wanted:continue
        src=SOURCE/name/'Prepared'/bank/'motion.json'
        info=json.loads(src.read_bytes())
        assert set(info['animations'])==wanted
        for k,spec in info['animations'].items():
            assert abs(spec['speed_mps']*100.-moves[k])<.00001
        bring(name,bank,little)
