"""Compare the two live skins to the saved, pre-alteration Flow bank.
Run after exporting the runner and grip. Pass an alternative directory
containing Manifest.json and the original Flow/ pair as the first argument.
"""
import hashlib
import json
import sys
from pathlib import Path
import numpy as np
from stride_cut import CAST, GLB, Rig, mag, shin_tuck


def compare(src,dst):
    old,new=GLB(src),GLB(dst)
    def primitive(g):
        return g.doc['meshes'][0]['primitives'][0]
    def field(g,k):
        return g.accessor(primitive(g)['attributes'][k])
    a,b=field(old,'POSITION'),field(new,'POSITION')
    untouched=(a[:,1]<=.16)|(a[:,1]>=.706)
    assert np.allclose(shin_tuck(a.astype('d')),b,rtol=0,atol=1.e-6)
    assert np.array_equal(a[untouched],b[untouched])
    for k in ['JOINTS_0','WEIGHTS_0','TEXCOORD_0']:
        assert np.array_equal(field(old,k),field(new,k)), k
    assert old.doc['nodes']==new.doc['nodes']
    for l,r in zip(primitive(old).get('targets',[]),primitive(new).get('targets',[]),strict=True):
        assert l.keys()==r.keys()
        for k,i in l.items():
            assert np.allclose(old.accessor(i),new.accessor(r[k]),rtol=0,atol=1.e-6), k
    for l,r in zip(old.doc.get('animations',[]),new.doc.get('animations',[]),strict=True):
        assert l['name']==r['name'] and l['channels']==r['channels']
        for x,y in zip(l['samplers'],r['samplers'],strict=True):
            for k in ('input','output'):
                assert np.array_equal(old.accessor(x[k]),new.accessor(y[k])), (l['name'],k)
    return dict(skin=src.stem,vertices=len(a),moved=int((mag(a-b)>1e-6).sum()),
                clips=len(old.doc.get('animations',[])),targets=len(primitive(old).get('targets',[])))


def calf(rig):
    v=rig.v[rig.v[:,1]<.70]
    return np.unique(np.round(v,6),axis=0)


if __name__=='__main__':
    root=Path(sys.argv[1] if len(sys.argv)>1 else 'QA/Stride/BankBeforeTuck')
    manifest=json.loads((root/'Manifest.json').read_text(encoding='utf-8-sig'))
    out=CAST/'FerryRunner'/'Prepared'
    for k in ('FerryRunner','Wanderer'):
        f='Flow/'+k+'.glb'
        assert hashlib.sha256((root/f).read_bytes()).hexdigest()==manifest[f]
        print(json.dumps(compare(root/f,out/f)))
    a,b=(calf(Rig('FerryRunner',k)) for k in ('Flow','Wanderer'))
    assert np.array_equal(a,b)
    print(len(a),'matching distinct positions below 70 cm')
