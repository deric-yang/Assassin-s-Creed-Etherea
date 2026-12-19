"""Flight cuts from CMU. Keep optical hips/shoulders, advancing knee and
the independent trailing leg. Ballistic translation belongs to the capsule.
"""
from stride_correct import *
from stride_take import chart

PREFIX=('Left','Right')
def observed(key,indices,mirror=False,direction=None):
    m=stride_cmu.read(key)
    times=np.arange(m.n)
    idx=np.asarray(indices)
    hip=m.P['Hips']
    if direction is None:
        d=hip[int(idx[-1])]-hip[int(idx[0])]
        direction=np.arctan2(d[0],d[2])
    frame=yaw(-direction)
    def opposite(k):
        if k.startswith('Left'):return 'Right'+k[4:]
        if k.startswith('Right'):return 'Left'+k[5:]
        return k
    ref=np.diag([-1.,1.,1.])
    P={};Q={}
    for k in m.P:
        src=opposite(k) if mirror else k
        x=mul(frame,CubicSpline(times,m.P[src]-hip)(idx))
        P[k]=x@ref if mirror else x
        q=frame@Slerp(times,R.from_matrix(m.Q[src]))(idx).as_matrix()
        Q[k]=ref@q@ref if mirror else q
    a,b=int(idx.min()),int(idx.max())
    meta=dict(source=key,input_fps=m.fps,input_frames=[a,b],mirror=mirror)
    return Note(P=P,Q=Q,h=CubicSpline(times,hip[:,1])(idx),n=len(idx),meta=meta)
def jump_arms(r,t,Q,hover):
    for s,side in zip(SIDES,PREFIX):
        sg=SIGN[s];up=t.P[side+'Arm']
        u=t.P[side+'ForeArm']-up;v=t.P[side+'Hand']-t.P[side+'ForeArm']
        # Rebuild on the destination lengths and elbow, keep captured flexion.
        L,K=[mag(r.delta[k+'_'+s]) for k in ('lowerarm','hand')]
        u=unit(u);v=unit(v)
        u[:,0]=sg*np.clip(sg*u[:,0]+.111+hover*.064,.083,.706)
        v[:,0]=sg*np.clip(sg*v[:,0],-.39,.483)
        elbow(r,Q,s,L*unit(u)+K*unit(v),L*u,roll=-.029)
        f='lowerarm_'+s
        Q['hand_'+s]=Q[f]@turn(2,-sg*(.022+.113*hover))
