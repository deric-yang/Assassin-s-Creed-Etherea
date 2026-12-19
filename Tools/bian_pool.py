"""One-shot ring travelling across a fixed patch, plus droplets at contact."""
from bian_mesh import *
from bian_weather import pane

def author():
    m=Kit('LampRipple')
    m.part='Capillary wave'
    n=20
    r=1.46
    stamps=arc(.125,.875,n)
    rows=[m.ids([(a,b,.014) for a in arc(-r,r,n)]) for b in arc(-r,r,n)]
    for j in range(n):
        for i in range(n):
            order=[(j,i),(j,i+1),(j+1,i+1),(j+1,i)]
            m.face('Disturbance',[rows[y][x] for y,x in order],[(stamps[x],y/n) for y,x in order],True)
    m.part='Beads'
    u=m.rng.uniform
    for j in range(1,29):
        a=j*2.4
        d=X*cos(a)+Y*sin(a)
        side=Z.cross(d)
        surf=d*u(.113,.182)+Z*.013
        k=u(.004,.0127)
        pane(m,'Disturbance',surf,side*k,Z*k*1.21,j)
        pane(m,'Disturbance',surf,d*k,Z*k*1.21,j)
    yield m
