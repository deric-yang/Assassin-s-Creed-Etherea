"""Assembly of the Night Heron. A new Tripo biped in the Flow reference frame.

No animation is fitted here. The new bind has to match every existing joint,
including the small nonzero twists in the courier's arms and boot soles.
All fitting parameters in this file are in cm. The interchange unit is m.
"""
from stride_rig import *
from scipy.interpolate import PchipInterpolator
from scipy.sparse import coo_matrix,diags
from scipy.sparse.linalg import spsolve
import weave_motion as wm
from stride_grasp import add,normals
import hashlib

HERO='NightHeron'
FOLDER=CAST/HERO/'Prepared'
OUT=FOLDER/'Tailored'
QA=ROOT/'QA'/HERO

def axis(src,dst,cross=1.):
    """Shortest arc with axial stretch. Do not scale the width with the length."""
    return between(src,dst)@(np.eye(3)*cross+np.outer(unit(src),unit(src))*(mag(dst)/mag(src)-cross))

def armsmooth(v,tri,desired,affine,amount):
    # Solve for positions using an edge differential constraint in the shoulder
    # and cuff. UV seam twins share a single degree of freedom.
    _,ids,invv=np.unique(np.round(v,4),axis=0,return_index=True,return_inverse=True)
    invv=invv.ravel()
    a,b,c=invv[tri].T
    i,j=np.unique(np.sort(np.vstack([np.c_[a,b],np.c_[b,c],np.c_[c,a]]),axis=1),axis=0).T
    use=(amount[ids[i]]+amount[ids[j]])>.000001
    use&=i!=j
    i=i[use];j=j[use]
    orig=v[ids]
    edge=orig[j]-orig[i]
    to=desired[ids].copy()
    grad=mul(.5*(affine[ids[i]]+affine[ids[j]]),edge)
    data=grad-(to[j]-to[i])
    norm=np.clip(mag(edge),.18,2.)**-.62
    w=norm**.5
    row=np.arange(len(i))
    d=coo_matrix((np.r_[-w,w],(np.r_[row,row],np.r_[i,j])),shape=(len(i),len(ids))).tocsr()
    strength=.06/np.clip(amount[ids],.00001,1.)
    adjust=spsolve((d.T@d+diags(strength)).tocsc(),d.T@(data*w[:,None]))
    return (to+adjust)[invv]

