"""The exact bank and water ribbons shared by the trial and dressed levels."""
from bian_mesh import *
import forks as f

def face(m,p,key='Stone'):
    points=[]
    for q in p:
        if not points or q!=points[-1]:points.append(q)
    if points and points[-1]==points[0]:points.pop()
    if len(points)>=3:m.face(key,m.ids(points))

def author():
    m=Kit('ForkShelf')
    w=Kit('ForkRun')
    # Winding follows bian_mesh: lobes meet at a common edge, never
    # overlapping faces. Both long edges are shared with Quay_Foundation.
    def bank(p,q):
        face(m,[(*p,0.),(*p,-5.13),(*q,-5.13),(*q,0.)])
    for a,b in each(f.SOUNDINGS):
        x,u,r,s,v=a
        X,U,R,S,V=b
        def flat(l,h,L,H):
            face(m,[(x,l,0.),(X,L,0.),(X,H,0.),(x,h,0.)])
        flat(f.LO,u,f.LO,U)
        flat(v,f.HI,V,f.HI)
        bank((X,U),(x,u))
        bank((x,v),(X,V))
        if s>r or S>R:
            flat(r,s,R,S)
            bank((x,r),(X,R))
            bank((X,S),(x,s))
        if X==f.SOUNDINGS[-1][0]:bank((X,V),(X,U))
        if x==13.:
            for low,high in [(f.LO,u),(r,s),(v,f.HI)]:bank((x,high),(x,low))
        for lo,hi,L,H in [(u,r,U,R),(s,v,S,V)]:
            # Keep the same displacement density as the Bian river panels.
            rows=[]
            count=max(5,round((X-x)*4.1))
            for i in range(count+1):
                t=i/count
                j=lo+(L-lo)*t
                k=hi+(H-hi)*t
                rows.append([(x+(X-x)*t,j+(k-j)*n/31.,0.) for n in range(32)])
            w.patch('Water',rows,True,True)
    yield m
    yield w
