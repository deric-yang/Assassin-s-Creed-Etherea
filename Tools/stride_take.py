"""Travelling takes in the performer's local path frame. Retain subtle
left/right timing. Regress neighboring strides onto a continuous cycle.
"""
from stride_rig import *
import stride_cmu
from scipy.signal import find_peaks
from scipy.interpolate import CubicSpline

@lru_cache(3)
def chart(key):
    cmu=key[0].isdigit()
    if key.startswith('K_'):
        import kimodo_stride
        m=kimodo_stride.read(key)
    elif cmu:m=stride_cmu.read(key)
    else:
        m=parse(key)
        stance=parse('Geno_stance')
        m.fps=60.
        m.Q={k:v@stance.Q[k][0].T for k,v in m.Q.items()}
    # Center the path using two-sided tangents. Capture volumes have hard
    # edges so use a partial window inside the entry and exit strides.
    h=m.P['Hips'];x=h.copy();x[:,1]=0.
    def delta(p):return np.gradient(p,axis=0)*m.fps
    raw=delta(x)
    vel=gf(raw,m.fps*.21,axis=0,mode='nearest')
    speed=mag(vel)
    f=unit(vel)
    angle=np.unwrap(np.arctan2(f[:,0],f[:,2]))
    bend=np.rad2deg(delta(angle))
    world=yaw(-angle)
    local={k:mul(world,v-h) for k,v in m.P.items()}
    # Find the instant each ankle passes beneath the hip. This is much
    # less sensitive to toe drag than picking the deepest point in a shoe.
    events={}
    for prefix in ('Left','Right'):
        z=local[prefix+'Foot'][:,2]
        ix,=np.where((z[:-1]>0)&(z[1:]<=0))
        events[prefix]=ix+z[ix]/(z[ix]-z[ix+1])
    m.events=events;m.local=local;m.ang=angle;m.bend=bend;m.v=speed
    return m

def options(key):
    m=chart(key)
    ls=m.events['Left'];rs=m.events['Right']
    rows=[]
    for mid in ls:
        right=rs[np.abs(rs-mid).argsort()[:2]]
        if len(right)<2 or not min(right)<mid<max(right):continue
        before,after=sorted(right)
        period=after-before
        if mid<period*.72 or mid+period*.72>=m.n:continue
        w=slice(int(mid-period*.63),int(mid+period*.63))
        speed=m.v[w].mean();st=period/m.fps
        err=abs(before+after-2*mid)/period
        bend=np.mean(abs(m.bend[w]))
        lean=np.mean(m.local['Head'][w,2])
        roll=np.mean(m.local['Head'][w,0])
        peak=min(np.max(m.local[t+'Foot'][w,2])-np.min(m.local[t+'Foot'][w,2]) for t in ('Left','Right'))
        if peak<.216 or speed<.365:continue
        score=2.8*speed-bend*.023-3.5*m.v[w].std()-4.*err-abs(roll)*8.
        rows.append(dict(centre=round(mid,2),period=round(period,2),seconds=round(st,3),speed=round(speed,3),
             bend=round(bend,1),lean=round(lean,3),score=round(score,3)))
    return sorted(rows,key=lambda r:-r['score'])

# These capture choices are measured in source frames. The third number is
# the usable crossfade radius in fraction of a stride.
TAKES={'35_01':(180.31,134.6,1.13),'35_18':(38.55,92.53,.894),
       '09_01':(92.11,88.93,.87),'127_08':(88.86,78.13,.861),
       '127_07':(84.86,82.23,.87),'143_01':(53.02,41.61,.94)}
def design(x,n):
    a=(x.reshape(-1,1)*np.pi*2)*np.arange(1,n+1)
    return np.hstack([np.ones((len(a),1)),np.sin(a),np.cos(a)])
def window(phase,count,harmonics=8,asym=.385):
    # The reflection adds low-weight data at the opposite half-stride to
    # preserve the human body plan through the seam, while retaining timing.
    f=np.r_[phase,phase+.5]
    w=np.exp(-np.square(phase/.57))*smooth(.89,.57,np.abs(phase))
    w=np.r_[w,w*asym]
    a=design(f,harmonics)
    penalty=.0027*np.r_[0.,np.tile((np.arange(1,harmonics+1)/4.)**5,2)]
    mat=(a.T*w[None,:])
    return design(np.arange(count)/count,harmonics)@np.linalg.solve(mat@a+np.diag(penalty),mat)
def mirror(k):
    if k.startswith('Right'):return 'Left'+k[5:]
    if k.startswith('Left'):return 'Right'+k[4:]
    return k
@lru_cache(16)
def take(key,n):
    m=chart(key)
    if key in TAKES:centre,period,extent=TAKES[key]
    else:
        best=options(key)[0];centre=best['centre'];period=best['period'];extent=.87
    idx=np.arange(max(0,int(centre-period*extent)),min(m.n,int(centre+period*extent)+1))
    phase=(idx-centre)/period
    raw=m.P['Hips'][idx]
    # Fit the velocity vector from the interior of the stride. This
    # suppresses heading oscillation from the pelvis, retaining the sway.
    weights=np.exp(-(phase/.56)**2)
    t=phase*period/m.fps
    basis=np.stack([np.ones_like(t),t],axis=1)
    if not key[0].isdigit():basis=np.c_[basis,t*t]
    path=np.linalg.lstsq(basis*weights[:,None],raw*weights[:,None],rcond=None)[0]
    centreline=basis@path
    centreline[:,1]=0.
    axis=path[1].copy();axis[1]=0.
    heading=np.arctan2(axis[0],axis[2])
    D=yaw(-heading)
    if not key[0].isdigit():
        deriv=path[1]+2*t[:,None]*path[2]
        D=yaw(-np.arctan2(deriv[:,0],deriv[:,2]))
    projected={k:mul(D,p[idx]-centreline) for k,p in m.P.items()}
    projQ={k:D@q[idx] for k,q in m.Q.items() if k in ('Hips','Spine','Spine1','Spine2','Spine3','Neck','Head','Neck1')}
    fit=window(phase,n,9,.481 if key.startswith('127') else .217)
    P={k:fit@np.vstack([p,projected[mirror(k)]*[-1.,1.,1.]]) for k,p in projected.items()}
    Q={}
    for k,q in projQ.items():
        u=rv(q)
        if mag(u).max()>2.56:raise ValueError(('torso axis',key,k))
        Q[k]=rot(fit@np.vstack([u,u*[1.,-1.,-1.]]))
    L=sum(mag(P['Left'+b]-P['Left'+a]).mean() for a,b in (('UpLeg','Leg'),('Leg','Foot')))
    # Character centre motion and limb displacement are expressed relative
    # to an equal-distance path, not the bob of the pelvis.
    speed=mag(axis)
    return Note(P=P,Q=Q,key=key,n=n,centre=centre,period=period,duration=period/m.fps,source_fps=m.fps,
               speed=speed,frames=(int(idx[0]),int(idx[-1])),leg=L,x=np.arange(n)/n)
if __name__=='__main__':
    for key in ['Neutral_FW','Neutral_FR','Rushed_FR','Old_FW','Heavyset_FW','Proud_FW','ArmsBySide_FW','CrowdAvoidance_FW']:
        r=options(key)
        print(key,len(r),r[:1],flush=True)
    for key in TAKES:
        m=take(key,60)
        print(key,np.round([m.speed,m.duration,m.leg],3),flush=True)
