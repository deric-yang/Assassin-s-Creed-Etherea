"""Bake licensed poses on each original Tripo skin. World-space rest axes, fixed root.
Ankle height is measured from actual weighted vertices after retargeting.
"""
from pathlib import Path
import argparse, sys, json, hashlib, copy, struct, math, functools
import numpy as np
from scipy.spatial.transform import Rotation as Rot, Slerp
from scipy.ndimage import gaussian_filter1d
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'Tools'))
from inspect_rig import GLB, inspect
from render_motion import sample

MAP={'Hips':'pelvis','Spine':'spine_01','Spine1':'spine_02','Spine2':'spine_03','Neck':'neck_01','Head':'Head','Root':'root'}
for side,s in [('Left','l'),('Right','r')]:
    for body,part in [('UpLeg','thigh'),('Leg','calf'),('Foot','foot'),('ToeBase','ball'),('Shoulder','clavicle'),('Arm','upperarm'),('ForeArm','lowerarm'),('Hand','hand')]:
        MAP[side+body]=part+'_'+s
    for finger in ['Thumb','Index','Middle','Ring','Pinky']:
        for i in [1,2,3]:
            MAP[f'{side}Hand{finger}{i}']=f'{finger.lower()}_0{i}_{s}'
ALIGN={'upperarm':'lowerarm','lowerarm':'hand','thigh':'calf','calf':'foot'}
HERO={'Rest':'Idle_Loop','Walk':'Walk_Loop','Jog':'Jog_Fwd_Loop','Run':'Sprint_Loop','Float':'Jump_Loop','Land':'Jump_Land',
      'Climb':'ClimbUp_1m','Sail':'NinjaJump_Idle_Loop','Tuck':'NinjaJump_Land','Gaze':'Idle_FoldArms_Loop','Dive':'Jump_Loop'}
PUBLIC={'Rest':'Idle_Loop','Walk':'Walk_Loop','Talk':'Idle_Talking_Loop','Wave':'Idle_Loop','Point':'Interact','Call':'Idle_Rail_Call',
        'Pause':'Idle_FoldArms_Loop','Carry':'Walk_Carry_Loop','Nod':'Yes','Pick':'PickUp_Table','Push':'Push_Loop','Sip':'Consume'}
def unit(v):return v/max(np.linalg.norm(v),1e-9)
def swing(a,b):
    a=unit(a);b=unit(b)
    axis=np.cross(a,b)
    return Rot.from_rotvec(unit(axis)*np.arctan2(np.linalg.norm(axis),np.dot(a,b))).as_matrix()
def parents(nodes):return {c:i for i,n in enumerate(nodes) for c in n.get('children',[])}
def sorted_tree(nodes):
    out=[]
    def visit(i):
        out.append(i)
        for c in nodes[i].get('children',[]):visit(c)
    par=parents(nodes)
    for i in range(len(nodes)):
        if i not in par:visit(i)
    return out
def load_motion():
    clips={}
    for k in (1,2):
        g=GLB(ROOT/f'SourceAssets/Quaternius/UAL{k}/UAL{k}_Standard.glb')
        for a in g.doc['animations']: clips[a['name']]=(g,a)
    return clips
