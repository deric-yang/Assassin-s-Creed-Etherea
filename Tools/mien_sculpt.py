"""Fair the facial planes of an articulated scan in its landmark frame.

One fitting unit is about 0.84 mm. Positions at UV seams must move together.
Fit the skin to a local plane weighted by area, leave the jaw silhouette and
hair alone, then restore the convex surface inside the orbital margins.
"""
import numpy as np
from scipy.spatial import cKDTree

def smooth(lo,hi,v):
    u=np.clip((v-lo)/(hi-lo),0.,1.)
    return u*u*(3.-2.*u)
def unit(n):return n/np.maximum(1.e-9,np.linalg.norm(n,axis=-1,keepdims=True))
def region(x,y,z,cfg):
    middle=(cfg.left[0]+cfg.right[0])*.5
    eyes=(cfg.left[1]+cfg.right[1])*.5
    centre=(eyes+cfg.mouth[1])*.5
    width=abs(cfg.right[0]-cfg.left[0])
    length=max(71.,cfg.mouth[1]-eyes)
    r=((x-middle)/(width*1.212))**2+((y-centre)/(length*1.27))**2
    return smooth(1.19,.54,r)*smooth(-59.,-32.,z)
def orbit(x,y,eye):
    hx,hy,w,h,slope,bend=eye
    r=(x-hx)/w
    cy=hy+slope*r+bend*np.minimum(1.41,r*r)
    return r,y-cy
def fields(p,f,cfg):
    x,y,z=p[:,:3].T
    cast=region(x,y,z,cfg)
    # Incident area weights avoid a kink at any transition of refinement.
    a,b,c=p[f,:3].transpose(1,0,2)
    normal=np.cross(b-a,c-a)
    areas=np.zeros(len(x))
    for ids in f.T:np.add.at(areas,ids,np.linalg.norm(normal,axis=1))
    ids=np.flatnonzero(cast>.001)
    tree=cKDTree(p[:,:3])
    d,j=tree.query(p[ids,:3],k=48)
    neighbours=p[j,:3]
    # Fit z(x,y) without moving projected features across the UV charts.
    # Depth is blended down at steep flanks to preserve silhouette and nostrils.
    dz=neighbours[:,:,2]-z[ids,None]
    sample=np.ones_like(neighbours)
    sample[:,:,:2]=neighbours[:,:,:2]-p[ids,None,:2]
    weights=np.exp(-.5*(d/4.71)**2)*np.maximum(areas[j],.196)
    gram=np.einsum('nmi,nm,nmj->nij',sample,weights,sample)
    gram+=np.diag([2.31,2.31,.001])
    rhs=np.einsum('nmi,nm,nm->ni',sample,weights,dz)
    fit=np.linalg.solve(gram,rhs[:,:,None])[:,:,0]
    tilt=1./np.sqrt(1.+(fit[:,:2]**2).sum(axis=1))
    active=cast[ids]*smooth(.41,.79,tilt)
    z[ids]+=.87*active*np.clip(fit[:,2],-1.24,1.24)
    for eye in (cfg.left,cfg.right):
        hx,hy,w,h,sl,b=eye
        r,v=orbit(x,y,eye)
        active=smooth(-52.,-32.,z)*smooth(1.73,1.14,abs(r))*smooth(h*.6+13.,h*.5+3.,abs(v))
        patch=np.flatnonzero(active>.01)
        zkey=z[patch]
        # Infer each eye's tangent plane locally. Slight forward rotation
        # leaves less of the far iris visible in a three-quarter view.
        basis=np.c_[x[patch]-hx,y[patch]-hy,np.ones(len(patch))]
        wgt=np.sqrt(areas[patch]*np.exp(-.5*((r[patch]/.87)**2+(v[patch]/8.4)**2)))
        tangent=np.linalg.lstsq(basis*wgt[:,None],zkey*wgt,rcond=None)[0]
        tangent[:2]=np.clip(tangent[:2],-.22,.22)
        distance=((x[patch]-hx)/w)**2+((y[patch]-hy)/14.5)**2
        radius=np.maximum(.0,1.-r[patch]**2)**.67
        lid=v[patch]+h*.516*radius
        under=v[patch]-h*.483*radius
        cap=basis@tangent+2.31-2.84*distance
        cap+=.76*np.exp(-.5*((lid+1.34)/1.72)**2)*radius
        cap-=.46*np.exp(-.5*((lid+4.55)/1.27)**2)*radius
        cap+=.47*np.exp(-.5*((under-1.28)/2.31)**2)*radius
        blend=smooth(1.82,.83,distance)*active[patch]
        z[patch]+=blend*np.clip(cap-zkey,-3.65,3.64)
    return cast
