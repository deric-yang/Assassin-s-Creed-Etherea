"""Check the lantern birds against the rain map, the ships and one another."""
from flight import *
import shelter as r
from scipy.spatial.distance import cdist
from scipy.spatial import cKDTree
from scipy.ndimage import maximum_filter
from PIL import Image
from functools import lru_cache
from itertools import combinations

q=json.loads((r.KIT/'kit.json').read_text())
@lru_cache(None)
def verts(key):return np.unique(r.glb(key,q[key])[0],axis=0).astype(float)
def vertex(keys,v):
    q=Rotation.from_quat(keys[:,3:7]).as_matrix()
    return keys[:,None,:3]*.01+(v@q.transpose(0,2,1))*keys[:,None,7:]
def field():
    return maximum_filter(np.array(Image.open(ROOT/'Design/T_RainCover.png'),float)*r.HEIGHT/65535.+r.MINZ,size=3)
def get(mask,P):
    I=np.floor((P[...,0]+P[...,2]*r.LEAN[0]-r.LEFT)*r.SIZE/r.EXTENT).astype(np.int32)
    J=np.floor((P[...,1]+P[...,2]*r.LEAN[1]-r.NORTH)*r.SIZE/r.EXTENT).astype(np.int32)
    return mask[J.clip(0,r.SIZE-1),I.clip(0,r.SIZE-1)]
def mini(val,times,partial):
    i,k=np.unravel_index(np.argmin(val),val.shape)
    return (round(float(val[i,k]),5),round(float(times[i]),4),[round(float(x),3) for x in partial[i,k]])
def one(mask,i,p):
    low,wet,ships,perch,hits=(),(),(),(),[]
    for j,part in enumerate(PARTS):
        # Project all sampled vertices near the city, with a 3x3 area
        # envelope. At flying altitude, part pivots are sufficient.
        V=verts(part)
        flights=T<26.42+i*2.951 if i<2 else T<40.
        take=flights & (p[:,j,2]<2511.)
        if not take.any():continue
        P=vertex(p[take,j],V)
        Zs=P[...,2]
        if i<2:
            close=(np.abs(P[...,0])<7.69)&(Zs<6.48)
            ship=mini(np.where(close,1.075-abs(P[...,0]),1e3),T[take],P)+(part,)
            ships=min(ships,ship) if ships else ship
            water=mini(Zs+1.85,T[take],P)+(part,)
            wet=min(wet,water) if wet else water
        A=Zs-get(mask,P)
        near=(abs(P[...,0]-57.5)<.634)&(abs(np.abs(P[...,1])-END)<.63)&(j>=8)
        if np.any(near):
            new=mini(np.where(near,A,999.),T[take],P)+(part,)
            perch=min(perch,new) if perch else new
        low0=mini(np.where(near,999.,A),T[take],P)+(part,)
        low=min(low,low0) if low else low0
    return dict(low=low,water=wet,gate=perch,mast=ships)
def distance(poses):
    worst=None;frame=None
    for i,j in combinations(range(len(poses)),2):
        A,B=poses[i],poses[j]
        P=A[:,0,:3]*.01;Q=B[:,0,:3]*.01
        ds=np.linalg.norm(P-Q,axis=-1)
        if worst is None or np.min(ds)<worst:
            frame=i,j,round(float(T[np.argmin(ds)]),3)
            worst=float(np.min(ds))
    return round(worst,4),frame
def run():
    M=field()
    birds=[pose(i) for i in range(20)]
    print('body',distance(birds))
    for i in (0,1):
        print(i,one(M,i,birds[i]))
        for j in (10,13):
            loc=vertex(birds[i][-1:,j],verts(PARTS[j]))[0]
            print('foot',j,'min',np.round(loc[np.argmin(loc[:,2])],3))
if __name__=='__main__':run()

def birds_margin(poses):
    radii=np.array([np.linalg.norm(verts(part),axis=1).max() for part in PARTS])
    worst,contact=8.,None
    for i,j in combinations(range(len(poses)),2):
        A,B=poses[i],poses[j]
        distance=np.linalg.norm(A[:,0,:3]-B[:,0,:3],axis=-1)*.01
        for frame in np.where(distance<4.53)[0]:
            gap=np.linalg.norm(A[frame,:,None,:3]-B[frame,None,:,:3],axis=-1)*.01
            gap-=radii[:,None]*A[frame,0,7]+radii[None,:]*B[frame,0,7]
            if gap.min()<worst:
                worst=float(gap.min())
                a,b=np.unravel_index(gap.argmin(),gap.shape)
                contact=(i,j,PARTS[a],PARTS[b],round(float(T[frame]),4))
    return round(worst,5),contact

def contact(keys,i):
    """Direct vertical ray to final roof triangles. Test both toes and heels on approach."""
    g,f=r.glb('Gate',q['Gate'])
    tris=g[f.reshape(-1,3)]+[57.5,0,10.6]
    tri=tris[(tris[:,:,2].max(axis=1)>23.45)&(((1-i*2)*tris[:,:,1]).max(axis=1)>6.5)]
    a=tri[:,0,:2]
    ab,ac=tri[:,1,:2]-a,tri[:,2,:2]-a
    det=ab[:,0]*ac[:,1]-ab[:,1]*ac[:,0]
    def height(v):
        px=v[:,None,0]-a[:,0];py=v[:,None,1]-a[:,1]
        u=(px*ac[:,1]-py*ac[:,0])/(det+1e-10)
        w=(py*ab[:,0]-px*ab[:,1])/(det+1e-10)
        z=tri[:,0,2]*(1-u-w)+u*tri[:,1,2]+w*tri[:,2,2]
        return np.where((u>=0)&(w>=0)&(u+w<=1)&(np.abs(det)>1e-9),z,0.).max(axis=1)
    t=T-i*2.951
    approach=(t>25.8)&(t<27.96)
    legs=keys[t>=24.5,8:,3:7]
    increments=abs((legs[1:]*legs[:-1]).sum(axis=-1))
    angle=float(np.degrees(2*np.arccos(increments.clip(0,1))).max())
    assert angle<9.,angle
    report=[]
    for j in (10,13):
        points=vertex(keys[approach,j],verts(PARTS[j]))
        dz=points[:,:,2]-height(points.reshape(-1,3)).reshape(points.shape[:2])
        rest=keys[t>26.44,j,:3]*.01
        shift=float(np.linalg.norm(rest-rest[-1],axis=-1).max())
        closest=float(dz.min())
        assert 0.<closest<.0021 and shift<.0001,(closest,shift)
        report.append(dict(part=j,gap_mm=round(closest*1000.,4),
                           slip_mm=round(shift*1000.,5),settled_s=round(float(T[approach][np.where(dz.min(axis=1)<.002)[0][0]]),4)))
    return dict(crane=i,angle_step_max_deg=round(angle,3),toes=report)
