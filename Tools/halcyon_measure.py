"""Read delivered GLBs back; assess contacts between and on baked keys.
Sampling the ToolGrip skin does not stand in for the UE runtime or cloth."""
from halcyon_portrait import *
from scipy.spatial.transform import Slerp
import hashlib
def frames(g,a,times):
    D=g.doc
    loc={}
    for entry in a['channels']:
        q=entry['target'];sam=a['samplers'][entry['sampler']]
        u,v=g.accessor(sam['input']).ravel(),g.accessor(sam['output'])
        if q['path']=='rotation':
            loc[q['node'],'R']=Slerp(u,Rot.from_quat(v))(np.clip(times,u[0],u[-1])).as_matrix()
        else:
            assert q['path']=='translation'
            loc[q['node'],'T']=np.stack([np.interp(times,u,r) for r in v.T]).T
    par={j:i for i,n in enumerate(D['nodes']) for j in n.get('children',())}
    done={}
    def mat(j):
        if j in done:return done[j]
        o=D['nodes'][j]
        m=np.broadcast_to(np.eye(4),(len(times),4,4)).copy()
        m[:,:3,:3]=loc.get((j,'R'),Rot.from_quat(o.get('rotation',(0,0,0,1))).as_matrix())
        m[:,:3,3]=loc.get((j,'T'),o.get('translation',(0,0,0)))
        assert np.allclose(o.get('scale',(1,1,1)),1.)
        if j in par:m=mat(par[j])@m
        done[j]=m
        return m
    return np.stack([mat(j) for j in range(len(D['nodes']))],axis=1)
def skin(g):
    s=g.doc['skins'][0];prim=g.doc['meshes'][0]['primitives'][0]
    a=prim['attributes']
    v,j,w=(g.accessor(a[k]) for k in ('POSITION','JOINTS_0','WEIGHTS_0'))
    ib=g.accessor(s['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
    ix=np.asarray(s['joints'])
    # Pre-group per bone so the test is linear in mesh size, not bones*vertices.
    pieces=[]
    for k,p in enumerate(ix):
        i,r=np.where(j==k)
        keep=w[i,r]>.000001
        i,r=i[keep],r[keep]
        pieces.append((p,i,(np.c_[v[i],np.ones(len(i))]@ib[k].T)*w[i,r,None]))
    def pose(m):
        sv=np.zeros_like(v,dtype='f8')
        for p,i,u in pieces:
            if len(i):sv[i]+=u@m[p,:3].T
        return sv
    return pose,v
def examine(i):
    name=NAMES[i];g,a=rig(name,TAKE);ids={n['name']:j for j,n in enumerate(g.doc['nodes'])}
    clock=np.arange(int(60*SPAN)+1)/60.
    mats=frames(g,a,clock);T=clock-CAST[i]
    xyz,bindxyz=skin(g)
    data={'source':name,'clip':a['name'],'samples':len(clock),'loops':float(abs(mats[-1]-mats[0]).max())}
    for s,side in [(1,'l'),(-1,'r')]:
        hand=mats[:,ids['hand_'+side]]
        grip=(hand@np.r_[bars(None,side),1.])[:,:3]
        mask=(T<-.05)|(T>13.547)
        # Both grips must reach the bar in the boat frame, including the
        # vertical recovery after coming back up over the bow.
        target=np.array([body_frame(*facing(i,t)).T@(stay(angle(i,t),GRIP,0.,-s*PALM)-centre(i,t)) for t in T])
        deviations=norm(grip-target,axis=-1)
        data[side+'_bar_cm']=float(max(deviations[mask])*100.)
        valid=[]
        for j,t in enumerate(T):
            if not 7.134<=t<9.44:continue
            (x,z),off,gait=handstep(side,t)
            if off>0:continue
            goal=np.array([x+.126,s*.31,z])
            where=centre(i,t)+body_frame(*facing(i,t))@grip[j]
            valid.append(norm(goal-where))
        data[side+'_rail_cm']=float(max(valid)*100.)
    def worst(k,v,t):
        if k not in data or v<data[k][0]:data[k]=(round(float(v),4),round(float(t),4))
    for j,t in enumerate(T):
        if not ((-5.<t<.25 and j%4==0) or 7.1<t<14.):continue
        p=xyz(mats[j])
        if t<=.25 or t>12.9:
            head=p[bindxyz[:,1]>1.411]
            if t>0. and t<1. or 12.9<t<13.54:
                head=(head@body_frame(*facing(i,t)).T+centre(i,t)-stay(angle(i,t),GRIP))[:,[0,2]]
            else:head=head[:,[1,2]]-np.array([GRIP-BALANCE,0])
            worst('head_gap_m',norm(head,axis=-1).min()-.017,t)
        if 7.1<t<14.:
            p=p@body_frame(*facing(i,t)).T+centre(i,t)
            if t>9.21:
                deck=p[p[:,0]<PROW]
                if len(deck):worst('min_deck_m',deck[:,2].min()-DECK,t)
                if 9.943<t<12.928 and len(deck):
                    worst('max_sole_m',DECK-deck[:,2].min(),t)
            if t>10.4:continue
            knees=p[(bindxyz[:,1]>.275)&(bindxyz[:,1]<.59)&(abs(p[:,1])<.286)]
            dist=norm(knees[:,None,[0,2]]-np.c_[np.full(6,LADDER),.74-.28*np.arange(6)],axis=-1)
            worst('knee_to_rung_m',dist.min()-.017,t)
    print(data,flush=True)
    return data
if __name__=='__main__':
    summary=[examine(i) for i in range(2)]
    (ROOT/'QA/Halcyon/Contacts.json').write_text(json.dumps(summary,indent=2))
