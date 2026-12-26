"""Fit an approved new Tripo surface to the existing 23-joint motion bank.

The new mesh, skin weights, texture set and UVs remain its own. The original
skeleton, motion, contact definitions and task files remain immutable. All
generation is external to this offline command.
"""
from copy import deepcopy
from pathlib import Path
import sys,json
import numpy as np
from scipy.interpolate import RBFInterpolator
from stride_rig import Rig,ROOT,CAST,mag,SIGN,smooth
from foundry import sha,read,history
import weave_motion as wm

LEDGER=ROOT/'Design/Willow.json'
TRIAL=ROOT/'QA/Thread'

# Raised cuff pivots, measured in the standing Tripo fit (metres).
# Each side keeps its own warp and the original hand frame.
CUFFS={
    'Baker':   ((-.006,.057,.104),(-.012,.031,.071)),
    'Hauler':  (( .006,.061,.088),( .003,.055,.074)),
    'Potter':  (( .007,.027,.108),( .008,.032,.104)),
    'SilkDyer':(( .004,.016,.043),( .001,.012,.052)),
}

def align_cuffs(role,P,p):
    if role not in CUFFS:return p
    q=p.copy()
    for s,(dy,dz,gain) in zip('rl',CUFFS[role]):
        e=P['lowerarm_'+s]
        a=P['upperarm_'+s]-e
        b=P['hand_'+s]-e
        x=(p[:,0]-e[0])*SIGN[s]
        d=abs(b[0])
        ramp=-min(.179,.868*abs(a[0]),abs(e[0])-.224)
        fall=1.-smooth(.037*d,.897*d,x)
        w=smooth(ramp,-.001,x)*fall
        # Limit the field to the sleeve, even beside the apron ties.
        w*=1.-smooth(.141,.211,np.abs(p[:,1]-e[1]))
        w*=1.-smooth(.221,.256,np.abs(p[:,2]-e[2]))
        cor=np.array([0.,dy,dz])
        q+=w[:,None]*cor
        v=q-e
        arm=np.where(x[:,None]<0.,(-a/abs(a[0]))[None,1:],(b/d)[None,1:])
        rad=v[:,1:]-x[:,None]*arm
        swell=gain*smooth(-.037,.017,x)*w
        q[:,1:]+=swell[:,None]*rad
    return q


