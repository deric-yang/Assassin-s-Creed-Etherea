"""Build speech and blink controls for our low-poly Tripo scans.

Work on a copy of the bind mesh. Retain the original joints, painted UVs,
fabric, skin weights and the set of animations. Split only the local triangles
around the mouth, join the upper and lower vermilion inside the lip and
model a second, recessed dental arch. The eyelid compresses the visible
sclera to a narrow seam and carries a small fold along the brow.
"""
from mien_study import *
import mien_sculpt as sculpt
from dataclasses import dataclass
from copy import deepcopy
from weave_motion import serialize
from math import sqrt
import hashlib
import likeness
CHANNELS=['Part','Round','Spread','Blink','Lift']+likeness.NAMES
@dataclass
class Features:
    mouth:tuple          # centre x, seam y, half-width, curvature, slope
    left:tuple           # x, y, half length, opening, slope, lid bias
    right:tuple
    scale:float=1.
    beard:float=0.
    laugh:float=0.
POSES={
    'Lecturer':Features((162.53,180.80,36.27,1.12,.41),
                      (122.42,92.65,18.73,10.7,-.33,1.39),(204.92,92.18,17.51,10.25,-.19,1.48),1.006,beard=.85),
    'Cantor':Features((163.64,223.65,31.18,-1.06,.61),
                      (117.35,128.24,17.58,10.68,.54,1.32),(202.85,128.16,17.85,10.46,-.89,1.48),1.),
    'FerryRunner':Features((163.,212.27,29.9,1.08,-.85),
                     (123.61,125.56,17.,9.32,1.51,1.83),(204.6,125.48,15.97,9.1,-1.6,1.37),.921),
    'Embroiderer':Features((162.,218.96,26.66,-.55,-.49),
                     (122.4,144.4,17.6,15.3,1.65,.54),(199.63,145.,17.17,14.4,-2.2,.54),.837),
    'GateClerk':Features((165.,214.12,32.49,.8,-1.09),
                     (125.,126.31,17.35,10.37,1.9,1.53),(203.6,126.64,18.53,11.14,-2.58,1.13),.983),
    'Hauler':Features((161.9,219.19,31.,-.68,-1.52),
                     (120.58,129.68,16.5,10.22,1.69,.74),(201.,128.39,16.7,10.24,-1.44,.82),.91),
    'Herbalist':Features((159.05,229.11,30.93,-3.19,-.05),
                     (119.09,145.4,18.47,12.86,2.54,1.63),(198.76,144.12,19.26,13.04,-1.66,1.52),.892),
    'InkMaster':Features((164.12,222.58,33.34,-.26,.53),
                     (124.84,132.61,15.83,10.82,.53,1.46),(202.,131.5,16.47,11.61,-1.16,1.42),.98),
    'Potter':Features((162.,206.51,32.,-.52,-1.18),
                     (115.28,127.74,17.97,13.82,-.58,1.17),(200.47,124.52,16.24,12.73,-.85,.93),.93),
    'ReedGirl':Features((161.45,204.59,23.35,-1.3,-1.39),
                     (125.11,133.12,15.34,9.44,.89,.21),(197.8,131.63,15.33,9.81,-1.48,.27),.756),
    'SilkDyer':Features((160.34,245.32,27.63,-1.15,-.6),
                     (120.05,166.56,18.17,12.34,1.74,.52),(204.12,165.79,17.42,12.96,-1.44,.61),.883),
    'Merchant':Features((165.6,188.9,29.37,2.62,.24),
                     (120.,91.17,16.,11.9,1.89,.67),(210.45,91.17,16.03,11.74,-2.,1.62),.933,65.),
    'RiverElder':Features((157.65,202.4,28.59,1.32,-1.26),
                     (124.,110.73,15.18,10.88,.91,.99),(201.39,108.8,15.89,10.81,-1.78,1.04),.883,73.),
    'Baker':Features((163.,191.38,51.64,-13.,-.19),
                     (112.,102.7,23.53,6.15,1.1,2.73),(213.,102.64,22.64,6.31,-1.27,2.85),1.01,0.,13.4),
    'Hostess':Features((159.9,212.62,36.95,-13.48,-.78),
                     (114.,118.54,19.24,11.23,1.57,3.95),(204.,117.3,19.64,10.86,-1.74,3.71),.882,0.,5.86),
    'Fisher':Features((163.,126.76,31.3,1.7,.68),
                      (121.,39.,16.7,10.,.72,1.64),(201.24,38.28,18.2,10.6,-.89,1.52),.98,116.),
    'Runner':Features((165.,210.16,30.97,-1.7,-.65),
                      (126.5,131.66,18.7,7.93,1.21,1.41),(201.3,130.44,17.84,9.48,-2.1,1.86),.948),
    'Traveller':Features((161.,217.8,27.,-1.86,-1.52),
                      (123.85,148.23,15.27,14.27,1.78,1.53),(198.75,148.74,15.56,13.81,-1.97,1.73),.878),
    'Woodworker':Features((161.,213.13,30.,-1.23,.1),
                      (121.55,126.28,15.,11.4,1.45,1.92),(204.11,126.24,16.53,11.9,-.73,2.3),.93,90.),
    'Musician':Features((167.,213.88,26.7,-1.39,-.52),
                      (127.5,133.56,18.48,15.35,1.41,1.67),(204.,133.54,16.3,17.61,-1.48,1.71),.88),
    'Matron':Features((159.6,223.9,28.8,-1.28,.5),
                      (123.6,141.6,15.,10.68,.92,1.61),(201.6,141.1,15.7,10.73,-.75,1.64),.884),
}
C=1./sqrt(1.+.08**2); S=.08*C
BASIS=np.array([[1.,0.,0.],[0.,-C,S],[0.,S,C]]).T
UNIT=360.*.91/.275
ORIGIN=np.array([162.,180.,0.])
def ramp(a,b,x):
    t=np.clip((x-a)/(b-a),0.,1.)
    return t*t*(3.-2.*t)
