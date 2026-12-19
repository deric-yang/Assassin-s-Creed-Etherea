"""Independent suspension points shared by the Blender set and the UE rig.
Positions in metres, relative to the city. The pivot of each module is at
the top of its cord. Use the lower face of the actual beam as the support.
"""
from pathlib import Path
import json
FITTINGS=[
    # module, finish, rib pattern, scale, reach, pivot z, lamp z, distances along the wall
    ('WardenPearl','Amber',True,1.552,4.662,5.897,4.494,(5.43,)),
    ('TabletSilk','Lamp',False,1.289,4.5,9.164,8.217,(4.073,)),
    ('RampartLight','Lamp',True,1.372,4.743,14.976,13.728,(5.665,8.816)),
    ('GateRose','Amber',True,1.372,4.743,14.976,13.728,(2.387,)),
    ('SentryMoon','Amber',True,1.046,4.124,19.838,18.803,(2.452,6.082))]
def lamps():
    for key,tone,round_,k,x,z,h,sets in FITTINGS:
        length=z-h
        bound=(.322 if round_ else .242)*k
        for dist in sets:
            for s in (-1,1):
                for side in (-1,1):
                    yield key,57.5+s*x,side*dist,z,length,bound
def export():
    rows=[[k]+[round(v*100,4) for v in seq] for k,*seq in lamps()]
    assert len(rows)==28
    p=Path(__file__).resolve().parents[1]/'Content'/'River'/'Data'/'GateLamps.json'
    p.write_text(json.dumps(dict(pins=rows),indent=1)+'\n')
if __name__=='__main__':export()
