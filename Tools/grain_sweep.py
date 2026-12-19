"""Numerical rehearsal of the crossing with a held grain boat.
The rail beam is the one on Rainbow with x = 4.02 m. +X points down the deck.
"""
import sys,math,json
from pathlib import Path
import numpy as np
import passage,canal,grain_clock as cue
ROOT=Path(__file__).resolve().parents[1]
AXIS=4.02
BEAM_HEIGHT=4.55*(1.-(AXIS/17.)**2)-.372
# Tip cap diameter 90 mm. The strap is a decagon of radius 168 mm.
DOCK=np.array([AXIS,-4.539,BEAM_HEIGHT-.168*math.cos(math.pi/10.)-.045])
PIVOT=np.array([4.015,-.941,2.158])
LENGTH=4.244
HOLD=3.52
def pike(b):
    """A full-length stave rolls into the beam, then withdraws below it.
    The hands guide the stave between them while the cap bears on the iron.
    """
    a=np.array(canal.basis(b['yaw'],b['pitch'],b['roll']))
    w=PIVOT
    p=b['pole']
    aim=(DOCK-np.array([b['x'],b['y'],b['z']]))@a.T
    d=aim-w
    f=d/np.linalg.norm(d)
    down=math.radians(11.5)
    h=np.array([math.cos(down),0.,math.sin(down)])
    d=h*(1-p)+f*p
    d/=np.linalg.norm(d)
    r=HOLD+(np.linalg.norm(aim-w)-HOLD)*p
    # Curl over the bow outside the curved beams. Withdraw along the same side.
    head=w+r*d
    world=np.array(canal.where(b,head))
    blend=cue.smooth(world[2],2.04,2.84)
    stop=DOCK[1]-.32*(1.-p)
    if blend>0. and p>0. and world[1]>stop:
        world[1]+=blend*(stop-world[1])
        head=(world-np.array([b['x'],b['y'],b['z']]))@a.T
        d=head-w
        d/=np.linalg.norm(d)
    return head-LENGTH*d,head
def phases(t):
    """Vectorised inverse test counterpart. Return signed coordinates without wrapping."""
    r=lambda a,b:np.where(t<=a,0,np.where(t>=b,t-(a+b)*.5,(b-a)*((t-a)/(b-a))**3*(1-.5*(t-a)/(b-a))))
    return -32.9+cue.CRUISE*(t-r(10.,15.))+cue.FAST*r(21.2,26.2)-cue.EXTRA*r(cue.TURN,cue.ON)
def gap(along,u,r,returning):
    """Earliest legal launch phases, including those displaced by passing boats."""
    low,high=passage.occupancy(1,returning)
    wait=np.zeros_like(along)
    for _ in range(7):
        now=along+wait
        delta=np.zeros_like(along)
        for i in range(4):
            if not i:
                start,end=r;q=(now+48.)%cue.LOOP-48.
            else:
                start,end=low,high;q=(-32.9+cue.CRUISE*now+70.1*i+140.2)%280.4-140.2
            delta=np.maximum(delta,np.where((q>start-.0001)&(q<end), (end-q)/(1. if not i else cue.CRUISE),0.))
        wait+=delta
        if delta.max()<1.e-9:break
    assert delta.max()<1.e-8
    return wait
def punt(returning):
    W0=1.746
    limits=cue.reserve(returning)
    t=np.linspace(0,passage.LIMITS[1],485)
    X,Y,W,L=np.array([passage.box(passage.move(1,a,returning)) for a in t]).T
    s=np.arange(-48.,cue.LOOP-48.,.02)
    wait=gap(s,t,limits,returning)
    best=[1.e3]*4
    for block in np.array_split(s+wait,40):
        age=block[:,None]+t[None,:]
        f=(age+48.)%cue.LOOP-48.
        for j in range(4):
            q=phases(f) if not j else -32.9+cue.CRUISE*f+70.1*j
            delta=Y-((q+140.2)%280.4-140.2)
            g=np.maximum(abs(X-3.15)-(1.71 if j else W0)-W,np.maximum(delta-(6.371 if j else 8.41),-delta-8.737)-L)
            best[j]=min(best[j],float(g.min()))
    return dict(returning=returning,window=limits,samples=s.size*t.size,minimum=best,
                delay=float(wait.max()),mean=float(wait.mean()),free=float(np.mean(wait==0)))
def sweep():
    T=np.linspace(-48.,cue.LOOP-48.,18501)
    shifted=phases(T)
    official=-32.9+cue.CRUISE*T
    miss=[float((shifted-official).min()),float((shifted-official).max())]
    space=70.1+miss[0]-8.737-8.41
    bounds=[np.inf]*3;maximum=[-np.inf]*3
    seated=[]
    for t in np.arange(8.,26.,.0125):
        b=cue.vessel(t)
        a,z=pike(b)
        assert np.linalg.norm(a-PIVOT)>.232 and a[2]>.905, (a,t)
        p0,p1=(np.array(canal.where(b,x)) for x in (a,z))
        bounds=np.minimum(bounds,np.minimum(a,z));maximum=np.maximum(maximum,np.maximum(a,z))
        assert abs(np.linalg.norm(p1-p0)-LENGTH)<1.e-6
        if cue.HOLD<t<20.11:seated.append(np.linalg.norm(p1-DOCK))
    report=dict(lag=miss,room=space,pole_bounds=[bounds.tolist(),maximum.tolist()],
        seat_m=float(max(seated)),pole_samples=len(seated),trips=[punt(False),punt(True)])
    return report
if __name__=='__main__':
    data=sweep()
    print(json.dumps(data,indent=1))
    path=ROOT/'QA/GrainSweep.json'
    path.write_text(json.dumps(data,indent=1))
    assert min(min(v['minimum']) for v in data['trips'])>.12
    assert data['room']>30. and data['seat_m']<.0001
    assert data['pole_bounds'][1][0]<8.36
