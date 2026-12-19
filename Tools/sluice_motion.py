"""One-handed, counterweighted sluice pull. All time samples in the runner's
local space, +X forward, +Y right. Both hand placements follow existing bone lengths.
"""
from kite_motion import *
ACTOR=(-53.725,29.939,.432)
HANDLE=np.array([.380,.275,1.213])
BRACE=np.array([.353,-.325,1.031])
def depth(t):
    return .296*ease(t,.805,1.41)*(1.-ease(t,1.758,2.312))
def pull():
    guest=Skin('FerryRunner','r01','Rest',(0.,0.,0.),(1.,1.,1.),0.)
    for sample_id in range(97):
        t=sample_id/30
        guest.reset(t*.887)
        reachout=span(t,.034,.647,2.129,2.922)
        pull=span(t,.741,1.437,1.579,2.181)
        look=span(t,1.98,2.664,2.856,3.193)
        guest.body(lean=7.36*reachout+15.0*pull,turn=6.667*reachout+13.5*pull-12.633*look,
                   roll=14.0*pull,nod=-12.3*reachout-14.633*pull,gaze=-8.13*reachout-28.*look)
        right=span(t,.087,.744,1.825,2.449)
        left=span(t,0.,.582,2.049,2.758)
        h=HANDLE-Z*depth(t)
        reach(guest,t,'r',h,right,-.561)
        reach(guest,t,'l',BRACE,left,-.584)
        guest.record(t,guest.axes.T@h,np.eye(3))
    return guest
def main():
    guest=pull()
    for sign in 'rl':
        track=[x for x in guest.errors if x[1]==sign]
        print(sign,max(track,key=lambda q:q[-1]))
    assert max(x[-1] for x in guest.errors)<.19
    guest.finish('Sluice01','DrawCord')
    doc=guest.here/'Sluice01'/'motion.json'
    report=json.loads(doc.read_text())
    report['animations']['DrawCord']['source']='Rest with original bilateral IK by Tools/sluice_motion.py'
    report['location_m']=ACTOR
    report['handle_cm']=[round(depth(k/30)*100,5) for k in range(97)]
    doc.write_text(json.dumps(report,indent=2))
    (ROOT/'Design/sluice_moves.json').write_text(json.dumps({'FerryRunner':'Sluice01'},indent=2))
if __name__=='__main__':main()
