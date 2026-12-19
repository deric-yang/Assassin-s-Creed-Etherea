"""Slope-adjusted versions of the same three linked cuts for low objects.
Prop choice only selects the pose. Hits still depend on the swept blade."""
from stride_fit import *
from scipy.interpolate import PchipInterpolator
def incline(r,ms):
    out=[]
    for m,keys in zip(ms,[
     [(0,0.),(13,.0),(16,.069),(18,.395),(20,.606),(22,.467),(27,.06),(31,0.)],
     [(0,0.),(14,0.),(17,.14),(19,.387),(21,.52),(23,.464),(26,.283),(34,0.)],
     [(0,0.),(38,.0),(41,.242),(44,.433),(47,.388),(50,.168),(53,.0)]]):
        f=np.arange(m.n)
        idx,amount=zip(*keys)
        tilt=PchipInterpolator(idx,amount)(np.clip(f,idx[0],idx[-1]))
        q=deepcopy(m.Q)
        for k,weight in [('spine_01',.143),('spine_02',.247),('spine_03',.305),('neck_01',.396),('Head',.45),
             ('clavicle_l',.305),('clavicle_r',.421),('upperarm_l',.26),('lowerarm_l',.211),('hand_l',.211),
             ('upperarm_r',.756),('lowerarm_r',.756),('hand_r',.938)]:
            q[k]=turn(0,weight*tilt)@q[k]
        m2=Note(**vars(m))
        m2.clip='Low'+m.clip[-1]
        m2.Q=q;m2.P=r.fk(q,m.P['pelvis'])
        out.append(m2)
    return out