def adapt(body,base,cuffs=True):
    # Regularised thin-plate displacements preserve continuous normals across
    # sleeve seams. Additional end anchors keep the face and fingers rigid.
    starts=[];ends=[];regular=[]
    def stance(s):return abs(s.P['foot_l'][0]-s.P['foot_r'][0])
    widen=stance(base)>stance(body)+.135 and stance(body)<.18
    # The peacock dancer's boots stand one ahead of the other in her
    # scan. The two legs are separate shells until the top of the thigh.
    # Preserve their section through the warp to the parallel stance.
    crossed=body.name=='BirdDancer'
    if crossed:
        from scipy.sparse import csr_matrix
        from scipy.sparse.csgraph import connected_components
        verts,idx=np.unique(body.v.round(6),axis=0,return_inverse=True)
        tri=body.tri[body.v[body.tri,1].max(1)<.623]
        a=idx[tri].ravel()
        b=idx[np.roll(tri,1,axis=1)].ravel()
        adj=csr_matrix((np.ones(len(a)),(a,b)),shape=(len(verts),)*2)
        shells=connected_components(adj,directed=False)[1][idx]
        feet={}
        for s in 'lr':
            w=body.weight(['foot_'+s])
            island=np.bincount(shells,weights=w).argmax()
            feet[s]=shells==island
            assert (feet[s]&(body.v[:,1]<.2)).sum()>1000
        assert not (feet['l']&feet['r']).any()
        assert not ((body.v[:,1]<.56)&~(feet['l']|feet['r'])).any()
    def leg_shape(p,q):
        for side,sel in feet.items():
            toe=body.P['foot_'+side]; knee=body.P['calf_'+side]
            ankle=base.P['foot_'+side].copy()
            ankle[0]=.058*SIGN[side]
            ankle[2]+=.041
            d0=ankle-toe
            d1=base.P['calf_'+side]-knee
            h=p[sel,1]
            mix=smooth(.096,knee[1],h)[:,None]
            blend=1.-smooth(.425,.599,h)[:,None]
            delta=d0*(1.-mix)+mix*d1
            # Shoe height follows its own sole, not the other toe.
            delta[:,1]*=smooth(.01,.251,h)
            q[sel]+=(p[sel]+delta-q[sel])*blend
        return q
    def point(k,delta=None,aim=None,epsilon=.00015):
        if delta is None:delta=np.zeros(3)
        starts.append(body.P[k]+delta)
        ends.append(base.P[k]+(delta if aim is None else aim))
        regular.append(epsilon)
    for k in body.names:
        if k=='root' or k.startswith(('clavicle','ball')):continue
        if crossed and k.startswith(('foot','calf')):
            if k=='foot_l':
                for a in [-.11,.11]:
                    for h in [.022,.434]:
                        starts.append(np.array([a,h,-.05]))
                        ends.append(np.array([a,h-.04*h,-.063]))
                        regular.append(.003)
            continue
        if k=='Head':
            point(k)
            for delta in ([.094,.098,.132],[-.094,.098,.132],[.081,.207,-.035],[-.081,.207,-.035],[0,.299,0],[0,.014,.193]):
                point(k,delta)
        elif k.startswith('foot'):
            a=body.P[k];b=base.P[k]
            off=(b-a)*[1.,0.,.56]
            # When the original pose is wide and the new feet touch,
            # do not magnify the whole leg with a global RBF. Translate
            # each shin separately while interpolating the cloth above.
            if widen:
                point(k,aim=a+off*[0.,1.,1.]-b)
                continue
            point(k,aim=a+off-b)
            for f in [-.057,.067,.159,.243]:
                point(k,[0.,-a[1],f],[off[0]+a[0]-b[0],-b[1],off[2]+a[2]+f-b[2]])
        elif k.startswith('hand'):
            point(k)
            d=SIGN[k[-1]]
            for v in [[d*.108,0,0],[d*.154,0,.045],[d*.157,0,-.054]]:
                point(k,v,epsilon=.0015)
        else:
            point(k)
    warp=RBFInterpolator(starts,np.subtract(ends,starts),smoothing=np.array(regular))
    p=body.v
    # Some older bind poses bring both ankle joints almost to the centre.
    # A single spatial warp would squeeze each new boot down to a blade.
    # On these fits preserve the cross section of each moving lower leg.
    narrow=stance(base)<.139 and stance(body)>.206
    if narrow or widen:
        left=body.weight(['thigh_l','calf_l','foot_l','ball_l'])
        right=body.weight(['thigh_r','calf_r','foot_r','ball_r'])
        split=left>=right
        # A single continuous displacement on shared triangles of aprons.
        wing=left/np.maximum(.001,left+right)
    def apply(x):
        q=x+warp(x)
        q[:,1]=x[:,1]+(q[:,1]-x[:,1])*smooth(.012,.236,x[:,1])
        if narrow:
            for side,idx in [('l',split),('r',~split)]:
                a=body.P['foot_'+side]
                b=body.P['calf_'+side]
                c=base.P['foot_'+side]
                d=base.P['calf_'+side]
                w=smooth(a[1],b[1],x[idx,1])
                s=1. if side=='l' else -1.
                ankle=s*max(.0578,s*c[0])
                knee=s*max(.076,s*d[0])
                p0=a[0]+(b[0]-a[0])*w
                p1=ankle+(knee-ankle)*w
                lo=p1+.948*(x[idx,0]-p0)
                weight=1.-smooth(b[1]-.196,b[1]+.344,x[idx,1])
                q[idx,0]+=(lo-q[idx,0])*weight
        if widen:
            delta=np.zeros_like(wing)
            for side,blend in [('l',wing),('r',1.-wing)]:
                old,new=body.P['foot_'+side],base.P['foot_'+side]
                w=smooth(.073,.427,x[:,1])
                calf=body.P['calf_'+side]
                seat=base.P['calf_'+side]
                d=(new[0]-old[0])*(1.-w)+w*(seat[0]-calf[0])
                delta+=d*blend
            shift=1.-smooth(.378,.811,x[:,1])
            q[:,0]+=(x[:,0]+delta-q[:,0])*shift
        if crossed:q=leg_shape(x,q)
        return align_cuffs(base.name,base.P,q) if cuffs else q
    v=apply(p)
    jac=np.stack([(apply(p+a*.00015)-v)/.00015 for a in np.eye(3)],axis=1)
    norm=np.linalg.solve(jac,body.n[:,:,None])[:,:,0]
    norm/=np.maximum(1e-10,mag(norm))[:,None]
    assert np.isfinite(norm).all() and np.isfinite(v).all()
    det=np.linalg.det(jac)
    assert det.min()>0,('folded surface',det.min())
    return v,norm,det.min()

