"""Fit the children's festival clothes on descendants of our original
Tripo rigs. Each height is in metres. Head and shoulder curves are
independent of the leg length. Keep the face controls and UV seams.
"""
from stride_cut import *
from stride_studio import Studio, Image, ImageDraw
# Physical height, measured mouth, eyes, crown width, hip joint,
# shoulder and the original brow centre. The high buns count towards height.
CUTS={
 'Traveller':(1.173,1.4061,1.4798,1.102,.528,.886,-.014),
 'Musician':(1.092,1.3904,1.4723,1.069,.486,.822,-.017),
 'SilkDyer':(1.298,1.414,1.495,1.049,.627,1.003,-.0071),
 'ReedGirl':(1.343,1.3762,1.4494,1.042,.642,1.036,-.0074),
}
# Neutral offsets in cm of the wrist in the previous proportional cut.
# Calibrated from the edge of the sleeve and narrowest skin cross-section.
# Local coordinates go out along the arm, forwards and up respectively.
WRISTS={
    'Musician': ((1.32,-1.67,.91),(2.81,-2.43,.68)),
    'Traveller':((-.67,-1.41,.03),(.59,-2.32,.32)),
    'SilkDyer': ((.05,-2.40,1.48),(.72,-2.41,1.36)),
    'ReedGirl': ((2.03,-2.10,.96),(2.86,-1.48,.0)),
}
def tailor(name,p,P,h,end):
    # Retain all skeletal pivots so sampled movements and rigid prop
    # sockets still resolve to their authored frames.
    out=p.copy()
    for side,d in SIGN.items():
        root=P['hand_'+side]
        span,front,lift=np.array(WRISTS[name][0 if d>0 else 1])*.01
        local=p-root
        s=local[:,0]*d
        a=smooth(-.128,-.029,s)
        reach=h*(.1015 if h>1.25 else .105)
        shift=np.where(s<span,s-span*np.clip((s+.128)/(span+.128),0.,1.),(s-span)*reach/(end[side]-span))
        out[:,0]+=d*(shift-s)
        out[:,1]-=a*lift
        out[:,2]-=a*front
    return out
# Side-specific distances in cm from each wrist to the last ring of
# exposed skin and the first complete ring of cloth. Applied in the
# wardrobe shader as well as here so dyed cloth ends at the actual seam.
HEMS=json.loads((ROOT/'Design/rolled_cuffs.json').read_text())
def plain_cuffs(name,v,P):
    if name not in HEMS:return v
    out=v.copy()
    for side,d in SIGN.items():
        key='hand_'+side
        wrist=P[key]
        outer=HEMS[name][0 if d>0 else 1]
        t=100.*(wrist[0]-v[:,0])*d
        # Alter the short-sleeved area in its own cross-sectional plane.
        # Keep the centre and surface of every grasp and the pivot of
        # the wrist. Ease the change far enough back into the rolled cuff.
        weight=smooth(0.,1.42,t)*smooth(outer[1]+3.,outer[0]-3.1,t)
        active=weight>0.
        s=t[active]
        index=[0,2,4,6,8,10,12,14,17,20]
        if name=='Traveller':
            y=[.25,.24,.2,.16,.1,.0,-.14,-.22,-.3,-.5] if d>0 else [.0,-.1,-.1,-.1,-.2,-.2,0.,-.1,-.4,-.53]
            z=[-.07,-.39,-.65,-1.1,-1.5,-2.,-2.3,-2.48,-2.6,-2.7]
            swell=np.array([.378,.231])
        else:
            y=[.08,.06,.0,.28,.7,1.1,1.3,1.4,1.47,1.5]
            z=[-.02,-.4,-.7,-1.2,-1.9,-2.5,-2.8,-2.9,-2.91,-2.91]
            swell=np.array([.334,.188])
        centre=np.c_[np.interp(s,index,y),np.interp(s,index,z)]
        pivot=v[active,1:]-wrist[1:]
        goal=(P['lowerarm_'+side]-wrist)[1:]*(s/((wrist[0]-P['lowerarm_'+side][0])*d*100.))[:,None]
        fill=(pivot-.01*centre)*swell*(1.-.34*smooth(6.,13.,s))[:,None]
        align=.53*(goal-.01*centre)
        out[active,1:]+=weight[active,None]*(fill+align)
    return out
