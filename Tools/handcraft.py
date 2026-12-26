"""Inspect and prepare original grip morphs on the Tripo-derived rigs."""
from kite_motion import *
from PIL import Image, ImageDraw
from pathlib import Path
import sys
NAMES=['Woodworker','SilkDyer','Matron','Embroiderer','FerryRunner']
def data(name,side,reference='r01'):
    sk=Skin(name,reference,'Rest',(0.,0.,0.),(1.,1.,1.),0.)
    prim=sk.doc['meshes'][0]['primitives'][0]
    a=prim['attributes']
    v,j,w=[sk.g.accessor(a[k]) for k in ['POSITION','JOINTS_0','WEIGHTS_0']]
    ids=sk.doc['skins'][0]['joints']
    h=sk.ids['hand_'+side]
    i=ids.index(h)
    t=sk.g.accessor(prim['indices']).reshape(-1,3).astype(int)
    active=np.sum((j==i)*w,axis=1)
    frame0=sk.rest[h,:3,3]
    sign=1 if side=='l' else -1
    xyz=(v-frame0)*np.array([sign,1,1])*100
    return sk,prim,h,v,xyz,t,active

def preview(stem,adapt=False):
    w,h=244,164
    canvas=Image.new('RGB',(4*w,len(NAMES)*h),'#172028')
    painter=ImageDraw.Draw(canvas)
    for row,name in enumerate(NAMES):
        for k,side in enumerate('rl'):
            _,_,_,_,xyz,tri,amt=data(name,side)
            if adapt:xyz=shape(name,side,xyz,amt)
            f=tri[(amt[tri].max(1)>.165)&(xyz[tri,0].min(1)>1.)]
            N=np.cross(xyz[f[:,1]]-xyz[f[:,0]],xyz[f[:,2]]-xyz[f[:,0]])
            N=N/np.maximum(.00001,np.linalg.norm(N,axis=1,keepdims=True))
            for i,d in enumerate((2,1)):
                x=w*(k*2+i)
                y=h*row
                X=x+9+11*xyz[:,0];Y=y+89-11*xyz[:,d]
                indices=np.argsort(xyz[f,3-d].mean(1))
                for j in indices:
                    rgb=int(75+165*abs(N[j]@np.array([.36,.81,.45])))
                    pt=[(X[q],Y[q]) for q in f[j]]
                    painter.polygon(pt,fill=(rgb,rgb,int(rgb*.93)))
                painter.text((x+7,y+3),name+' '+side+' X/'+'YZ'[d-1],'#7ecdd6')
                if i==1 and adapt:
                    cx=x+9+11*9.8;cy=y+89-11*(.5 if side=='l' else .9)
                    painter.ellipse((cx-17,cy-17,cx+17,cy+17),'#96591e','#eed6b0')
                for q in [0,5,10,15,20]:
                    painter.line((x+9+11*q,y+143,x+9+11*q,y+149),fill='#fcaf61')
                painter.line((x+9,y+146,x+w-11,y+146),fill='#cc9b67')
    canvas.save(ROOT/'QA'/(stem+'.png'))

# Table measured in cm in each bind-local frame. Angles compensate for
# the substantial pronation that the generator left in some rest meshes.
BASIS={
 'Baker':[(3,1.38,-3.52,-.139,.252,93),(2,1.83,.55,-.17,.231,92)],
 'InkMaster':[(3,.25,-1.19,-.056,.053,-6),(2,-.04,.168,-.043,-.15,-5)],
 'Hauler':[(3,.42,-5.8,-.064,.457,2),(2,.34,-1.864,-.064,.221,3)],
 'Fisher':[(3,.48,-1.52,-.031,.182,-1),(2,.71,.26,-.06,.064,2)],
 'Herbalist':[(3,.16,-2.64,.187,.109,29),(2,1.27,-3.76,.174,.142,30)],
 'Potter':[(3,1.1,-2.8,-.16,.484,65),(2,1.55,-.214,-.267,.461,73)],
 'Musician':[(3,.68,-2.8,-.032,-.105,4),(2,-.32,-1.97,.053,-.111,3)],
 'Hostess':[(3,-.54,-5.5,.024,.205,-12),(2,-.471,-2.24,.185,-.146,-9)],
 'Traveller':[(3,-.147,-2.31,.019,-.024,-9),(2,-.81,-.91,.089,-.087,-8)],
 'Merchant':[(3,-.74,-2.75,-.056,.199,25),(2,-1.6,-3.03,-.191,.283,26)],
 'Runner':[(3,2.,-1.92,-.042,.549,-8),(2,.536,.174,.057,-.174,15)],
 'Woodworker':[(4,2.,-3.,-.082,.457,60),(2,1.3,-2.9,-.058,.464,62)],
 'SilkDyer':[(4,2.,-2.9,.014,-.026,6),(2,2.,-3.5,.004,-.021,5)],
 'Matron':[(4,1.91,-1.64,-.119,.196,68),(2,2.061,-2.404,-.04,.181,68)],
 'Embroiderer':[(4,1.746,-1.19,-.082,.173,130),(2,2.356,-1.585,-.156,.144,125)],
 'FerryRunner':[(4,1.89,-2.9,.095,.016,5),(2,1.189,-2.018,.001,.01,6)]}
