"""Four hexagonal lanterns. The turned wood base floats at z=0.
The six pictures are pieces of coloured paper between bamboo reeds.
Metres at export, centimetres at the workbench.
"""
from bian_mesh import *

# The same grip is used by the reader on every lantern. The other panels
# remain visible as the boat turns with the flow.
GRIP=(-24.1,0.,12.4)
NAMES=['PinwheelLamp','SoundingLamp','SchoolLamp','ApricotLamp']
PAPER=['HempPaper','PaperScreen','ColdPaper','PaperScreen']
RIM=['VermilionSeal','WovenGold','SeaFoam','JewelPaper']
INK='HideInk'
RED='HideRed'
GOLD='WovenGold'
BLUE='HideBlue'
WHITE='HempPaper'

def picture(m,style,i):
    a=i*tau/6
    n=X*cos(a)+Y*sin(a)
    along=Y*cos(a)-X*sin(a)
    base=n*(17.8*cos(pi/6)+.075)+Z*23.9
    def loc(u,v,z=0.):return base+along*u+Z*v+n*z
    def panel(tint,uv,layer=0):
        a=m.ids([loc(u,v,.044*layer) for u,v in uv])
        area=sum(p[0]*q[1]-p[1]*q[0] for p,q in zip(uv,uv[1:]+uv[:1]))
        assert abs(area)>.001
        m.face(tint,a if area>0. else a[::-1])
    def disc(tint,u,v,r,layer=0,h=None,n=16):
        h=r if h is None else h
        panel(tint,[(u+cos(tau*j/n)*r,v+sin(tau*j/n)*h) for j in range(n)],layer)
    def arcstrip(tint,u,v,r,w,lo,hi,layer=0,n=16):
        m.patch(tint,[[loc(u+q*cos(t),v+q*sin(t),layer*.044) for t in arc(lo,hi,n+1)] for q in (r-w/2,r+w/2)],flip=True)
    def strip(tint,pts,w,layer=0):
        for p,q in zip(pts,pts[1:]):
            du=q[0]-p[0];dv=q[1]-p[1];gain=w*.5/hypot(du,dv)
            corners=[(u-dv*gain*l,v+du*gain*l) for (u,v),l in [(p,1),(p,-1),(q,-1),(q,1)]]
            panel(tint,corners,layer)
    for d in (-1,1):
        strip(RED,[(-7.7,10.47*d),(-7.7,8.61*d),(-5.97,8.61*d),(-5.97,10.47*d),
                   (5.97,10.47*d),(5.97,8.61*d),(7.7,8.61*d),(7.7,10.47*d)],.45)
    if i%3:
        # Ruyi framed paper windows. On the two broad sides the motif
        # is repeated in reverse orientation as the lamp turns.
        arcstrip(RED,0,0,4.35,.46,0,tau,0,27)
        for j in range(4):
            a=tau*j/4
            panel(GOLD,[(r*cos(t),r*sin(t)) for r,t in [(1,a),(4.6,a-.42),(7.7,a),(4.6,a+.42)]],1)
        disc(RIM[style],0,0,1.48,2)
        return
    if style==0:
        strip(INK,[(0,.8),(-1.45,-9)],.65)
        for j in range(5):
            a=tau*j/5
            def rotate(u,v):return u*cos(a)-v*sin(a),u*sin(a)+v*cos(a)+1.1
            panel([RED,BLUE,RED,BLUE,RED][j],[rotate(*p) for p in [(0,0),(4.05,-2.15),(6.86,.63),(2.9,1.88)]],1+j*.1)
            panel(GOLD,[rotate(*p) for p in [(.33,.08),(3.9,-1.4),(4.9,.42)]],2)
        disc(INK,0,1.1,1.43,3)
        disc(WHITE,0,1.1,.77,4)
    elif style==1:
        # The hull is a continuous cut silhouette with a triangular sail.
        for j in range(3):
            y=-5.3-j*1.51
            strip(BLUE,[(-6+j*.71,y),(-3,y+.43),(1,y-.11),(6.18-j*.61,y+.48)],.55)
        panel(INK,[(-7.47,-1.36),(-4.18,-4.),(4.57,-4.),(7.55,-1.79),(1.7,-2.6),(-3.9,-2.43)])
        strip(INK,[(-1.2,-2.77),(-1.2,7.57)],.66,1)
        panel(RED,[(-.6,.12),(-.6,7.2),(2.76,4.71),(5.94,-.41)],1)
        for j in range(3):
            strip(GOLD,[(-.6,1+j*1.8),(4.91-j,1+j*1.8)],.19,2)
        panel(BLUE,[(-5.64,-1.02),(-1.9,5.45),(-1.92,-.46)],1)
        disc(RED,-5.1,6.4,1.85)
    elif style==2:
        disc(INK,0,0,6.61,1,n=24)
        disc(WHITE,0,0,5.94,2,n=24)
        for j in range(6):
            a=tau*j/6
            panel(BLUE if j%2 else RED,[(r*cos(t),r*sin(t)) for t,r in
                  [(a-.36,5.85),(a+.36,5.85),(a+.61,4.59),(a,2.92),(a-.61,4.59)]],3+j*.1)
            strip(INK,[(r*cos(a),r*sin(a)) for r in (1.5,3.6)],.43,4)
        disc(GOLD,0,0,2.,5,n=6)
        disc(INK,0,0,1.3,6,n=6)
        strip(RED,[(-7.31,-5.1),(-4.51,-7.37),(-.3,-8.17)],.61,3)
    else:
        # The double eye, little copper brow mirror and fringed beard
        # recall the lion at the east gate.
        for d in (-1,1):
            disc(RED,5.56*d,4.38,1.83,1,2.38)
        disc(RED,0,0,6.06,2,5.63)
        for j in range(5):
            panel(INK,[(j*2.-5.,-3.2),(j*2.-4.,-8.13+abs(j-2)*.95),(j*2.-3.,-3.2)],3)
        for d in (-1,1):
            disc(INK,2.99*d,.78,3.06,4)
            disc(WHITE,2.99*d,.78,2.33,5)
            disc(INK,2.73*d,.54,1.37,6)
            disc(WHITE,2.13*d,1.3,.52,7)
            disc(RED,2.24*d,-3.47,2.58,7,1.17)
        disc(GOLD,0,4.51,1.89,8)
        disc(INK,0,4.51,1.01,9)
        disc(GOLD,0,-2.54,1.73,8,1.11)
        disc(WHITE,0,-2.4,.6,9)

