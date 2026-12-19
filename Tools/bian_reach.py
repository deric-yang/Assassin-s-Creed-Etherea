"""Unit quads on a 20 cm lattice. World space in the Bian shader keeps edges phase locked."""
from bian_mesh import *

def sheet():
    m=Kit('Reach')
    m.part='Current'
    m.patch('Water',[[(x,y,0.) for x in arc(-13.06,13.06,132)] for y in arc(-5.,5.,50)],True)
    return m

def author():
    yield sheet()
