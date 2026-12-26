"""The longer gauze runs are bound just below the wrist. Local metres."""
from silk_score import *
from scipy.ndimage import gaussian_filter1d
def fall(m,s,side,sg):
    N=s.frames-1
    origin=lerp(m.P['lowerarm_'+side],m.P['hand_'+side],.799)[:-1]
    hand=origin+np.array([0.,-.051,0.])
    shoulder=m.P['upperarm_'+side][:-1]
    chest=m.P['spine_03'][:-1]
    waist=m.P['pelvis'][:-1]
    head=m.P['Head'][:-1]+m.Q['Head'][:-1]@[.0,.124,.014]
    j=16
    ln=(1.119 if s.clip=='SilkOriole' else 1.041)/(j-1)
    marks=hand[0]+np.arange(j)[:,None]*[0,-ln,0]
    duration=1./60
    prev=marks.copy()
    output=[]
    radius=np.array([.249,.237,.16,.324,.345])
    # Pre-roll a full period. Stagger odd and even edges so a length
    # correction does not bias the cloth towards the free end.
    for i in range(-N,N):
        h=hand[i]
        vel=(marks-prev)*.956
        prev=marks.copy()
        marks+=vel+[0.,-9.81*duration**2,0.]
        marks[0]=h
        ys=waist[i]
        knees=(m.P['calf_l'][i%N]+m.P['calf_r'][i%N])*.5
        piv=np.stack([chest[i],ys,head[i],knees,(knees+ys)*.5])
        for step in range(11):
            a=step%2
            r=marks[a:-1:2]
            t=marks[a+1::2]
            d=t-r
            corr=.5*d*(1.-ln/np.maximum(.000001,mag(d)))[:,None]
            t-=corr
            r+=corr
            if step in (1,5,9):
                dv=marks[1:,None]-piv
                lengths=mag(dv)
                force=np.maximum(radius-lengths,0.)/np.maximum(lengths,.00001)
                marks[1:]+=(dv*force[:,:,None]).sum(axis=1)*.682
                marks[1:,1]=np.maximum(marks[1:,1],.037)
            marks[0]=h
        marks[1:-1]+=.059*(.5*(marks[:-2]+marks[2:])-marks[1:-1])
        if i>=0:output.append(marks.copy())
    path=np.stack(output)
    path=gaussian_filter1d(path,.88,axis=0,mode='wrap')
    direction=unit(np.gradient(path,axis=1))
    # Use the arm frame at the cuff. Transport the flat ribbon down the
    # trace so a raised arm cannot flip it through a degenerate cross.
    u=np.linspace(0.,1.,j)
    v=np.linspace(-1.,1.,6)
    a=s.a[:-1,None]
    swing=.519*sin(5.*u+3.*a)+.302*cos(7.*u-8.*a)
    arm=unit(shoulder-origin)
    across=unit(np.cross(arm,m.P['lowerarm_'+side][:-1]-origin))
    tangent=m.Q['spine_03'][:-1]@[.31*sg,0,.951]
    frame=[]
    for k in range(j):
        if k==0:want=unit(.92*tangent+.08*across)
        else:want=frame[-1]
        t=direction[:,k]
        axis=unit(want-(t*want).sum(1,keepdims=True)*t)
        frame.append(axis)
    frame=np.stack(frame,axis=1)
    other=np.cross(direction,frame)
    axis=cos(swing)[:,:,None]*frame+sin(swing)[:,:,None]*other
    other=np.cross(direction,axis)
    spread=(.073+.024*u)[None,:,None]
    width=spread*v[None,None,:]
    pleats=.0117*sin(2.13*pi*v[None,None,:]+.304*swing[:,:,None])
    p=path[:,:,None]+axis[:,:,None]*width[:,:,:,None]+other[:,:,None]*pleats[:,:,:,None]
    p[:,:,:,1]=np.maximum(.012,p[:,:,:,1])
    return p
