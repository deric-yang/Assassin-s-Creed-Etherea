"""Fit a common point on two different hands, using the actual palm surfaces.

The fit is done once in the imported component frame (X left, Y forward,
Z up, centimetres). The engine solves the elbow and forearm roll after
blending gait or conversation. No bone translations or per-frame stretch.
"""
from stride_rig import *
import json,hashlib,sys
from scipy.optimize import least_squares
from scipy.spatial import cKDTree
from PIL import Image,ImageDraw
PAIRS=[('Hostess','Musician',67.,92.),('RiverElder','Traveller',67.,96.),
       ('InkMaster','SilkDyer',71.,102.),('Matron','ReedGirl',71.,89.)]
BASE=ROOT/'QA/Kin'
# The finger pads in these models have distinct lengths and natural cupping.
# In particular the elder already has a bent index finger in the source.
CLOSURE=dict(Hostess=1.69,InkMaster=1.61,RiverElder=1.22,Matron=1.57,
             Musician=1.31,Traveller=1.43,SilkDyer=1.31,ReedGirl=1.31)
def uas(p):return p[..., [0,2,1]]*100.
def lift(p,f=.57):
    # Flexion around a gently curved metacarpal arc. Keep the thumb
    # separate and stay cylindrical across the thickness at each knuckle.
    x,y,z=p.T
    a=.47
    r=.61/f
    t=np.maximum(0,x-a)/r
    s,c=np.sin(t),np.cos(t)
    u=x+(r+z)*s-t*r
    v=z*c+r*(c-1.)
    # Smoother than an individual finger bend at this mesh resolution.
    return p+(np.stack((u,y,v),1)-p)*(1.-smooth(.06,.285,y))[:,None]
def read(n,adult):
    r=Rig(n,'Mien' if adult else 'Sapling' if (CAST/n/'Prepared/Sapling/measurements.json').exists() else 'Small')
    take=Rig(n,'Flow' if adult else 'SmallFlow')
    side='r' if adult else 'l'
    a,b,k=['%s_%s'%(s,side) for s in ('upperarm','lowerarm','hand')]
    direct=np.array([-1 if adult else 1,1,1])
    local=uas(r.v-r.P[k])
    w=r.weight([k])
    length=np.percentile((local[:,0]*direct[0])[w>.63],99.55)
    g=local*direct/length
    def warp(p):
        v=uas(p-r.P[k])*direct
        change=lift(v/length,CLOSURE[n])*length-v
        return p+((change*direct)[:,[0,2,1]]*.01)*smooth(.23,.69,w)[:,None]
    bent=uas(warp(r.v)-r.P[k])
    # Find the inner pads at the base of the fingers. The thumb sticks
    # out on +Y and is excluded from estimating the face of the palm.
    v=np.where((w>.63)&(g[:,0]>.31)&(g[:,0]<.82))[0]
    zone=bent[v]
    mid=np.median(zone,axis=0)
    axis=np.linalg.eigh(np.cov(zone.T))[1][:,0]
    if axis[2]<0:axis=-axis
    u=unit([direct[0],0.,0.])
    across=unit(u-axis*np.dot(axis,u))
    rim=np.cross(axis,across)*direct[0]
    offset=(bent-mid)@axis
    dist=(bent-mid)@rim
    mid=mid+axis*np.percentile(offset[v],13)
    mid+=across*(length*(.574 if adult else .513)-np.dot(mid,across))
    target=mid.copy()
    near=(abs(dist)<length*.215)&(abs((bent-mid)@across)<length*.185)
    active=(w>.7)&(g[:,0]>.225)
    mid+=axis*np.percentile((bent-mid)[near&active]@axis,9)
    surfaces=[]
    for tag in ['Walk','Rest','Nod','Talk']:
        move=take.read(tag)
        centers=uas(move.P[a])
        surfaces.extend([np.mean(centers,axis=0),*(centers[[np.argmax(centers[:,2]),np.argmin(centers[:,1]),np.argmax(centers[:,1])]])])
    points=bent[active]
    return Note(r=r,warp=warp,P=np.stack(surfaces),arm=mag(uas(r.delta[b])),reach=mag(uas(r.delta[k])),
       offset=mid,normal=axis,tip=across,cloud=points,original=local[active],name=n,
       X=uas(r.delta[b]),Y=uas(r.delta[k]),sign=direct[0],length=length,hand=k)
