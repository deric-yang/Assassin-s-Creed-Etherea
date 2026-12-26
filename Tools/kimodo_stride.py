"""Project the sampled SOMA pose on the local gait chart used by the cloth rigs.
The 77 joint orientation and position takes are source data only.
"""
import json
from pathlib import Path
import os
from types import SimpleNamespace
import numpy as np
from kimodo_paths import MODEL,CODE,REV
from hashlib import sha256

BANK=Path(__file__).resolve().parents[1]/'SourceAssets'/'Kimodo'

def read(key):
    f=Path(os.environ.get('BIAN_STRIDES',str(BANK)))/(key[2:]+'.npz')
    info=json.loads(f.with_suffix('.json').read_bytes())
    assert (info['checkpointSHA256'],info['code'],info['version'])==(MODEL,CODE,REV)
    assert sha256(f.read_bytes()).hexdigest()==info['sha256'] and info['fps']==30
    with np.load(f,allow_pickle=False) as d:
        order=d['names'].tolist()
        p=d['posed_joints'].astype(float)
        q=d['global_rot_mats'].astype(float)
    assert p.shape==(info['frames'],len(order),3)
    assert np.isfinite(p).all() and np.isfinite(q).all()
    idx={'Hips':'Hips','Spine':'Spine1','Spine1':'Spine2','Spine2':'Chest','Neck':'Neck1','Head':'Head'}
    for side in ['Left','Right']:
        for a,b in [('UpLeg','Leg'),('Leg','Shin'),('ToeBaseEnd','ToeEnd')]:
            idx[side+a]=side+b
        for k in ['Foot','Shoulder','Arm','ForeArm','Hand']:
            idx[side+k]=side+k
    return SimpleNamespace(n=len(p),fps=30.,P={k:p[:,order.index(v)] for k,v in idx.items()},
                    Q={k:q[:,order.index(v)] for k,v in idx.items() if k[0] not in 'LR'})

def carriage(q,bone,t):
    # Global rotation vectors in radians about the lateral, up and path axes.
    # Counter the hips with the shoulders. For the reveller the lower ribs
    # cross the support line before the head catches up, not a rigid roll.
    track=t.key.split('_')[1]
    j=['pelvis','spine_01','spine_02','spine_03','neck_01','Head'].index(bone)
    pitch={
        'loose':[0,4,6,8,13,21],
        'lithe':[-2,.5,1,1.6,2.1,7.3],
        'soldier':[-2.,1.,2.,3.,4.,4.],
        'spring':[0,2,4,6,5,10],
        'slow':[1,3,6,8,12,17],
    }.get(track,[-.3,2.,3.,4.,5.,9.])
    q[:,0]+=np.deg2rad(pitch[j])-q[:,0].mean()
    p=t.x*2*np.pi
    if track=='loose':
        q[:,2]+=np.sin(p+.19*j)*[.026,.049,.074,.106,.156,.187][j]
        q[:,1]+=.065*np.cos(p-.21*j)
        q[:,0]+=.044*np.sin(p*2.-.27*j)*j/5
    elif track=='lithe':
        q[:,2]+=[-.031,-.012,.006,.014,.025,.021][j]*np.sin(p-.69)
        q[:,1]+=[0.,0.,0.,.018,.031,.044][j]*np.cos(p-.91)
    elif track=='soldier':
        q[:,1]+=.024*np.sin(p-.186)*(j-1.5)*.47
    return q

def test():
    from stride_take import chart,take,options
    for f in Path(os.environ.get('BIAN_STRIDES',str(BANK))).glob('*.npz'):
        key='K_'+f.stem
        rows=options(key)
        if not rows:
            print(key,'no passage')
            continue
        best=rows[0]
        m=take(key,60)
        print(key,len(rows),*[best[k] for k in ['centre','period','speed','bend','lean']],end=' ')
        for j in ['LeftHand','RightHand','Head','LeftFoot']:
            track=m.P[j]-m.P['Hips']
            print(np.round(.001*np.round(1000*np.r_[track[:,1].mean(),np.ptp(track[:,2]),np.ptp(track[:,0])]),3),end=' ')
        print()
if __name__=='__main__':test()