def normals(p,f,basis,cfg):
    xyz=p[:,:3]
    cast=region(*xyz.T,cfg)
    part=np.flatnonzero(cast>.0001)
    a,b,c=xyz[f].transpose(1,0,2)
    n=-(np.cross(b-a,c-a)@basis.T)
    w=np.zeros_like(xyz)
    for j in f.T:np.add.at(w,j,n)
    # A physical normal for duplicated vertices on either side of a seam.
    d,j=cKDTree(xyz).query(xyz[part],k=36)
    filt=np.exp(-.5*(d/3.67)**2)
    smooth=unit(np.einsum('nij,ni->nj',w[j],filt))
    use=(np.sum(smooth*p[part,3:6],axis=1)>.28)
    radius=np.ones(len(part))
    for eye in (cfg.left,cfg.right):
        r,v=orbit(*xyz[part,:2].T,eye)
        focus=np.exp(-.5*((r/.84)**2+(v/6.77)**2))
        radius=np.minimum(radius,1.-focus*.38)
    n=unit(w[part])
    smooth=unit(n*(1.-radius[:,None])+smooth*radius[:,None])
    s=cast[part,None]*use[:,None]
    p[part,3:6]=unit(p[part,3:6]*(1.-s)+smooth*s)

def skin_tones(q,source,cfg):
    tex=np.asarray(source.model.visual.material.image,dtype=float)/255.
    rgb=tex[tuple((np.mod(q[:,7:5:-1],1.)*tex.shape[:2]).astype(int).T)]
    tone=[]
    for eye in [cfg.left,cfg.right]:
        u,v=orbit(q[:,0],q[:,1],eye)
        ok=(abs(u)<1.29)&(v>eye[3]*.5+3.5)&(v<eye[3]*.5+21.)&(q[:,2]>-51.)
        assert ok.any()
        tone.append(np.median(rgb[ok],axis=0)**2.2)
    avg=np.mean(tone,axis=0)
    return [(.46*x+.54*avg).round(5).tolist() for x in tone]

def limit_folds(controls,tri):
    """A local orientation constraint for the sharpest eyelid corners.

    The derivative of the triangle's signed area with respect to a vertex
    is the opposite edge crossed with the original normal. Project failing
    corners back onto the allowed side of the constraint. Share corrections
    at UV splits and preserve the separate upper and lower lip keys.
    """
    p,*blends=controls
    delta=np.stack(blends)
    moving=np.linalg.norm(delta,axis=2).max(axis=0)>.001
    tr=tri[moving[tri].any(axis=1)]
    _,pick,inv=np.unique(np.round(p,6),axis=0,return_index=True,return_inverse=True)
    inv=inv.ravel()
    a,b,c=p[tr].transpose(1,0,2)
    cross=np.cross(b-a,c-a)
    area=np.linalg.norm(cross,axis=1)
    # Test the two ends of the eyelid trajectory with the brow raised.
    # A pursed or spread mouth may part simultaneously.
    limits=np.r_[np.eye(5),[[0.,0.,0.,1.,1.],[1.,.23,.24,0.,0.],
             [.74,.72,.03,0.,0.],[.45,.11,.86,0.,0.],[.94,.07,.44,0.,0.]]]
    areas=area
    for w in limits:
        solve=3 if w[3] else int(w.argmax())
        test=tr[(areas>.004)&(np.linalg.norm(delta[solve,tr],axis=2).max(axis=1)>.0001)]
        if not len(test):continue
        a,b,c=p[test].transpose(1,0,2)
        cross=np.cross(b-a,c-a)
        area=np.linalg.norm(cross,axis=1)
        axis=cross/area[:,None]
        minimum=np.maximum(area*.038,.00001)
        current=p+np.einsum('i,ijk->jk',w,delta)
        # Revisit adjacent faces with each projected correction.
        for turn in range(24):
            a,b,c=current[test].transpose(1,0,2)
            projected=np.sum(axis*np.cross(b-a,c-a),axis=1)
            bad=projected<minimum
            if not np.any(bad):break
            subset=test[bad]
            q=current[subset]
            grad=np.cross(q[:,[1,2,0]]-q[:,[2,0,1]],axis[bad,None,:])
            cost=np.maximum(1.e-9,(grad**2).sum(axis=(1,2)))
            intensity=(minimum[bad]*1.15-projected[bad])/cost
            correction=grad*intensity[:,None,None]
            ids=inv[subset].ravel()
            flat,rewire=np.unique(ids,return_inverse=True)
            fix=np.zeros((len(flat),3))
            np.add.at(fix,rewire.ravel(),correction.reshape(-1,3))
            count=np.bincount(rewire.ravel())
            fix/=count[:,None]
            applies=np.where(np.isin(inv,flat))[0]
            amount=fix[np.searchsorted(flat,inv[applies])]
            current[applies]+=amount
            delta[solve,applies]+=amount/w[solve]
    return [p,*delta]