def author():
    for style,name in enumerate(NAMES):
        m=Kit(name)
        m.part='Cedar float'
        m.lathe('Oak',(0,0,0),[(-6.67,14.2),(-1.6,22.6),(3.,23.7),(5.,21.9),(5.57,15.)],18)
        m.ring('Burnished',(0,0,3.06),23.45,.61,24)
        m.lathe('Vermilion',(0,0,5.),[(0.,13.),(3.,15.),(5.5,17.29)],12)
        for j in range(11):
            a=(j-5)*tau/12
            n=V((cos(a),sin(a),0));w=V((-sin(a),cos(a),0))
            # Two rows of paper lotus petals folded along their spine.
            t=[(17.1,4.7,0),(19.83,5.87,3.83),(22.15,8.32,3.41),(24.4,12.2,.01)]
            petal=[[n*(r-.42*abs(v))+w*width*v+Z*(z-.61*abs(v)) for v in (-1.,0.,1.)] for r,z,width in t]
            m.patch(RIM[style],petal,True)
            m.patch('MoonScale',petal,True,flip=True)
        m.part='Bent willow handle'
        for d in (-1.,1.):
            m.rod('Oak',(-17.,8.2*d,5.),(-24.1,7.5*d,12.4),.86)
            m.rod('GoldCord',(-24.1,5.7*d,12.4),(-24.1,8.1*d,12.4),1.2,10)
        m.rod('MadderOil',(-24.1,-8.71,12.4),(-24.1,8.71,12.4),.97,10)
        m.part='Silk and bamboo'
        # The silhouette is a hexagon with flats normal to X.
        m.rod(PAPER[style],(0,0,11.),(0,0,36.4),17.8,6,smooth=False,angle=pi/6)
        for z in [10.27,35.29]:
            m.rod('HideInk',(0,0,z),(0,0,z+1.92),18.27,6,smooth=False,angle=pi/6)
            m.rod(GOLD,(0,0,z+.84),(0,0,z+1.31),18.51,6,smooth=False,angle=pi/6)
        for j in range(6):
            a=(j+.5)*tau/6
            m.post(INK,17.81*cos(a),17.81*sin(a),11.,25.5,.62,6)
            picture(m,style,j)
        m.part='Lidded blossom'
        m.lathe('MadderOil',(0,0,37.),[(-.7,17.5),(.79,20.),(2.6,15.),(4.3,10.7),(5.,6.31)],12)
        m.ring(GOLD,(0,0,37.97),19.75,.55,24)
        for j in range(12):
            a=j*tau/12
            m.rod(RIM[style],(19.5*cos(a),19.5*sin(a),38.12),(5.*cos(a),5.*sin(a),42.23),.64,6,.395)
        m.lathe('Burnished',(0,0,42.),[(0.,6.1),(1.29,6.94),(2.47,4.1),(3.,3.32)],14)
        m.lathe('Wick',(0,0,44.),[(0.,1.58),(2.18,2.11),(4.71,1.56),(8.75,.03)],10)
        m.v=[(x*.01,y*.01,z*.01) for x,y,z in m.v]
        m.uv=[(x*.01,y*.01) for x,y in m.uv]
        yield m