def solveik(r,tip,orient,pole):
    def dot(a,b):return (a*b).sum(-1)
    def cross(a,b):return np.cross(a,b)
    C=r.P
    delta=tip-C;dist=mag(delta)
    D=unit(delta); U,V=r.arm,r.reach
    length=np.clip(dist,np.sqrt(U*U+V*V+2.*U*V*np.cos(np.deg2rad(146.))),U+V-.26)
    x=(U*U+length**2-V*V)/(2*length)
    Plane=unit(cross(D,pole))
    F=unit(cross(Plane,D))
    A=D*x[:,None]+F*np.sqrt(np.maximum(0,U*U-x*x))[:,None]
    B=D*length[:,None]-A
    def q(p,a):
        return axes(a,cross(-Plane,a))@axes(p,np.array([0.,1.,0.])).T
    Upper=q(r.X,A);Lower=q(r.Y,B)
    elbow=C+A
    # The wrist shouldn't pay for pronation or supination. Extract the
    # long-axis rotation of the forearm before measuring the bend.
    twist=orient@inv(Lower)
    axis=unit(B)
    vv=R.from_matrix(twist).as_quat()
    theta=2.*np.arctan2(dot(vv[:,:3],axis),vv[:,3])
    theta=(theta+np.pi)%(2*np.pi)-np.pi
    pure=rot(axis*theta[:,None])@Lower
    wrist=mag(rv(orient@inv(pure)))
    armrom=mag(rv(Upper))
    return Note(theta=theta,bend=wrist,upper=armrom,slip=abs(dist-length),loc=elbow,margin=dist-(U+V-.65))
def prepare(A,B,space,height):
    B.P[:,0]-=space
    def info(param,full=False):
        spot=param[:3]
        RA,RB=rot(param[3:9].reshape(2,3))
        poleA=np.array([param[9],-1.,-.06])
        poleB=np.array([param[10],param[11],-1.])
        za=RA@A.normal;zb=RB@B.normal
        wa=spot-RA@A.offset+za*.048
        wb=spot-RB@B.offset+zb*.048
        L=solveik(A,wa,RA,poleA)
        Rr=solveik(B,wb,RB,poleB)
        if full:return wa,RA,poleA,wb,RB,poleB,L,Rr
        equations=[]
        for j,d in enumerate([L,Rr]):
            equations.extend([np.maximum(d.margin+.8,0)*5,d.slip*8,
             np.maximum(abs(d.theta)-1.42,0)*3,d.theta*.23,
             np.maximum(d.bend-.52,0)*14,d.bend*.59,
             np.maximum(d.upper-2.49,0)*3,
             np.minimum(-d.loc[:,0]-23.5 if j==0 else d.loc[:,0]+space-14.,0)*.27])
        return np.hstack([*equations,
          (spot-[-.565*space,10.,height])*[.37,.26,.23], (za+zb)*6.7,
          (RA@A.tip-[-.28,.26,-.92])*2.6, (RB@B.tip-[.68,.47,.54])*2.5,
          (param[9:]-[-.47,-.18,-.78])*1.76])
    best=None
    for i in (-1,1):
        init=np.r_[[-.567*space,10.,height],rv(turn(1,-1.14)@turn(0,i*.86)),
                       rv(turn(1,-.81)@turn(0,-i*1.43)),[-.52,-.12,-.71]]
        result=least_squares(info,init,max_nfev=45,ftol=2.e-6,gtol=1.e-5)
        if best is None or result.cost<best.cost:best=result
    return best.x,info(best.x,True)
def generate():
    profiles={};pairs=[];rows=[]
    for large,little,space,h in PAIRS:
        A=read(large,True);B=read(little,False)
        X,(wa,RA,da,wb,RB,db,a,b)=prepare(A,B,space,h)
        spot=X[:3]
        def profile(d,M,j):
            delta=R.from_matrix(M).as_quat()
            return dict(spot=spot.tolist(),wrist=d.tolist(),orientation=delta.tolist(),pole=j.tolist())
        profiles[large]=profile(wa,RA,da)
        profiles[little]=profile(wb+np.array([space,0.,0.]),RB,db)
        for r,s in [(A,a),(B,b)]:
            print(r.name,'reach',round(s.slip.max(),3),'wrist',np.round(np.degrees(s.bend.max()),1),
                  'roll',np.round(np.degrees(abs(s.theta).max()),1),'elbow',s.loc.mean(0).round(1),flush=True)
        g=(A.cloud@RA.T+wa);k=(B.cloud@RB.T+wb)
        first=RA@A.normal;second=RB@B.normal
        print('joint',spot.round(2),'normal error',round(mag(first+second),3),'separation',round(cKDTree(g).query(k)[0].min(),3))
        rows.append((g-spot,k-spot,wa-spot,wb-spot,a.loc[0]-spot,b.loc[0]-spot))
        pairs.append((A,B))
    (BASE/'Fingers.json').write_text(json.dumps(profiles,indent=1))
    compare(rows)
    return pairs,profiles