def unit(a):
    return a/np.maximum(1.e-9,np.linalg.norm(a,axis=1,keepdims=True))
def packed(f,rev):
    # XYZ in the fitting frame, local normals, UV and dense bone weights.
    source=GLB(ROOTS/f.name/'Prepared'/rev/(f.name+'.glb'))
    skin=source.doc['skins'][0]
    attrs=source.doc['meshes'][0]['primitives'][0]['attributes']
    def get(key):return source.accessor(attrs[key])
    assert skin['joints']==f.doc['skins'][0]['joints']
    assert len(get('POSITION'))==len(f.model.vertices)
    xyz=(get('POSITION')-np.round(f.at,3))@BASIS*UNIT+ORIGIN
    weights=np.zeros((len(xyz),len(skin['joints'])))
    np.add.at(weights,(np.arange(len(xyz))[:,None],get('JOINTS_0').astype(int)),get('WEIGHTS_0'))
    weights/=np.maximum(1.e-9,weights.sum(1,keepdims=True))
    return np.c_[xyz,get('NORMAL'),get('TEXCOORD_0'),weights]

def mouth(cfg,u):
    x,y,w,a,b=cfg.mouth
    t=(u-x)/w
    return t,y+np.clip(t,-1.1,1.1)*b+a*np.minimum(1.21,t*t)