def flat(name,side,xyz):
    xx,y,z,s,t,angle=BASIS[name][side=='l']
    axis=unit(np.array([1,s,t]))
    sideaxis=lx(-angle)@Z
    up=unit(np.cross(sideaxis,axis))
    basis=np.stack([axis,up,np.cross(axis,up)])
    return (xyz-np.array([xx,y,z]))@basis.T+np.array([3,0.,0.])
def shape(name,side,xyz,amt):
    x,y,z=flat(name,side,xyz).T
    ramp=lambda q:(lambda v:v*v*(3-2*v))(np.clip(q,0,1))
    length=x[amt>.5].max()
    u=(x-1.)/(length-1.)
    bind=.5 if side=='l' else .9
    y0,z0,depth,width,thumb= {
       'Herbalist':(.81,.21,1.11,1.076,.649),
       'Potter':(.568,.821,1.09,1.09,.636),
       'Musician':(.727,-.21,1.,1.,.67),
       'InkMaster':(.491,-.125,1.16,1.211,.64),
       'Baker':(.86,.14,1.13,1.265,.64),
       'Hauler':(.727,-.38,1.194,1.236,.658),
       'Fisher':(.926,.07,1.112,1.073,.642),
       'Hostess':(.932,-.31,1.06,.985,.618),
       'Traveller':(.864,.045,1.,1.,.679),
       'Merchant':(.76,-.167,1.087,1.225,.676),
       'Runner':(.687,.613,1.06,1.061,.65),
       'Woodworker':(.42,1.05,1.21,1.16,.697),
       'SilkDyer':(.79,.06,1.,1.,.68),
       'Matron':(.69,-.6,1.,.94,.65),
       'Embroiderer':(1.11,-.42,1.,.81,.57),
       'FerryRunner':(1.18,-.33,1.05,1.14,.64)
    }[name]
    taper=ramp((u-.61)/.35)
    dy=(y-y0+taper*((1.38 if name=='Woodworker' else 1.19) if name!='SilkDyer' else .61))/depth
    dz=(z-z0)/width
    oppose=ramp((.5*dz-dy-2.35+(.41 if name=='Embroiderer' else 0))/1.41)*ramp((dz-.47)/1.27)
    # Approximate the three linked phalanges by a single rolled surface.
    # Palm is tangent to the bar. Fingers turn under and the thumb opposes
    # them from the other side, towards the base of the first finger.
    phi=np.clip((u-.441)*6.31,.0,3.72)
    R=np.maximum(1.74,2.86+.828*dy)
    X=9.8+np.minimum(0.,(u-.441)*17.43)+R*np.sin(phi)
    Y=R*np.cos(phi)
    Z=.98*dz+.119*np.sin(phi)
    a=ramp((u-.089)/(thumb-.089))
    r=np.maximum(1.73,3.5-(dy+.8+3.67*a)*.71)
    th=-.5-2.261*a
    oX=9.8+r*np.sin(th)-np.maximum(.0,.221-u)*18.
    oY=r*np.cos(th)
    oZ=dz*(1.-.57*a)+.95*a
    oppose*=1.-ramp((u-thumb+.003)/.061)
    # Support the web of the thumb against the upper side of the bar.
    theta=lerp(np.arctan2(X-9.8,Y)+np.where(phi>np.pi,np.pi*2.,0.),th,oppose)
    dist=lerp(np.hypot(X-9.8,Y),np.hypot(oX-9.8,oY),oppose)
    if name=='Embroiderer':dist+=.167
    changed=np.stack([9.8+dist*np.sin(theta),bind+dist*np.cos(theta),lerp(Z,oZ,oppose)-1.2]).T
    alpha=ramp((u+.03)/.311)*ramp((amt-.12)/.65)*ramp((xyz[:,0]+.68)/3.1)
    return lerp(xyz,changed,alpha[:,None])
if __name__=='__main__':preview('HandsBent',True)

def normals(verts,faces,old,v0,active):
    # Area-weight the new face normals and weld split UVs across the
    # fingers only. Keep the source split normals on the robe and face.
    v=verts[faces]
    n=np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0])
    ids=np.unique(np.round(v0,6),axis=0,return_inverse=True)[1].ravel()
    a=np.zeros_like(verts)
    for tri in faces.T:np.add.at(a,ids[tri],n)
    b=a[ids]
    length=np.linalg.norm(b,axis=1,keepdims=True)
    return np.where((length>1e-11)&active[:,None],b/np.maximum(length,1.e-11),old)