def compare(rows):
    grid=Image.new('RGB',(848,4*212),'#19232b')
    draw=ImageDraw.Draw(grid)
    for i,row in enumerate(rows):
        for j,rotate in enumerate([turn(2,0.),turn(2,.96),turn(0,1.54),turn(2,-1.54)]):
            def q(p):
                x,y,z=rotate@p;return np.array([212*j+106,212*i+106])+np.array([x,-z])*5.2
            g,k,a,b,c,d=row
            draw.line([tuple(q(a)),tuple(q(c))],fill='#d3763d',width=4)
            draw.line([tuple(q(b)),tuple(q(d))],fill='#376f88',width=4)
            for p,col in [(g,'#f5be75'),(k,'#77e7fe')]:
                for v in p:
                    x,y=q(v)
                    draw.ellipse([x-1.,y-1.,x+1.,y+1.],fill=col)
    grid.save(BASE/'Clasps.png')
if __name__=='__main__':generate()

def clothed(hand):
    r=hand.r
    doc=deepcopy(r.g.doc);buf=bytearray(r.g.binary)
    dst=CAST/r.name/'Prepared'/'Clasp'
    dst.mkdir(exist_ok=True)
    def put(v):
        while len(buf)%4:buf.append(0)
        delta=np.ascontiguousarray(v.astype('<f4'))
        raw=delta.tobytes()
        doc['bufferViews'].append(dict(buffer=0,byteOffset=len(buf),byteLength=len(raw),target=34962))
        buf.extend(raw)
        ix=len(doc['accessors'])
        doc['accessors'].append(dict(bufferView=len(doc['bufferViews'])-1,byteOffset=0,count=len(v),componentType=5126,
                 type='VEC3',min=delta.min(axis=0).tolist(),max=delta.max(axis=0).tolist()))
        return ix
    delta=hand.warp(r.v)-r.v
    h=.00004
    jac=np.stack([(hand.warp(r.v+d)-hand.warp(r.v-d))/(2*h) for d in np.eye(3)*h],-1)
    a,b,c=jac.transpose(2,0,1)
    J=np.stack([np.cross(b,c),np.cross(c,a),np.cross(a,b)],2)
    det=np.linalg.det(jac)
    area=lambda v:np.cross(v[r.tri[:,1]]-v[r.tri[:,0]],v[r.tri[:,2]]-v[r.tri[:,0]])
    flat=area(r.v);fold=area(r.v+delta)
    flips=np.where((flat*fold).sum(axis=1)<-1.e-12)[0]
    if det.min()<=.07 or len(flips):raise ValueError((hand.name,det.min(),flips))
    normals=unit(mul(J,r.n))-r.n
    normals[mag(delta)<1.e-7]=0
    mesh=doc['meshes'][0];mesh['primitives'][0]['targets'].append(dict(POSITION=put(delta),NORMAL=put(normals)))
    mesh['extras']['targetNames'].append('Clasp')
    mesh['weights'].append(0.)
    for nd in doc['nodes']:
        if nd.get('mesh')==0 and 'weights' in nd:nd['weights'].append(0.)
    doc['buffers'][0]['byteLength']=len(buf)
    sha=serialize(doc,buf,dst/(r.name+'.glb'))
    data=dict(sha256=sha,name=r.name,source=r.version,source_sha256=hashlib.sha256((dst.parent/r.version/(r.name+'.glb')).read_bytes()).hexdigest(),
              targets=mesh['extras']['targetNames'],vertices=int((mag(delta)>.00001).sum()),folds=len(flips),closure=CLOSURE[hand.name],det_min=round(float(det.min()),4))
    (dst/'curl.json').write_text(json.dumps(data,indent=2))
    print(r.name,data['vertices'],data['det_min'],sha[:9],flush=True)

def publish():
    profiles=json.loads((BASE/'Fingers.json').read_text())
    for large,little,space,h in PAIRS:
        A=read(large,True);B=read(little,False)
        clothed(A);clothed(B)
        profiles[little]['spot'][0]+=space
        for key in [large,little]:
            v=profiles[key]
            q=R.from_quat(v['orientation']).as_matrix()
            v['offset']=(q.T@(np.array(v['spot'])-v['wrist'])).tolist()
            v['side']='r' if key==large else 'l'
    (ROOT/'Content/River/Data/Clasp.json').write_text(json.dumps(profiles,indent=1))
if __name__=='__main__' and '--save' in sys.argv:publish()
