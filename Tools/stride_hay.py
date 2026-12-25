"""Diving into the East Gate's straw and climbing back onto the stone.

Coordinates in metres. +Z is forward, Y up. The old airborne and rest clips
frame an original prone, pull-through, two-hand vault and staggered landing.
The cart is centred on (39,0) with the rear rail 1.923 m downstage.
"""
from stride_bank import curve, bind_arm, anatomical_hand, check, place, lim_q, leg, skews
from stride_export import Rig, SIGN, X, Y, Z, R, rot, rv, inv, mag, smooth, turn, axes, mix, unit, pack
from scipy.spatial.transform import Slerp
from scipy.ndimage import gaussian_filter1d
import numpy as np
import sys

AIR = 100
CART = 212
FPS = 60.


def journey(t):
    # Mirror StrawStep(). Clear the rail before the capsule descends.
    s = np.clip(t / 3.16, 0., 1.)
    dist = 3.21 * (s*s*(3.-2.*s))
    ground = 1.354 * (1.-smooth(2.30, 2.682, t))
    return dist[:, None]*Z + ground[:, None]*Y


def stroke(r):
    t = np.arange(-AIR, CART+1)/FPS
    a = np.clip(t, -.52, 3.52)
    Q = {'root': np.broadcast_to(np.eye(3), (len(a), 3, 3))}
    hip = curve(a, (-.52, 0, 2.272, 0), (-.28, 0, 2.254, 0),
        (-.13, 0, 2.093, 0), (-.034, 0, 1.646, 0),
        (0, 0, 1.561, 0), (.033, .013, 1.208, .102), (.106, .026, 1.055, .185),
        (.265, .031, 1.088, .214), (.41, .028, 1.065, .216), (.549, .021, 1.082, .248),
        (.826, -.063, 1.238, .371), (1.14, .036, 1.542, .695),
        (1.432, -.073, 1.643, 1.102), (1.71, -.036, 1.872, 1.477),
        (1.91, .039, 2.003, 1.815), (2.075, .07, 2.027, 2.098),
        (2.24, .052, 1.875, 2.423), (2.413, .029, 1.501, 2.775),
        (2.565, .043, .99, 3.033), (2.647, .031, .714, 3.126),
        (2.743, .023, .648, 3.175), (2.976, -.023, .8, 3.217),
        (3.269, -.019, .976, 3.21), (3.52, -.019, .972, 3.21))
    # Pelvis, breastbone, head, yaw and side-to-side load transfer.
    posture = curve(a,
        (-.52, .73, 1.48, 1.46, -.18, -.05), (-.123, 1.534, 1.50, 1.284, .045, .018),
        (.0, 1.613, 1.59, 1.424, .02, .019), (.099, 1.61, 1.64, 1.61, .108, .086),
        (.275, 1.49, 1.528, 1.46, .166, .079), (.434, 1.513, 1.542, 1.49, .107, .042),
        (.694, 1.344, 1.137, .417, -.154, -.04), (.937, 1.027, .869, .401, -.20, -.121),
        (1.131, .722, .727, .316, -.116, -.08), (1.432, .921, 1.012, .539, .211, .109),
        (1.65, 1.221, 1.316, .84, .041, .027), (1.837, 1.22, 1.313, .862, -.196, -.081),
        (2.026, .893, .864, .602, -.318, -.249), (2.289, .44, .454, .238, -.164, -.163),
        (2.503, .26, .264, .221, -.112, -.043), (2.693, .729, 1.062, .854, .082, .094),
        (2.785, .846, 1.106, .601, .073, .077), (3.1, .344, .497, .122, -.026, .02),
        (3.4, -.061, -.044, .13, -.103, 0), (3.52, -.035, -.031, .13, -.11, 0))
    for k, p, e, f in [('pelvis',0.,0.,1.), ('spine_01',.36,0.,.61),
                       ('spine_02',.74,0.,.19), ('spine_03',1.,0.,-.43),
                       ('neck_01',1.,.58,-.16), ('Head',1.,1.,.203)]:
        angle = (posture[:,0]*(1.-p)+posture[:,1]*p)*(1.-e)+posture[:,2]*e
        Q[k] = turn(1,posture[:,3]*f)@turn(2,posture[:,4]*(1.-.68*e))@turn(0,angle)
    for s,d in SIGN.items():
        Q['clavicle_'+s] = Q['spine_03']@turn(1,-d*(.134+.096*smooth(1.77,1.137,a)))@turn(2,-d*.114)
    P = r.fk({k:Q.get(k,Q['root']) for k in r.names},hip)
    for s,d in SIGN.items():
        b = a + (.03 if d==1 else -.03)
        # The elbows fold behind the wrists. Gather close to the chest, then
        # plant one palm on the rail, then the other, before stepping out.
        wrist = curve(b, (-.55,.65,-.01,.55), (-.225,.512,-.06,.716),
            (.0,.378,-.114,.79), (.145,.351,-.115,.866), (.32,.35,-.121,.892),
            (.511,.352,-.069,.946), (.719,.391,-.011,1.096), (.951,.369,.082,1.139),
            (1.116,.335,.102,1.223), (1.287,.34,.141,1.486),
            (1.523,.344,.18,1.843), (1.701,.326,.185,1.878))
        reach = wrist.copy()
        reach[:,0]*=d
        reach[:,1] += 1.294+(hip[:,1]-1.06)*smooth(.689,.237,a)
        late = curve(a,
            (1.565,.359,1.451,1.823),(1.705,.359,1.451,1.845),
            (1.852, .421 if d>0 else .337,1.621 if d>0 else 1.456,1.995),
            (2.068, .491, 2.031 if d>0 else 1.785, 2.634 if d>0 else 2.081),
            (2.272,.598,2.08,2.84 if d>0 else 2.476),
            (2.506,.689,1.344,3.217 if d>0 else 2.823),
            (2.69,.563,.768,3.598 if d>0 else 3.393),
            (2.867,.389,.574,3.789 if d>0 else 3.552),
            (3.175,.274,.808,3.381),(3.425,.23,.914,3.189))
        late[:,0]*=d
        reach = reach+(late-reach)*smooth(1.574,1.658,a)[:,None]
        # Roll the heels of the hands onto the straw. Tilt is constrained
        # independently of the supporting elbow by anatomical_hand.
        amount=smooth(1.728,2.26,a)
        target=reach-P['upperarm_'+s]
        across=Q['spine_03']@X
        bias=np.cross(across,unit(target))+across*(d*(.671-.432*amount))[:,None]
        radius=.155+.017*np.logaddexp(0.,(mag(target)-.155)/.017)
        radius=.531-.018*np.logaddexp(0.,(.531-radius)/.018)
        bind_arm(r,Q,s,unit(target)*radius[:,None],bias)
        h='hand_'+s
        q=axes(d*unit(np.array([-.214*d,.04,1.])),Y)
        support=smooth(-.351,.02,a)*(1.-smooth(1.691,2.295,a))
        anatomical_hand(r,Q,s,mix(Q[h],np.broadcast_to(q,Q[h].shape),support),1.31)
        if d>0:
            foot=curve(a,(-.52,.234,1.78,-.532),(-.17,.203,1.225,-.844),
                (.0,.148,1.21,-.832),(.102,.134,1.124,-.67),
                (.391,.174,1.058,-.642),(.727,.237,1.035,-.464),
                (1.045,.314,1.121,.097),(1.329,.454,1.197,.728),
                (1.537,.449,1.37,1.192),(1.715,.414,1.398,1.461),
                (1.9,.49,1.567,1.852),(2.002,.519,1.636,2.229),
                (2.198,.348,1.361,2.73),(2.374,.224,.887,2.963),
                (2.542,.18,.222,3.284),(2.591,.172,.098,3.315),(2.717,.172,.09,3.315),
                (3.051,.172,.086,3.315),(3.173,.184,.158,3.217),
                (3.303,.137,.086,3.094),(3.52,.137,.086,3.094))
        else:
            foot=curve(a,(-.52,.119,1.764,-.69),(-.184,.163,1.341,-.852),
                (.0,.155,1.26,-.815),(.121,.205,1.163,-.657),
                (.413,.194,1.066,-.632),(.843,.251,1.055,-.331),
                (1.138,.224,1.178,.015),(1.368,.26,1.248,.396),
                (1.618,.215,1.302,.866),(1.866,.161,1.357,1.225),
                (2.076,.231,1.593,1.601),(2.253,.269,1.571,1.984),
                (2.362,.274,1.329,2.295),(2.58,.191,.469,2.753),
                (2.727,.164,.128,2.886),(2.798,.182,.129,2.925),
                (2.934,.167,.201,3.102),(3.046,.14,.087,3.253),(3.52,.14,.087,3.253))
        foot[:,0]*=d
        foot[:,1]+=(hip[:,1]-1.56)*smooth(.0,-.20,a)
        knee=posture[:,0]*smooth(1.306,.598,a)
        out=smooth(.54,1.404,a)*smooth(2.54,2.05,a)
        pole=unit(np.c_[d*(.168+.537*out),-np.sin(knee)+.13,.974*np.cos(knee)])
        leg(r,Q,s,foot-P['thigh_'+s],pole)
        ankle='foot_'+s
        tip=smooth(1.582 if d>0 else 2.4,.895,a)*1.341
        tip+=smooth(2.54,2.107,a)*smooth(1.75,2.044,a)*.295
        orient=turn(1,d*(.102+.355*out)-skews(r,s))@turn(0,tip)
        Q[ankle]=Q['calf_'+s]@lim_q(inv(Q['calf_'+s])@orient,1.049)
        Q['ball_'+s]=Q[ankle]@turn(0,-.13*out)
    # Match the original dive at full arm extension. Blend LOCAL rotations
    # (not joint positions), so every bone keeps its measured bind length.
    flow=Rig('FerryRunner','Flow')
    flight=flow.read('Dive')
    rest=flow.read('Rest')
    root=hip-journey(t)
    for src,clock,weight in [
        (flight,np.clip((t+AIR/FPS)/1.72,0.,1.)*.5*flight.t,smooth(-.12,-.671,t)),
        (rest,np.zeros_like(t),smooth(3.042,3.483,t))]:
        base={}
        for k in r.names:
            if k=='root':
                base[k]=Q[k]
                continue
            parent=r.par[k]
            local=inv(Q[parent])@Q[k]
            ref=inv(src.Q[parent])@src.Q[k]
            wanted=Slerp(src.time,R.from_matrix(ref))(clock).as_matrix()
            base[k]=base[parent]@mix(local,wanted,weight)
        Q=base
        old=np.c_[[np.interp(clock,src.time,c) for c in src.P['pelvis'].T]].T
        root+=(old-root)*weight[:,None]
    # Keep the outstretched lead arm just ahead of the shoulder plane
    # instead of straight out to the side in the incoming flight.
    chest=Q['spine_03']
    forward=chest@turn(1,-.171*smooth(-1.575,-1.082,t)*smooth(-.317,-.622,t))@inv(chest)
    for k in ('upperarm_l','lowerarm_l','hand_l'):
        Q[k]=forward@Q[k]
    # Smooth rotations using neighbouring quaternion samples with sign
    # continuity. Leave the pelvis translation untouched for ground contact.
    for k,q in Q.items():
        if k=='root':continue
        u=R.from_matrix(q).as_quat()
        u[1:]*=np.cumprod(np.where((u[1:]*u[:-1]).sum(1)<0.,-1.,1.))[:,None]
        Q[k]=R.from_quat(gaussian_filter1d(u,1.24,axis=0,mode='nearest')).as_matrix()
    m=place(r,Q,root,'Sheaf',np.arange(len(t))/FPS)
    m.metadata=dict(source='FerryRunner / Flow / Dive + Rest, original cart recovery',
        operation='Two-hand rail support, trailing leg vault, asymmetric stone landing',
        dive_frames=AIR,cart_frames=CART)
    return m



