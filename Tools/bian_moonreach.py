"""The curved towpath and live Bian. Preserve 20 cm seam vertices."""
from bian_mesh import *
import bow_quay as f

def author():
    f.soundings()
    m=Kit('BowGround')
    m.part='Stone bank'
    sections=[f.START]+[f.FIRST+.5*i for i in range(161) if f.START<f.FIRST+.5*i<f.END]+[f.END]
    for s in (-1,1):
        def band(y):
            x=f.x_at(s,y)
            # Shore and floor share their seam. The shelf on the west
            # points up with X increasing along the row. Reverse on east.
            line=[(f.CUT*s,y,0.),(x,y,0.),(x,y,-5.19)]
            return line if s<0 else line[::-1]
        m.patch('Street',[band(y)[:2] if s<0 else band(y)[1:] for y in sections])
        m.patch('Stone',[band(y)[1:] if s<0 else band(y)[:2] for y in sections])
    yield m
    m=Kit('BowWater')
    m.part='Current'
    rows=[]
    for j in range(401):
        y=f.FIRST+.2*j
        a,b=f.water(y)
        rows.append([(a-.06+(b-a+.12)*i/132.,y,0.) for i in range(133)])
    m.patch('Water',rows,True)
    yield m
