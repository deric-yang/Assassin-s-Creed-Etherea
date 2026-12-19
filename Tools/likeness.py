"""Four identity blend shapes in each face's neutral chart.
Work in a continuous vector field over the whole connected region.
The same field affects each duplicated seam vertex, gum and tooth.
"""
from pathlib import Path
import numpy as np
import json
ROOT=Path(__file__).resolve().parents[1]
NAMES=['Mandible','Malar','Bridge','Forehead']
def ramp(a,b,t):
    u=np.clip((t-a)/(b-a),0.,1.)
    return u*u*(3.-2.*u)
def fields(p,cfg):
    # Local y points down. Local z points out of the surface.
    span=(cfg.right[0]-cfg.left[0])/2.
    hh=cfg.mouth[1]-(cfg.left[1]+cfg.right[1])/2
    u=span/40.
    v=hh/74.
    x,y,z=p.T
    X=(x-(cfg.left[0]+cfg.right[0])/2)/u
    Y=(y-(cfg.left[1]+cfg.right[1])/2)/v
    Z=z/((v+u)*.5)
    # A fully closed lid projects to a very narrow horizontal fold. Translate
    # the two seams together even at extreme brow or jaw proportions.
    for hx,hy,length,gap,slope,bend in (cfg.left,cfg.right):
        region=ramp(2.5,1.44,np.abs((x-hx)/length))*ramp(gap+29.,gap*.64+6.4,np.abs(y-hy))
        region*=ramp(-97.,-49.,z)
        Y=Y+(hy-(cfg.left[1]+cfg.right[1])*.5-Y*v)/v*region
    w=ramp(150.,108.,np.abs(x-162.))*ramp(402.,330.,y)
    w*=ramp(-96.,-22.,Y)*ramp(-209.,-106.,Z)
    # Lower face, jaw angle, projection of the chin and lip complex.
    # A common field over the oral cavity keeps the inner lip surface aligned.
    jaw=ramp(26.,99.,Y)*ramp(197.,125.,Y)
    a=np.array([10.4*np.tanh(X/72.)*jaw, -6.1*jaw,
                3.7*jaw*ramp(72.,17.,abs(X))])
    # Mid face. Restrict displacement above the fillet line on the head.
    cheek=np.exp(-((Y-28.)/49.)**2-((abs(X)-62.)/43.)**2)
    b=np.array([X*.105*cheek, -3.4*cheek,
                (5.25*cheek-2.15*ramp(55.,23.,np.abs(X))*ramp(71.,33.,np.abs(Y)))])
    # Nose / philtrum / brow bridge.
    nose=np.exp(-(X/26.)**2-((Y-31.)/35.)**2)
    c=np.array([-X*.145*nose,4.42*nose,(8.01-1.9*ramp(29.,3.,Y))*nose])
    # Independent proportions of the eye line, temples, and lower forehead.
    arcs=np.exp(-((Y+7.)/35.)**2-((abs(X)-39.)/48.)**2)
    d=np.array([X*.082*arcs,(4.78-.068*(abs(X)-28))*arcs,
                (2.9*ramp(19.,-6.,Y)-1.2)*arcs])
    return np.stack([a,b,c,d],axis=0).transpose(0,2,1)*np.array([u,v,(u+v)/2])*w[None,:,None]

# These controls appear in this order in the Blender chart. Include the
# closure and raised brow together as well as the mixed production poses.
STRESS=np.r_[np.zeros((1,5)),np.eye(5),[
    [.95,.09,.13,.0,.64],[.31,.79,.06,.1,.08],[.22,.08,.71,.99,.72],
    [.84,.14,.35,.84,.77],[.61,.62,.17,.54,.52],[.02,.03,.0,1.,.93],
    [0.,0.,0.,1.,1.],[1.,.23,.24,0.,0.],[.74,.72,.03,0.,0.],
    [.45,.11,.86,0.,0.],[.94,.07,.44,0.,0.]]]
