"""The runner holds the two handles of each of the four votives.
The last 470 ms of the approach play separately. Times below are measured since E.
"""
from kite_motion import Skin, PchipInterpolator, reach, ROOT, np, span, ease, json
import sys
from scipy.spatial.transform import Rotation as Rot, Slerp

def anchor(t):
    lift=ease(t,1.606,1.974)
    push=min(max((t-1.734)/.406,0.),1.)
    return .46+.243*push*push, .184+.121*lift
def grip(t,d):
    x,z=anchor(t)
    withdraw=ease(t,2.143,2.51)
    return np.array([x-.067+.064*withdraw,d*(.202+.059*withdraw),z+.183+.047*withdraw])

def take(save=False):
    p=Skin('FerryRunner','Pier01','Kneel',(0.,0.,0.),(1.,1.,1.),0.)
    trace=PchipInterpolator([.47,1.112,1.419,2.31,2.877,3.658,4.198,4.885,5.969],
                           [0.,.681,1.111,2.03,2.621,3.039,3.89,4.273,5.19])
    release_hold=(1.384,2.145)
    for j in range(166):
        t=.47+j/30
        p.reset(float(trace(min(t,5.969))))
        reach_in=span(t,.731,1.39,1.661,2.002)
        send=span(t,1.871,2.219,2.514,3.427)
        watching=span(t,1.264,2.138,4.381,5.672)
        p.body(lean=22.34*reach_in+6.8*watching+17.14*send,
               nod=-10.84*reach_in-6.41*send-14.64*watching,gaze=7.21*span(t,2.52,3.82,4.31,5.427))
        x,z=anchor(t)
        for s,d in [('l',-1.),('r',1.)]:
            w=span(t,.869+.063*d,release_hold[0],release_hold[1]+.208,2.951+.029*d)
            reach(p,t,s,grip(t,d),w,-.31-.352*send)
        p.record(t,p.axes.T@np.array([x,0.,z]),p.axes.T)
    active=[v for v in p.errors if release_hold[0]<=v[0]<=release_hold[1]]
    worst=max(active,key=lambda q:q[-1])
    print('Lamp handle',len(active),'worst',worst,'through follow',max(p.errors,key=lambda q:q[-1]))
    # At the wrist's half-turn, shortest-path interpolation from the source
    # can switch branches. Set a continuous approach and relax into the recovery.
    for side in 'lr':
        for a,b in ((10,27),(61,79)):
            poses=p.moves[('hand_'+side,'rotation')]
            s=Slerp([a,b],Rot.from_quat([poses[a],poses[b]]))
            poses[a+1:b]=list(s([a+(b-a)*ease(t,a,b) for t in range(a+1,b)]).as_quat())
        for bone in ('upperarm','lowerarm','hand'):
            poses=p.moves[(bone+'_'+side,'rotation')]
            # Settle once after the release and lift together for the stand.
            a,b=81,115
            s=Slerp([a,b],Rot.from_quat([poses[a],poses[b]]))
            poses[a+1:b]=list(s([a+(b-a)*ease(t,a,b) for t in range(a+1,b)]).as_quat())
    peak=[]
    for (k,channel),keys in p.moves.items():
        if channel!='rotation':continue
        for i in range(1,len(keys)):
            if np.dot(keys[i-1],keys[i])<0:keys[i]=-keys[i]
        q=Rot.from_quat(np.array(keys))
        angle=np.rad2deg((q[1:]*q[:-1].inv()).magnitude())
        peak.append((float(max(angle)),k,int(np.argmax(angle))))
    print('Peak per frame',sorted(peak,reverse=True)[:5])
    assert worst[-1]<.1 and max(peak)[0]<20.
    if save:
        p.finish('Lamp01','Release')
        file=p.here/'Lamp01/motion.json'
        data=json.loads(file.read_text())
        data['animations']['Release']['source']=p.base+' with two-handle IK by Tools/lamp_motion.py'
        file.write_text(json.dumps(data,indent=2))
        (ROOT/'Design/lamp_moves.json').write_text(json.dumps({'FerryRunner':'Lamp01'},indent=2))

if __name__=='__main__':take('--save' in sys.argv)
