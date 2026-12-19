"""Hand-laid rope, twisted mooring lines and split-bamboo scaffolding."""
from bian_mesh import *

def lash(m,ctr,axis,r=.113,count=5,thick=.011,skew=0,key='Straw'):
    c=V(ctr);d,y,z=frame(c,c+axis+Z*skew)
    pts=[]
    for i in range(count*13+1):
        a=tau*i/13;v=thick*2.05*(i/13-count*.5)
        pts.append(c+v*d+r*(cos(a)*y+sin(a)*z)*(1+.019*sin(.4*a)))
    m.pipe(key,pts,thick,5,d)
    return pts[-1]

def coil(m,ctr,r=.232,k=4,h=.018,flatten=.82,key='Straw',tail=True):
    c=V(ctr)+Z*h
    pts=[]
    for i in range(26*k+1):
        t=i/26;a=tau*t+.13
        R=r-(k-t)*(h*2.18)+.009*sin(3*a+.45)+.006*sin(5*a-.16*t)
        p=c+V((cos(a)*R,flatten*sin(a)*R,.006*sin(2*a)+max(0,sin(a*.2))**4*.02))
        pts.append(p)
    if tail:
        pts.extend([c+V((r*.96,.132,0)),c+V((r+.041,.18,-.002)),c+V((r+.16,.224,.001))])
    m.pipe(key,pts,h,6)
    return pts[0],pts[-1]

def pole(m,a,b,r=.043):
    a=V(a);b=V(b)
    d=(b-a).normalized()
    m.rod('Bamboo',a,b,r,9,r*.889)
    m.rod('Straw',b,b+.002*d,r*.74,8)
    m.rod('Oak',b+.002*d,b+.003*d,r*.62,8)
    l=(b-a).length;s=.074
    while s<l-.036:
        p=a+d*s
        m.rod('Oak',p-.012*d,p+.008*d,r*(1.13-.11*s/l),8)
        m.rod('Straw',p,p+.008*d,r*(1.16-.11*s/l),8)
        s+=m.rng.uniform(.247,.383)

def awl(m,c,z,turn=.7):
    x,y=c
    d=V((cos(turn),sin(turn),0))
    p=V((x,y,z+.035))
    m.rod('Bamboo',p-d*.13,p+d*.18,.026,8)
    m.rod('Iron',p+d*.172,p+d*.255,.018,8,.002)
    m.rod('Iron',p+d*.149,p+d*.169,.029,8)