def tailor(r,flow):
    v=r.v*100
    x,y,z=v.T
    dst={k:p*100 for k,p in flow.P.items()}
    weights=np.zeros((len(v),len(flow.names)))
    def give(bone,a):weights[:,flow.id[bone]]+=a
    # Vertical landmarks measured at the ankle, greave top, patella, rise,
    # waist, shoulder and chin. The original automatic left ankle was at 2.7.
    alt=PchipInterpolator([0,10,28,43,58.55,88,103,117,135,148,157,183.4],
                          [0,9.36,23.6,36.4,50.65,81.1,97.2,112.3,131.5,145.7,155.5,183.4])
    target_y=alt(y)
    side=x+.34+smooth(98,140,y)*.82
    tx=side*(1.-.063*smooth(77,116,y)*smooth(163,137,y))
    tz=z+np.interp(y,[0,57,79,104,118,140,157,182],[3.,2.6,2.1,2.86,2.35,3.98,2.65,2.31])
    core=np.c_[tx,target_y,tz]
    # Articulated boot, cut the ball where the sole actually hinges. Match
    # the existing contact polygon without flattening the turned-up toe.
    for s,d in SIGN.items():
        g=side*d
        ankle=dst['foot_'+s];toe=dst['ball_'+s]
        centre=np.array([d*(17.99 if s=='l' else 19.06),0.,-10.86 if s=='l' else -10.2])
        upright=unit(np.array([d*.142,0.,1.]))
        forward=unit((toe-ankle)*[1.,0.,1.])
        foot=between(upright,forward)
        heel=ankle.copy();heel[1]=0
        boot=(v-centre)@foot.T
        boot[:,2]*=.855
        boot[:,0]*=1.01
        boot+=heel
        boot[:,1]=np.maximum(0.,np.minimum(.949*y,target_y+.31))
        # At the patella straighten the shaft into the calibrated knee axis.
        leg=core.copy()
        leg[:,0]+=d*np.interp(y,[25,56,72,90,103],[.1,1.2,1.68,.52,0])
        leg[:,2]+=np.interp(y,[25,47,56,73,90],[0.,1.23,.037,.243,0.])
        leg=lerp(boot,leg,smooth(13.,48.,y)[:,None])
        amount=(g>0.)*smooth(100.,79.,y)*smooth(38.,24.,abs(x))
        core=lerp(core,leg,amount[:,None])
    affine=np.broadcast_to(np.eye(3),(len(v),3,3)).copy()
    arm_sum=np.zeros(len(v))
    tune=np.zeros(len(v))
    desired=core.copy()
    for s,d in SIGN.items():
        shoulder,elbow,wrist,palm=[np.array(k) for k in [
            [d*18.45-1.2,146.,-7.27],[d*30.96-1.09,120.63,-6.76],
            [d*45.34-1.09,101.2,-.70],[d*54.65-1.09,86.35,3.12]]]
        upper,fore,hand=['%s_%s'%(k,s) for k in ('upperarm','lowerarm','hand')]
        a=r.weight([upper,fore,hand])
        arm=smooth(.168,.85,a)*smooth(159.,150.,y)
        sleeve=smooth(-6.65,7.31,(v-elbow)@unit(wrist-shoulder))
        palm_w=smooth(-3.3,3.25,(v-wrist)@unit(palm-elbow))
        upper_w=arm*(1.-sleeve)
        lower_w=arm*sleeve*(1.-palm_w)
        hand_w=arm*sleeve*palm_w
        arm_sum+=arm
        # Longer, lower elbows. Wrist bent a little in the original mesh.
        A=axis(elbow-shoulder,dst[fore]-dst[upper],.975)
        B=axis(wrist-elbow,dst[hand]-dst[fore],.977)
        C=between(palm-wrist,np.array([d,0.,0.]))*.97
        for src,key,mat,w in [(shoulder,upper,A,upper_w),(elbow,fore,B,lower_w),(wrist,hand,C,hand_w)]:
            desired+=w[:,None]*((v-src)@mat.T+dst[key]-core)
            affine+=w[:,None,None]*(mat-np.eye(3))
            give(key,w)
        tune+=smooth(.03,.47,a)*smooth(103.,137.,y)*smooth(159.,154.,y)
    body=1.-arm_sum
    assert body.min()>-1.e-4
    # Keep the girdle with the pelvis, out of the influence of the arms
    # and knee, including the seam down the middle of the short tunic.
    legs=body*smooth(105.3,90.,y)
    for s,d in SIGN.items():
        branch=legs*smooth(-3.6,3.6,side*d)
        h=target_y
        ankle=smooth(4.53,13.46,h)
        knee=smooth(42.,61.,h+.20*(core[:,2]+2.4))
        toe=dst['ball_'+s]
        aim=unit((toe-dst['foot_'+s])*[1.,0.,1.])
        roll=smooth(-4.65,2.91,(core-toe)@aim)
        give('ball_'+s,branch*(1.-ankle)*roll)
        give('foot_'+s,branch*(1.-ankle)*(1.-roll))
        give('calf_'+s,branch*ankle*(1.-knee))
        give('thigh_'+s,branch*knee)
    blouse=body-legs
    skull=smooth(147.4,159.3,y-.069*tz)*(1.-smooth(11.,18.,abs(side)))
    neck=smooth(140.,153.,y)*(1.-smooth(6.,15.,abs(side)))
    give('Head',blouse*skull)
    give('neck_01',blouse*(1.-skull)*neck)
    jacket=blouse*(1.-skull)*(1.-neck)
    clav=smooth(126.,149.,y)*smooth(5.,16.8,abs(side))*.65
    for s,d in SIGN.items():give('clavicle_'+s,jacket*clav*(side*d>0))
    torso=jacket*(1.-clav)
    for k,lo,hi in [('pelvis',95.,112.),('spine_01',109.,123.),('spine_02',121.,140.)]:
        above=smooth(lo,hi,y)
        give(k,torso*(1.-above))
        torso*=above
    give('spine_03',torso)
    assert np.allclose(weights.sum(1),1.)
    chosen=np.argsort(-weights,axis=1)[:,:4]
    w=np.take_along_axis(weights,chosen,axis=1)
    w/=w.sum(axis=1,keepdims=True)
    vv=armsmooth(v,r.tri,desired,affine,tune)*.01
    # Centre both palms in the documented 34 mm handle coordinate frame.
    for s,d in SIGN.items():
        pivot=flow.P['hand_'+s]
        part=(vv-pivot)*100
        a=smooth(-4.1,4.6,part[:,0]*d)
        b=smooth(-7.,12.,part[:,0]*d)
        depth=1.61 if d==1 else 2.49
        part[:,2]-=depth*a
        part[:,1]-=b*(.66 if d==1 else .78)
        part[:,0]*=1.-.06*b
        vv=part*.01+pivot
    N=normals(vv,r.tri)
    # Preserve the original smooth normals at cut UV islands.
    delta=N-unit(mul(affine,normals(r.v,r.tri)))
    NN=unit(unit(mul(affine,r.n))+delta)
    return vv,NN,chosen,w

