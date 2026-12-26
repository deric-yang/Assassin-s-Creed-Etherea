"""Cross-shoulder roll out of the East Gate straw cart.

+Z is downstage (-X in engine), Y up, metres. Ground and hand beats
are absolute targets. Limbs follow a rotating frame through inversion.
"""
from stride_bank import curve, bind_arm, anatomical_hand, check, place, lim_q, leg, skews
from stride_export import Rig, SIGN, X, Y, Z, R, rot, rv, inv, mag, smooth, turn, axes, mix, unit, pack
from scipy.spatial.transform import Slerp
from scipy.ndimage import gaussian_filter1d
import numpy as np
import sys

AIR = 100
CART = 153
FPS = 60.


def journey(t):
    # Mirror StrawStep(). Clear the rail before the capsule descends.
    s = np.clip(t / 2.24, 0., 1.)
    dist = 3.21 * (s*s*(3.-2.*s))
    ground = 1.354 * (1.-smooth(1.535, 1.935, t))
    return dist[:, None]*Z + ground[:, None]*Y


def stroke(r):
    t = np.arange(-AIR, CART+1)/FPS
    a = np.clip(t, -.52, 2.55) - .081*smooth(.17,.403,t)*smooth(.855,.421,t)
    Q = {'root': np.broadcast_to(np.eye(3), (len(a), 3, 3))}
    hip = curve(a, (-.52, 0, 2.272, 0), (-.28, 0, 2.254, 0),
        (-.13, 0, 2.093, 0), (-.034, 0, 1.646, 0),
        (0, 0, 1.561, 0), (.033, .013, 1.208, .102), (.106, .026, 1.055, .185),
        (.265, .031, 1.088, .214), (.398, .029, 1.077, .227), (.527, .008, 1.214, .257),
        (.668, -.028, 1.509, .369), (.812, -.082, 1.814, .568),
        (.969, -.116, 2.044, .849), (1.053, -.103, 2.018, 1.096),
        (1.172, -.053, 1.814, 1.522), (1.311, .013, 1.548, 1.913),
        (1.446, .081, 1.468, 2.188), (1.603, .094, 1.324, 2.465),
        (1.787, .072, .91, 2.749), (1.894, .05, .641, 2.899),
        (1.973, .018, .616, 2.997), (2.132, -.056, .776, 3.127),
        (2.328, -.034, .937, 3.19), (2.52, -.019, .972, 3.21))
    # Unwrap pitch angles through the turn. Tuck the chin before the
    # shoulder takes weight and open again over the tail.
    posture = curve(a,
        (-.52, .73, 1.48, 1.46, -.18, -.05), (-.123, 1.534, 1.50, 1.284, .045, .018),
        (.0, 1.613, 1.59, 1.424, .02, .019), (.099, 1.61, 1.64, 1.61, .108, .086),
        (.275, 1.49, 1.528, 1.46, .166, .079), (.397, 1.49, 1.529, 1.463, .107, .042),
        (.55, 1.289, 1.09, .661, -.171, -.076), (.677, 1.186, 1.145, .94, -.207, -.168),
        (.772, 1.377, 1.628, 2.289, -.18, -.209), (.91, 1.912, 2.593, 3.585, -.134, -.284),
        (1.043, 2.69, 3.49, 4.489, .014, -.39), (1.156, 3.574, 4.301, 5.037, .23, -.229),
        (1.306, 4.682, 5.344, 5.881, .217, .079), (1.461, 5.762, 6.308, 6.531, -.078, .226),
        (1.623, 6.34, 6.682, 6.456, -.192, .171), (1.774, 6.497, 6.625, 6.378, -.134, .038),
        (1.949, 7.038, 7.413, 7.024, .097, -.167), (2.011, 7.071, 7.384, 6.851, .053, -.181),
        (2.31, 6.503, 6.617, 6.39, -.127, .041), (2.535, 6.248, 6.252, 6.413, -.11, 0))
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
        # A two-hand press. Lead arm crosses under the cheek.
        b=np.clip(b,-.55,.793)
        wrist = curve(b, (-.55,.65,-.01,.55), (-.225,.512,-.06,.716),
            (.0,.378,-.114,.79), (.145,.351,-.115,.866), (.32,.35,-.121,.892),
            (.47,.352,-.009,.914), (.584,.363,.113,.941), (.793,.363,.113,.941))
        wrist[:,0]*=d
        wrist[:,1] += 1.294+(hip[:,1]-1.06)*smooth(.478,.27,a)
        hold=curve(np.clip(a,.625,1.637),
            (.625,.212,-.231,.417),(.825,.094,-.042,.412),
            (.981,-.106 if d>0 else .067,-.17,.321),(1.16,.023,-.19,.31),
            (1.324,.214,-.186,.38),(1.509,.449,-.107,.343),(1.637,.5,-.162,.249))
        hold[:,0]*=d
        hold=P['upperarm_'+s]+np.einsum('ijk,ik->ij', Q['spine_03'],hold)
        reach=wrist+(hold-wrist)*smooth(.682-.039*d,.887-.021*d,a)[:,None]
        late=curve(np.maximum(a,1.45),
            (1.45,.596,1.915,2.611),(1.594,.636,1.601,2.894-.1*d),
            (1.768,.622,1.075,3.192-.21*d),(1.918,.503,.489+.114*d,3.479-.225*d),
            (2.014,.42,.433+.142*d,3.628-.136*d),(2.17,.303,.651,3.617-.045*d),
            (2.34,.247,.872,3.381),(2.55,.23,.914,3.189))
        late[:,0]*=d
        reach += (late-reach)*smooth(1.44,1.689,a)[:,None]
        amount=smooth(.662,.99,a)
        target=reach-P['upperarm_'+s]
        across=Q['spine_03']@X
        bias=np.cross(across,unit(target))+across*(d*(.671-.432*amount))[:,None]
        radius=.155+.017*np.logaddexp(0.,(mag(target)-.155)/.017)
        radius=.531-.018*np.logaddexp(0.,(.531-radius)/.018)
        bind_arm(r,Q,s,unit(target)*radius[:,None],bias)
        h='hand_'+s
        q=axes(d*unit(np.array([-.214*d,.04,1.])),Y)
        support=smooth(-.351,.02,a)*(1.-smooth(.65,.798,a))
        anatomical_hand(r,Q,s,mix(Q[h],np.broadcast_to(q,Q[h].shape),support),1.31)
        # Trace the feet in the frame of the pelvis while the actor is
        # inverted. Keep one foot ahead to break the fall.
        x=np.clip(a+.036*d,.382,1.75)
        flex,bend,splay=curve(x, (.382,.13,.379,.018),(.553,.69,1.346,.163),
            (.71,1.273,1.81,.226),(.9,1.595,1.944,.26),(1.094,1.893,2.135,.202),
            (1.287,2.057,2.238,.221),(1.48,1.763,1.967,.196),
            (1.641,1.086,1.551,.19),(1.75,.616,.961,.132)).T
        femur=Q['pelvis']@turn(1,d*splay)@turn(0,-flex)
        tibia=femur@turn(0,bend)
        middle=P['thigh_'+s] + (femur@(-Y))*mag(r.delta['calf_'+s]) + (tibia@(-Y))*mag(r.delta['foot_'+s])
        early=curve(np.minimum(a,.67),(-.52,.18,1.69,-.563),(-.17,.203,1.26,-.834),
            (.0,.148,1.21,-.832),(.102,.134,1.124,-.67),
            (.391,.174,1.092,-.642),(.676,.245,1.222,-.331))
        early[:,0]*=d
        early[:,1]+=(hip[:,1]-1.56)*smooth(.0,-.20,a)
        if d>0:
            end=curve(np.maximum(a,1.52),
                (1.52,.27,.936,2.934),(1.711,.245,.417,3.169),(1.798,.205,.142,3.207),
                (1.835,.203,.091,3.21),(2.183,.203,.087,3.21),(2.284,.164,.133,3.152),
                (2.397,.137,.086,3.094),(2.55,.137,.086,3.094))
        else:
            end=curve(np.maximum(a,1.52),
                (1.52,.225,.981,2.766),(1.725,.213,.527,2.566),(1.896,.198,.133,2.636),
                (1.953,.192,.134,2.624),(2.021,.192,.141,2.614),(2.174,.173,.151,2.972),
                (2.297,.14,.087,3.253),(2.55,.14,.087,3.253))
            end[:,0]*=-1
        start=smooth(.417,.702,a)[:,None]
        finish=smooth(1.458,1.764,a)[:,None]
        foot=early+(middle-early)*start
        foot+=(end-foot)*finish
        pole=unit(femur@Z + d*.1*X)
        pole=unit(pole+(unit(np.array([d*.263,.015,.964]))-pole)*finish)
        leg(r,Q,s,foot-P['thigh_'+s],pole)
        ankle='foot_'+s
        tip=turn(1,d*.102-skews(r,s))@turn(0,1.341*smooth(.66,.409,a))
        orient=mix(tip,tibia@turn(0,.071),start[:,0])
        orient=mix(orient,tip,smooth(1.498,1.822,a))
        Q[ankle]=Q['calf_'+s]@lim_q(inv(Q['calf_'+s])@orient,1.049)
        Q['ball_'+s]=Q[ankle]
    # Match the original dive at full arm extension. Blend LOCAL rotations
    # (not joint positions), so every bone keeps its measured bind length.
    flow=Rig('FerryRunner','Flow')
    flight=flow.read('Dive')
    rest=flow.read('Rest')
    root=hip-journey(t)
    for src,clock,weight in [
        (flight,np.clip((t+AIR/FPS)/1.72,0.,1.)*.5*flight.t,smooth(-.12,-.671,t)),
        (rest,np.zeros_like(t),smooth(2.215,2.521,t))]:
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
        Q[k]=R.from_quat(gaussian_filter1d(u,1.49,axis=0,mode='nearest')).as_matrix()
    m=place(r,Q,root,'Sheaf',np.arange(len(t))/FPS)
    m.metadata=dict(source='FerryRunner / Flow / Dive + Rest, original cart recovery',
        operation='Arm press, diagonal shoulder roll, trailing foot step and split stone landing',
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
    late=t>=1.835
    soles=skinned[late,:,1].min(1)
    assert soles.min()>-.015 and soles.max()<.036
    print('buried, metres:',buried[:,:,1].min(),buried[:,:,1].max())
    print('ground, metres:',soles.min(),soles.max())
    for side in SIGN:
        palm=r.weight(['hand_'+side])>.57
        skin=skinned[(t>=.605)&(t<=.698)][:,palm]
        print('on straw',side,skin[:,:,1].min(),skin[:,:,1].min(1).max())
        assert skin[:,:,1].min(1).max()<1.395
    # Verify the entire skin crossing the wooden lip. The body must
    # turn through inversion before both boots leave the vehicle.
    lip=skinned[(skinned[:,:,2]>1.51)&(skinned[:,:,2]<2.06)]
    print('tail clearance above ground:',lip[:,1].min())
    assert lip[:,1].min()>1.17
    assert (m.P['pelvis']-m.P['Head'])[:,1].max()>.41
    if save:
        _,record=pack(r,[m],folder='CartFall')
        print(record)


if __name__=='__main__':
    build('--save' in sys.argv)
