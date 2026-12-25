"""Plot corrections for the outlying hill courts. Preserve the front sills and the
original height of the block. Only the footprint behind the sill is shortened.
"""
from pathlib import Path
import json

def table():
    path = Path(__file__).resolve().parents[1] / 'Design/Terraces/Copse.json'
    return json.loads(path.read_bytes())

def index(key, centre):
    return (key, *[round(x, 4) for x in centre])

def adjust(objects):
    changes = {index(r['mesh'], r['p']):r for r in table()}
    for o in objects:
        item = changes.pop(index(o['mesh'],o['p']),None)
        if not item:
            continue
        if abs(o['yaw']-item['yaw'])>.001 or any(abs(a-b)>.00001 for a,b in zip(o['scale'],item['scale'])):
            raise ValueError('Stale court or canopy adjustment at '+str(o['p']))
        o.update(p=tuple(item['place']),yaw=item['face'],scale=tuple(item['extent']))
    if changes:
        raise ValueError('Review the western terrace layouts at '+str(list(changes)))

def footprint(o):
    """Keep the stair plan keyed to the parcel when a neighbouring wall is set back."""
    for r in table():
        if r['mesh']==o['mesh'] and index(r['mesh'],r['place'])==index(o['mesh'],o['p']):
            return dict(o,p=r['p'],scale=r['scale'])
    return o
