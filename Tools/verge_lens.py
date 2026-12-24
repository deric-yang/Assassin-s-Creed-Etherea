"""Compare the third-person player camera with the rendered oil-shops.

Reads heronCoachVerge runs. No animated cart, people or rain in the mesh
query, and a clear line is not visual acceptance. Inspect the PNG sequence too.
"""
from pathlib import Path
import argparse
from collections import Counter

import numpy as np

from witness_lens import hits, local_tree


def sample(path):
    rows = []
    for line in path.read_text(encoding='utf-8-sig',errors='replace').splitlines():
        if 'BIAN verge ' in line:
            rows.append(line.split('BIAN verge ')[1].split())
    if not rows:
        raise ValueError(f'No player camera trace in {path}')
    data = np.asarray(rows,dtype=float)
    if data.shape[1]!=11 or not np.isfinite(data).all():
        raise ValueError('Malformed camera samples')
    return data


def check(data, hz, strict, walking=False):
    if hz<=0:raise ValueError('Expected a positive fixed clock')
    stops = np.unique(data[:,0])
    assert np.array_equal(stops,[0,1]), stops
    scene = local_tree([[118.3,-40.9,1.69],[115.3,-40.9,1.69]],5.7)
    for stop in stops:
        run = data[data[:,0]==stop]
        clock, at, eye = run[:,1], run[:,2:5]/100., run[:,5:8]/100.
        assert len(clock)>=6.27*hz and np.allclose(np.diff(clock),1./hz,atol=.00005)
        assert clock[0] <= .85+1.1/hz and clock[-1]>=7.2-1.1/hz
        assert np.ptp(run[:,8])>67.,'Camera did not turn'
        if walking:
            x, turn = ((117.70,-40.41),(117.10,-39.81))[int(stop)]
            assert np.max(abs(at[:,0]-x))<.12, 'Did not approach the shop'
            assert abs(at[0,1]+37.40)<.15 and abs(at[-1,1]+37.40)<.24, 'Missing the retreat'
            assert abs(at[:,1].min()-turn)<.10, 'Did not reach the post or lamp'
        else:
            mark = ((118.64,-37.58),(115.80,-37.60))[int(stop)]
            assert np.max(np.linalg.norm(at[:,:2]-mark,axis=1))<.08,'Not on the mark'
        assert np.all((at[:,2]>.8)&(at[:,2]<1.20)), 'Not at ground level'
        assert np.max(abs(run[:,8]-(59.+68.*np.clip((clock-1.)/6.,0.,1.)))) < 1.
        assert np.max(abs(run[:,9]+(13. if stop else 8.))) < .06, 'Pitch changed'
        assert np.all((run[:,10]>=70.)&(run[:,10]<=86.)), 'Invalid field of view'
        yaw, pitch = np.deg2rad(run[:,8]),np.deg2rad(run[:,9])
        forward = np.c_[np.cos(yaw)*np.cos(pitch),np.sin(yaw)*np.cos(pitch),np.sin(pitch)]
        right = np.c_[-np.sin(yaw),np.cos(yaw),np.zeros_like(yaw)]
        up = np.cross(forward,right)
        scale = np.tan(np.deg2rad(run[:,10])*.5)
        print('mark',int(stop),'frames',len(clock))
        reach = np.linalg.norm(eye-(at+[0,0,.34]),axis=1)
        speed = np.linalg.norm(np.diff(eye,axis=0),axis=1)*hz
        print('reach',np.round([reach.min(),reach.max()],3),'m, peak',round(float(max(speed)),3),'m/s')
        # The roof test has a separate path. Here the head should
        # remain in the free view even with the player's back at the shop.
        top=at+[0,0,.96]-eye
        depth=(top*forward).sum(axis=1)
        across=(top*right).sum(axis=1)/(depth*scale)
        above=(top*up).sum(axis=1)/(depth*scale*9./16)
        print('hood relative to frame',round(float(np.abs(across).max()),3),round(float(above.max()),3))
        if strict:
            assert min(depth)>.28 and max(abs(across))<.84 and max(above)<1.,'Hood left the frame'
        rays = {'head':(eye,at+[0,0,.72]),'back':(eye,at+[0,0,.29]),
                'path':(eye[:-1],eye[1:])}
        for side in [-1,1]:
            for upper in [-1,1]:
                direction = forward+(right*side+up*upper*(9./16))*scale[:,None]
                rays[f'near {side} {upper}'] = (eye,eye+direction*.15)
        blocked = 0
        for label,(start,end) in rays.items():
            result=list(hits(scene,start,end))
            if result:
                ids=np.array([k for k,_,_ in result])
                print(label,len(result),Counter(label for _,label,_ in result),
                      'times',np.round([clock[min(ids)],clock[max(ids)]],3))
                blocked+=len(result)
        if strict:
            assert not blocked, 'Camera crossed visible geometry'
            assert reach.min()>(.50 if walking else 1.45) and max(speed)<8.,'Inspect sudden camera motion'


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('log',type=Path)
    p.add_argument('--hz',type=int,default=30)
    p.add_argument('--check',action='store_true')
    p.add_argument('--walk',action='store_true')
    a=p.parse_args()
    check(sample(a.log),a.hz,a.check,a.walk)
