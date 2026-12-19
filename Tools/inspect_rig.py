"""Read GLB skeletal data and validate skin influence coverage without a DCC."""
import argparse
import json
import struct
from pathlib import Path
import numpy as np

class GLB:
    def __init__(self,path):
        data=Path(path).read_bytes()
        magic,version,size=struct.unpack_from('<4sII',data)
        assert (magic,version,size)==(b'glTF',2,len(data))
        offset=12
        while offset<len(data):
            length,kind=struct.unpack_from('<II',data,offset); offset+=8
            chunk=data[offset:offset+length]; offset+=length
            if kind==0x4e4f534a: self.doc=json.loads(chunk)
            elif kind==0x004e4942: self.binary=chunk
    def accessor(self,index):
        a=self.doc['accessors'][index]; v=self.doc['bufferViews'][a['bufferView']]
        dtype=np.dtype({5120:'i1',5121:'u1',5122:'<i2',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']])
        width={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}[a['type']]
        offset=v.get('byteOffset',0)+a.get('byteOffset',0)
        result=np.ndarray((a['count'],width),dtype=dtype,buffer=self.binary,offset=offset,
                          strides=(v.get('byteStride',width*dtype.itemsize),dtype.itemsize)).copy()
        if a.get('normalized'):
            result=result.astype(float)/np.iinfo(dtype).max
            if dtype.kind=='i': result=np.maximum(result,-1)
        return result

def inspect(path):
    glb=GLB(path); d=glb.doc
    report={'source':str(Path(path).resolve()),'skins':[], 'animations':[], 'primitives':[]}
    for skin in d.get('skins',[]):
        report['skins'].append({'name':skin.get('name',''),'joint_count':len(skin['joints']),
                               'joints':[d['nodes'][j].get('name',str(j)) for j in skin['joints']]})
    for anim in d.get('animations',[]):
        inputs=[glb.accessor(s['input']) for s in anim['samplers']]
        report['animations'].append({'name':anim.get('name',''),'channels':len(anim['channels']),
                                     'duration_seconds':float(max(x.max() for x in inputs))})
    for mesh in d.get('meshes',[]):
        for p in mesh['primitives']:
            a=p['attributes']; r={'mesh':mesh.get('name',''),'vertices':len(glb.accessor(a['POSITION']))}
            if 'WEIGHTS_0' in a:
                w=glb.accessor(a['WEIGHTS_0']); sums=w.sum(axis=1)
                if 'WEIGHTS_1' in a: sums+=glb.accessor(a['WEIGHTS_1']).sum(axis=1)
                r.update(unweighted_vertices=int((sums<0.001).sum()),weight_sum_min=float(sums.min()),
                         weight_sum_max=float(sums.max()),nonfinite_weights=int((~np.isfinite(w)).sum()))
            else:r['unskinned']=True
            report['primitives'].append(r)
    return report

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source',type=Path);parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args();report=inspect(args.source)
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(json.dumps(report,indent=2),encoding='utf-8')
    print(json.dumps(report,indent=2))