def refine(points,faces,cfg):
    # Conforming subdivision. Every adjacent face sees the same midpoint
    # even when only one side needs more detail.
    edge_map={}
    for step in range(5):
        p=points[:,:3]
        triangles=p[faces]
        u,v,z=triangles.mean(axis=1).T
        x,y,w,*_=cfg.mouth
        near=(abs(u-x)<w*1.7+19)&(abs(v-y)<36)&(z>-51)
        for h,k,l,o,*_ in (cfg.left,cfg.right):
            near|=(abs(u-h)<l+19)&(abs(v-k)<o+14)&(z>-53)
        near|=sculpt.region(u,v,z,cfg)>.015
        tri=faces[near]
        es=np.sort(np.stack([tri,tri[:,[1,2,0]]],axis=-1).reshape(-1,2),axis=1)
        a,b=np.unique(es,axis=0).T
        q=(p[a]+p[b])*.5
        t,line=mouth(cfg,q[:,0])
        target=np.full_like(t,10.)
        target[sculpt.region(*q.T,cfg)>.021]=5.86
        target[(abs(t)<1.44)&(abs(q[:,1]-line)<26)]=6.51
        target[(abs(t)<1.21)&(abs(q[:,1]-line)<9.5)]=3.78
        for h,k,l,o,*_ in (cfg.left,cfg.right):
            target[(abs(q[:,0]-h)<l+6)&(abs(q[:,1]-k)<o+5)]=2.42
        mask=np.linalg.norm(p[b]-p[a],axis=1)>target
        a,b=a[mask],b[mask]
        if not len(a):break
        # A texture seam has independent vertex indices on either side.
        # Subdivide both physical copies even when one triangle's centroid
        # fell just outside the fitting window.
        seam,rev=np.unique(p.round(5),axis=0,return_inverse=True)
        rev=rev.reshape(-1)
        touched=np.zeros(len(seam),bool)
        touched[rev[a]]=True;touched[rev[b]]=True
        check=faces[touched[rev[faces]].sum(axis=1)>=2]
        idx=np.unique(np.sort(np.stack([check,check[:,[1,2,0]]],axis=-1).reshape(-1,2),axis=1),axis=0)
        def code(pairs):
            low,high=np.sort(rev[pairs],axis=1).T
            return low*len(seam)+high
        a,b=idx[np.isin(code(idx),code(np.stack([a,b],axis=1)))].T
        edge_map={tuple(pair):len(points)+i for i,pair in enumerate(np.stack([a,b],axis=1))}
        points=np.r_[points,(points[a]+points[b])*.5]
        split=np.zeros(len(points),bool);split[a]=True;split[b]=True
        use=(split[faces].sum(axis=1)>=2)
        extra=[]
        def mid(a,b):return edge_map.get((min(a,b),max(a,b)))
        for i,j,k in faces[use]:
            e=[mid(i,j),mid(j,k),mid(k,i)]
            n=3-e.count(None)
            if n==0:extra.append((i,j,k));continue
            if n==3:
                a,b,c=e
                extra.extend([(i,a,c),(a,j,b),(c,b,k),(a,b,c)])
            else:
                which=e.index(None) if n==2 else next(s for s in range(3) if e[s]!=None)
                i,j,k=np.roll([i,j,k],-which)
                a,b,c=e[which:]+e[:which]
                if n==1:extra.extend([(i,a,k),(a,j,k)])
                else:
                    extra.append((k,c,b))
                    if np.linalg.norm(points[i,:3]-points[b,:3])<np.linalg.norm(points[j,:3]-points[c,:3]):
                        extra.extend([(c,i,b),(i,j,b)])
                    else:extra.extend([(i,j,c),(j,b,c)])
        faces=np.r_[faces[~use],np.array(extra)]
    return points,faces

def opening(points,faces,cfg):
    # Cut across triangulation inside the fold instead of painting an open
    # mouth on top of a closed surface. Each cut edge has two owners.
    x,y,z=points[:,:3].T
    u,line=mouth(cfg,x)
    d=y-line
    d=np.where(abs(d)<.015,np.where(d<0,-.015,.015),d)
    sign=d<0
    need=(np.ptp(sign[faces].astype(int),axis=1)>0)&(np.min(abs(u[faces]),axis=1)<1.13)&(np.mean(z[faces],axis=1)>-38)
    extra=[];front=[];ring=[];tags=[];cache={}
    def cut(i,j):
        a,b=min(i,j),max(i,j)
        if (a,b) not in cache:
            r=d[a]/(d[a]-d[b])
            point=points[a]+r*(points[b]-points[a])
            count=len(points)+len(front)
            cache[a,b]=(count,count+1)
            front.extend([point,point])
            tags.extend([-1.,1.])
        return cache[a,b]
    for tri in faces[need]:
        segment=[]
        upper=[];lower=[]
        for i,j in zip(tri,np.roll(tri,-1)):
            (upper if sign[i] else lower).append(i)
            if sign[i]!=sign[j]:
                pair=cut(i,j)
                upper.append(pair[0]);lower.append(pair[1]);segment.append(pair)
        for row in [upper,lower]:
            extra.extend([(row[0],row[i],row[i+1]) for i in range(1,len(row)-1)])
        ring.append(segment)
    assert len(ring)>=8
    return np.r_[points,front],np.r_[faces[~need],extra],np.r_[np.sign(d),tags],np.array(ring)

