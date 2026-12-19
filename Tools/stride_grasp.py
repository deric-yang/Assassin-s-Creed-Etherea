"""Progressive finger curl on the runner's scanned hands. Carry the
fingertips round an arc through the knuckles and bring in the thumb
separately. The model has no phalange joints. Keep both wrists rigid.
"""
from stride_cut import *
def curve(r,s,firm):
    d=SIGN[s]
    a=r.P['hand_'+s];X,Y,Z=(r.v-a).T*100
    x=X*d
    y=Y+.03 if d==1 else Y-.16
    z=Z+.561
    selected=smooth(.84,3.76,x)*smooth(.17,.81,r.weight(['hand_'+s]))
    length=15.86
    # The little finger folds slightly sooner than the forefinger.
    side=np.clip(z/4.27,-1.,1.)
    base=6.81-.82*side*side+.385*side
    extent=np.maximum(.001,x-base)
    distance=extent*(1.02-.061*side)
    middle=.577-.163*extent-.026*side
    thickness=(y-middle)*(.94 if firm else 1.)
    # Integrate the tangent along the finger, with curvature concentrated
    # at the two interphalangeal joints. Preserve skin thickness.
    def tangent(h):
        if firm:return (.956*smooth(-.06,2.16,h)+1.35*smooth(2.19,4.69,h)+.695*smooth(4.932,7.31,h))+.1
        return (.436*smooth(-.06,2.17,h)+.429*smooth(2.44,4.916,h)+.161*smooth(5.,7.7,h))+.128
    xx=base.copy()
    yy=np.full_like(base,.577)-.026*side
    for i in range(12):
        angle=tangent((i+.5)*distance/12)
        xx+=np.cos(angle)*extent/12
        yy-=np.sin(angle)*extent/12
    turn=tangent(distance)
    xx+=thickness*np.sin(turn)
    yy+=thickness*np.cos(turn)
    zz=z*(1.-(.123 if firm else .058)*smooth(2.,7.5,extent))
    pick=smooth(base-.41,base+.84,x)
    nx=lerp(x,xx,pick);ny=lerp(y,yy,pick);nz=lerp(z,zz,pick)
    thumb=smooth(2.99,4.95,z-.494*y)*smooth(12.52,10.12,x)*smooth(1.06,3.97,x)
    # The thumb turns across the grip, it does not roll with the fingers.
    u=smooth(1.15,9.74,x)
    bend=(1.053 if firm else .436)*u
    height=y+1.39; width=z-3.74
    tx=x-u*(1.69 if firm else .31)
    ty=height*np.cos(bend)-width*np.sin(bend)-1.39-u*(1.89 if firm else .348)
    tz=height*np.sin(bend)+width*np.cos(bend)+3.74-u*(2.93 if firm else .86)
    q=np.stack([d*(lerp(nx,tx,thumb)-x),lerp(ny,ty,thumb)-y,lerp(nz,tz,thumb)-z],axis=1)
    return q*.01*selected[:,None]
def area(p,f):
    t=p[f]
    return np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0])
def normals(p,f):
    N=np.zeros_like(p)
    n=area(p,f)
    for i in range(3):np.add.at(N,f[:,i],n)
    return unit(N)
def add(doc,buf,arr,desc='VEC3',target=34962):
    buf.extend(b'\0'*((-len(buf))%4))
    raw=np.asarray(arr,dtype='<f4').tobytes()
    index=len(doc['bufferViews']);vd=dict(buffer=0,byteOffset=len(buf),byteLength=len(raw))
    if target is not None:vd['target']=target
    doc['bufferViews'].append(vd)
    buf.extend(raw)
    n=len(doc['accessors'])
    row=np.asarray(arr,dtype='<f4').reshape((len(arr),-1))
    doc['accessors'].append(dict(bufferView=index,componentType=5126,count=len(arr),type=desc,
             min=row.min(0).tolist(),max=row.max(0).tolist()))
    return n
def bake():
    r=Rig('FerryRunner','Wanderer')
    doc=deepcopy(r.g.doc);buf=bytearray(r.g.binary)
    mesh=doc['meshes'][0];face=mesh['primitives'][0]
    F=r.tri
    N=normals(r.v,F)
    output=CAST/r.name/'Prepared/Flow'
    output.mkdir(exist_ok=True)
    for s in SIDES:
        from stride_handle import drum,evaluate
        from stride_palm import close_hand,collect
        from press_grip import corner,hold
        for mode in ['Relax','Close','Mallet','Corner']+(['Pinch','Block'] if s=='r' else []):
            key=mode+s.upper()
            if mode=='Mallet':
                v=drum(r,s)
                low,inside=evaluate(r,s,v)
                assert 1.73<inside<1.85
            elif mode=='Close':v=close_hand(r,s)
            elif mode=='Pinch':v,pad=collect(r)
            elif mode=='Corner':
                v,pad,width=corner(r,s)
                assert 1.2<width<2.4
            elif mode=='Block':v=hold(r)
            else:v=curve(r,s,False)
            change=normals(r.v+v,F)-N
            mask=smooth(.000021,.00107,mag(v))
            dn=unit(r.n+change*mask[:,None])-r.n
            attrs=dict(POSITION=add(doc,buf,v),NORMAL=add(doc,buf,dn))
            face['targets'].append(attrs)
            mesh['extras']['targetNames'].append(key)
            mesh['weights'].append(0.)
            use=mag(v)>.001
            print(key,use.sum(),round(mag(v).max()*100.,2))
    h=serialize(doc,buf,output/'Wanderer.glb')
    rec=json.loads((output.parent/'Wanderer/fit.json').read_text())
    rec['sha256']=h;rec['targets']=mesh['extras']['targetNames']
    (output/'body.json').write_text(json.dumps(rec,indent=2))
def study():
    from stride_studio import Studio,Image
    r=Rig('FerryRunner','Rover')
    studio=Studio(r,283,219)
    from stride_palm import close_hand
    out=Image.new('RGB',(3*285,2*221*3),'#121718')
    for n,q in enumerate([None,False,True]):
        p=r.v.copy()
        for s in SIDES:
            if q is not None:p+=close_hand(r,s) if q else curve(r,s,False)
        N=unit(r.n+(normals(p,r.tri)-normals(r.v,r.tri)))
        for l,s in enumerate(SIDES):
            d=SIGN[s];anchor=r.P['hand_'+s]
            for j,ang in enumerate([69,0,-44]):
                im=studio.render(None,0,angle=d*13,pitch=ang,height=.185,centre=anchor+[d*.076,-.011,0.],raw=(p,N))
                out.paste(im,(285*j,(2*n+l)*221))
    studio.close()
    out.save(CACHE/'Grasp.jpg',quality=96)
if __name__=='__main__':study();bake()