def build(save=False):
    r=Rig('FerryRunner','Rover')
    m=stroke(r)
    t=np.arange(-AIR,CART+1)/FPS
    for audit in check(r,m):
        assert not (audit['bad'] or audit['opposite'] or audit['skew']),audit
        assert audit['high'] < 150. and audit['tip'] < 74.,audit
        print(audit['side'],audit['limb'],round(audit['low'],2),round(audit['high'],2))
    for k in r.names[1:]:
        q=inv(m.Q[r.par[k]])@m.Q[k]
        peak=np.rad2deg(mag(rv(inv(q[1:])@q[:-1]))).max()
        assert peak<15.,(k,peak)
    base=journey(t)
    # Measure the full bind (separate hood and garment are inspected in UE).
    skinned=r.skin(m)+base[:,None,:]
    buried=skinned[(t>=.113)&(t<=.44)]
    assert buried[:,:,1].max()<1.345 and buried[:,:,1].min()>.823
    late=t>2.598
    soles=skinned[late,:,1].min(1)
    assert soles.min()>-.023 and soles.max()<.05
    print('buried, metres:',buried[:,:,1].min(),buried[:,:,1].max())
    print('ground, metres:',soles.min(),soles.max())
    for side in SIGN:
        palm=r.weight(['hand_'+side])>.57
        skin=skinned[(t>=1.52)&(t<=1.7)][:,palm]
        print('on straw',side,skin[:,:,1].min(),skin[:,:,1].min(1).max())
        assert skin[:,:,1].min(1).max()<1.465
    if save:
        _,record=pack(r,[m],folder='CartFall')
        print(record)


if __name__=='__main__':
    build('--save' in sys.argv)
