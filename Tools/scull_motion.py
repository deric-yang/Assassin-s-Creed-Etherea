"""Double-handed sweep on a bent sculling oar. Distances are in the local frame of the hull."""
from tea_motion import *
from math import tau
BASE=(-1.221,.047,.679)
FACING=163.
PIVOT=np.array([-1.865,.684,1.293])
TIP=np.array([-.421,-.212,-1.569])
GRIP=np.array([.357,-.462,.411])
TANGENT=np.array([-.006,-.371,.144])
def attitude(k):
    # Wide sweep around the thole, feathering the blade at either end of the stroke.
    h=tau*k
    return lx(5.12*sin(h))@ly(2.72*sin(h)+1.11*sin(2*h))@Rot.from_rotvec(unit(TIP)*radians(9.112*cos(h))).as_matrix()
def perform(write=True):
    host=Skin('RiverElder','r01','Rest',BASE,(1.,1.,1.),FACING)
    n=60
    for j in range(n+1):
        t=j/30;h=tau*j/n
        r=attitude(j/n)
        host.reset(0.)
        host.body(lean=5.93+3.11*sin(h-.623),turn=-.745+6.2*cos(h),roll=3.24*sin(h),nod=-2.21+1.08*cos(h-.2),gaze=7.2-4.53*cos(h-.23))
        for s,u in [('l',.013),('r',.689)]:
            target=PIVOT+r@(GRIP+u*TANGENT)
            left=s=='l'
            wrist=orient([.14,-.136,.97],[.30,-1,.04]) if left else orient([.14,-.18,-.96],[-.42,-1,.19])
            host.solve(t,s,host.inv@(target-host.origin),wrist,1.,-.372)
        host.record(t,host.axes.T@(PIVOT-host.origin),host.axes.T@r@frame(0.))
    if not write:return host
    samples=host.finish('Oar01','Scull')
    assert max(row[2] for row in host.errors)<.2
    (ROOT/'Design/scull_moves.json').write_text(json.dumps({'RiverElder':'Oar01'},indent=2))
    path=ROOT/'Content/River/Data/Punt.json'
    path.write_text(json.dumps(dict(pilot=list(np.round(100*np.asarray(BASE),6)),heading=FACING,poses=samples),separators=(',',':')))
if __name__=='__main__':perform()