def young(r,refit=True):
    name=r.name
    h,mouth,eye,width,hip,shoulder,brow=CUTS[name]
    scale=h/r.h
    wide=h/1.18
    inch=scale*(1.28 if h<1.2 else 1.13)
    top=r.v[:,1].max()
    def shape(points):
        x,y,z=points.T
        # Short lower face, rounder forehead, mouth closer to the eyes.
        # Establish a neck before broadening the cheeks to keep the collar.
        a=x-brow
        chin=mouth-.045
        skull=smooth(mouth-.116,mouth-.015,y)*smooth(.263,.067,abs(a))
        front=smooth(-.048,.018,z)
        E=np.exp(-((y-eye)/.028)**2-((abs(a)-.034)/.039)**2)*front
        lower=np.exp(-((y-(mouth+.021))/.058)**2-(abs(a)/.068)**4)*front
        cheek=np.exp(-((abs(a)-.048)/.041)**2-((y-eye+.053)/.051)**2)*front
        nose=np.exp(-(a/.025)**2-((y-eye+.04)/.049)**2)*front
        jaw=np.exp(-((y-mouth+.024)/.033)**2)*front
        # Shoulder width, torso and sleeves follow separate tailoring curves.
        u=x*scale*(1.+.061*np.exp(-((y-.69)/.27)**2))
        v=np.interp(y,[0.,.109,.473,.839,1.045,1.268,chin,top],
                    [0.,.081*wide,hip*.524,hip,hip+.143*wide,shoulder-.012,shoulder+.034,h])
        w=z*scale
        arm=smooth(.096,.229,np.abs(x))*smooth(.895,1.173,y)
        arm_tip=np.interp(abs(x),[0.,.185,.408,.584,.77,.99],[0.,.122,.291,.455,.559,.689])*wide
        u=lerp(u,np.sign(x)*arm_tip,arm)
        v=lerp(v,shoulder+(y-r.P['upperarm_l'][1])*.66*wide,arm)
        # Level the shoulder slope gently on both sides of the chest.
        nape=smooth(1.03,1.23,y)*smooth(chin,1.225,y)
        v=lerp(v,shoulder+(y-r.P['upperarm_l'][1])*.623*wide,nape*(1.-arm))
        w=.98*w-.010*nape*(1.-arm)*smooth(-.05,.097,z)
        sx=inch*width*(1.+.031*cheek+.112*jaw-.028*lower)
        ux=brow*scale+a*sx+E*(a-np.tanh(a/.011)*.029)*.116
        cheekline=shoulder+.0657
        vy=np.interp(y,[1.17,chin,mouth,eye,eye+.044,top],
                     [shoulder-.119,shoulder+.032,cheekline,cheekline+.061+(h-1.148)*.025,
                      cheekline+.105+(h-1.148)*.035,h])
        vy+=E*(y-eye)*.134+.0004*cheek
        wz=(z+.055)*inch*1.021-.055*scale +.0035*cheek-.0068*nose-.0036*jaw-.0017*lower
        u=lerp(u,ux,skull);v=lerp(v,vy,skull);w=lerp(w,wz,skull)
        return np.stack((u,v,w),axis=1)
    P=dict(zip(r.names,shape(np.stack([r.P[k] for k in r.names]))))
    P['root']=np.zeros(3)
    P['pelvis']=np.array([0.,hip,0.])
    P['spine_01']=np.array([.0,hip+.065*wide,-.008])
    P['spine_02']=np.array([.0,(hip+shoulder)*.5,-.019])
    P['spine_03']=np.array([.0,shoulder-.094*wide,-.026])
    P['neck_01']=np.array([brow*.24,shoulder+.006,-.025])
    P['Head']=np.array([brow*scale,shoulder+.041,-.032])
    points=shape(r.v)
    for s,d in SIGN.items():
        # Put the ankles into the shoes. Some source ankle origins lie on
        # the floor. Never inherit an axis on the wrong side of the calf.
        boot=points[(points[:,0]*d>.002)&(points[:,1]<.074)]
        mid=(boot.min(0)+boot.max(0))*.5
        mid[0]=d*max(.028,d*mid[0])
        P['thigh_'+s]=np.array([d*.062*wide,hip,.0])
        P['calf_'+s]=np.array([d*.03*wide+mid[0]*.47,(hip+.058)*.5,mid[2]+.013])
        P['foot_'+s]=np.array([mid[0],.059*wide,mid[2]-.025])
        P['ball_'+s]=np.array([mid[0]+d*.004,.0261*wide,mid[2]+.048])
        P['clavicle_'+s]=P['neck_01']
        for k,p in [('upperarm',.119),('lowerarm',.294),('hand',.455)]:
            key=k+'_'+s
            P[key][0]=d*p*wide
        P['upperarm_'+s][1]=shoulder
    tip={k:np.max(d*(points[:,0]-P['hand_'+k][0])) for k,d in SIGN.items()}
    def finish(v):
        base=tailor(name,shape(v),P,h,tip)
        return plain_cuffs(name,base,P) if refit else base
    return finish(r.v),finish,P
