"""Verify the exported headers, ties and hems, independent of a render."""
from pathlib import Path
import argparse
import hashlib
import json
import struct
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
SOURCE=ROOT/'SourceAssets'/'Architecture'
FREE={'Woad','Hemp','Madder','Petition','Mist'}
def folded(name,entry):
    raw=(SOURCE/('SM_'+name+'.glb')).read_bytes()
    assert hashlib.sha256(raw).hexdigest()==entry['sha256']
    size=struct.unpack_from('<I',raw,12)[0]
    d=json.loads(raw[20:20+size])
    b=memoryview(raw)[28+size:]
    def read(i):
        item=d['accessors'][i]
        view=d['bufferViews'][item['bufferView']]
        n={'VEC2':2,'VEC3':3,'SCALAR':1}[item['type']]
        dtype=np.dtype({5126:'<f4',5125:'<u4',5123:'<u2',5121:'B'}[item['componentType']])
        return np.ndarray((item['count'],n),dtype=dtype,buffer=b,
                       offset=view.get('byteOffset',0)+item.get('byteOffset',0),
                       strides=(view.get('byteStride',n*dtype.itemsize),dtype.itemsize))
    for obj in d['meshes']:
        for surface in obj['primitives']:
            key=d['materials'][surface['material']]['name'].removeprefix('Mat_')
            if not key.startswith('Tied'):continue
            attrs=surface['attributes']
            yield key,read(attrs['POSITION'])[:,(0,2,1)],read(attrs['TEXCOORD_0']),read(surface['indices']).reshape((-1,3))

def verify(imported):
    table=json.loads((SOURCE/'kit.json').read_bytes())
    if imported:
        active=json.loads((ROOT/'QA/kit_import.json').read_bytes())
    locks=[]
    panes=0
    surfaces=set()
    woven=set()
    levels=0
    for name,e in table.items():
        if e['category'] not in ('college','cloister','grotto','verses','precincts','postcards') or name=='Supplications':
            continue
        locks.append(name)
        assert not FREE.intersection(e['slots']),(name,e['slots'])
        if imported:
            prev=active[name]
            assert e['sha256']==prev['sha256'] and prev.get('applied'),name
            assert sorted(e['slots'])==sorted(prev['slots']),name
            assert not prev.get('retired_slots') or prev['inactive_remapped'],name
        woven.update(x for x in e['slots'] if x.startswith('Mounted'))
        if not any(x.startswith('Tied') for x in e['slots']):continue
        for key,v,uv,f in folded(name,e):
            surfaces.add(key)
            # Exported face winding, consistent range, grip strip and no UV
            # seam across a fall. Every longitudinal edge must lead down.
            assert key in e['slots']
            assert len(f)%2728==0 and len(f)>0
            rows=len(f)//2728
            panes+=rows
            assert np.isfinite(v).all() and np.isfinite(uv).all()
            assert uv.min()>=0. and uv.max()<=1.
            turns=np.round(uv[:,1]*31).astype(int)
            assert np.allclose(uv[:,1]*31,turns,atol=.0001)
            assert np.sum(turns==0)==rows*45 and np.sum(turns==31)==rows*45
            assert np.sum(turns==19)==rows*45
            levels+=np.sum(np.abs(uv[:,1]-.611)<=.054)
            tri=uv[f]
            assert np.max(np.ptp(tri,axis=1),axis=0)[1]<.033
            diff=np.diff(v[f,2],axis=1)
            delta=np.diff(tri[:,:,1],axis=1)
            assert (diff[delta>.01]<-.002).all() and (diff[delta<-.01]>.002).all()
            assert abs((np.abs(np.linalg.det(np.diff(tri,axis=1))).sum()*.5)-rows)<.0001
    assert len(woven)==3 and len(surfaces)==4 and panes>=20 and len(locks)>=65
    print(f'{len(locks)} assemblies, {panes} curtain falls, {levels} vertices in binding strips, '
          f'{len(woven)} fixed and {len(surfaces)} tied weaves'+(' + verified UE imports' if imported else ''))

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--imports',action='store_true')
    verify(p.parse_args().imports)
