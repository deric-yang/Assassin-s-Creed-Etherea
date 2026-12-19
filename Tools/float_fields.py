"""Bake periodic turbulence, surface tension pockets and fine bubbles.
Three independent linear components, sampled in the moving fluid frame.
"""
from pathlib import Path
import numpy as np
from scipy.ndimage import gaussian_filter
from scipy.spatial import cKDTree
from PIL import Image
ROOT=Path(__file__).resolve().parents[1]
def bake():
    n=1024
    g=np.random.default_rng(74711)
    def noise(s):
        a=gaussian_filter(g.standard_normal((n,n),dtype=np.float32),s,mode='wrap')
        return a/a.std()
    def froth(count,warp):
        xy=np.stack(np.indices((n,n)),axis=-1).astype(np.float32)/n
        xy+=np.stack([warp*(noise(13)*.009+noise(4)*.0021+noise(1)*.00058) for _ in range(2)],axis=-1)
        f=cKDTree(g.random((count,2)),boxsize=1.)
        ab=f.query(xy%1.,k=2,workers=3)[0]*np.sqrt(count)
        near,far=ab[:,:,0],ab[:,:,1]
        edge=np.exp(-((far-near)*7.1)**2)
        bubble=np.exp(-((near-.3)*7.4)**2)
        return (edge*.43+bubble*.57)
    a=noise(31)*.6+noise(17)*.62+noise(7)*.49+noise(2.7)*.43+noise(.85)*.26
    b=froth(697,1.24)
    c=froth(4813,.38)
    m=np.stack([.48+.201*a,b,c],axis=-1)
    Image.fromarray(np.uint8(np.clip(m*255+.5,0.,255.))).save(ROOT/'Design/T_WaterAir.png')
if __name__=='__main__':bake()
