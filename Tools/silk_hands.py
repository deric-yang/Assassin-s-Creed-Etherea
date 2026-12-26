"""Low-cost hand shapes for soloists on the shared 23-joint skeleton.
No extra finger joints, animation assets or material slots. Work in the
individual mesh so a change in the size of the glove is harmless.
"""
from stride_rig import Rig,mag,ROOT,unit
from weave_motion import serialize,GLB
import json,sys,hashlib
import numpy as np

HANDS={'SnowWidow':(.63,.68),'OchreHand':(1.53,.57),'CypressMan':(.74,.68),
       'IronOrchid':(1.13,1.09),'JackalHelm':(1.19,1.15),'NightWarden':(1.16,1.24),'EbonBlade':(.58,.77),
       'PlumSlipper':(.49,.68),
       'AmberPerfume':(1.05,1.64),
       'WispSwallow':(.44,.49),
       'PoolReed':(.86,.88),
       'CinnabarBloom':(0.66,0.58),
       'NightPear':(0.53,1.71),
       'LakeMatron':(0.81,0.63),
       'PearlGuest':(0.52,0.64),
       'PearlSinger':(0.63,0.43),
       'BirdDancer':(0.38,0.41),
       'TeaDrummer':(1.73,1.51),
       'OrchidKeeper':(0.75,0.77),
       'CypressMist':(0.56,0.59),
       'RestingJun':(0.5,0.78),
       'TeaBath':(1.08,1.38),
       'NightScholar':(1.15,0.75),
       'IndigoFan':(.41,1.83),'PlumHost':(.48,.62),'HeronLute':(1.02,.89),
       'RubyDancer':(.48,.42),'LotusDancer':(.32,.44),'PearlSongstress':(.57,.61),
       'SaffronPour':(1.09,1.89),'JadeTea':(.68,1.86),'ReedPipes':(1.07,1.12)}
def smooth(u):
    u=np.clip(u,0.,1.)
    return u*u*(3.-2.*u)
def shape(r,name,s):
    k='hand_'+s
    sg=(1. if s=='l' else -1.)
    angle=HANDS[name][0 if sg>0 else 1]
    # Retain the thumb, model the crease as a continuous cylinder rather
    # than scaling or shearing the fingertips.
    sign=np.array([sg,1.,1.])
    p=(r.v-r.P[k])*sign
    w=r.weight([k])
    length=np.percentile(p[w>.83,0],99.)
    tip=np.median(p[(w>.83)&(p[:,0]>.838*length)],axis=0)
    base=np.median(p[(w>.83)&(p[:,0]>.38*length)&(p[:,0]<.594*length)],axis=0)
    d=unit(tip-base)
    twist=np.cross(d,np.array([0.,1.,0.]))
    zz=unit(twist)
    rot=np.stack([d,np.cross(zz,d),zz],axis=1)
    q=(p-base)@rot
    size=np.linalg.norm(tip-base)
    # Earlier crease and closed grip for handles, later for the silk cue.
    z=np.clip(q[:,2]/.036,-1,1)
    pinch=angle>1.5
    home=.019*size if pinch else .132*size
    l=np.clip(q[:,0]-home,0,size*1.47)
    # The distal fingers curve first. Avoid a discontinuous crease where
    # the four phalanges are joined on the original fitted surface.
    theta=angle*(1.-z*(.087 if pinch else .296))
    radius=np.maximum((size-home)*.821/theta,.0345)
    arc=np.minimum(l/radius,theta)
    extra=l-arc*radius
    x=home+np.sin(arc)*(radius+q[:,1])+np.cos(arc)*extra
    y=np.cos(arc)*(radius+q[:,1])-radius-np.sin(arc)*extra
    result=q.copy()
    result[:,0]=x
    result[:,1]=y
    weight=smooth((w-.42)/.52)*smooth((q[:,0]-home)/.012)
    return ((result-q)@rot.T*sign)*weight[:,None]
def publish(name):
    path=ROOT/'SourceAssets/Characters'/name/'Prepared/Portrait'
    src=path/(name+'.glb')
    r=Rig(name,'Portrait')
    f=r.g
    doc=f.doc
    mesh=doc['meshes'][0]
    # Masked faces are rigid shells and have no expression channels.
    # Add only the two grip targets to those meshes.
    target=mesh.setdefault('extras',{}).setdefault('targetNames',[])
    mesh.setdefault('weights',[])
    mesh['primitives'][0].setdefault('targets',[])
    assert not any(k.startswith('Orchid') for k in target)
    note=json.loads((path/'measurements.json').read_bytes())
    assert note['sha256']==hashlib.sha256(src.read_bytes()).hexdigest()
    data=bytearray(f.binary)
    def put(v):
        a=v.astype('<f4')
        data.extend(bytes((-len(data))%4))
        doc['bufferViews'].append(dict(buffer=0,byteOffset=len(data),byteLength=a.nbytes,target=34962))
        data.extend(a.tobytes())
        doc['accessors'].append(dict(bufferView=len(doc['bufferViews'])-1,componentType=5126,count=len(v),
                                type='VEC3',min=a.min(0).tolist(),max=a.max(0).tolist()))
        return len(doc['accessors'])-1
    def normals(p):
        v=p[r.tri]
        u=np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0])
        out=np.zeros_like(p)
        for i in r.tri.T:np.add.at(out,i,u)
        return u,unit(out)
    base,first=normals(r.v)
    for side in 'lr':
        change=shape(r,name,side)
        after,later=normals(r.v+change)
        ratio=mag(after)/np.maximum(mag(base),1e-14)
        collapse=(ratio<.194)&(mag(base)>.000001)
        dn=unit(r.n+(later-first))-r.n
        dn[mag(change)<.000002]=0.
        if collapse.any():raise ValueError((name,side,collapse.sum()))
        key='Orchid'+side.upper()
        target.append(key)
        mesh['weights'].append(0.)
        mesh['primitives'][0]['targets'].append(dict(POSITION=put(change),NORMAL=put(dn)))
        note['targets'][key]=dict(affected=int((mag(change)>.00002).sum()),reach_mm=float(mag(change).max()*1000.),
                                  curled_radians=HANDS[name][0 if side=='l' else 1],collapsed=int(collapse.sum()))
    note['sha256']=serialize(doc,data,src)
    assert GLB(src).doc['meshes'][0]['extras']['targetNames']==target
    (path/'measurements.json').write_text(json.dumps(note,indent=2))
    return note
if __name__=='__main__':
    for name in sys.argv[1:] or HANDS:
        r=Rig(name,'Portrait')
        for s in 'lr':
            v=r.v+shape(r,name,s)
            a,b=[np.cross(q[r.tri[:,1]]-q[r.tri[:,0]],q[r.tri[:,2]]-q[r.tri[:,0]]) for q in [r.v,v]]
            print(name,s,'collapsed',np.sum((mag(b)<.194*mag(a))&(mag(a)>.000001)),'ratio',np.round(np.percentile(mag(b)/np.maximum(mag(a),1.e-9),[0,99.96]),2))