def protect(points,faces,fields):
    # Sign of projected area is quadratic in the profile weights. Evaluate
    # its linear and quadratic coefficients against each speech pose. Only
    # revisit affected faces after the first sweep.
    from itertools import product
    corners=np.array(list(product((-1.,1.),repeat=4)))
    base=points[0]
    active=np.linalg.norm(fields,axis=2).max(axis=0)>.0001
    f=faces[active[faces].any(1)]
    a,b,c=base[f].transpose(1,0,2)
    n=np.cross(b-a,c-a)
    area=np.linalg.norm(n,axis=1)
    use=area>.004
    f=f[use]
    n=n[use]/area[use,None]; area=area[use]
    _,weld=np.unique(np.round(base,6),axis=0,return_inverse=True)
    weld=weld.ravel()
    keep=np.arange(len(f))
    for attempt in range(19):
        if not len(keep):break
        tri=f[keep];axis=n[keep]
        # Compute the expansion in two planar coordinates for each face.
        e=base[tri[:,1]]-base[tri[:,0]]
        e=e/np.maximum(1e-12,np.linalg.norm(e,axis=1))[:,None]
        t=np.cross(axis,e)
        def edge(p,i):
            v=p[:,tri[:,i]]-p[:,tri[:,0]]
            return (np.einsum('kij,ij->ki',v,e),np.einsum('kij,ij->ki',v,t))
        x,y=edge(fields,1);s,z=edge(fields,2)
        q=x[:,None,:]*z[None,:,:]-y[:,None,:]*s[None,:,:]
        bound=np.abs(q).sum((0,1))
        ux,uy=edge(points,1);us,uz=edge(points,2)
        margin=area[keep]*.011
        edits=[]
        for pose in STRESS:
            blend=np.r_[1.,pose]
            a,b,c,d=(np.einsum('i,ij->j',blend,v) for v in (ux,uy,us,uz))
            current=a*d-b*c
            linear=x*d+a*z-y*c-b*s
            floor=np.minimum(current*.62,margin)
            suspect=np.flatnonzero((current-bound-np.abs(linear).sum(0)<floor)&(current>1.e-8))
            if not len(suspect):continue
            test=current[suspect]+corners@linear[:,suspect]+np.einsum('pi,pj,ijk->pk',corners,corners,q[:,:,suspect])
            where=test.argmin(0)
            value=test[where,np.arange(len(suspect))]
            bad=value<floor[suspect]
            if not bad.any():continue
            k=suspect[bad]
            cut=tri[k]
            w=corners[where[bad]]
            shifted=(np.einsum('i,ipjk->pjk',blend,points[:,cut,:])+
                     np.einsum('pi,ipjk->pjk',w,fields[:,cut,:]))
            g=np.cross(shifted[:,[1,2,0]]-shifted[:,[2,0,1]],axis[k,None,:])
            offset=(floor[k]*1.55-value[bad])/np.maximum(1.e-10,(g*g).sum((1,2))*4.)
            correction=np.einsum('p,pi,pjk->pjik',offset,w,g)
            edits.append((weld[cut].ravel(),correction.reshape(-1,4,3)))
        if not edits:break
        ids=np.concatenate([r[0] for r in edits])
        corr=np.concatenate([r[1] for r in edits])
        keys,indices=np.unique(ids,return_inverse=True)
        fix=np.zeros((len(keys),4,3))
        np.add.at(fix,indices.ravel(),corr)
        fix/=np.bincount(indices.ravel())[:,None,None]
        update=np.flatnonzero(np.isin(weld,keys))
        fields[:,update]+=fix[np.searchsorted(keys,weld[update])].transpose(1,0,2)
        keep=np.flatnonzero(np.isin(f,update).any(1))
    return fields

def variants(name,ids,p,fields):
    # Maximise the least mean-square vertex separation within a group, so
    # small casts also use varied silhouettes. Neutral is the first landmark.
    active=((p[:,1]>78)&(p[:,1]<322)&(np.abs(p[:,0]-162)<111)&(p[:,2]>-96))
    inc=fields[:,active,:].reshape(len(NAMES),-1)
    gram=inc@inc.T*1.e6/active.sum()
    rng=np.random.default_rng(sum((i+1)*ord(x) for i,x in enumerate(name)))
    samples=rng.uniform(-1.,1.,(2700,4))
    samples=samples[(np.linalg.norm(samples,axis=1)<1.66)]
    best=np.full(len(samples),1.e4)
    chosen=np.zeros((len(ids),4))
    for i in range(1,len(ids)):
        r=samples-chosen[i-1]
        best=np.minimum(best,np.einsum('si,si->s',r@gram,r))
        j=np.argmax(best)
        chosen[i]=np.round(samples[j],4)
    # Preserve the faces of the first company. New arrivals use the
    # following farthest points, independent of future casting order.
    initial=sum(int(k[1:])<=222 for k in ids)
    assert all(int(k[1:])<=222 for k in ids[:initial])
    order=np.r_[rng.permutation(initial),np.arange(initial,len(ids),dtype=int)]
    weights=chosen[order]
    diff=weights[:,None,:]-weights[None,:,:]
    pair=np.sqrt(((diff@gram)*diff).sum(axis=-1))
    minimum=pair[np.triu_indices(len(ids),1)].min()
    return dict(zip(ids,weights.tolist())),round(float(minimum),4)
def company():
    from mien_shapes import POSES,BASIS,UNIT,ORIGIN,model
    data=json.loads((ROOT/'Content/River/Data/Riverfolk.json').read_text())
    groups={}
    for r in data['residents']:groups.setdefault(r['skin'],[]).append(r['id'])
    actors=[]
    study={}
    for name,ids in sorted(groups.items()):
        m=model(name)
        raw=(m.shape[0]-np.round(m.source.at,3))@BASIS*UNIT+ORIGIN
        weights,distance=variants(name,ids,raw,m.shape[-4:])
        study[name]=dict(count=len(ids),nearest_mm=distance)
        print(name,len(ids),distance,flush=True)
        for key,blend in weights.items():
            actors.append(dict(id=key,skin=name,profile=blend))
    assert len(actors)==len(data['residents'])
    assert len({r['id'] for r in actors})==len(actors)
    (ROOT/'Content/River/Data/Likeness.json').write_text(json.dumps(dict(fields=NAMES,actors=actors),separators=(',',':')))
    (ROOT/'QA/Mien/Separation.json').write_text(json.dumps(study,indent=1))
if __name__=='__main__':company()
