"""Check long displaced edges, irrespective of camera angle. Report most stretched triangles."""
import sys,json,numpy as np
from draught import HOME,ROOT
from inspect_rig import GLB
from render_motion import sample
for label in ['Miller','Chestnut']:
    rev=sys.argv[1]
    g=GLB(HOME/label/'Prepared'/rev/(label+'.glb'))
    p=g.doc['meshes'][0]['primitives'][0];a=p['attributes']
    v=g.accessor(a['POSITION']);j=g.accessor(a['JOINTS_0']);w=g.accessor(a['WEIGHTS_0'])
    tri=g.accessor(p['indices']).reshape(-1,3)
    ix=tri.reshape(-1);jx=tri[:,[1,2,0]].ravel()
    ref=np.linalg.norm(v[ix]-v[jx],axis=1)
    basis=np.stack(sample(g,{},0))
    q=v[:,None,:]-basis[j,:3,3]
    stretch=[]
    for t in np.linspace(0.,1.,31):
        m=np.stack(sample(g,g.doc['animations'][0],t))
        sk=((np.einsum('nkij,nkj->nki',m[j,:3,:3],q)+m[j,:3,3])*w[:,:,None]).sum(1)
        gap=np.linalg.norm(sk[ix]-sk[jx],axis=1)-ref
        s=int(np.argmax(gap))
        stretch.append(dict(at=round(float(t),3),p999=float(np.percentile(gap,99.9)),max=float(gap[s]),
                            a=v[ix[s]].round(4).tolist(),b=v[jx[s]].round(4).tolist(),over5cm=int(np.sum(gap>.05))))
    (ROOT/'QA'/label/rev/'stretch.json').write_text(json.dumps(stretch,indent=1))
    print(label,rev,max(stretch,key=lambda r:r['max']))
