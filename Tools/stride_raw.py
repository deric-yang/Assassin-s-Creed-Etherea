"""Read the six-channel BVH motions published by Daniel Holden.
All distances in metres, +X actor left, +Y vertical and +Z forward.
Retain translation keys. A BVH offset is the default, not a second translation.
"""
from pathlib import Path
import hashlib,json,time
import numpy as np
from scipy.spatial.transform import Rotation as R
from scipy.ndimage import gaussian_filter1d as gf
from gait_source import BASE,ROOT
from types import SimpleNamespace as Note
FPS=60.
CACHE=ROOT/'QA/Stride'
CACHE.mkdir(exist_ok=True)
def unit(v):
    return v/np.maximum(1.e-10,np.linalg.norm(v,axis=-1,keepdims=True))
def mul(a,v):
    return (a@v[...,None])[...,0]
def inv(a):return np.swapaxes(a,-2,-1)
def yaw(y):
    y=np.asarray(y)
    c,s=np.cos(y),np.sin(y)
    z=np.zeros_like(y)
    return np.stack([c,z,s,z,1+z,z,-s,z,c],axis=-1).reshape(y.shape+(3,3))
def parse(name):
    p=BASE/(name+'.bvh')
    if name.startswith('Geno_'):
        payload=p.read_bytes()
        want={'Geno_stance':'6cb8f9717f42958964bfcde0df04414f765611a3',
              'Geno_bind':'e4a625739a67fd3c4bc5ba45bd2732942357eecc'}[name]
        assert hashlib.sha1(('blob '+str(len(payload))+'\0').encode()+payload).hexdigest()==want
    else:
        sig=json.loads(p.with_suffix('.bvh.json').read_text())['source_sha256']
        with p.open('rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==sig
    names=[]; parents=[]; stack=[]; offsets=[]; i=-1
    with p.open('rb') as f:
        while True:
            row=f.readline().decode().strip()
            if row=='MOTION':break
            if row.startswith(('ROOT','JOINT')):
                names.append(row.split()[-1]);parents.append(stack[-1] if stack else -1)
                i=len(names)-1
            if row.startswith('End Site'):i=-2
            if row=='{':stack.append(i)
            if row=='}':stack.pop()
            if row.startswith('CHANNELS'):assert row.split()[1:]==['6','Xposition','Yposition','Zposition','Zrotation','Yrotation','Xrotation']
            if row.startswith('OFFSET') and stack[-1]!=-2:offsets.append([float(v) for v in row.split()[1:]])
        n=int(f.readline().split()[-1]); dt=float(f.readline().split()[-1])
        if n>1:assert abs(dt-1/FPS)<1.e-5
        cache=CACHE/(name+'.npy')
        if cache.exists() and cache.stat().st_mtime>p.stat().st_mtime:
            a=np.load(cache)
        else:
            a=np.fromstring(f.read().decode('ascii'),sep=' ',dtype=np.float64).reshape(n,len(names),6)
            np.save(cache,a)
    assert len(names)==len(offsets) and a.shape==(n,len(names),6)
    idx=dict(zip(names,range(len(names))))
    use=[j for j,k in enumerate(names) if not k.endswith(('1','2','3','4')) or k.startswith(('Spine','Neck')) or k.endswith(('Index1','Pinky1','Middle1','Thumb1'))]
    loc=a[:,:,:3]*.01
    rot=np.empty((n,len(names),3,3))
    rot[:,use]=R.from_euler('ZYX',a[:,use,3:].reshape(-1,3),degrees=True).as_matrix().reshape(n,len(use),3,3)
    pos=np.zeros_like(loc)
    for j in use:
        top=parents[j]
        if top<0:pos[:,j]=loc[:,j];continue
        pos[:,j]=pos[:,top]+mul(rot[:,top],loc[:,j])
        rot[:,j]=rot[:,top]@rot[:,j]
    return Note(name=name,joints=names,parent=parents,P={names[j]:pos[:,j] for j in use},
                Q={names[j]:rot[:,j] for j in use},n=n,default=np.array(offsets)*.01)
if __name__=='__main__':
    import sys
    for name in sys.argv[1:]:
        m=parse(name)
        n=['Hips','Spine3','Head','LeftShoulder','LeftArm','LeftForeArm','LeftHand','LeftHandMiddle1','LeftUpLeg','LeftLeg','LeftFoot','LeftToeBase','LeftToeBaseEnd']
        print(name,m.n)
        for k in n:print(k,np.round(m.P[k][0]*100,2),np.round(m.P[k][:,1].min()*100,2))
        if m.n>1:
            v=np.linalg.norm(np.gradient(gf(m.P['Hips'][:,[0,2]],9,axis=0),axis=0),axis=1)*60
            print('speed',np.round(np.percentile(v,[0,10,50,90,99]),3))