def generate(name,revision='Grip01',baked=False,sides='lr',reference='r01'):
    sk,prim,_,base,_,faces,amt=data(name,'l',reference)
    a=prim['attributes']
    normal=sk.g.accessor(a['NORMAL'])
    weights=sk.g.accessor(a['WEIGHTS_0']).astype(float)
    joints=sk.g.accessor(a['JOINTS_0'])
    mesh=sk.doc['meshes'][0]
    def put(pos):
        i=sk.put(pos,'VEC3')
        sk.doc['accessors'][i].update(min=pos.min(axis=0).astype(float).tolist(),max=pos.max(axis=0).astype(float).tolist())
        return i
    tags=[];offsets=[]
    report={}
    for side in sides:
        _,_,index,_,xyz,_,amt=data(name,side,reference)
        posed=shape(name,side,xyz,amt)
        if revision=='DrumGrip':
            # A diagonal, overhand grip. Curl the four fingers around the
            # handle first, then turn the knuckles in the palm. Leave the
            # wrist seam undisturbed and preserve the finger/handle radii.
            assert baked and name=='Fisher'
            flatx=flat(name,side,xyz)[:,0]
            s=np.clip((flatx-.67)/5.164,0.,1.)*np.clip((amt-.16)/.62,0.,1.)
            slope=np.deg2rad(-48.)*s*s*(3.-2.*s)
            x=posed[:,0]-9.8
            z=posed[:,2]+1.2
            posed[:,0]=9.8+x*np.cos(slope)-z*np.sin(slope)
            posed[:,2]=-1.2+z*np.cos(slope)+x*np.sin(slope)
        delta=(posed-xyz)*np.array([1. if side=='l' else -1.,1.,1.])*.01
        active=np.linalg.norm(delta,axis=1)>1.e-6
        assert 110<active.sum()<(.06*len(active) if reference=='Willow' else 1500)
        # Eliminate the small residual lower-arm weights at the fingertips.
        # Otherwise a bent wrist can displace the contacts by over 1 cm.
        q=np.clip((flat(name,side,xyz)[:,0]-2.5)/5.3,.0,1.)
        fade=(q*q*(3.-2.*q))*np.clip((amt-.45)/.33,0.,1.)
        joint=sk.doc['skins'][0]['joints'].index(index)
        w=joints==joint
        weights=lerp(weights,w.astype(float)/np.maximum(1,w.sum(1)[:,None]),fade[:,None])
        if baked:offsets.append(delta)
        else:
            new_normal=normals(base+delta,faces,normal,base,active)
            prim.setdefault('targets',[]).append({'POSITION':put(delta),'NORMAL':sk.put(new_normal-normal,'VEC3')})
            tags.append('Grip'+side.upper())
        dist=np.linalg.norm(posed[:,:2]-np.array([9.8,.5 if side=='l' else .9]),axis=1)
        if revision=='DrumGrip':
            stem=np.deg2rad(48.)
            axis=np.array([np.sin(stem),0.,np.cos(stem)])
            q=posed-[9.8,.5 if side=='l' else .9,-1.2]
            dist=np.linalg.norm(q-np.outer(q@axis,axis),axis=1)
            dist[(q@axis)<-7.5]=np.inf
        report[side]=dict(vertices=int(active.sum()),grip_radius_cm=round(float(dist[active].min()),3),
                          maximum_cm=round(float(np.linalg.norm(delta,axis=1).max()*100.),3))
    a['WEIGHTS_0']=sk.put(weights/np.maximum(1.e-5,weights.sum(axis=1,keepdims=True)),'VEC4')
    if baked:
        final=base+sum(offsets)
        a['POSITION']=put(final)
        a['NORMAL']=sk.put(normals(final,faces,normal,base,np.linalg.norm(final-base,axis=1)>1.e-6),'VEC3')
    else:
        mesh['weights']=[0.]*len(tags)
        mesh.setdefault('extras',{})['targetNames']=tags
    # The importer reuses the previously generated skin material in UE.
    for k in ['animations','images','textures','samplers']:sk.doc.pop(k,None)
    sk.doc['materials']=[dict(name='PreparedLinen')]
    dest=sk.here/revision;dest.mkdir(exist_ok=True,parents=True)
    digest=serialize(sk.doc,sk.buf,dest/(name+'.glb'))
    details=dict(model=name,sha256=digest,input=sk.source.relative_to(ROOT).as_posix(),
             source_sha256=hashlib.sha256(sk.source.read_bytes()).hexdigest(),hands=report,targets=tags)
    print(name,report)
    (dest/'measurements.json').write_text(json.dumps(details,indent=2))
if __name__=='__main__' and '--save' in sys.argv:
    for name in sys.argv[sys.argv.index('--save')+1:]:
        generate(name,baked='--baked' in sys.argv)