def fit(name):
    face=Rig(name,'Mien')
    v,warp,joints=young(face)
    step=.0001
    jac=np.stack([(warp(face.v+d)-warp(face.v-d))/(2.*step) for d in step*np.eye(3)],2)
    det=np.linalg.det(jac)
    if det.min()<.023:raise ValueError((name,'folding cut',det.min(),face.v[det.argmin()]))
    dest=CAST/name/'Prepared'/'Small'
    dest.mkdir(exist_ok=True)
    # Rebuild the inverse binds and transfer all nine facial shape deltas.
    # Blend about the real wrist rather than pivoting half the sleeve.
    weights=np.stack([face.weight([k]) for k in face.names],axis=1)
    for side,d in SIGN.items():
        key='hand_'+side
        hand,arm=face.id[key],face.id['lowerarm_'+side]
        pair=weights[:,hand]+weights[:,arm]
        blend=smooth(-.027,.021,d*(v[:,0]-joints[key][0]))
        weights[:,hand]=pair*blend
        weights[:,arm]=pair-weights[:,hand]
    anchors,skin=dense4(face,weights)
    doc,buf=fit_skin(face,v,joints,anchors,skin,warp)
    # An adult jaw or bridge at full displacement makes a child's
    # chin pointed and pinches the eyelid against the cheek at rest.
    # Scale only identity targets. Keep blink, speech and brow travel.
    gain=dict(Mandible=.53,Malar=.67,Bridge=.61,Forehead=.72)
    mesh=doc['meshes'][0]
    for field,target in zip(mesh['extras']['targetNames'],mesh['primitives'][0]['targets']):
        if field not in gain:continue
        for kind,index in target.items():
            assert kind in ('POSITION','NORMAL')
            view=doc['bufferViews'][doc['accessors'][index]['bufferView']]
            offset=view.get('byteOffset',0)+doc['accessors'][index].get('byteOffset',0)
            assert view.get('byteStride',12)==12
            values=np.frombuffer(buf,offset=offset,count=len(v)*3,dtype='<f4')
            values*=gain[field]
            for bound in ('min','max'):
                if bound in doc['accessors'][index]:
                    doc['accessors'][index][bound]=(getattr(values.reshape(-1,3),bound)(axis=0)).tolist()
            del values
    h=serialize(doc,buf,dest/(name+'.glb'))
    r=Rig(name,'Small')
    assert max(mag(r.P[k]-joints[k]) for k in joints)<1e-4
    info=dict(sha256=h,source='Mien',source_sha256=hashlib.sha256((dest.parent/'Mien'/(name+'.glb')).read_bytes()).hexdigest(),
        base=name,identity_travel=gain,min_determinant=round(float(det.min()),6),requested_height_m=CUTS[name][0],height_m=r.h,lengths_cm={k:round(mag(j)*100,4) for k,j in r.delta.items()},
        changes='New head, cheeks, jaw, brow and forehead. New trunk and limb proportions, collar and ankle centres. Original Tripo bone hierarchy and UVs. Calibrated wrist centres, narrower cuffs and forearm weights.'+(' Matched short sleeves to measured skin edges and reshaped forearm sections.' if name in HEMS else ''),
        targets=doc['meshes'][0]['extras']['targetNames'])
    (dest/'fit.json').write_text(json.dumps(info,indent=2))
    print(name,len(v),round(r.h,4),h[:12])
    return r
def gallery(tag):
    h=339
    out=Image.new('RGB',(4*h,4*h))
    for i,name in enumerate(CUTS):
        r=fit(name)
        old=Rig(name)
        r.g=old.g
        studio=Studio(r,h,h)
        for j,angle in enumerate([0,72,0,30]):
            if j<2:
                plate=studio.render(angle=angle,joints=(j==1),height=1.50,centre=np.array([0.,.703,0.]))
            else:plate=studio.render(angle=angle,height=.37,centre=np.array([0.,r.P['Head'][1]+.108,0.]))
            out.paste(plate,(j*h,i*h))
        studio.close()
    out.save(CACHE/(tag+'.jpg'),quality=96)
if __name__=='__main__':gallery('Small04')
