"""The courier takes a two-hand roller from the fire watch.
Local components in metres, +X towards the river. One timed representation
drives the line profile, roller, reach target, acceleration and camera path.
"""
from tea_motion import *
import watch
from math import pi
REV='Watch01'
CLIP='Roller'
from watch_path import LIFE,START,SPAN,TA,TB,V,DX,HALF,PALM,HEIGHT,SAG,phase,raise_roller

def leg(a,t,s,press,f):
    # Flexion at the thigh and extension at the knee are independent.
    # Hold bone lengths exactly by rotating each segment as a rigid link.
    lo,up,ankle,toe=[n+'_'+s for n in ('calf','thigh','foot','ball')]
    sign=1. if s=='r' else -1.
    br=span(t,3.12,4.06,4.53,5.14)
    tuck=span(t,.81,1.415,1.925,2.81)
    wave=sin((t-.876)*3.33+.52*sign)
    swingout=(1-tuck)*(1-br)
    q=radians(48+31*tuck+sign*17.3+swingout*wave*12+17*br)
    k=radians(-8-31*tuck+sign*18+br*39+swingout*11*wave)
    s1=a.axes.T@unit(np.array([sin(q),sign*(.183+.082*tuck),-cos(q)]))
    s2=a.axes.T@unit(np.array([sin(k),sign*.072,-cos(k)]))
    for n,ref,dest in [(up,lo,s1),(lo,ankle,s2)]:
        raw=a.W[n]
        target=swing(raw@a.local[ref],dest)@raw
        a.W[n]=blend(raw,target,f)
        a.P[ref]=a.P[n]+a.W[n]@a.local[ref]
    a.W[ankle]=blend(a.W[ankle],lx(22-32*br+sign*5)@a.W[ankle],f)
    a.P[toe]=a.P[ankle]+a.W[ankle]@a.local[toe]
def pose(t,a):
    u=phase(t)
    a.reset(t*.672)
    pulse=span(t,.62,.887,.948,1.21)+span(t,4.88,5.107,5.162,5.611)
    hang=span(t,.74,1.348,4.38,5.03)
    easein=span(t,.07,.616,5.163,5.744)
    lean=span(t,1.076,2.19,2.81,4.71)
    shake=sin((t-1.)*3.6)
    # The free arm stays on the bar while the second hand closes.
    a.body(lean=2.14*easein-7.7*lean+5.17*pulse,turn=1.78*hang*shake,
           roll=-2.58*hang*shake,nod=8*hang-6.2*pulse,gaze=4.84*hang*shake)
    for side,sign in [('r',1.),('l',-1.)]:
        leg(a,t,side,pulse,span(t,.91,1.48,4.349,5.075))
        goal=a.inv@np.array([DX,HALF*sign,PALM])
        hand=orient(-sign*unit(np.array([-.226*sign,.827,.535])),np.array([0,.094,-1.]))
        f=span(t,.033 if sign>0 else .139,.641 if sign>0 else .741,
               5.309 if sign>0 else 5.224,5.973 if sign>0 else 5.945)
        a.solve(t,side,goal,hand,f,-.54)
    a.record(t,a.inv@np.array([DX,0.,PALM]),np.eye(3))

def make():
    a=Skin('FerryRunner','r01','Rest',(0.,0.,0.),(1.,1.,1.),0.)
    for i in range(round(LIFE*30)+1):pose(i/30,a)
    return a

def save():
    a=make()
    worst=max(a.errors,key=lambda e:e[-1])
    print('Maximum grip drift',worst)
    assert worst[-1]<.19
    a.finish(REV,CLIP)
    doc=a.here/REV/'motion.json'
    m=json.loads(doc.read_text())
    m['animations'][CLIP]['source']='Retargeted Rest with original hand constraints and leg poses by Tools/watch_motion.py'
    doc.write_text(json.dumps(m,indent=2))
    (ROOT/'Design/watch_moves.json').write_text(json.dumps({'FerryRunner':REV}))
if __name__=='__main__':save()
