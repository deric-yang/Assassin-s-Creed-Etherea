"""The lighter Swift with hinged stem, silk-marked cargo and a fixed-length pike."""
from bian_mesh import *
from bian_goods import lamp,crate,cask,weave
from bian_traffic import keel,cabin
from grain_rig import *
from bian_fairwater import fittings,roll
def sack(m,x,y,z,a,b,h,turn=0.,ink=False):
    m.part='New season rice'
    d=V((cos(turn),sin(turn),0))
    q=Z.cross(d)
    o=V((x,y,z))
    def point(t,v):
        rounded=lambda v:(1. if v>=0 else -1.)*abs(v)**.618
        end=(.153+.865*sin(pi*v)**.539)
        index=rounded(cos(t))
        rr=1.+.027*sin(t*5.-.3)+.019*cos(t*12.+v*5.)
        return o+d*(a*end*index*rr)+q*(b*end*rounded(sin(t))*rr)+Z*(h*(v+.019*sin(t*4)*sin(pi*v)))
    m.profile('Hemp' if ink else 'Cream',[[point(tau*j/16,v) for j in range(16)] for v in (.0,.05,.139,.34,.56,.742,.879,.954,1.)],True,True)
    for j,t in enumerate((.0,pi/2.,pi,1.5*pi)):
        f=lambda v:point(t,v)-o
        m.pipe('Cord' if j%2 else 'Straw',[o+f(v)+V((f(v).x,f(v).y,0))*.033 for v in arc(.013,.99,9)],.009 if j%2 else .012)
    m.ring('Straw',o+Z*h*.991,.051,.011)
    if ink:
        m.box('Rag',o+d*.078+Z*(h+.006),(.161,.071,.012),turn*180/pi)
        m.box('Tabard',o+d*.114+Z*(h+.013),(.038,.047,.004),turn*180/pi)
