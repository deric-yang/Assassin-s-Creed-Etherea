"""Two original, looped riding poses fitted to the watchman's existing rig.

Local Y is up in the GLB. The translation on the horse is measured from
Chestnut/Spine_4. The girth, irons and bridle follow the evaluated skeletons.
"""
import numpy as np
from stride_fit import Rig, turn, leg, solve, flex_arm, mag, SIGN, smooth
from stride_handle import mallet
from stride_audit import check
from stride_export import pack


def pose(r,call):
    a=r.read('Rest')
    a.clip='CallRoad' if call else 'InSaddle'
    a.metadata=dict(author='Tools/ward_saddle.py',seat='Chestnut/Spine_4',reference='GateClerk/Flow/Rest')
    t=a.time/a.t
    wave=np.sin(np.pi*2.*t)
    push=smooth(.05,.24,t)*(1.-smooth(.61,.92,t)) if call else np.zeros(a.n)
    lift=smooth(.062,.251,t)*(1.-smooth(.36,.622,t)) if call else np.zeros(a.n)
    reach=smooth(.167,.39,t)*(1.-smooth(.51,.801,t)) if call else np.zeros(a.n)
    # Let the chant move through the rider's shoulder girdle. The hips
    # stay firmly seated, while horse motion is applied at runtime.
    centre=np.repeat([[0.,.923,0.]],a.n,axis=0)
    centre[:,1]+=.003*wave
    a.Q['pelvis']=turn(0,.061+.016*wave)
    bend=.155+.008*wave+.095*push
    for key,f in [('spine_01',.41),('spine_02',.68),('spine_03',.91),
                  ('neck_01',.848),('Head',.29),('clavicle_l',1.),('clavicle_r',1.)]:
        a.Q[key]=turn(0,f*bend)@turn(1,f*(.037*wave-.084*push))@a.Q[key]
    base=r.fk(a.Q,centre)
    for side,sg in SIGN.items():
        # Calf on the outside of the saddle roll. Heel a little lower
        # than the toe. Knee follows the diagonal, never folds backwards.
        foot='foot_'+side
        ankle=np.array([.407*sg,.222,.106])
        leg(r,a.Q,side,ankle-base['thigh_'+side],np.array([.638*sg,0.,1.]))
        a.Q[foot]=turn(1,np.zeros(a.n)+sg*.164)@turn(0,-.052+.002*wave)
        a.Q['ball_'+side]=a.Q[foot].copy()
        # The left hand keeps both reins on the call. The free right arm
        # sweeps outwards to clear the street before settling at the pommel.
        goal=np.repeat([[sg*.114,1.097,.267]],a.n,axis=0)
        goal[:,1]+=.009*wave
        if side=='r':
            goal[:,0]-=.149*lift+.231*reach
            goal[:,1]+=.409*lift+.151*reach
            goal[:,2]+=.095*lift-.169*reach
        else:
            goal[:,0]-=.032*push
            goal[:,2]+=.028*push
        fore=r.delta['lowerarm_'+side]
        palm=r.delta['hand_'+side]
        shoulder=base['upperarm_'+side]
        pole=np.array([sg*.7,-1.,-.66])
        u,v,_=solve(mag(fore),mag(palm),goal-shoulder,pole,.023)
        flex_arm(r,a.Q,side,u,v,roll=.12*wave-.29,pitch=.06,wrist=.11)
    a.P=r.fk(a.Q,centre)
    return a


def build():
    r=Rig('GateClerk','Flow')
    bank=[pose(r,False),pose(r,True)]
    for motion in bank:
        tests=check(r,motion)
        for rec in tests:
            if rec['bad'] or rec['skew'] or rec['opposite'] or rec['tip']>76.:
                raise ValueError(rec)
        for s in ('l','r'):
            grip=motion.P['hand_'+s]+motion.Q['hand_'+s]@mallet(s)
            print(motion.clip,s,'knee, ankle, hand',np.round([motion.P['calf_'+s][0],motion.P['foot_'+s][0],grip[0]],3))
            assert np.min(abs(motion.P['calf_'+s][:,0]))>.351
        assert min(np.min(q['low']) for q in tests)>15.
    peak,receipt=pack(r,bank,'Riding')
    assert max(a['delta_deg'] for a in peak)<15.5
    print('Riding',receipt['sha256'][:12],max(a['delta_deg'] for a in peak))


if __name__=='__main__':
    build()
