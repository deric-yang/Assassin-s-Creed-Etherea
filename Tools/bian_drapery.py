"""Cloth tension, stitches, weighted fringe and wind. UV.y is distance from the supporting line."""
from bian_mesh import *
DYES=('Madder','Woad','Hemp')
def curtain(m,key,anchor,w,h,sag=0.,hem=.04,turn=0.,torn=False,n=18,stretch=0,gradient=0):
    # Front in +X. Suspended at the upper edge and cut apart near the bottom.
    c=V(anchor);pin=V((cos(turn),sin(turn),0));right=V((-sin(turn),cos(turn),0))
    rng=m.rng;u=rng.uniform;folds=max(3,int(w*3.83))
    wave=u(0,6.28);wear=u(.44,.766)
    cuts={rng.randint(1,n-1):u(.10,.41) for i in range(max(1,n//8))} if torn else {}
    def pt(i,t):
        f=i/n;a=f-.5
        st=sin(pi*f)
        top=(f-.5)*gradient-sag*st
        ha=top-h*t*(1.-cuts.get(i,0.)*t**6)
        ha-=sag*t*.612*st+hem*t**2*(.74*sin(7*pi*f+wave)+.412*cos(12*pi*f))
        if torn:ha+=.029*t**5*sin(39.1*i+wave)
        s=(.032+.068*t)*sin(tau*folds*f+wave-t*.92)+.026*t*sin(tau*f*(2*folds+1)+2*t)
        drift=stretch*t**1.4+.026*sin(2*pi*t)*st
        return c+right*(a*w-.026*t*st)+Z*ha+pin*(.028+s+drift)
    lines=10 if h>.51 else 6
    ids=[m.ids([pt(i,j/lines) for i in range(n+1)]) for j in range(lines+1)]
    for j in range(lines):
        for i in range(n):
            q=[(j,i),(j+1,i),(j+1,i+1),(j,i+1)]
            m.face(key,[ids[a][b] for a,b in q],[(b/n,a/lines) for a,b in q],True)
    if torn:
        for i in range(n+1):
            if i%2:continue
            # Split a narrow strip, still sewn to the lower hem for matching motion.
            a=pt(i,1.);t=u(.025,.125)
            bits=[a,a+right*.015,a+right*.028+pin*.035-Z*t,a+right*.026+pin*.035-Z*t]
            m.face(key,m.ids(bits),[(i/n,1.),(i/n+.008,1.),(i/n+.01,1.02),(i/n+.008,1.02)])
def hang_chain(m,x,y,z,count=3,k=.718,dye='Lamp',top=.134):
    from bian_goods import lamp
    y0=y
    for j in range(count):
        r=k*(1.-.068*j)
        hl=(.39+top)*r
        lamp(m,x,y,z-hl,r,dye,True,top+.014)
        z-=hl+.583*r
        top=.24
def sales_cloth(m,k,dye):
    # Dyed bolt thrown over the front of the stall with an uneven hand-stitched edge.
    curtain(m,DYES[(k+1)%3],(.545,0,.85),2.415,.51,.049,.039,0,k in (3,4),28,.036)
    m.box('Oak',(.542,0,.836),(.053,2.586,.059))
    for side in (-1,1):
        y=side*1.167
        m.beam('Timber',(.441,y,.156),(.52,y,.829),.065,.076)
        m.rod('Brass',(.529,y,.832),(.606,y,.832),.022,9)
        for i in range(4):
            p=-.416+(.013 if i%2 else -.002)
            m.ring('Straw',(p,side*1.326,.96+i*.024),.058,.011,9)
