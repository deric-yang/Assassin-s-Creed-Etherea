"""Compare real actor-space UE samples with the authored upper-house rolls.

Run after fengle_walk.roll. Never seek the game clock or read a saved game.
Only compare recorded frames. The offline test cannot evaluate occlusion,
finger shape, the temperature of a light or the expression on a face.
"""
from pathlib import Path
import csv,sys,json,struct,zlib
from collections import defaultdict
import numpy as np
from scipy.spatial.transform import Rotation, Slerp
from upper_cast import PARTS
from stride_rig import Rig,ROOT,mag

BONES=['hand_l','hand_r','Head','foot_l','foot_r','pelvis']

def cues(key):
    path=ROOT/'Content/River/Data/Chamber'/(key+'.bin')
    b=path.read_bytes()
    sign,tag,n,stride,_,obj,count,crc,scale=struct.unpack_from('<8If',b)
    assert sign==0x534c4b31 and tag==zlib.crc32(key.encode('ascii'))
    assert obj in (0,1,2,3,9,10,11),key
    buf=zlib.decompress(b[36:])
    assert len(buf)==count and zlib.crc32(buf)==crc
    n*=stride
    q=np.frombuffer(buf,dtype='<f4',count=n*9).reshape(n,9)
    out=[]
    if obj:
        out.append(q[:,2:9])
        if obj==9:out.append(np.frombuffer(buf,dtype='<f4',count=n*7,offset=n*36).reshape(n,7))
    return out

def take(ref,key,rows):
    seq=ref.read(key)
    data=np.array(rows)
    assert data.shape[1] in (34,42)
    frame=data[:,0].astype(int)
    t=data[:,1]
    assert np.all(np.diff(frame)>0) and np.min(t)>=0. and np.max(t)<seq.t+.013
    joints=data[:,2:20].reshape(-1,6,3)
    live=data[:,20:34].reshape(-1,2,7)
    rest=np.stack([seq.P[k][:,[0,2,1]]*100. for k in BONES],axis=1)
    u=(t*60.)%(seq.n-1)
    i=u.astype(int)
    a=(u-i)[:,None,None]
    def err(offset):
        k=(i+offset)%(seq.n-1)
        return mag(joints-(rest[k]*(1.-a)+rest[k+1]*a))*10.
    d=err(0)
    lag=[round(float(np.median(err(x))),3)for x in (-2,-1,0,1,2)]
    peak=np.unravel_index(np.argmax(d),d.shape)
    sample=dict(samples=len(t),range_s=np.round([min(t),max(t)],3).tolist(),
            shift_mm=lag,by_joint_mm=dict(zip(BONES,d.max(0).round(3))),p99_mm=round(np.percentile(d,99.),3),
            worst_frame=int(frame[peak[0]]),worst_bone=BONES[peak[1]],props=[])
    for side,q in enumerate(cues(key)):
        assert len(q)==seq.n-1
        q=np.vstack([q,q[:1]])
        p=q[i,:3]+a[:,0]*(q[i+1,:3]-q[i,:3])
        r=Slerp(np.arange(len(q)),Rotation.from_quat(q[:,3:]))(u)
        rot=Rotation.from_quat(live[:,side,3:])
        deg=np.rad2deg((rot.inv()*r).magnitude())
        delta=mag(p-live[:,side,:3])*10.
        sample['props'].append(dict(mm=round(float(max(delta)),5),degrees=round(float(max(deg)),5)))
    if data.shape[1]==42:
        from upper_score import build
        contacts=build(key).contacts
        sample['contact_mm']={}
        swap=np.eye(3)[[0,2,1]]
        for s,(pad,aim) in contacts.items():
            j=0 if s=='l' else 1
            q=Rotation.from_quat(data[:,34+j*4:38+j*4])
            # Convert the mean curled palm centre to the live component
            # frame, then compare with the authored moving grip. The
            # separate prop test above independently verifies its frame.
            def sample_ue(p):
                return (p[i]+a[:,0]*(p[i+1]-p[i]))@swap*100.
            gap=mag(joints[:,j]+q.apply(sample_ue(pad))-sample_ue(aim))*10.
            sample['contact_mm'][s]=round(float(np.max(gap)),3)
    return sample

def check(file):
    groups=defaultdict(list)
    with (file/'Upper.csv').open() as f:
        for frame,name,*row in csv.reader(f):
            groups[name].append([int(frame),*map(float,row)])
    results={}
    for base in sorted(set(PARTS[k].rig for k in groups)):
        ref=Rig(base,'UpperHouses')
        for key,v in groups.items():
            if PARTS[key].rig!=base:continue
            d=take(ref,key,v)
            results[key]=d
            print(key,d['samples'],d['p99_mm'],max(d['by_joint_mm'].values()),d.get('contact_mm','positions only'))
    dest=file/'joint_check.json'
    dest.write_text(json.dumps(results,default=float,indent=2))
    assert set(results)==set(PARTS)
    for name,d in results.items():
        assert d['samples']>=PARTS[name].seconds*20 and max(d['by_joint_mm'].values())<1.,(name,d)
        assert all(p['mm']<.015 and p['degrees']<.03 for p in d['props']),(name,d)
        if 'contact_mm' in d:
            assert max(d['contact_mm'].values(),default=0.)<5.7,(name,d)
    print('Visible frames:',sum(x['samples'] for x in results.values()))
if __name__=='__main__':
    check(Path(sys.argv[1]))
