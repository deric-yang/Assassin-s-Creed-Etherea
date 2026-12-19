"""Render the dressed geometry at recorded UE poses relative to the player's heading."""
from stride_replay import replay
from stride_dress import Fit,Image
import numpy as np
from scipy.spatial.transform import Rotation
from pathlib import Path
def level(m):
    A=Rotation.from_rotvec(np.deg2rad(m.yaw)[:,None]*[0.,1.,0.]).as_matrix()
    origin=np.column_stack([-m.y,m.floor,m.x])*.01
    for k in m.P:
        m.P[k]=np.einsum('nij,nj->ni',A,m.P[k]-origin)
        m.Q[k]=A@m.Q[k]
    return m
def inspect(out,rows,times,angles=0.,w=183,h=293,zoom=2.01,mid=.943):
    J=Image.new('RGB',((w+2)*len(times)-2,(h+2)*len(rows)-2),'#1d2428')
    for i,item in enumerate(rows):
        case,adapt=item if type(item)==tuple else (item,None)
        r,m=replay(case)
        if adapt: adapt(r)
        level(m)
        fit=Fit(r,w,h)
        try:
            for j,t in enumerate(times):
                f=int(np.argmin(abs(m.time-t)))
                angle=angles[j] if np.ndim(angles) else angles
                image=fit.render(m,f,angle=angle,height=zoom,centre=np.array([0.,mid,0.]))
                J.paste(image,(j*(w+2),i*(h+2)))
        finally:fit.close()
    J.save(Path('QA')/(out+'.jpg'),quality=96,subsampling=0)
if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser()
    p.add_argument('name');p.add_argument('cases',nargs='+')
    p.add_argument('--times',nargs='+',type=float,default=[1.172,1.275,1.375,1.47,1.54,1.648])
    p.add_argument('--angle',type=float,default=0.)
    f=p.parse_args()
    inspect(f.name,f.cases,f.times,f.angle)