@functools.lru_cache(None)
def reference(name):
    g,a=LIBRARY[name]
    nodes=g.doc['nodes']
    nmap={n['name']:i for i,n in enumerate(nodes)}
    ref=np.stack(sample(g,{},0))
    duration=max(g.accessor(s['input']).max() for s in a['samplers'])
    frames=round(float(duration)*30)
    times=np.linspace(0,duration,frames+1)
    # All original clips use linear TRS or step keys. Use SLERP for rotations.
    mats=np.repeat(np.eye(4)[None,None,:,:],len(times),axis=0).repeat(len(nodes),axis=1)
    for i,n in enumerate(nodes):
        mats[:,i,:3,:3]=Rot.from_quat(n.get('rotation',[0,0,0,1])).as_matrix()
        mats[:,i,:3,3]=n.get('translation',[0,0,0])
    for c in a['channels']:
        s=a['samplers'][c['sampler']]
        ix=c['target']['node'];k=c['target']['path']
        t=g.accessor(s['input']).ravel().astype(float);v=g.accessor(s['output']).astype(float)
        assert s.get('interpolation','LINEAR')=='LINEAR'
        if k=='rotation':
            q=Rot.from_quat(v)
            mats[:,ix,:3,:3]=Slerp(t,q)(times.clip(t[0],t[-1])).as_matrix() if len(t)>1 else q.as_matrix()[0]
        elif k=='translation':
            mats[:,ix,:3,3]=np.array([np.interp(times,t,v[:,j]) for j in range(3)]).T
        elif k=='scale':assert np.max(abs(v-1))<.02
    par=parents(nodes)
    for i in sorted_tree(nodes):
        if i in par:mats[:,i]=mats[:,par[i]]@mats[:,i]
    return ref,mats,nmap,times
def serialize(doc,blob,out):
    doc['buffers'][0]['byteLength']=len(blob)
    encoded=json.dumps(doc,separators=(',',':')).encode()
    encoded+=b' '*((-len(encoded))%4);blob.extend(b'\0'*((-len(blob))%4))
    raw=struct.pack('<4sII',b'glTF',2,28+len(encoded)+len(blob))+struct.pack('<II',len(encoded),0x4e4f534a)+encoded+struct.pack('<II',len(blob),0x004e4942)+blob
    out.write_bytes(raw)
    return hashlib.sha256(raw).hexdigest()
