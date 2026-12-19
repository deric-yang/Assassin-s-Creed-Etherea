"""Damp isolated velocity spikes in a catch or release. Do not filter
independent Cartesian tracks at the elbow or knee. A signed hinge and a
separate pronation angle keep the joint on its flexion plane.
"""
from stride_correct import *
def gentle(r,m,keys,sigma):
    def soft(v):return gf(v,sigma,axis=0,mode='nearest')
    def quat(q):
        x=R.from_matrix(q).as_quat()
        x[1:]*=np.cumprod(np.where((x[1:]*x[:-1]).sum(1)<0,-1.,1.))[:,None]
        return R.from_quat(unit(soft(x))).as_matrix()
    for arm in keys:
        for s in SIDES:
            Q=m.Q
            a,b,c=[k+'_'+s for k in (('upperarm','lowerarm','hand') if arm else ('thigh','calf','foot'))]
            par=r.par[a]
            U0=Q[a]
            V0=Q[b]
            hand=inv(V0)@Q[c]
            u=U0@unit(r.delta[b])
            v=V0@unit(r.delta[c])
            pole=(1. if arm else -1.)*(U0@unit(np.cross(r.delta[b],Z)))
            angle=np.arctan2((v*np.cross(pole,u)).sum(1),(v*u).sum(1))
            zero=rotation(r.delta[c],Z,v,(1. if arm else -1.)*np.cross(pole,v))
            twist=np.unwrap((rv(V0@inv(zero))*v).sum(1))
            delta=inv(Q[par])@U0
            w=np.ones(m.n)
            U=Q[par]@mix(delta,quat(delta),w)
            pole=(1. if arm else -1.)*(U@unit(np.cross(r.delta[b],Z)))
            u=U@unit(r.delta[b])
            flex=lerp(angle,soft(angle),w)
            v=mul(rot(pole*flex[:,None]),u)
            V=rotation(r.delta[c],Z,v,(1. if arm else -1.)*np.cross(pole,v))
            V=rot(v*lerp(twist,soft(twist),w)[:,None])@V
            Q[a]=U;Q[b]=V
            # Preserve hand orientation when the palm is supporting weight.
            local=lim_q(inv(V)@Q[c],.765 if arm else 1.276)
            Q[c]=V@mix(local,quat(hand),w*.66)
    m.P=r.fk(m.Q,m.P['pelvis'])
    m.metadata['joint_timing']=f'local angular filtering, {sigma} samples'
    return m
def revise(r,m):
    # Crown already has a continuous palm target and a soft elbow reach.
    # Filtering that recovered grip would slide it across the stone.
    if m.clip=='Climb':return gentle(r,m,[True,False],1.13)
    if m.clip=='Tuck':return gentle(r,m,[False],.94)
    if m.clip=='Wade':return gentle(r,m,[False],.81)
    return m
