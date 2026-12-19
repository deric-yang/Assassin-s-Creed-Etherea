"""Single-storey attached shop variants for interior party walls."""
from bian_shops import shop
from shared_walls import VARIANTS,TYPES
def author():
    for k,key in VARIANTS:
        m=shop(k,1,TYPES[key])
        m.name+=key
        yield m