def pack(body,base,dest):
    assert set(body.names)==set(base.names) and body.par==base.par
    doc=deepcopy(body.g.doc)
    buf=bytearray(body.g.binary)
    def put(a,kind,extent=False,integer=False):
        wide=integer and np.max(a)>65535
        a=np.asarray(a,dtype='<u4' if wide else '<u2' if integer else '<f4')
        assert np.isfinite(a).all()
        while len(buf)%4:buf.append(0)
        view=len(doc['bufferViews'])
        doc['bufferViews'].append(dict(buffer=0,byteOffset=len(buf),byteLength=a.nbytes))
        buf.extend(a.tobytes())
        at=len(doc['accessors'])
        spec=dict(bufferView=view,componentType=5125 if wide else 5123 if integer else 5126,type=kind,count=len(a))
        if extent:spec.update(min=a.min(0).reshape(-1).tolist(),max=a.max(0).reshape(-1).tolist())
        doc['accessors'].append(spec)
        return at
    mesh=doc['meshes'][0]
    skin=doc['skins'][0]
    nodes=doc['nodes']
    for k in body.names:nodes[body.node[k]]['translation']=base.delta[k].tolist()
    mesh['name']=base.name
    for node in nodes:
        if 'mesh' in node:node['name']=base.name
    skin['name']=base.name+'Rig'
    mat=np.repeat(np.eye(4)[None],len(skin['joints']),axis=0)
    mat[:,:3,3]=[-base.P[nodes[i]['name']] for i in skin['joints']]
    skin['inverseBindMatrices']=put(mat.transpose(0,2,1).reshape(-1,16),'MAT4')
    attr=mesh['primitives'][0]['attributes']
    v,norm,jac=adapt(body,base)
    from loom_cut import PANELS,divide
    count=len(body.tri)
    if body.name=='BirdDancer':
        # The near shoe received weights from the opposite toe in rigging.
        # Purge them on the welded shoe by depth in the original stance.
        weights=body.w.copy()
        for side,opposite in [('l','r'),('r','l')]:
            mask=(body.v[:,1]<.125)&((body.v[:,2]>-.035)==(side=='l'))
            columns=np.isin(body.j,[body.id[k+'_'+opposite]for k in ('calf','foot','ball')])
            weights[mask[:,None]&columns]=0.
        assert weights.sum(axis=1).min()>.51
        weights/=weights.sum(axis=1,keepdims=True)
        attr['WEIGHTS_0']=put(weights,'VEC4')
    if body.name in PANELS:
        v,norm,uv,ids,w,tri=divide(body,base,v,norm)
        count=len(tri)
        attr.update(TEXCOORD_0=put(uv,'VEC2'),JOINTS_0=put(ids,'VEC4',integer=True),WEIGHTS_0=put(w,'VEC4'))
        mesh['primitives'][0]['indices']=put(tri.ravel(),'SCALAR',integer=True)
    attr.update(POSITION=put(v,'VEC3',True),NORMAL=put(norm,'VEC3'))
    attr.pop('TANGENT',None)
    # Store a few original takes in the work copy for offline comparison.
    # The actual engine import reads only the skin and the five speech and
    # four likeness targets. No motion clip is duplicated in the game.
    doc['animations']=[]
    for key in ['Rest','Walk','Talk','Carry']:
        if key not in base.tracks:continue
        anim=deepcopy(base.tracks[key])
        for ch in anim['channels']:
            t=ch['target']
            t['node']=body.node[base.g.doc['nodes'][t['node']]['name']]
        lookup={}
        for s in anim['samplers']:
            for p in ('input','output'):
                a=s[p]
                if a not in lookup:
                    lookup[a]=put(base.g.accessor(a),base.g.doc['accessors'][a]['type'],p=='input')
                s[p]=lookup[a]
        doc['animations'].append(anim)
    dest.parent.mkdir(exist_ok=True,parents=True)
    digest=wm.serialize(doc,buf,dest)
    return dict(sha256=digest,vertices=len(v),triangles=count,min_jacobian=round(jac,5))

