"""The second watch uniform. Bend each hand around the actual handle in bind space.
Keep the nine independently fitted expressions. Geometry source is the
unmodified Tripo rig and its Portrait derivative.
"""
from stride_rig import *
from stride_handle import drum,evaluate
from stride_grasp import add,normals
from pathlib import Path
import json,hashlib

def bake():
    r=Rig('ShieldFoot','Portrait')
    work=CAST/r.name/'Prepared'
    dest=work/'Armed'
    dest.mkdir(exist_ok=True)
    doc=deepcopy(r.g.doc)
    buf=bytearray(r.g.binary)
    mesh=doc['meshes'][0]
    face=mesh['primitives'][0]
    n=normals(r.v,r.tri)
    stats={}
    for s in SIDES:
        delta=drum(r,s)
        vert,gap=evaluate(r,s,delta)
        assert gap>=1.76
        dn=normals(r.v+delta,r.tri)-n
        face['targets'].append(dict(POSITION=add(doc,buf,delta),NORMAL=add(doc,buf,dn)))
        mesh['weights'].append(0.)
        mesh['extras']['targetNames'].append('Shaft'+s.upper())
        for node in doc['nodes']:
            if node.get('mesh')==0 and 'weights' in node:node['weights'].append(0.)
        stats[s]=dict(vertices=int((mag(delta)>.0001).sum()),edge_cm=vert,inside_cm=gap)
    sha=serialize(doc,buf,dest/(r.name+'.glb'))
    info=dict(sha256=sha,grip=stats,source_sha256=hashlib.sha256((work/'Portrait/ShieldFoot.glb').read_bytes()).hexdigest(),targets=mesh['extras']['targetNames'])
    (dest/'measurements.json').write_bytes(json.dumps(info,indent=2,default=float).encode())
    (ROOT/'Design/ShieldFoot.json').write_bytes((json.dumps(info,indent=2,default=float)+'\n').encode())
    print(sha)
if __name__=='__main__':bake()
