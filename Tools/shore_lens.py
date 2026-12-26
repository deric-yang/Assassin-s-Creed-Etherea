"""Locate the mesh and material under a pixel of a 16:9 inspection lens.
Works on city instances, not the runtime props. Masked vegetation is skipped.
"""
import sys, re, json
from math import tan, radians
from pathlib import Path
from functools import lru_cache
import numpy as np
from scipy.spatial.transform import Rotation
from west_scatter import ROOT, CATALOGUE, surfaces


@lru_cache(30)
def parts(key):
    return [(s,p,i) for s,p,i in surfaces(key) if 'Spray' not in s and s not in ('Bark','Kerria')]


def lens(name):
    src=''.join((ROOT/'Source/Bianjing'/k).read_text('utf8') for k in ('RiverEavesCheck.cpp','RiverSurfaceLens.inl'))
    m=re.search(r'\{TEXT\("'+name+r'"\),\{([^}]+)\},\{([^}]+)\},([\d.]+)',src)
    p,t=[np.array(list(map(float,m[i].split(',')))) for i in (1,2)]
    f=t-p
    f/=np.linalg.norm(f)
    right=np.cross([0,0,1],f)
    right/=np.linalg.norm(right)
    up=np.cross(f,right)
    return p,np.stack([f,right,up],axis=1),tan(radians(float(m[3]))*.5)


def hit(name,points,limit=100.,layout=None):
    p,view,zoom=lens(name)
    rays=np.array([[1.,(a*2.-1.)*zoom,(1.-b*2.)*zoom*9/16] for a,b in points])@view.T
    result=[(limit,None)]*len(points)
    if layout is None:layout=json.loads((ROOT/'Design/city.json').read_bytes())['objects']
    for placement in layout:
        key=placement['mesh']
        data=CATALOGUE.get(key)
        if not data or key in ('RidgeContact','SlopeContact','FenContact'):continue
        delta=np.subtract(p,placement['p'])
        matrix=Rotation.from_euler('ZYX',(placement['yaw'],-placement['pitch'],-placement['roll']),degrees=True).as_matrix()/placement['scale']
        orig=delta@matrix
        dirs=rays@matrix
        lo,hi=(np.subtract(data[k],orig)/(dirs+1e-14) for k in ('min','max'))
        near=np.maximum(0,np.minimum(lo,hi).max(1))
        end=np.minimum(np.array([t[0] for t in result]),np.maximum(lo,hi).min(1))
        if not (near<end).any():continue
        for mat,v,idx in parts(key):
            c=(v-orig)
            depth=c@(view[:,0]@np.linalg.inv(matrix).T)
            if depth.max()<.01:continue
            for j in np.flatnonzero(near<end):
                axis=dirs[j]
                ux=np.cross(axis,[0,0,1])
                uy=np.cross(axis,ux)
                # Discard faces whose projections cannot contain the centre.
                a=(c@ux)[idx]
                select=(a.min(1)<=0.) & (a.max(1)>=0.)
                if not select.any():continue
                sub=idx[select]
                a=a[select]
                b=(c@uy)[sub]
                area=a*np.roll(b,-1,axis=1)-b*np.roll(a,-1,axis=1)
                sel=(np.all(area<0,axis=1)|np.all(area>0,axis=1))
                if not sel.any():continue
                weights=np.roll(area[sel],-1,axis=1)
                distance=(weights*depth[sub[sel]]).sum(1)/weights.sum(1)
                q=distance[distance>.01].min(initial=limit)
                if q<result[j][0]:result[j]=(q,(key,mat,np.round(p+rays[j]*q,2).tolist()))
    return result


if __name__=='__main__':
    for q in sys.argv[1:]:
        name,coords=q.split('=')
        pts=[(float(t.split(',')[0]),float(t.split(',')[1])) for t in coords.split('+')]
        print(name)
        for xy,(_,detail) in zip(pts,hit(name,pts)):print(xy,detail)