def bake(label,height,hero,rev,only=None):
    folder=ROOT/'SourceAssets/Characters'/label
    orig=folder/'rig.glb'
    glb=GLB(orig)
    doc=copy.deepcopy(glb.doc);buf=bytearray(glb.binary)
    def put(data,kind,bounds=False):
        data=np.asarray(data,dtype='<f4')
        assert np.all(np.isfinite(data)),kind
        while len(buf)%4:buf.append(0)
        view=len(doc['bufferViews'])
        doc['bufferViews'].append(dict(buffer=0,byteOffset=len(buf),byteLength=data.nbytes))
        buf.extend(data.tobytes())
        idx=len(doc['accessors'])
        a=dict(bufferView=view,componentType=5126,type=kind,count=len(data))
        if bounds:a.update(min=data.min(axis=0).reshape(-1).tolist(),max=data.max(axis=0).reshape(-1).tolist())
        doc['accessors'].append(a)
        return idx
    nodes=doc['nodes'];skin=doc['skins'][0];joints=skin['joints']
    rig=set(joints);par=parents(nodes);tree=[i for i in sorted_tree(nodes) if i in rig]
    rest=np.stack(sample(glb,{},0))
    names={i:MAP.get(nodes[i]['name'].split(':')[-1],nodes[i]['name'].split(':')[-1]) for i in joints}
    index={v:k for k,v in names.items()}
    assert all(k in index for k in ['pelvis','hand_l','hand_r','foot_l','foot_r','root']),names
    left=rest[index['hand_l'],:3,3]-rest[index['hand_r'],:3,3]
    left[1]=0;left=unit(left)
    up=np.array([0.,1.,0.])
    basis=np.stack([left,up,np.cross(left,up)])
    prim=doc['meshes'][0]['primitives'][0]
    attr=prim['attributes']
    pos=glb.accessor(attr['POSITION'])@basis.T
    N=glb.accessor(attr['NORMAL'])@basis.T
    H=height*.01/np.ptp(pos[:,1])
    offset=basis@rest[index['root'],:3,3]
    offset[1]=pos[:,1].min()
    vertices=(pos-offset)*H
    # Use a rig-centred origin rather than a bounding-box midpoint for asymmetrical hair and collars.
    attr['POSITION']=put(vertices,'VEC3',True)
    attr['NORMAL']=put(N,'VEC3')
    if 'TANGENT' in attr:
        tan=glb.accessor(attr['TANGENT']);tan[:,:3]=tan[:,:3]@basis.T
        attr['TANGENT']=put(tan,'VEC4')
    bind=(rest[:,:3,3]@basis.T-offset)*H
    inv=np.repeat(np.eye(4)[None,:,:],len(joints),axis=0)
    inv[:,:3,3]=-bind[joints]
    skin['inverseBindMatrices']=put(inv.transpose(0,2,1).reshape(-1,16),'MAT4')
    local=np.zeros_like(bind)
    for i in tree:
        p=par.get(i,-1)
        local[i]=bind[i]-(bind[p] if p in rig else 0)
        n=nodes[i]
        n.pop('matrix',None);n.pop('scale',None);n.pop('rotation',None)
        n.update(name=names[i],translation=local[i].tolist())
    for i,n in enumerate(nodes):
        if i not in rig:
            assert np.max(np.abs(rest[i]-np.eye(4)))<.01
            if 'mesh' in n:n['name']=label
    doc['meshes'][0]['name']=label
    skin['name']=label+'Rig'
    for i,mat in enumerate(doc['materials']):mat['name']=label+'Cloth'+str(i)
    for i,im in enumerate(doc['images']):im['name']=label+'Surface'+str(i)
    weights=glb.accessor(attr['WEIGHTS_0']).astype(float)
    joint_ids=np.array(joints)[glb.accessor(attr['JOINTS_0']).astype(int)]
    assert np.isfinite(weights).all() and np.min(weights.sum(1))>.99
    sock=np.where(vertices[:,1]<.165*height*.01)[0]
    sock=sock[::max(len(sock)//560,1)]
    socket_ids=joint_ids[sock]
    vlocal=vertices[sock,None,:]-bind[socket_ids,:]
    doc['animations']=[]
    report=dict(model=label,height_cm=height,source=orig.name,sha256_rig=hashlib.sha256(orig.read_bytes()).hexdigest(),joints=len(rig),
                vertices=len(pos),triangles=len(glb.accessor(prim['indices']))//3,weighted_min=round(float(np.min(weights.sum(1))),6),
                axis=basis.tolist(),animations={})
    anims=HERO if hero else PUBLIC
    for nick,clip in anims.items():
        if only and nick not in only:continue
        S,F,src,times=reference(clip)
        nframes=len(times)
        t=times/times[-1]
        # Use source absolute orientation delta, adjusted for the target's A/T rest slope.
        world=np.tile(np.eye(3),(nframes,len(nodes),1,1))
        pivots=np.zeros((nframes,len(nodes),3))
        hip=index['pelvis'];ship=src['pelvis']
        delta=(F[:,ship,:3,3]-S[ship,:3,3])*bind[hip,1]/S[ship,1,3]
        delta[:,2]-=delta[:,2].mean()
        delta[:,0]-=delta[:,0].mean()
        if nick in ['Climb','Sail','Float','Dive']:delta[:,1]=np.clip(delta[:,1],-.145,.025)
        moves={}
        for i in tree:
            bone=names[i];p=par.get(i,-1)
            parent=world[:,p] if p in rig else np.eye(3)[None,:,:]
            part=bone.split('_')[0]
            if bone in src:
                b=src[bone]
                world[:,i]=F[:,b,:3,:3]@S[b,:3,:3].T
                if part in ALIGN:
                    child=ALIGN[part]+bone[-2:]
                    correction=swing(bind[index[child]]-bind[i],S[src[child],:3,3]-S[b,:3,3])
                    world[:,i]=world[:,i]@correction
                if part=='hand':
                    world[:,i]=world[:,i]@swing(bind[i]-bind[index['lowerarm'+bone[-2:]]],S[b,:3,3]-S[src['lowerarm'+bone[-2:]],:3,3])
            else:world[:,i]=parent
            if nick=='Wave' and bone in ('upperarm_r','lowerarm_r','hand_r'):
                # Raise the right palm, sweep the forearm twice and ease back into the standing pose.
                amp=np.clip(np.sin(np.pi*t)*1.75,0,1)
                osc=21*np.sin(4*np.pi*t)
                u=bind[index['lowerarm_r']]-bind[index['upperarm_r']]
                f=bind[index['hand_r']]-bind[index['lowerarm_r']]
                target=swing(u,[-.56,.13,.79]) if part=='upperarm' else Rot.from_euler('z',osc[:,None],degrees=True).as_matrix()@swing(f,[-.05,.96,.24])
                rel=Rot.from_matrix(world[:,i].transpose(0,2,1)@target).as_rotvec()
                world[:,i]=world[:,i]@Rot.from_rotvec(rel*amp[:,None]).as_matrix()
            if nick=='Dive' and part in ['upperarm','lowerarm','hand']:
                side=1 if bone.endswith('_l') else -1
                axis=bind[index['lowerarm'+bone[-2:]]]-bind[index['upperarm'+bone[-2:]]]
                dst=swing(axis,[side,.12,.25])
                amp=np.clip(np.sin(np.pi*t),0,1)**.55
                rel=Rot.from_matrix(world[:,i].transpose(0,2,1)@dst).as_rotvec()
                world[:,i]=world[:,i]@Rot.from_rotvec(rel*amp[:,None]).as_matrix()
            if nick=='Dive' and bone not in ('root',):
                world[:,i]=Rot.from_euler('x',np.sin(np.pi*t[:,None])*58,degrees=True).as_matrix()@world[:,i]
            local_r=parent.transpose(0,2,1)@world[:,i]
            q=Rot.from_matrix(local_r).as_quat()
            for j in range(1,nframes):
                if np.dot(q[j-1],q[j])<0:q[j]*=-1
            if np.max(abs(q[:,:3]))>.00001:moves[(i,'rotation')]=q
            pivots[:,i]=(pivots[:,p] if p in rig else 0)+parent@local[i]
            if i==hip:pivots[:,i]+=delta
        # Find the lower envelope of both deformed shoes. Preserve authored flight time.
        sole=np.zeros(nframes)
        for k in range(0,nframes,12):
            ys=np.einsum('tnij,nij->tni',world[k:k+12,socket_ids,1,:],vlocal)+pivots[k:k+12,socket_ids,1]
            sole[k:k+len(ys)]=np.min(np.einsum('tni,ni->tn',ys,weights[sock]),axis=1)
        correction=np.zeros(nframes)
        if nick not in ('Sail','Float','Dive','Climb'):
            limit=.12 if nick not in ('Run','Jog') else .035
            correction=gaussian_filter1d(np.clip(.006-sole,-limit,.18),.65,mode='nearest')
            delta[:,1]+=correction
        # Original arm and leg motion is never applied to the actor root.
        root=par[hip]
        moves[(hip,'translation')]=local[hip]+np.einsum('tji,tj->ti',world[:,root],delta)
        outanim=dict(name=nick,channels=[],samplers=[])
        key=put(times,'SCALAR',True)
        for (i,k),vs in moves.items():
            access=put(vs,'VEC4' if k=='rotation' else 'VEC3')
            outanim['channels'].append(dict(sampler=len(outanim['samplers']),target=dict(node=i,path=k)))
            outanim['samplers'].append(dict(input=key,output=access,interpolation='LINEAR'))
        doc['animations'].append(outanim)
        report['animations'][nick]=dict(source=clip,seconds=round(float(times[-1]),5),frames=nframes,
            sole_range_cm=[round(float(x*100),2) for x in [min(sole+correction),max(sole+correction)]])
    dest=folder/'Prepared'/rev
    dest.mkdir(exist_ok=True,parents=True)
    report['sha256']=serialize(doc,buf,dest/(label+'.glb'))
    (dest/'motion.json').write_text(json.dumps(report,indent=2))
    print(label,rev,len(doc['animations']),report['vertices'],report['triangles'],flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('name');p.add_argument('--height',type=float,default=181);p.add_argument('--hero',action='store_true')
    p.add_argument('--rev',default='r01')
    args=p.parse_args()
    LIBRARY=load_motion()
    bake(args.name,args.height,args.hero,args.rev)