def hull():
    m=Kit('Tidegrain')
    keel(m,False);cabin(m,False);fittings(m)
    m.part='Folded spar cheeks'
    x,_,h=HINGE
    for sign in [-1,1]:
        s=sign
        m.box('Charred',(x,s*.251,.814),(.93,.207,.206))
        m.box('Oak',(x,s*.251,1.418),(.283,.173,1.394))
        m.beam('Timber',(x+.418,s*.252,.866),(x,s*.252,1.618),.18,.182)
        for z in [1.073,1.603,1.845,2.087]:
            m.box('Iron',(x,s*.251,z),(.311,.194,.058))
            for w in [-1,1]:m.melon('Burnished',(x+s*w*.078,s*.353,z),.021,.017,.021)
        m.rod('Iron',(x,0.,h),(x,s*.393,h),.096,14)
        m.rod('Brass',(x,s*.381,h),(x,s*.421,h),.072,12,.059)
        m.rod('Cord',(x+.391,s*.271,.793),(x+.533,s*.383,1.068),.027,7)
    # Low transverse plinth, no towers in the sweep of the mast.
    m.box('Timber',(x,0,.783),(.673,.873,.137))
    x,y,h=WHEEL
    m.part='Gearing'
    m.box('Timber',(x+.237,y,.792),(.416,.813,.173))
    for s in [-1,1]:
        m.beam('Oak',(x+.241,y+s*.303,.794),(x+.278,y+s*.118,h),.136,.134)
        m.box('Brass',(x+.248,y+s*.299,.932),(.165,.175,.056))
    m.box('Charred',(x+.274,y,h),(.176,.469,.329))
    for j in range(4):
        m.ring('Straw',(x+.242+.029*j,y,h),.268,.024,23,X)
    for s in [-1,1]:
        m.cord('Cord',(x+.375,y+s*.183,h+.027),(HINGE[0]+.135,.365,1.732+.22*s),.013,.021,7)
    for xx,yy,zz in HELMS:
        m.part='Grip boards'
        for v in range(-2,3):
            a=xx+.136*v
            m.box('Deck',(a,yy,zz-.047),(.128,.649,.094))
            for s in [-1,1]:m.post('Iron',a,yy+.273*s,zz-.013,.018,.012,6)
    for s in [-1,1]:
        for k in range(2):
            xx=-2.69+k*1.23
            yy=s*1.215
            for j in range(2):
                sack(m,xx,yy,.718+j*.316,.491,.243,.335,-.026*s,j==1)
        for k in range(4):m.ring('Straw',(.252,.715*s,.743+.031*k),.171+.026*k,.018,17)
        m.part='Prow bands'
        for j in range(2):
            points=[]
            for xx,w,z in [(2.481,1.438,.677),(3.594,1.285,.769),(4.862,.958,.954),(5.627,.513,1.169),(6.094,.218,1.276)]:
                points.append((xx,s*(w+.081),z+.198-j*.134))
            m.pipe('Brass',points,.013,6)
        m.melon('Charred',(5.578,s*.599,1.178),.173,.044,.125,16,7)
        m.ring('Burnished',(5.579,s*.635,1.177),.098,.017,19,Y)
        m.melon('Hemp',(5.585,s*.641,1.167),.06,.032,.058,13,6)
        m.rod('Iron',(5.613,s*.632,1.167),(5.613,s*.676,1.167),.038,10)
        m.part='Quay lights'
        m.post('Timber',-4.427,s*1.266,.929,.907,.062,8)
        m.rod('Bamboo',(-4.427,s*1.266,1.756),(-4.427,s*.812,1.756),.029,7)
        lamp(m,-4.431,s*.897,1.468,.533,'Amber',True,.244)
    for j in range(2):
        for k in range(3-j):
            sack(m,.396+.791*k+.33*j,-.813,.735+j*.351,.388,.391,.376,.129*(-1)**k,j==1)
    for j in range(3):
        sack(m,3.312+j*.574,.643-j*.063,.816+j*.084,.297,.337,.329,.149*j,j%2==0)
    for j in range(2):
        sack(m,3.563+j*.562,.521,.816+.325+j*.09,.324,.267,.312,-.11,j%2==1)
    # Knotted lines bind the sacks rather than crossing the work area.
    for j in range(5):
        xx=.34+.414*j
        m.pipe('Cord',[(xx,-1.331,.791),(xx,-1.197,1.292),(xx,-.877,1.499),
                       (xx,-.567,1.411),(xx,-.267,.786)],.013)
        m.ring('Brass',(xx,-1.341,.927),.069,.015,10,X)
    for j in range(3):
        m.pipe('Straw',[(3.159,.341,.954),(3.644,.382+.137*j,1.47),(4.213,.354+.173*j,1.558),(4.785,.639,.989)],.014)
    return m

def pole():
    m=Kit('TidePole')
    m.part='Hand bound stave'
    length=4.244
    m.rod('Bamboo',(.0,0,0),(length-.018,0,0),.03,13,.026)
    for k in range(14):
        t=.128+k*.284
        m.rod('ReedOil',(t,0,0),(t+.022,0,0),.033,11,.031)
    for a,w in [(.014,.205),(.34,.971),(3.823,.18)]:
        m.rod('Vermilion',(a,0,0),(a+w,0,0),.031,12,.031)
        for j,x in enumerate(arc(a,a+w,int(w/.039))):
            m.ring('Straw' if j%5 else 'Cord',(x,0,0),.031,.003,9,X)
    m.rod('Brass',(0.,0,0),(.092,0,0),.033,11)
    m.rod('Iron',(length-.217,0,0),(length,0,0),.031,12,.034)
    m.melon('Burnished',(length,0,0),.045,.045,.045,20,12)
    return m
def reel():
    m=Kit('TideCrab')
    m.part='Eight peg handwheel'
    m.rod('Timber',(-.164,0,0),(.416,0,0),.096,15,.087)
    m.rod('Brass',(-.161,0,0),(-.126,0,0),.098,15)
    for x in [-.026,.052,.189,.333]:m.ring('Brass',(x,0,0),.102,.023,20,X)
    for r,u,key in [(.158,.021,'Brass'),(.291,.049,'Timber'),(.378,.027,'Iron'),(.343,.037,'Vermilion')]:
        m.ring(key,(0,0,0),r,u,32,X)
    for j in range(8):
        a=tau*j/8.
        d=Y*cos(a)+Z*sin(a)
        m.rod('Oak',d*.112,d*.382,.035,8,.029)
        m.rod('Iron',d*.125,d*.158,.041,8)
        v=d*.346
        m.rod('Timber',v,v-X*.214,.027,10)
        m.rod('Brass',v-X*.054,v-X*.078,.034,10)
        m.rod('Burnished',v-X*.194,v-X*.219,.035,10,.026)
        m.rod('Burnished',v+X*.042,v+X*.059,.028,8,.023)
    return m