def jumper(r,clip):
    stationary=clip=='Bound'
    fall=clip=='Float'
    mirrored=clip=='Soar'
    key='127_26' if stationary else '127_21'
    x=np.linspace(0.,1.,44)
    sample=64.+x*72.
    if fall:sample=96.+x*41.
    m=chart(key)
    d=m.ang[99]
    t=observed(key,sample,mirrored,d)
    p=t.P
    Q=upper_body(r,t,2,arm=False)
    # Soften shoulder elevation; the right-leading run holds a clear
    # line from the leading knee to the opposite forearm.
    hover=np.sin(x*np.pi)
    jump_arms(r,t,Q,hover)
    H=np.zeros((len(x),3))
    H[:,1]=.924+.049*hover-.076*smooth(.81,1.,x)
    H[:,2]=-.017-.061*smooth(.74,1.,x)
    if stationary:
        H[:,1]+=-.079*(1.-smooth(.0,.314,x))
        H[:,2]+=.037
    if fall:H[:,1]=.898-.062*x;H[:,2]=-.054*x
    for s,side in zip(SIDES,PREFIX):
        sg=SIGN[s];ank=p[side+'Foot']
        u=unit(p[side+'Leg']-p[side+'UpLeg'])
        v=unit(ank-p[side+'Leg'])
        l,k=lengths(r,s)
        first=u*l
        target=first+v*k
        knee=first-unit(target)*(unit(target)*first).sum(1)[:,None]
        pole=unit(np.cross(unit(target),X))
        # Correct the sign in space, including fully folded airborne knees.
        natural=unit(pole+sg*X*.091)
        w=smooth(.02,.113,mag(knee))*smooth(.0,.59,(natural*unit(knee)).sum(1))
        aim=unit(approach(natural,unit(knee),.61*w))
        target[:,0]*=.61
        target[:,0]+=sg*(.012+.042*hover)
        if not stationary:
            target[:,2]=target[:,2]*.88-.041*hover
            target[:,1]*=1.-.071*hover
        else:
            # Standing takeoff and landing. The source clears a bar with
            # an approach, so return the feet over the launch footprint.
            target[:,2]*=.67
            target[:,1]*=1.-.155*hover
        ground=np.array([sg*.133,.089,sg*.041-.012])
        goal=ground-H-Q['pelvis']@r.delta['thigh_'+s]
        release=smooth(.0,.261,x) if stationary else 1.
        return_w=smooth(.634,1.,x) if stationary else 0.
        target=lerp(goal,target,np.asarray(release*(1.-return_w))[...,None])
        if not stationary:
            front=(s=='r')!=mirrored
            settle=np.array([sg*.112,.086,.103 if front else -.253])-H-Q['pelvis']@r.delta['thigh_'+s]
            target=lerp(target,settle,smooth(.774,1.,x)[:,None]*(.93 if front else .468))
        leg(r,Q,s,target,aim)
        axis=p[side+'ToeBaseEnd']-ank
        pitch=np.unwrap(np.arctan2(-axis[:,1],axis[:,2]))
        pitch-=2.*np.pi*np.round(np.median(pitch)/(2.*np.pi))
        pitch=ease(np.clip(pitch-.236,-.29,1.43),1.32)
        pitch+=hover*.149
        if stationary:pitch*=smooth(.0,.334,x)*(1.-smooth(.68,1.,x))
        else:pitch*=1.-smooth(.71,1.,x)*(.986 if front else .464)
        Q['foot_'+s]=yaw(sg*.098)@turn(0,pitch)@yaw(-skews(r,s))
        Q['ball_'+s]=yaw(sg*.098)@turn(0,pitch*.85)@yaw(-skews(r,s))
    times=np.arange(len(x))/FPS
    out=place(r,Q,H,clip,times)
    low=np.minimum(*[r.skin(out,r.sock[s])[:,:,1].min(1) for s in SIDES])
    # Keep foot clearance over the launch plane without double-counting
    # the capsule's 96cm ballistic arc.
    hh=ease(np.maximum(.003-low,0),.83)
    H[:,1]+=hh
    out=place(r,Q,H,clip,times)
    out.metadata=t.meta
    return out
def land(r):
    x=np.linspace(0.,1.,30)
    t=observed('127_26',136.+x*43.,False,chart('127_26').ang[99])
    q=upper_body(r,t,2,arm=False)
    hover=np.sin(x*np.pi)
    jump_arms(r,t,q,hover)
    dip=np.clip((t.h[0]-t.h)*1.12,-.07,.22)
    H=np.zeros((len(x),3));H[:,1]=.863-dip
    Q=q
    for k,j in [('pelvis',.12),('spine_01',.152),('spine_02',.177),('spine_03',.214),('neck_01',.156),('Head',.083)]:
        Q[k]=turn(0,hover*j)@Q[k]
    H[:,2]=-.047-.053*hover
    for s,sg in SIGN.items():
        point=np.array([sg*.143,.089,sg*.041-.013])
        aim=point-H-Q['pelvis']@r.delta['thigh_'+s]
        leg(r,Q,s,aim,np.array([sg*.24,.0,1.]))
        Q['foot_'+s]=Q['ball_'+s]=np.tile(yaw(sg*.159-skews(r,s)),(len(x),1,1))
    out=place(r,Q,H,'Land',np.arange(len(x))/FPS)
    out.metadata=t.meta
    return out
def leaps(r):
    return [jumper(r,k) for k in ('Sail','Soar','Bound','Float')]+[land(r)]
def examine(name='Jump1',angle=-74,joints=False):
    from stride_studio import Studio,Image
    r=Rig('FerryRunner','Rover');allmoves=leaps(r)
    width=195;height=253
    studio=Studio(r,width,height)
    page=Image.new('RGB',((width+1)*7,(height+1)*4),'#314140')
    for j,m in enumerate([allmoves[i] for i in [0,2,3,4]]):
        for col,i in enumerate(np.linspace(0,m.n-1,7).round().astype(int)):
            page.paste(studio.render(m,i,angle=angle,joints=joints),((width+1)*col,(height+1)*j))
        print(m.clip,[(q['side'],q['limb'],round(q['high']),round(q['low']),round(q['tip']),q['opposite']) for q in check(r,m)])
    studio.close()
    page.save(CACHE/(name+'.jpg'),quality=96)
if __name__=='__main__':examine()