def save_base():
    QA.mkdir(exist_ok=True,parents=True)
    wm.bake(HERO,183.4,True,'r01',only=['BindOnly'])
    r=Rig(HERO,'r01')
    flow=Rig('FerryRunner','Flow')
    v,n,j,w=tailor(r,flow)
    doc=deepcopy(r.g.doc)
    buf=bytearray(r.g.binary)
    doc.pop('animations',None)
    doc['nodes']=deepcopy(flow.g.doc['nodes'])
    doc['scenes']=deepcopy(flow.g.doc['scenes'])
    doc['skins']=deepcopy(flow.g.doc['skins'])
    skin=doc['skins'][0]
    skin['inverseBindMatrices']=add(doc,buf,flow.g.accessor(skin['inverseBindMatrices']),'MAT4',None)
    for node in doc['nodes']:
        if 'mesh' in node:node['name']=HERO;node.pop('weights',None)
    prim=doc['meshes'][0]['primitives'][0]
    a=prim['attributes']
    # JOINTS are indices in skin.joints, independent of the traversal order.
    indices=np.array([skin['joints'].index(flow.node[k]) for k in flow.names])[j]
    a['POSITION']=add(doc,buf,v)
    a['NORMAL']=add(doc,buf,n)
    a['WEIGHTS_0']=add(doc,buf,w,'VEC4')
    buf.extend(b'\0'*((-len(buf))%4))
    raw=indices.astype('<u2').tobytes()
    a['JOINTS_0']=len(doc['accessors'])
    doc['accessors'].append(dict(bufferView=len(doc['bufferViews']),componentType=5123,count=len(v),type='VEC4'))
    doc['bufferViews'].append(dict(buffer=0,byteOffset=len(buf),byteLength=len(raw),target=34962))
    buf.extend(raw)
    OUT.mkdir(exist_ok=True)
    serialize(doc,buf,OUT/(HERO+'.glb'))
    rr=Rig(HERO,'Tailored')
    assert rr.names==flow.names and np.max(abs(rr.base-flow.base))<1.e-6
    print(len(rr.tri),'triangles',len(rr.names),'joints',round(rr.h*100.,2),'cm')

if __name__=='__main__':save_base()