def spar():
    m=Kit('TideSpar')
    m.part='Bound spruce'
    # The standing end folds aft, with the gathered cloth above the shaft.
    m.post('Oak',0,0,-.157,7.055,.132,17,.067)
    for z in [.23,.62,1.71,2.19,2.841,3.953,5.144,5.563,6.337,6.576,6.837]:
        r=.14-z*.009
        m.post('Iron',.0,.0,z,.071,r,15)
        for j in range(3):m.ring('Straw',(0.,0.,z-.017*j),r,.008,12)
    m.post('Brass',0,0,6.872,.095,.085,12,.047)
    m.melon('Burnished',(0,0,6.967),.047,.047,.086,13,7)
    for s in [-1,1]:
        m.beam('Timber',(0,s*.039,6.453),(FACE,s*1.392,TOP),.074,.074)
        m.cord('Straw',(.043,0.,6.839),(FACE,s*1.335,TOP),.057,.012,12)
        m.cord('Cord',(.04,0.,6.744),(.166,s*.764,TOP+.012),.018,.009,10)
        m.rod('Brass',(.143,s*1.354,TOP+.124),(.143,s*1.354,TOP-.063),.033,9)
    # A narrow pennon streamed inboard. Keep the standing end below the height of the ball.
    grid=[]
    for t in arc(0.,1.,16):
        col=[]
        for u in arc(0.,1.,5):
            v=t*(1.-(1.-abs(u*2-1))*.177)
            col.append((-.044-.956*v,.042+v*.111*sin(v*8.+u*.4),6.835-.242*u-.133*v+.063*sin(v*7.)))
        grid.append(col)
    m.patch('Madder',grid,True)
    m.pipe('Straw',[a[0] for a in grid],.01,5)
    return m
def leaf(j):
    m=Kit(f'TideFold{j+1:02}')
    m.part='Bound linen'
    def pos(t,a):
        v=(j+t)/16.
        w=width(v)
        # Keep the crease and shared hinge edges exactly matched.
        q=2*a-1.
        rip=.0043*sin(pi*t)*sin(27*q+12*v)+.0029*sin(t*pi*2)*sin(51*q)
        return V((rip,w*q,-PLEAT*t))
    nv,nu=5,28
    ids=[m.ids([pos(y/nv,x/nu) for x in range(nu+1)]) for y in range(nv+1)]
    for y in range(nv):
        for x in range(nu):
            ij=[(y,x),(y+1,x),(y+1,x+1),(y,x+1)]
            m.face('SwiftLoom',[ids[b][a] for b,a in ij],[(a/nu,1.-(j+b/nv)/16.) for b,a in ij],True)
    for a in (0.,1.):
        m.pipe('Hemp',[pos(t,a) for t in arc(0,1,nv)],.0075,5,X)
    return m
def yard():
    m=Kit('TideBatten')
    m.part='Thin bamboo batten'
    m.rod('Bamboo',(0.,-1.406,0.),(0.,1.406,0.),.026,10)
    for j in range(13):
        y=(j-6)*.222
        m.rod('ReedOil',(0,y-.022,0),(0,y+.021,0),.029,8)
        m.ring('Hemp',(0,y+.012,0),.029,.004,8,Y)
    for s in [-1.,1.]:
        m.rod('Brass',(0,s*1.38,0),(0,s*1.425,0),.031,9,.021)
    return m
def line():
    m=Kit('TideLine')
    m.post('Straw',0,0,0,1.,.012,7)
    return m
def author():
    yield hull()
    yield roll()
    yield pole()
    yield reel()
    yield spar()
    yield yard()
    yield line()
    for j in range(16):yield leaf(j)
