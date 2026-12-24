"""Matched end bays. Build from the actual shop and open loft masters."""
from roof_returns import VARIANTS
from shared_walls import TYPES
from bian_shops import shop
from bian_trusses import loft

def author():
    for key,(levels,k,face,_) in VARIANTS.items():
        if key=='OilLoft':
            yield loft('CottonLoft',meeting=key)
        else:
            yield shop(k,levels,TYPES.get(face,()),meeting=key)
