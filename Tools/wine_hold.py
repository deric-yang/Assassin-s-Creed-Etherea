"""Fit the right hand of the Mien character to a goblet stem or silk fan.
The material slots, skeleton, face controls and all unrelated vertices
remain shared or unchanged. Bake once per costume. No live flex solver.
"""
from stride_rig import *
from wine_people import CERAMIC
from handcraft import shape,flat,normals,BASIS
from willow import contact
import hashlib

def relax(r,key):
    # Bend the fingers of the other hand loosely into the palm. Preserve
    # each model's splayed thumb and the shape of the proximal palm.
    weight=r.weight(['hand_l'])
    p=(r.v-r.P['hand_l'])*100.
    pp=flat(key,'l',p)
    f=pp[:,0]
    end=np.percentile(f[weight>.554],99.7)
    rest=end*.528
    amount=.98 if key not in ('Musician','Fisher','Merchant') else .694
    radius=(end-rest)/amount
    y=np.clip(pp[:,1],-3.3,3.3)
    a=np.clip(f-rest,0.,radius*1.122)/radius
    offset=np.c_[(radius+y)*np.sin(a)-radius*a,(radius+y)*(np.cos(a)-1.),np.zeros(len(a))]
    # Reuse the fitted Willow basis to return to mesh space.
    invmap=flat(key,'l',np.eye(3))-flat(key,'l',np.zeros((3,3)))
    change=offset@invmap.T
    return change*(smooth(.48,.849,weight)*.01)[:,None]

def turn_hand(key):
    # The market costumes use Willow T poses. The old street hands have
    # different neutral rotations, even for names that did not change.
    BASIS[key]=contact(key)
    r=Rig(key,'Mien')
    w=r.weight(['hand_r'])
    axes=np.array([-1.,1.,1.])
    xyz=(r.v-r.P['hand_r'])*axes*100.
    curl=shape(key,'r',xyz,w)
    tip=flat(key,'r',xyz)[:,0]
    influence=smooth(.5,5.56,tip)*smooth(.14,.73,w)
    # The stem has radius 1.7 cm. A fan has a bound handle at the palm.
    pivot=np.array([9.8,.9,-1.2])
    grip=curl-pivot
    grip[:,:2]*=1.-.063*influence[:,None]
    # Centre the palm on the clear cylindrical band, between the cup
    # and the spreading foot. Width, heel and metacarpal tilt differ
    # even on bodies that share a rig. Work on the individual surface.
    front=(tip>3.808)&(w>.581)
    zlo,zhi=np.percentile(grip[front,2],[.18,99.86])
    span=min(1.,7.575/(zhi-zlo))
    centre=(zlo+zhi)*.5
    influence=smooth(-1.,4.12,tip)*smooth(.19,.69,w)
    tilted=(grip[:,2]-centre)*span-.46
    grip[:,2]+=influence*(np.clip(tilted,-4.185,3.278)-grip[:,2])
    # Keep a sliver of contact for the palm. A tight bound also prevents
    # projecting through the stem on the thumb side.
    radius=np.maximum(1.e-5,mag(grip[:,:2]))
    grip[:,:2]*=(1.+influence*(np.maximum((1.748+.155*smooth(.61,3.37,abs(grip[:,2]+.461)))/radius,1.)-1.))[:,None]
    # Tilt the cylinder to meet gravity halfway through a raising gesture.
    # The fan follows the hand fully and has no such correction.
    a=(-.166 if key!='Musician' else -.156)*influence
    x=grip[:,0].copy()
    z=grip[:,2].copy()
    grip[:,0]=x*np.cos(a)-z*np.sin(a)
    grip[:,2]=x*np.sin(a)+z*np.cos(a)
    change=(grip+pivot-xyz)*axes*.01+relax(r,key)
    moved=mag(change)>.000001
    v=r.v+change
    n=normals(v,r.tri,r.n,r.v,moved)
    assert np.all(np.isfinite(n)) and 104<moved.sum()<3211
    # Remove residual sleeve influence on the finger pads.
    j=r.j==r.id['hand_r']
    weight=lerp(r.w,j.astype(float)/np.maximum(1,j.sum(axis=1,keepdims=True)),(smooth(2.,6.611,tip)*smooth(.45,.743,w))[:,None])
    weight/=weight.sum(axis=1,keepdims=True)
    doc=deepcopy(r.g.doc)
    buf=bytearray(r.g.binary)
    vals=doc['meshes'][0]['primitives'][0]['attributes']
    for field,data in [('POSITION',v),('NORMAL',n),('WEIGHTS_0',weight)]:
        attr=doc['accessors'][vals[field]]
        assert attr['componentType']==5126 and len(data)==attr['count']
        view=doc['bufferViews'][attr['bufferView']]
        assert not view.get('byteStride') or view['byteStride']==data.shape[1]*4
        pos=view.get('byteOffset',0)+attr.get('byteOffset',0)
        payload=data.astype('<f').tobytes()
        assert len(payload)<=view['byteLength']
        buf[pos:pos+len(payload)]=payload
        if 'min' in attr:attr['min']=data.min(axis=0).tolist()
        if 'max' in attr:attr['max']=data.max(axis=0).tolist()
    root=CAST/key/'Prepared'
    dst=root/'MienStem'
    dst.mkdir(exist_ok=True)
    sha=serialize(doc,buf,dst/(key+'.glb'))
    before=json.loads((root/'Mien'/'measurements.json').read_text())
    radius=mag(grip[:,:2])
    record=dict(sha256=sha,source='Mien',source_sha256=before['sha256'],
        model=key,targets=sorted(before['targets']),vertices=int(moved.sum()),
        stem_mm=round(float(radius[front].min())*10.,2),
        grip_low_mm=round(float(zlo)*10.,3),grip_high_mm=round(float(zhi)*10.,3),
        height_scale=round(float(span),5))
    (dst/'measurements.json').write_text(json.dumps(record,indent=1))
    saved=Rig(key,'MienStem')
    assert np.max(np.abs(saved.v-v))<.000002
    print(key,record['vertices'],record['stem_mm'],flush=True)
    return record
if __name__=='__main__':
    items=[turn_hand(k) for k in CERAMIC]
    (ROOT/'Design/Stem.json').write_bytes((json.dumps(items,indent=1)+'\n').encode())