def flex(p,cfg,sign):
    x,y,z=p[:,:3].T
    mm=UNIT*.001
    u,line=mouth(cfg,x)
    d=y-line
    rad=np.maximum(0.,1.-u**2)
    # Preserve an actual fold for the idle pose. Do not double a painted grin.
    limit=ramp(-58.,-30.,z)
    front=ramp(-43.,-22.,z)
    curvature=rad**1.45*limit
    lip=curvature*ramp(10.,0.,abs(d))
    v=p[:,:3].copy()
    v[:,1]+=(.213+cfg.laugh*.103)*lip*sign
    v[:,2]+=(.57*lip+.29*curvature*ramp(7.,0.,abs(d-3.)))
    coeff=mm*cfg.scale
    # Jaw hinge, opening the mouth round a transverse axis at the ear.
    jaw=ramp(-8.,11.,d)*ramp(93.+cfg.beard,48.+cfg.beard,d)
    jaw*=ramp(-74.,-12.,z)*ramp(68.,28.,abs(x-cfg.mouth[0]))
    lower=ramp(27.,2.,d)*curvature*(sign>0)
    up=ramp(18.,0.,-d)*curvature*(sign<0)
    move=coeff*((6.77+3.3*rad)*jaw*(1.-lower)+15.65*lower-3.72*up)
    part=np.c_[.22*u*jaw,move,coeff*(-3.9*jaw-1.23*lower+1.28*up)]
    mouth_zone=ramp(1.82,.438,abs(u))*ramp(24.,3.,abs(d))*front
    purse=mouth_zone*coeff
    close=np.c_[-11.37*u*purse,1.55*purse*sign*ramp(1.,.58,abs(u)),5.43*purse]
    side=(u*ramp(1.99,.93,abs(u))*front*ramp(28.,1.,abs(d)))
    smile=np.c_[3.77*side,-3.25*abs(side),-.62*abs(side)]*coeff
    blink=np.zeros_like(part)
    lift=np.zeros_like(part)
    for hx,hy,length,gap,slope,bend in (cfg.left,cfg.right):
        r=(x-hx)/length
        f=np.maximum(0.,1.-(r/1.27)**2)**.83
        centre=hy+slope*r+bend*np.minimum(1.,r*r)
        low=centre+f*(gap*.518+1.)
        high=centre-f*(gap*.482+1.)
        amount=(low-high)
        # Keep the lash visible. A fifth of the movement is the lower lid.
        inner=np.clip((low-y)/np.maximum(.001,amount),0.,1.)
        ease=np.minimum(ramp(high-18.,high,y),ramp(low+14.,low,y))
        support=amount*ease*limit
        blink[:,1]+=(inner-.133)*support*.935
        blink[:,2]+=np.sin(np.pi*inner)*support*.035
        brow=ramp(1.67,.6,abs(r))*limit*ramp(high-48.,high-19.,y)*ramp(high+7.,high-14.,y)
        lift[:,1]-=4.62*brow
        lift[:,2]+=.86*brow
    return [v,part,close,smile,blink,lift]

