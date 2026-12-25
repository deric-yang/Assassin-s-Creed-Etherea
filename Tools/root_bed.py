"""Produce linear terrain control data for the walk beside the two forks.

1024 square packed RGB channels. R is root litter, G the larger damp
soil bed, B punctate contacts. Coordinates in bian_verge.py are authoritative.
No shift to gameplay soil, street width, water boundaries or the footstep map.
"""
import argparse
from hashlib import sha256

import numpy as np
from scipy.ndimage import gaussian_filter
from PIL import Image
import bian_verge as v

PATH=v.ROOT/'Design/T_RootBed.png'


def build():
    n=1024
    a=np.zeros((n,n),np.float32)
    def stamp(x,y,wide,long,t):
        px=(x-11.)*(n/16.)-.5
        py=(y-80.)*(n/64.)-.5
        dx=wide*(n/16.);dy=long*(n/64.)
        ia,ib=max(0,int(px-dx*2.821)),min(n,int(px+dx*2.821)+1)
        ja,jb=max(0,int(py-dy*2.821)),min(n,int(py+dy*2.821)+1)
        du=(np.arange(ia,ib)-px)/dx
        dv=(np.arange(ja,jb)-py)/dy
        a[ja:jb,ia:ib]+=t*np.exp(-.5*(du[None,:]**2+dv[:,None]**2))
    for k,x,y,h,r in v.survey():
        if k=='rush':
            stamp(x,y,.036,.058,.591)
        else:
            t=min(.197,.048+h*.219)
            stamp(x,y,t,.053+t*1.11,.814)
    for x,y in ((13.73,95.87),(13.62,112.51),(21.61,140.)):
        stamp(x,y,.56,.69,4.41)
    rng=np.random.default_rng(125611)
    def noise(s):
        data=gaussian_filter(rng.standard_normal(a.shape,dtype=np.float32),(s,s*3.))
        return data/data.std()
    warp=noise(.92)*.086+noise(2.78)*.131+noise(8.82)*.18
    blanket=gaussian_filter(a,(6.5,15.7))
    litter=gaussian_filter(a,(1.76,6.2))
    edge=gaussian_filter(a,(.56,1.46))
    result=np.stack([litter/(.37+litter),blanket/(.239+blanket),edge/(.71+edge)],axis=-1)
    result*=np.clip(1.+warp[:,:,None],.115,1.46)
    margin=np.minimum(np.arange(n),n-1-np.arange(n))
    mask=np.clip((margin-4.)/13.,0.,1.)
    result*=mask[:,None,None]*mask[None,:,None]
    raw=np.rint(np.clip(result,0.,1.)*255.).astype('uint8')
    assert raw[0].max()==raw[-1].max()==raw[:,0].max()==raw[:,-1].max()==0
    return raw


def check(raw):
    # The top of the worn cart rut stays brighter than the turf either side.
    def read(x,y):
        i=int((x-11.)*64)
        j=int((y-80.)*16)
        return raw[j,i].astype(float)/255.
    roots=np.array([read(p[1],p[2]) for p in v.survey()])
    lane=np.array([read(v.tracks(y)+.746*side,y) for y in np.arange(84.5,120.,.072) for side in (-1,1)])
    print('Roots',roots.mean(0).round(3),'Ruts',lane.mean(0).round(3))
    assert roots[:,0].mean()>.56 and lane[:,0].max()<.08 and lane[:,1].mean()<.036


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--verify',action='store_true')
    args=ap.parse_args()
    raw=build()
    check(raw)
    if not args.verify:Image.fromarray(raw).save(PATH)
    assert np.array_equal(np.asarray(Image.open(PATH)),raw)
    print(PATH.name,sha256(PATH.read_bytes()).hexdigest())
