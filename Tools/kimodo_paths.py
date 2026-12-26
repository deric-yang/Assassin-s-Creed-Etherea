"""Offline kinematic motion generation. Needs the separate Kimodo environment.

Point CHECKPOINT_DIR at the parent of Kimodo-SOMA-RP-v1. Never downloads
a text model. Paths and keyframes in this tool are original and metric.
"""
import argparse
import hashlib
import os
from pathlib import Path
import json
import time
import numpy as np

REV='defbe1f34f5fd031eb0ccfe19f3f92a9880c287b'
MODEL='8adcdaa459bc58b6942b7c49d39a84dbb95d89f367f3f23bdc681b1e83ccad67'
SOURCE='https://huggingface.co/nvidia/Kimodo-SOMA-RP-v1'
CODE='e1c219c99b4b94ba48be1fb6a1cbc64ecee4c954'

def load(device):
    p=Path(os.environ['CHECKPOINT_DIR'])/'Kimodo-SOMA-RP-v1'/'model.safetensors'
    with p.open('rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==MODEL
    import torch
    from kimodo.model.load_model import load_model
    class Silence(torch.nn.Module):
        # Kimodo zeroes both tokens and attention for a blank prompt.
        # No text features are involved in the constraints-only pass.
        def forward(self,texts):
            assert all(not text.strip() for text in texts)
            return torch.zeros((len(texts),50,4096),device=device),[0]*len(texts)
    torch.set_num_threads(5)
    return load_model('kimodo-soma-rp-v1',device=device,text_encoder=Silence())

# For guided walks constrain a few sole contacts and a loose pendulum at
# alternating wrists. No captured pose is fed to the network. Knights and
# porters keep one wrist close enough to raise a pole or grasp an apron.
CONTACTS={
    'soldier':(32,.202,.091,.221,.988),
    'slow':(38,.132,.066,.217,.999),
    'loose':(42,.225,.123,.346,.978),
    'lithe':(36,.105,.059,.198,.994),
    'hurry':(28,.242,.077,.233,.96),
    'play':(24,.286,.088,.275,.962),
    'spring':(30,.321,.093,.318,.964),
    'amble':(34,.185,.075,.235,.989),
}

def gesture(model,style,path,yaw,speed):
    import torch
    from kimodo.constraints import EndEffectorConstraintSet
    from scipy.spatial.transform import Rotation
    sk=model.skeleton
    frames=len(path)
    period,swing,step,out,height=CONTACTS[style]
    keys=np.arange(0,frames,period//2,dtype=np.int64)
    p=np.zeros((len(keys),sk.nbjoints,3),dtype='f')
    q=np.tile(np.eye(3),(len(keys),sk.nbjoints,1,1)).astype('f')
    def turn(axis,angle):
        return Rotation.from_euler(axis,np.asarray(angle).reshape(-1,1)).as_matrix()
    cycle=keys//(period//2)
    beat=1.-2.*(cycle%2)
    base=np.c_[path[keys,0],height-.007+.006*beat,path[keys,1]]
    p[:,sk.root_idx]=base
    head=turn('y',yaw[keys])
    p[:,sk.bone_index['LeftLeg']]=base+.102*head[:,:,0]
    p[:,sk.bone_index['RightLeg']]=base-.102*head[:,:,0]
    use=[]
    def put(label,tip,anchor,r,ext):
        a,b=[sk.bone_index[k] for k in (label,tip)]
        use.append(label)
        q[:,a]=head@r
        p[:,a]=base+(head@anchor[:,:,None])[:,:,0]
        p[:,b]=p[:,a]+q[:,a]@ext
    for name,side in [('Left',1),('Right',-1)]:
        lift=beat*side
        e=np.ones(len(keys))
        back=lift<0
        pitch=np.where(back,.265,-.117)
        ankle=np.c_[step*side*e,np.where(back,.109,.092)-base[:,1],
                    -.039+speed*period/120.*lift]
        put(name+'Foot',name+'ToeBase',ankle,turn('x',pitch),[0.,-.051,.132])
        # Each wrist counters the impact of its own foot.
        forward=.056-lift*swing
        height_hand=-.118+.083*abs(swing/.285)+.03*back
        if style=='soldier' and name=='Right':
            forward=.263-.013*lift
            height_hand=.089+.017*lift
        if style=='loose':
            height_hand+=.084*(-side)+.052*np.cos(1.7*cycle)
        if style in ('spring','play'):height_hand+=.127*back
        hands=np.c_[side*(out+.014*lift),height_hand,forward]
        rot=turn('x',-.117+lift*swing*1.63)@turn('z',-side*1.525*e)
        put(name+'Hand',name+'HandMiddleEnd',hands,rot,[side*.168,-.053,-.007])
    def tensor(x):return torch.from_numpy(x).to(model.device)
    return [EndEffectorConstraintSet(sk,tensor(keys),tensor(p),tensor(q),
                    tensor(path[keys]),joint_names=use)]

def route(model,frames,style,speed):
    import torch
    from kimodo.constraints import Root2DConstraintSet
    t=np.arange(frames)/30.
    d=speed*t
    side=np.zeros_like(d)
    yaw=np.zeros_like(d)
    if style in ('stagger','loose'):
        side=.125*np.sin(4.285*t)+.088*np.sin(2.73*t)
        yaw=.163*np.cos(4.285*t)
        d+=.053*np.sin(4.285*t)
    if style in ('skip','play','spring'):
        side=.053*np.sin(4.69*t)
        d+=.083*np.sin(9.38*t)
    path=np.stack([side,d],axis=-1).astype('f')
    heading=np.stack([np.cos(yaw),np.sin(yaw)],axis=-1).astype('f')
    grip=[]
    if style in CONTACTS:
        grip=gesture(model,style,path,yaw,speed)
    ids=np.unique(np.r_[np.arange(0,frames,5),frames-1])
    if grip:ids=np.setdiff1d(ids,grip[0].frame_indices.cpu().numpy())
    def tensor(x):return torch.from_numpy(x).to(model.device)
    return grip+[Root2DConstraintSet(model.skeleton,tensor(ids.astype('int64')),tensor(path[ids]),
                    global_root_heading=tensor(heading[ids]))]

def make(model,output,seed,style,speed,frames,steps,weight,post=False):
    import torch
    tag=style+'_'+str(seed)
    clock=time.perf_counter()
    torch.manual_seed(seed)
    with torch.inference_mode():
        data=model('',frames,steps,constraint_lst=route(model,frames,style,speed),
                   cfg_weight=[0.,weight],return_numpy=True,post_processing=post,
                   progress_bar=lambda it,**_:it)
    joints=model.output_skeleton.bone_order_names
    for k,v in data.items():
        if isinstance(v,np.ndarray):
            assert np.isfinite(v).all(),k
            print(k,v.shape,v.dtype,flush=True)
    out=output/(tag+'.npz')
    out.parent.mkdir(parents=True,exist_ok=True)
    np.savez_compressed(out,names=joints,**data)
    print(tag,'seconds',round(time.perf_counter()-clock,2),joints[:12],flush=True)
    info=dict(style=style,speed=speed,frames=frames,fps=30,steps=steps,weight=weight,
              postprocess=post,seed=seed,text=None,device=str(model.device),
              code=CODE,model=SOURCE,version=REV,checkpointSHA256=MODEL,
              sha256=hashlib.sha256(out.read_bytes()).hexdigest(),torch=str(torch.__version__))
    out.with_suffix('.json').write_bytes((json.dumps(info,indent=2)+'\n').encode())

if __name__=='__main__':
    arg=argparse.ArgumentParser(description=__doc__)
    arg.add_argument('specs',nargs='+',help='style,speed,seed')
    arg.add_argument('--steps',type=int,default=32)
    arg.add_argument('--weight',type=float,default=2.)
    arg.add_argument('--frames',type=int,default=151)
    arg.add_argument('--device',default='cpu')
    arg.add_argument('--out',default='Tracks',type=Path)
    arg.add_argument('--post',action='store_true')
    args=arg.parse_args()
    network=load(args.device)
    for spec in args.specs:
        name,v,n=spec.split(',')
        make(network,args.out,int(n),name,float(v),args.frames,args.steps,args.weight,args.post)
