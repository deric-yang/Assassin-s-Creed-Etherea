"""Fit the ferry runner for travel. Different bind pose, same character.
Work from the Tripo source skin, including the facial version. Originals
and all material coordinates are preserved. Output a distinct rig.
"""
from stride_rig import *
def replace(doc,buf,i,x):
    a=doc['accessors'][i]
    view=doc['bufferViews'][a['bufferView']]
    assert len(x)==a['count'] and 'byteStride' not in view
    dtype={5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']]
    x=np.array(x,dtype=dtype)
    start=view.get('byteOffset',0)+a.get('byteOffset',0)
    b=x.tobytes()
    assert len(b)<=view['byteLength']
    buf[start:start+len(b)]=b
    for name,fn in [('min',np.min),('max',np.max)]:
        if name in a:a[name]=fn(x,axis=0).tolist()

def shin_tuck(points):
    # Re-centre each gathered trouser leg around its own knee. The left
    # seam sat 30 mm closer to the other leg. Keep the ankle and skirt.
    x,y,z=points.T
    s=np.where(x>-.009,1.,-1.)
    length=smooth(.16,.378,y)*smooth(.706,.537,y)
    cuff=smooth(.167,.369,y)*smooth(.64,.51,y)
    middle=np.interp(y,[.16,.30,.41,.54,.64,.71],[.156,.146,.128,.111,.101,.102])
    outer=np.interp(y,[.16,.30,.41,.54,.64,.71],[.187,.171,.161,.143,.125,.124])
    centre=np.where(s>0.,middle,-outer)
    target=s*np.interp(y,[.083,.504,.982],[.175,.149,.088])
    leg=x+length*(target-centre-(x-centre)*.225)
    depth=z+cuff*(.011-.114*(z+.059))
    return np.c_[leg,y,depth]

def travel_shape(points,fit=True):
    x,y,z=points.T
    d=np.sign(x);a=abs(x)
    l=smooth(.13,.39,a)*smooth(1.166,1.358,y)
    # The long front panels start below the sash, at 66 cm in this skin.
    # Preserve the boot contact envelope. Slim paired trouser legs about
    # their respective centrelines, and remove the barrel at the waist.
    shin=smooth(.067,.325,y)*smooth(.726,.539,y)
    hem=smooth(.5,.715,y)*smooth(1.526,1.297,y)
    waist=np.exp(-((y-1.027)/.159)**2)
    u=x-(x-d*.151)*.173*shin*smooth(0.,.091,a)
    u=u-x*(.085*hem+.054*waist)
    # Slightly smaller head, preserving mouth and eyelid shapes.
    head=smooth(1.465,1.54,y)*smooth(.188,.125,a)
    u=u-(x-.008)*.045*head
    v=np.interp(y,[0.,.133,.419,.667,.93,1.075,1.419,1.545,1.81],
                    [0.,.146,.471,.735,.981,1.126,1.464,1.582,1.834])
    w=z-.148*shin*(z+.063)-(z+.017)*(.068*hem+.083*waist)
    w=w-(z+.016)*head*.045
    # Lengthen sleeved arm and re-centre the wrist inside its cuff.
    span=np.interp(a,[0.,.148,.23,.414,.482,.636,.718,.846],
                       [0.,.141,.219,.465,.549,.718,.793,.908])
    sleeve_mid=np.interp(a,[.146,.26,.4,.52,.641,.81],[1.425,1.421,1.438,1.47,1.484,1.497])
    axis=np.interp(a,[.153,.24,.32,.51,.66,.849],[-.034,-.052,-.072,-.076,-.061,-.058])
    thin=.179-.103*smooth(.52,.635,a)
    # Account for the 3.0 cm left/right difference in the scan.
    span+=d*.0147*smooth(.576,.813,a)
    u=lerp(u,d*span,l)
    v=lerp(v,1.465+(sleeve_mid-1.422)*.51+(y-sleeve_mid)*(1.-thin),l)
    w=lerp(w,-.03+(axis+.046)*.43+(z-axis)*(1.-thin),l)
    coords=np.c_[u,v,w]
    return shin_tuck(coords) if fit else coords
def normalize_skin(r,pts):
    w=np.stack([r.weight([k]) for k in r.names],axis=1)
    x,y,z=pts.T
    for s,sg in SIGN.items():
        def side(k):return r.id[k+'_'+s]
        # Remap the wrist to the real hinge. The old hand weights extended
        # into the arm guard. Keep hand and finger vertices rigid here.
        fore=side('lowerarm');hand=side('hand')
        pair=w[:,fore]+w[:,hand]
        w[:,hand]=pair*smooth(.67,.762,sg*x)
        w[:,fore]=pair-w[:,hand]
        upper=side('upperarm');pair=w[:,fore]+w[:,upper]
        w[:,fore]=pair*smooth(.377,.575,sg*x)
        w[:,upper]=pair-w[:,fore]
        # The previous ankle was below the heel counter. Keep the outsole
        # on the foot, place the distal joint at the actual ball of the foot.
        calf=side('calf');foot=side('foot');toe=side('ball')
        pair=w[:,calf]+w[:,foot]+w[:,toe]
        w[:,calf]=pair*smooth(.047,.146,y)*(1.-smooth(.0,.141,z))
        w[:,toe]=(pair-w[:,calf])*smooth(-.008,.084,z)*smooth(.136,.07,y)
        w[:,foot]=pair-w[:,calf]-w[:,toe]
        high=side('thigh')
        factor=smooth(.22,.329,y)*smooth(.73,.636,y)
        pair=w[:,high]+w[:,calf]
        w[:,high]=lerp(w[:,high],pair*smooth(.399,.597,y),factor)
        w[:,calf]=pair-w[:,high]
    return dense4(r,w)
def dense4(r,w):
    ix=np.argsort(-w,axis=1)[:,:4]
    weights=np.take_along_axis(w,ix,axis=1)
    weights/=np.sum(weights,axis=1,keepdims=True)
    order=r.g.doc['skins'][0]['joints']
    ids=np.array([order.index(r.node[k]) for k in r.names])
    return ids[ix],weights
def travel_bones():
    P=dict(root=(0,0,0),pelvis=(0,.981,0),spine_01=(.002,1.074,-.006),spine_02=(.004,1.205,-.011),
            spine_03=(.007,1.336,-.018),neck_01=(.008,1.466,-.025),Head=(.01,1.522,-.028))
    for s,d in SIGN.items():
        P['clavicle_'+s]=P['neck_01']
        P['upperarm_'+s]=(.182*d,1.463,-.031)
        P['lowerarm_'+s]=(.471*d,1.475,-.047)
        P['hand_'+s]=(.728*d,1.508,-.041)
        P['thigh_'+s]=(.088*d,.982,0.)
        P['calf_'+s]=(.149*d,.504,-.023)
        P['foot_'+s]=(.175*d,.083,-.069)
        P['ball_'+s]=(.212*d,.037,.049)
    return {k:np.array(v,dtype=float) for k,v in P.items()}

def fit_skin(r,points,bones,j,w,shape):
    doc=deepcopy(r.g.doc);buf=bytearray(r.g.binary)
    attrs=r.prim['attributes']
    doc.pop('animations',None)
    for k in r.names:
        par=r.par[k]
        doc['nodes'][r.node[k]]['translation']=(bones[k]-bones.get(par,0.)).tolist()
    skin=doc['skins'][0]
    invbind=np.tile(np.eye(4),(len(r.names),1,1))
    for i,num in enumerate(skin['joints']):
        invbind[i,3,:3]=-bones[doc['nodes'][num]['name']]
    replace(doc,buf,skin['inverseBindMatrices'],invbind.reshape(len(r.names),16))
    # Cofactor of the space warp for normal transfer. Independent normals
    # on UV islands retain the original artist's smoothing.
    d=.00007
    J=np.stack([(shape(r.v+q*d)-shape(r.v-q*d))/(2*d) for q in np.eye(3)],axis=-1)
    adj=np.cross(np.roll(J,-1,axis=-1),np.roll(J,1,axis=-1),axis=-2)
    N=unit(mul(adj,r.n))
    replace(doc,buf,attrs['POSITION'],points)
    replace(doc,buf,attrs['NORMAL'],N)
    replace(doc,buf,attrs['JOINTS_0'],j)
    replace(doc,buf,attrs['WEIGHTS_0'],w)
    for target in r.prim.get('targets',[]):
        i=target['POSITION'];delta=r.g.accessor(i)
        replace(doc,buf,i,shape(r.v+delta)-points)
        if 'NORMAL' in target:
            ix=target['NORMAL']
            replace(doc,buf,ix,unit(mul(adj,r.n+r.g.accessor(ix)))-N)
    return doc,buf
def cut(variant='r01'):
    r=Rig('FerryRunner',variant)
    v=travel_shape(r.v)
    p=travel_bones()
    # Weighting is defined on the untucked pattern. A smoothed fold above
    # the shin must not shift calf weights onto the animated forefoot.
    j,w=normalize_skin(r,travel_shape(r.v,fit=False))
    doc,buf=fit_skin(r,v,p,j,w,travel_shape)
    dest='Rover' if variant=='r01' else 'Wanderer'
    output=CAST/r.name/'Prepared'/dest
    output.mkdir(exist_ok=True)
    h=serialize(doc,buf,output/(r.name+'.glb'))
    check=Rig(r.name,dest)
    assert abs(check.v-v).max()<1e-5
    assert max(mag(check.P[k]-p[k]) for k in p)<1e-5
    (output/'fit.json').write_text(json.dumps(dict(sha256=h,source=variant,
        source_sha256=hashlib.sha256((output.parent/variant/(r.name+'.glb')).read_bytes()).hexdigest(),
        name=r.name,changes='Tailored rest skin, paired trouser seams around the travelling knee, revised extents and centres of rotation, corrected arm, boot and knee weights',
        shoulder_wrist=sum(mag(check.delta[k]) for k in ['lowerarm_l','hand_l']),height=check.h,
        targets=doc['meshes'][0].get('extras',{}).get('targetNames',[])),indent=2))
    print(dest,len(v),np.round(check.h,3),h[:10])
if __name__=='__main__':
    cut()
    cut('Mien')