def study(role,revision):
    from mien_study import read_face,Bunch,view
    face=read_face(role,revision)
    out=TRIAL/('Fit'+role+'.png')
    view(Bunch(geometry={'face':face.model}),0,np.round(face.at,3),.275,324,360).save(out)
    return out.name

def sample(role,source):
    base=Rig(role,'Flow')
    # Prepare only the reference pose, without retargeting an animation.
    h=round(base.h*100)
    wm.bake(source,h,False,'r01',{'BindOnly'})
    body=Rig(source,'r01')
    dest=CAST/role/'Prepared/Willow'/(role+'.glb')
    digest=pack(body,base,dest)
    new=Rig(role,'Willow')
    assert max(mag(new.P[k]-base.P[k]) for k in base.names)<1.e-6
    assert 'Rest' in new.tracks
    info=dict(source=source,height_cm=h,jobs={key:history(source,key) for key in ('model','check','rig')},fitted=digest)
    print(role,source,study(role,'Willow'),digest)
    (TRIAL/('Fit'+role+'.json')).write_text(json.dumps(info,indent=2))

def contact(role):
    import handcraft
    # Estimate pronation and hand direction from the individual T pose.
    # Grip deformation bends those fingers around the existing handle axis.
    result=[]
    for side in 'rl':
        *_,xyz,faces,w=handcraft.data(role,side,'Willow')
        x=xyz[:,0]
        distal=np.percentile(x[w>.6],98)
        area=(w>.57)&(x>.14*distal)&(x<.79*distal)
        assert area.sum()>22
        palm=xyz[area]
        slope,offset=np.linalg.lstsq(np.c_[palm[:,0]-3,np.ones(len(palm))],palm[:,1:],rcond=None)[0]
        fy,fz=np.clip(slope,-.68,.68)
        normal=np.linalg.eigh(np.cov((palm[:,1:]-np.outer(palm[:,0]-3,slope)).T))[1][:,0]
        if normal[0]<0.:normal*=-1
        angle=float(np.rad2deg(np.arctan2(-normal[1],normal[0])))
        result.append([round(float(k),4) for k in [3,*offset,fy,fz,angle]])
    return result

def finish(role,pins,variants=None,prefix='Trial'):
    import mien_shapes as m
    import handcraft
    m.POSES[role]=m.Features(**pins)
    forms=variants or read(ROOT/'Design/mien.json')['imports'][role]
    info=read(TRIAL/('Fit'+role+'.json'))
    info.update(face=pins,contacts=contact(role) if len(forms)>1 else [],variants={})
    if info['contacts']:handcraft.BASIS[role]=info['contacts']
    for form in forms:
        suffix=form.removeprefix('Mien')
        variant='Willow'+suffix
        if suffix:
            handcraft.generate(role,variant,True,'l' if suffix=='PaperGrip' else 'lr','Willow')
        spec=m.write(role,variant,reference='Willow',out_name=prefix+form)
        info['variants'][form]={k:spec[k] for k in ('vertices','triangles','sha256','seam')}
    print('CONTACT',role,info['contacts'])
    if not prefix:
        ledger=read(LEDGER) if LEDGER.exists() else {}
        ledger[role]=info
        LEDGER.write_bytes((json.dumps(ledger,indent=2,ensure_ascii=False,sort_keys=True)+'\n').encode('utf8'))
    return info

def main(args):
    TRIAL.mkdir(exist_ok=True,parents=True)
    for arg in args:sample(*arg.split('='))
    from loom_review import review
    roles=[s.split('=')[0] for s in args]
    review(roles,'Refit'+roles[0],'Willow','Willow')
if __name__=='__main__':main(sys.argv[1:])