def model(name,variant='r01',reference='r01'):
    source=read_face(name,reference)
    cfg=POSES[name]
    q,tri=refine(packed(source,variant),source.model.faces,cfg)
    sculpt.fields(q,tri,cfg)
    sculpt.normals(q,tri,BASIS,cfg)
    q,tri,sign,pairs=opening(q,tri,cfg)
    controls=sculpt.limit_folds(flex(q,cfg,sign),tri)
    mat=np.zeros((len(q),2))
    mat[:,0]=-sculpt.region(*q[:,:3].T,cfg)
    # The opening is a real seam. Run short inward strips down to the
    # back, then up to the lower lip. Dental ridges sit inside this cavity.
    join=np.unique(pairs.reshape(-1,2),axis=0)
    join=join[np.argsort(q[join[:,0],0])]
    top,bot=join.T
    u,_=mouth(cfg,q[top,0])
    assert len(join)>4
    rings=[];extra=[];extra_control=[]
    def addrow(rate,inset,channel,y,edge=0.):
        idx=len(q)+len(mat_extra)*len(top)+np.arange(len(top))
        mat_extra.append(np.c_[channel+.5+.46*u,np.full_like(u,y)])
        row=q[top]*(1.-rate)+q[bot]*rate
        extra.append(row)
        props=[]
        for j,arr in enumerate(controls):
            a=arr[top]*(1.-rate)+arr[bot]*rate
            if j==0:
                a[:,2]-=inset
                a[:,1]+=edge*np.maximum(0.,1.-u*u)
            elif j==1:
                a[:,2]-=inset*.135
            props.append(a)
        extra_control.append(props)
        return idx
    mat_extra=[]
    # (fraction, recess in fitting units, UV1 channel, palette coordinate)
    banks=[
        [(0.,.0,2.,0.),(.095,3.,2.,.11),(.345,10.,2.,.35),(.56,12.,2.,.56),
         (.775,8.,2.,.84),(.92,3.,2.,.94),(1.,0.,2.,1.)],
        [(.014,4.53,4.,.0,-2.96),(.178,4.29,4.,.74,-.47),(.253,4.42,4.,1.,.242)],
        [(.863,4.99,6.,.0,.24),(.976,4.63,6.,1.,1.48)],
    ]
    # Respect actual edge connectivity and seam duplicates at texture borders.
    n={tuple(row):i for i,row in enumerate(join)}
    a,b=np.array([(n[tuple(i)],n[tuple(j)]) for i,j in pairs]).T
    a,b=np.where(u[a]<u[b],a,b),np.where(u[a]<u[b],b,a)
    for j,bank in enumerate(banks):
        prev=None
        valid=(abs((u[a]+u[b])*.5)<(.824 if j else 1.077)) & (abs(u[a]-u[b])>1.e-5)
        x=a[valid];z=b[valid]
        for row in bank:
            curr=addrow(*row)
            if prev is not None:
                rings.extend([np.stack([prev[x],curr[x],prev[z]],axis=1),
                              np.stack([curr[x],curr[z],prev[z]],axis=1)])
            prev=curr
    inside=np.vstack(rings)
    v=np.vstack([q,*extra])
    f=np.vstack([tri,inside])
    shape=np.array([np.vstack([a,*[e[i] for e in extra_control]]) for i,a in enumerate(controls)])
    profile=likeness.protect(shape,tri,likeness.fields(shape[0],cfg))
    shape=np.concatenate([shape,profile],axis=0)
    shape[0]=(shape[0]-ORIGIN)@BASIS.T/UNIT+np.round(source.at,3)
    shape[1:]=shape[1:]@BASIS.T/UNIT
    coords=(v[:,:2]-ORIGIN[:2])/256.
    features=dict(vars(cfg),eyes=sculpt.skin_tones(q,source,cfg))
    nz=unit(v[:,3:6])
    nz[len(q):]=[0,0,1]
    uv=v[:,6:8]
    w=v[:,8:]
    joints=np.argsort(-w,axis=1,kind='stable')[:,:4]
    weights=np.take_along_axis(w,joints,axis=1)
    weights/=weights.sum(axis=1,keepdims=True)
    return Bunch(source=source,name=name,variant=variant,landmarks=coords,feature=features,mat=np.vstack([mat,*mat_extra]),
                 uv=uv,nz=nz,joints=joints,weights=weights,shape=shape,faces=f,
                 boundary=len(q),tabs=join,skinfaces=tri,oral=inside)

