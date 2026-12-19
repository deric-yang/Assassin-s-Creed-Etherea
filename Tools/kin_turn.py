"""Turn a pair of joined palms about the hold without lengthening either arm.
In bind centimetres. Validate the adjusted grip against animated UE hands.
"""
from kin_surface import *

def carry(a,b,point,yaw):
    # Preserve relative orientation and surface depth on both palms, while
    # allowing the elbows to settle under the newly turned wrists. A small
    # forward reach leaves space between the child's forearm and chest.
    def state(x):
        q=rot(x[:3]);shift=x[3:6]
        for i,d in enumerate([a,b]):
            w=q@(d.wrist-point)+point+shift
            control=d.pole.copy()
            if i==0:control[[0,2]]+=x[6:8]
            else:control[:2]+=x[8:10]
            pose=q@d.M
            yield d,w,pose,control,solveik(d.d,w,pose,control)
    def score(x):
        cost=[np.r_[x[:2]*5.,(x[2]-np.deg2rad(yaw))*9.,x[3:6]*[.31,.19,.37],x[6:]*2.7]]
        for d,w,pose,pole,arm in state(x):
            cost.extend([np.maximum(arm.margin+.61,0.)*8.,
              np.maximum(np.abs(arm.theta)-1.385,0.)*12.,arm.theta*.093,
              np.maximum(arm.bend-.483,0.)*21.,arm.bend*.37,
              np.maximum(mag(arm.loc-d.old.loc)-8.,0.)*.47])
        return np.concatenate(cost)
    x=least_squares(score,np.zeros(10),max_nfev=87,ftol=1.e-6).x
    print(a.d.name,b.d.name,'turn',np.degrees(x[:3]).round(2),'shift',x[3:6].round(2),flush=True)
    for d,w,Q,pole,arm in state(x):
        d.wrist=w;d.M=Q;d.pole=pole;d.normal=d.M@d.d.normal
        d.mesh=cutaway(d.d,Q,w,arm.loc[0])
        d.surface=Surface(d.mesh)

def turn(tag,angles,refine=2):
    p=json.loads((BASE/'CuffRoll02Fit.json').read_text())
    stats={}
    samples=[]
    for (la,li,space,h),yaw in zip(PAIRS,angles):
        A=initial(read(la,True),p,0.)
        B=initial(read(li,False),p,space)
        samples.append([A.mesh,B.mesh])
        carry(A,B,np.array(p[la]['spot']),yaw)
        for i in range(refine):
            x,loss,(a,u,b,v)=solve(A,B,min(2,i+1),slack=.081 if i==0 else .052)
            limits=[]
            for d,T,w,offset in [(A,a,u,0.),(B,b,v,space)]:
                Q=T@d.M
                arm=solveik(d.d,w,Q,d.pole)
                d.mesh=cutaway(d.d,Q,w,arm.loc[0]);d.surface=Surface(d.mesh)
                d.wrist=w;d.M=Q;d.normal=Q@d.d.normal
                limits.append([round(float(np.degrees(np.max(abs(m)))),3) for m in [arm.theta,arm.bend]]+[round(float(arm.slip.max()),4)])
                row=p[d.d.name]
                row['wrist']=(w+[offset,0.,0.]).tolist()
                row['orientation']=R.from_matrix(Q).as_quat().tolist()
                row['pole']=d.pole.tolist()
        gauge=marks(A.mesh,B.mesh,2)
        for key in (la,li):p[key]['spot']=gauge['centre']
        samples.append([A.mesh,B.mesh])
        print(la,limits,gauge['signed_mm'],gauge['span_mm'],gauge['near'],flush=True)
        stats[la]=dict(limits=limits,check=gauge,yaw=yaw)
    show(samples,tag,193)
    (BASE/(tag+'.json')).write_text(json.dumps(stats,indent=2))
    (BASE/(tag+'Fit.json')).write_text(json.dumps(p,indent=2))
    return stats

def publish_turn(tag):
    stats=json.loads((BASE/(tag+'.json')).read_text())
    p=json.loads((BASE/(tag+'Fit.json')).read_text())
    assert len(p)==8 and len(stats)==4
    for k,s in stats.items():
        g=s['check']
        assert g['inside']==0 and .02<g['signed_mm']<.71 and min(g['near'])>1,k
        assert all(t<91. and b<33. and e<.009 for t,b,e in s['limits']),k
    sockets(p)

def sockets(p):
    (BASE/'Fingers.json').write_text(json.dumps(p,indent=1))
    # Only socket data changed. Keep the same meshes, morph targets and
    # associated SHA256 manifest already imported by the editor.
    for large,little,space,h in PAIRS:
        p[little]['spot'][0]+=space
        for k in (large,little):
            v=p[k]
            q=R.from_quat(v['orientation']).as_matrix()
            v['offset']=(q.T@(np.array(v['spot'])-v['wrist'])).tolist()
            v['side']='r' if k==large else 'l'
    (ROOT/'Content/River/Data/Clasp.json').write_text(json.dumps(p,indent=1))

if __name__=='__main__':
    tag=sys.argv[1]
    turn(tag,list(map(float,sys.argv[2:6])))
    if '--publish' in sys.argv:publish_turn(tag)
