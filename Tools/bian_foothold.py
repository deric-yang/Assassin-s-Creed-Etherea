"""Re-use the actual triangulation where the old backdrop meets the new paths.

Read the GLBs of the two surveyed ridges. Import the resulting game mesh
without simplification. Do not put the distant second or third ranges in
Chaos, or add collision under the visible river or west temple staircase.
"""
from bian_mesh import *
from dyke_ground import bank_faces

def author():
    m=Kit('FenContact')
    table={}
    def vertex(v):
        if v not in table:table[v]=m.ids([v])[0]
        return table[v]
    for tri in bank_faces():
        a,b,c=map(V,tri)
        if (b-a).cross(c-a).length_squared<.00000001:continue
        m.face('Gritstone',[vertex(q) for q in tri])
    yield m
