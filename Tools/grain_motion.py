"""Drive the bow tender's palms along the stave without stretching the spar.
Time is the exact local sailing clock. A no-load idle can be replayed outside.
"""
from kite_motion import *
from grain_sweep import pike,cue,PIVOT,LENGTH
from grain_plan import HELMS
from math import pi
import json,sys
YAW=-58.
F=3.
LAST=39.
def hand(t,side,a,z):
    along=(z-a)/LENGTH
    high=cue.tip(t)
    press=span(t,13.17,15.,20.,22.17)
    space=.166+.018*high-.011*press
    drift=.027*sin((t-F)*pi)*span(t,10.,14.,19.,22.)
    return PIVOT+along*(space*(1 if side=='r' else -1)+drift)
def build(save=True,stride=1,yaw=YAW):
    actor=Skin('Hauler','r01','Rest',HELMS[0],(1.,1.,1.),yaw)
    spanmax=round(30*(LAST-F))
    worst={}
    clearance=[]
    for i in range(0,spanmax+1,stride):
        t=F+i/30.
        a,z=pike(cue.vessel(t))
        force=cue.tip(t)
        effort=span(t,13.16,15.4,19.56,22.014)
        breathe=sin((t-F)*pi+.412)
        light=cos((t-F)*pi)
        strain=sin(15.13*t)*effort
        actor.reset(.74)
        actor.body(lean=13.67+4.836*effort+1.613*breathe+.561*strain,turn=1.92+6.92*force+2.217*light,
                   roll=-2.13*light-2.211*effort,nod=3.19-28.24*force-3.622*breathe,
                   gaze=-10.74+6.34*force-2.361*light)
        for side in ['l','r']:
            reach(actor,t,side,hand(t,side,a,z),1.,-.716)
            clearance.append(np.linalg.norm((z-a)/LENGTH))
        if stride==1:actor.record(t-F,np.zeros(3),np.eye(3))
    for side in ['l','r']:
        worst[side]=max([e for e in actor.errors if e[1]==side],key=lambda e:e[-1])
        print('worst',side,worst[side],flush=True)
    if not save:return worst
    assert stride==1 and max(e[-1] for e in actor.errors)<.06
    rev='Tide01';nick='ShoreUp'
    actor.finish(rev,nick)
    f=actor.here/rev/'motion.json'
    report=json.loads(f.read_text())
    report['animations'][nick]['source']='Rest with two continuous palm constraints by Tools/grain_motion.py'
    report.update(pivot=PIVOT.tolist(),yaw=yaw,origin=HELMS[0],start=F,end=LAST)
    f.write_text(json.dumps(report,indent=2))
    (ROOT/'Design/grain_moves.json').write_text(json.dumps({'Hauler':rev},indent=2))
if __name__=='__main__':build('--write' in sys.argv,1 if '--write' in sys.argv else 5)
