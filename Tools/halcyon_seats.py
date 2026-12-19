"""Blender staging copies. Merge the shaped palms and animated rigs without
altering the request originals, bind skeletons or engine delivery files."""
from halcyon_measure import frames,TAKE,ROOT,GLB,SPAN,bars
from halcyon_score import STAND
from handcraft import serialize
import numpy as np,hashlib,json
WORK=ROOT/'QA/Halcyon/Actors'
def attributes(g):return g.doc['meshes'][0]['primitives'][0]['attributes']
def instrument(name):
    root=ROOT/'SourceAssets/Characters'/name/'Prepared'
    sources=[root/k/(name+'.glb') for k in (TAKE,'ToolGrip')]
    g,hand=[GLB(p) for p in sources]
    assert g.doc['skins'][0]['joints']==hand.doc['skins'][0]['joints']
    a,b=attributes(g),attributes(hand)
    assert np.array_equal(g.accessor(a['JOINTS_0']),hand.accessor(b['JOINTS_0']))
    buf=bytearray(g.binary)
    for attr in ('POSITION','NORMAL','WEIGHTS_0'):
        v=hand.accessor(b[attr]).astype('<f4')
        assert v.shape==g.accessor(a[attr]).shape and len(v)>500
        d=g.doc['accessors'][a[attr]]
        d['componentType']=5126
        d['byteOffset']=0;d.pop('normalized',None)
        if attr=='POSITION':d.update(min=v.min(0).tolist(),max=v.max(0).tolist())
        d['bufferView']=len(g.doc['bufferViews'])
        g.doc['bufferViews'].append(dict(buffer=0,byteOffset=len(buf),byteLength=v.nbytes,target=34962))
        buf.extend(v.tobytes())
    path=WORK/(name+'.glb')
    digest=serialize(g.doc,buf,path)
    print(name,digest[:12])
    dump=GLB(path)
    for attr in ('POSITION','NORMAL','WEIGHTS_0'):
        assert np.allclose(dump.accessor(attributes(dump)[attr]),hand.accessor(b[attr]))
    record=dict(model=name,sha256=digest,inputs={p.relative_to(ROOT).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in sources})
    if name in ('Woodworker','Musician'):
        count=round(SPAN*30)
        sample=frames(dump,dump.doc['animations'][0],np.arange(count)/30.)
        ids={obj['name']:j for j,obj in enumerate(dump.doc['nodes'])}
        for side in ('lr' if name=='Woodworker' else 'l'):
            t=sample[:,ids['hand_'+side]]
            grip=(t@np.r_[bars(None,side),1.])[:,:3]
            direction=t[:,:3,2]*(-1 if name=='Woodworker' else 1)
            def to_blender(v):return v[:,[0,2,1]]*[1.,-1.,1.]
            np.save(WORK/(name+side+'.npy'),np.c_[to_blender(grip),to_blender(direction)])
    return record
if __name__=='__main__':
    WORK.mkdir(exist_ok=True,parents=True)
    group={name:instrument(name) for name in ('Runner','Traveller','Woodworker','Musician')}
    (WORK/'sources.json').write_text(json.dumps(group,indent=2))