def write(name,variant='r01',prefix='Mien',reference='r01',out_name=None):
    m=model(name,variant,reference)
    Q=m.source
    source=ROOTS/name/'Prepared'/variant/(name+'.glb')
    output=source.parent.parent/(out_name or prefix+('' if variant=='r01' else variant))
    output.mkdir(parents=True,exist_ok=True)
    doc=deepcopy(Q.doc)
    coords=m.shape[0]
    assert np.isfinite(m.shape).all() and np.max(np.abs(m.shape[1:]))<.041
    assert m.weights.min()>=0. and np.max(abs(m.weights.sum(axis=1)-1.))<.0001
    assert m.joints.max()<len(doc['skins'][0]['joints'])
    body=m.faces[:len(m.skinfaces)]
    def normals(p):
        a,b,c=p[body].transpose(1,0,2)
        N=np.cross(b-a,c-a)
        v=np.zeros_like(p)
        for j in body.T:np.add.at(v,j,N)
        return N,unit(v)
    surface,rest=normals(coords)
    stats={}
    data=bytearray()
    for k in ['animations','images','textures','samplers','extensions','extensionsUsed','extensionsRequired']:
        doc.pop(k,None)
    doc.update(accessors=[],buffers=[{}],bufferViews=[],materials=[dict(name='PreparedLinen')])
    def put(values,kind,integer=False,bounds=False,target=None):
        large=integer and kind=='SCALAR' and np.max(values)>65535
        a=np.asarray(values,dtype=('<u4' if large else '<u2' if integer else '<f4'))
        if integer:assert a.max()==np.max(values)
        data.extend(b'\0'*((-len(data))%4))
        view=dict(buffer=0,byteOffset=len(data),byteLength=a.nbytes)
        if target:view['target']=target
        data.extend(a.tobytes())
        acc=dict(bufferView=len(doc['bufferViews']),componentType=5125 if large else 5123 if integer else 5126,count=len(a),type=kind)
        if bounds:acc.update(min=a.min(axis=0).tolist(),max=a.max(axis=0).tolist())
        doc['bufferViews'].append(view);doc['accessors'].append(acc)
        return len(doc['accessors'])-1
    skin=doc['skins'][0]
    skin['inverseBindMatrices']=put(Q.g.accessor(skin['inverseBindMatrices']),'MAT4')
    def attr(x,fmt='VEC3',i=False,b=False):
        return put(x,fmt,i,b,34962)
    attributes=dict(POSITION=attr(coords,b=True),NORMAL=attr(m.nz),
                    TEXCOORD_0=attr(m.uv,'VEC2'),TEXCOORD_1=attr(m.mat,'VEC2'),
                    TEXCOORD_2=attr(m.landmarks,'VEC2'),
                    JOINTS_0=attr(m.joints,'VEC4',True),WEIGHTS_0=attr(m.weights,'VEC4'))
    targets=[]
    for key,d in zip(CHANNELS,m.shape[1:]):
        shifted,N=normals(coords+d)
        flip=(np.sum(shifted*surface,axis=1)<-1.e-12)
        weight=ramp(.00001,.00054,np.linalg.norm(d,axis=1))
        dn=unit(m.nz+weight[:,None]*(N-rest))-m.nz
        dn[m.boundary:]=0.
        targets.append(dict(POSITION=attr(d,b=True),NORMAL=attr(dn)))
        stats[key]=dict(affected=int((weight>0.).sum()),flipped=int(flip.sum()),reach_mm=float(np.linalg.norm(d,axis=1).max()*1000.))
    doc['meshes']=[dict(name=name,primitives=[dict(material=0,indices=put(m.faces.ravel(),'SCALAR',True,target=34963),
        attributes=attributes,targets=targets)],weights=[0.]*len(CHANNELS),extras=dict(targetNames=CHANNELS))]
    out=output/(name+'.glb')
    h=serialize(doc,data,out)
    back=GLB(out)
    assert back.doc['meshes'][0]['extras']['targetNames']==CHANNELS
    assert np.allclose(back.accessor(attributes['POSITION']),coords,atol=.000001)
    measure=dict(source=source.relative_to(ROOT).as_posix(),sha256=h,model=name,variant=variant,
            landmarks=m.feature,
            source_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),
            vertices=len(coords),triangles=len(m.faces),bones=len(skin['joints']),
            seam=len(m.tabs),targets=stats)
    print(name,output.name,measure['vertices'],measure['triangles'],stats,flush=True)
    (output/'measurements.json').write_text(json.dumps(measure,indent=2))
    return measure
if __name__=='__main__':
    for name in sys.argv[1:]:write(*name.split(':'))
