"""Fit and animate the generated four-foot Tripo rig. Coordinates are expressed in metres.
Preserve the original horse and donkey meshes unmodified in their raw folders.
"""
from weave_motion import *
from render_motion import scene_at
from check_motion import view
import math,io
from PIL import Image,ImageDraw
from scipy.spatial import cKDTree
from math import sin,cos,pi,acos,atan2,tau
HOME=ROOT/'SourceAssets/Characters'
rig=GLB(HOME/'Chestnut/rig.glb')
rest=np.stack(sample(rig,{},0))
base=rest[:,:3,3]*[-1,1,-1]
# Preserve the full 51-joint tree, adding the two distal hoof joints that the solver omitted.
HIERARCHY={ch:p for p,n in enumerate(rig.doc['nodes']) if p<51 for ch in n.get('children',[])}
HIERARCHY.update({51:13,52:46})
TREE=rig.doc['skins'][0]['joints']+[51,52]
LIMBS=[[16,15,14,13,51],[22,21,20,19,18],[45,44,43,42,41],[49,48,47,46,52]]
names={i:rig.doc['nodes'][i]['name'].split(':')[-1] for i in range(51)}
names[50]='root'
for k,chain in enumerate(LIMBS):
    for j,id in enumerate(chain):names[id]=['fore_R','fore_L','hind_R','hind_L'][k]+'_'+str(j)
def clamp(x,a,b):return max(a,min(b,x))
def Rx(a):return Rot.from_euler('x',a).as_matrix()
def Ry(a):return Rot.from_euler('y',a).as_matrix()
def nearest(dir,target):return math.atan2(target[2]-dir[2],dir[1]-target[1])
def point(angle,r):return np.array([0,-cos(angle)*r,sin(angle)*r])
def solve(points,end,sign,up):
    # Three-link leg bent about the elbow and hock. Keep segment lengths, shift the load over the planted foot.
    ps=points.copy()
    delta=ps[1:4]-ps[:3]
    l=np.linalg.norm(delta[:,1:],axis=1)
    p=ps[0]
    reach=np.linalg.norm((end-p)[1:])
    cap=l[1]+l[2]-.00002
    aim=nearest(p,end)
    low=acos(clamp((l[0]**2+reach**2-cap**2)/(2*l[0]*reach),-1,1))
    angle=aim-sign*(min(1.17,low*(.992-.425*up)) if sign>0 else min(low,.442+.167*up))
    ps[1]=p+point(angle,l[0]);ps[1,0]=points[1,0]
    remaining=np.linalg.norm((end-ps[1])[1:])
    t=acos(clamp((l[1]**2+remaining**2-l[2]**2)/(2*l[1]*remaining),-1,1))
    ps[2]=ps[1]+point(nearest(ps[1],end)+sign*t,l[1]);ps[2,0]=points[2,0]
    ps[3]=end
    return ps
def fit(donkey):
    bind=np.vstack([base[:51].copy(),[-.092,.039,.124],[.1,.039,-.23]])
    bind[50]=0
    if donkey:
        bind[:,0]*=.835
        bind[:,1]*=.853
        bind[:,2]*=.958
        bind[0:6,1]*=1.016
        for i in [32,33,34,35,36,37,38,39]:
            a=(39-i)/7
            bind[i,2]=-.347-.145*a
            bind[i,1]=.461-.304*a
        for k,c in enumerate(LIMBS):
            if k<2:
                bind[c]=np.array([[-.064 if k==0 else .042,h,z] for h,z in [(.419,.194),(.328,.134),(.176,.143),(.061,.14),(.031,.165)]])
            else:bind[c]=np.array([[-.068 if k==2 else .074,h,z] for h,z in [(.415,-.274),(.301,-.207),(.184,-.334),(.063,-.307),(.028,-.277)]])
    return bind
def donkey_weights(points,b):
    # A near-surface transfer of generated rig joints with side, height and rear limits to avoid tail/hoof cross-talk.
    values=np.zeros((len(points),len(b)))
    X,Y,Z=points.T
    body=[i for i in range(32) if i<13 or i>23]+[40,39]
    def draw(ids,weights,softness):
        idx=np.where(weights>.001)[0]
        if not len(idx):return
        ds=np.full((len(idx),len(ids)),1e5)
        for q,j in enumerate(ids):
            children=[c for c in ids if HIERARCHY.get(c)==j]
            for c in children or [j]:
                v=b[c]-b[j];d=points[idx]-b[j]
                t=np.clip((d@v)/max(v@v,.000001),0.,1.)
                ds[:,q]=np.minimum(ds[:,q],np.linalg.norm(d-v*t[:,None],axis=1))
        scores=np.exp(-(ds-ds.min(1)[:,None])/softness)
        values[np.ix_(idx,ids)]+=scores/np.maximum(scores.sum(1)[:,None],.0000001)*weights[idx,None]
    tail_edge=np.interp(Y,[.14,.18,.217,.25,.28,.36,.4,.44],[-.421,-.419,-.408,-.385,-.375,-.377,-.379,-.379])
    tail=((Z<tail_edge)&(Y>.12)).astype(float)*np.clip((.482-Y)/.064,0.,1.)
    draw([39,38,37,36,35,34,33,32],tail,.0215)
    total=tail.copy()
    for k,c in enumerate(LIMBS):
        def smooth(lo,hi,x):
            f=np.clip((x-lo)/(hi-lo),0,1);return f*f*(3-2*f)
        mid=-.012 if k<2 else .0
        edge=np.maximum(.0045,smooth(.235,.36,Y)*.065)
        side=smooth(mid-edge,mid+edge,X)
        if k%2==0:side=1-side
        if k<2:
            zmask=smooth(.036,.103,Z)*(1-smooth(.20,.266,Z))
            zmask=np.where((Y<.21)&(Z>.027)&(Z<.265),1,zmask)
            edge_width=smooth(.02,.108,Z)*(1-smooth(.236,.317,Z))
        else:
            zmask=smooth(.104,.193,-Z)
            edge_width=smooth(.09,.168,-Z)
        shoulder=.414 if k<2 else .409
        frac=1-smooth(.247,shoulder,Y)
        height=smooth(.198,.33,Y)
        midline=1-smooth(.216,.26,Y)*(1-smooth(.0,.048,np.abs(X-mid)))
        val=(1-tail)*frac*side*midline*(zmask*(1-height)+edge_width*height)
        draw(c,val,.0118)
        total+=val
    draw(body,np.clip(1-total,0,1),.025)
    js=np.argsort(-values,axis=1)[:,:4]
    wt=np.take_along_axis(values,js,axis=1)
    assert wt.sum(1).min()>.001
    return js,wt/wt.sum(1)[:,None]
def fit_mesh(name):
    donkey=name=='Miller'
    src=HOME/name/('model.glb' if donkey else 'rig.glb')
    g=GLB(src);doc=copy.deepcopy(g.doc)
    prim=doc['meshes'][0]['primitives'][0]
    attr=prim['attributes']
    vertices=g.accessor(attr['POSITION']).astype(float)
    basis=np.array([[0,0,-1],[0,1,0],[1,0,0.]]) if donkey else np.diag([-1.,1.,-1.])
    vertices=vertices@basis.T
    vertices[:,1]-=vertices[:,1].min()
    binds=fit(donkey)
    if donkey:J,W=donkey_weights(vertices,binds)
    else:
        # Tripo's original horse weights. Blend the two added hooves at the pastern.
        W=g.accessor(attr['WEIGHTS_0']).astype(float)
        J=np.array(g.doc['skins'][0]['joints'])[g.accessor(attr['JOINTS_0']).astype(int)]
        for k in [0,3]:
            child=LIMBS[k][-1];parent=LIMBS[k][-2]
            delta=np.where(J==parent,W,0)*np.clip((.073-vertices[:,1:2])/.042,0,1)
            amt=delta.sum(1)
            change=(amt>.01)
            if not change.any():continue
            W[change]-=delta[change]
            rows=np.where(change)[0];col=W[rows].argmin(1)
            W[rows,col]=amt[rows];J[rows,col]=child
        W/=W.sum(1)[:,None]
    # Reconcile split UV seams before diffusing only along connected surface edges.
    from scipy.sparse import coo_matrix
    xyz,si=np.unique(np.round(vertices,5),axis=0,return_inverse=True)
    si=si.ravel()
    f=si[g.accessor(prim['indices']).reshape(-1,3)]
    edge0=f.reshape(-1);edge1=np.roll(f,1,axis=1).reshape(-1)
    edge=coo_matrix((np.ones(len(edge0)),(edge0,edge1)),shape=(len(xyz),len(xyz))).tocsr()
    edge=edge+edge.T
    d=np.maximum(np.asarray(edge.sum(1)).ravel(),1.)
    wt=np.zeros((len(xyz),len(binds)),dtype=float)
    for col in range(4):np.add.at(wt,(si,J[:,col]),W[:,col])
    wt/=np.maximum(wt.sum(1)[:,None],.000001)
    if not donkey:
        x,y,z=xyz.T
        # The inside of the stirrup moves with the saddle and cannot follow a knee.
        mask=(np.abs(x)>.121)&(z>-.23)&(z<.126)&(y>.321)
        wt[mask]=0;wt[mask,26]=1
        # A side projection overlaps the offside hock and tail. They are separate connected surfaces below the rump.
        from scipy.sparse.csgraph import connected_components
        select=(y<.51)&(z<-.09)
        below=edge.multiply(select[None,:]).multiply(select[:,None]).tocsr()
        below.eliminate_zeros()
        _,labels=connected_components(below,directed=False)
        loose=labels==labels[z.argmin()]
        assert 900<loose.sum()<1400,loose.sum()
        offside=labels==labels[np.argmin(np.linalg.norm(xyz-binds[41],axis=1))]
        bad=offside&(y<.288)
        wt[bad,32:39]=0
        wt[bad]/=np.maximum(wt[bad].sum(1)[:,None],.001)
        near_tail=cKDTree(binds[32:39]).query(xyz[loose],k=1)[1]+32
        wt[loose]=0;wt[loose,near_tail]=1
    # Spine children have the exact same bind-to-pose transform. Preserve the weight budget at the shoulder.
    rigid=[12,17,23,24,25,26,27,29,30,31,39,40]
    wt[:,28]+=wt[:,rigid].sum(1)
    wt[:,rigid]=0
    alpha=.6*np.clip((xyz[:,1:2]-.077)/.121,0,1)
    for _ in range(13):
        wt=wt*(1.-alpha)+alpha*(edge@wt)/d[:,None]
    wt=wt[si]
    J=np.argsort(-wt,axis=1)[:,:4]
    W=np.take_along_axis(wt,J,axis=1)
    W/=W.sum(1)[:,None]
    height=132 if donkey else 176
    scale=height*.01/np.ptp(vertices[:,1])
    return doc,bytearray(g.binary),vertices*scale,binds*scale,J,W,scale,height,basis,g,src
def move(b,donkey,scale,vertices,halt=False):
    # 5.6 s at 60 Hz on all four feet. The posture breathes with the
    # chest, while both the heel and toe of each hoof stay in contact.
    frames=337 if halt else 31
    matrices=np.repeat(np.eye(4)[None,None],frames,axis=0).repeat(len(b),axis=1)
    times=np.linspace(0.,1.,frames)
    per_frame=[]
    feet={}
    for k,c in enumerate(LIMBS):
        xside=vertices[:,0]>-.01 if k%2 else vertices[:,0]<-.01
        front=vertices[:,2]>-.08 if k<2 else vertices[:,2]<-.08
        feet[k]=np.where(xside & front & (vertices[:,1]<.098))[0]
    # Order of ground contacts is left hind, left fore, right hind, right fore.
    lengths=[1.,1.,1.,1.] if not donkey else [.8333]*4
    for frame,t in enumerate(times):
        world=matrices[frame]
        wave=tau*t
        rise=scale*(-.012+.0054*cos(2*wave-.14))
        shift=scale*.0094*sin(wave+.18)
        if halt:
            rise=scale*(-.011+.0036*cos(2*wave-.14)+.0013*sin(wave+.33))
            shift=scale*.0058*sin(wave+.18)
        delta=np.array([shift,rise,0.])
        for j in TREE:
            parent=HIERARCHY.get(j)
            if parent is None:continue
            v=b[j]-b[parent]
            world[j,:3,3]=world[parent,:3,3]+world[parent,:3,:3]@v
            if parent==50:world[j,:3,3]+=delta
            world[j,:3,:3]=world[parent,:3,:3]
            if j in [11,9,6]:
                world[j,:3,:3]=world[j,:3,:3]@Rx(.019*cos(2*wave+.55))@Ry(.009*sin(wave+.3))
                if halt:
                    # Survey the side of the road. Ease away from the bit
                    # before tucking the head back under the rider's hand.
                    world[j,:3,:3]=world[j,:3,:3]@Rx(.021*sin(wave))@Ry(.037*sin(wave+.24))
            if 33<=j<=38:
                swish=.036*cos(wave*2+j*.43)
                if halt:
                    swish+=.118*sin(3.4*wave+j*.54)*sin(.5*wave)**8
                world[j,:3,:3]=world[j,:3,:3]@Rot.from_euler('z',swish).as_matrix()
        ground=[]
        for k,chain in enumerate(LIMBS):
            phase=(t+[.25,.75,.5,.0][k])%1
            contact=.608
            progress=clamp((phase-contact)/(1-contact),0.,1.)
            amount=sin(pi*progress)**1.5
            distance=lengths[k]*((contact*.5-phase)+(3-2*progress)*progress*progress)
            if halt:
                amount=progress=phase=0.
                distance=(.075,-.082,-.059,.071)[k]*scale
            a=b[chain].copy()
            basep=a+delta
            end=a[3].copy()
            target_front=.154 if donkey else .152
            target_back=-.311 if donkey else -.342
            end[2]=scale*(target_front if k<2 else target_back)+distance
            end[1]+=(.091 if donkey else .12)*amount-vertices[feet[k],1].min()+.002
            end[0]+=(-1 if k%2==0 else 1)*.018*amount
            ps=solve(basep,end,1 if k<2 else -1,amount)
            # Keep the height of the hoof in support. Roll off the heel through swing.
            tilt=Rx((-.35 if k<2 else -.24)*amount*cos(progress*pi-.76))
            ps[4]=ps[3]+tilt@(a[4]-a[3])
            for i,j in enumerate(chain):
                world[j,:3,3]=ps[i]
                world[j,:3,:3]=swing(a[i+1]-a[i],ps[i+1]-ps[i]) if i<3 else tilt
            if phase<=contact:ground.append(k)
        per_frame.append(ground)
    return times*(5.6 if halt else 1.),matrices,feet,per_frame
def bake_animal(name,revision='r01',halt=False):
    donkey=name=='Miller'
    d,buf,v,b,J,W,scale,height,basis,g,src=fit_mesh(name)
    def put(arr,shape,bounds=False,integral=False):
        arr=np.asarray(arr,dtype='<f4' if not integral else '<u2')
        assert np.isfinite(arr).all()
        while len(buf)%4:buf.append(0)
        view=len(d['bufferViews'])
        d['bufferViews'].append(dict(buffer=0,byteOffset=len(buf),byteLength=arr.nbytes))
        buf.extend(arr.tobytes());idx=len(d['accessors'])
        ac=dict(bufferView=view,componentType=5126 if not integral else 5123,type=shape,count=len(arr))
        if bounds:ac.update(min=arr.min(0).reshape(-1).tolist(),max=arr.max(0).reshape(-1).tolist())
        d['accessors'].append(ac)
        return idx
    prim=d['meshes'][0]['primitives'][0];a=prim['attributes']
    a['POSITION']=put(v,'VEC3',True)
    a['NORMAL']=put(g.accessor(a['NORMAL'])@basis.T,'VEC3')
    if 'TANGENT' in a:
        tg=g.accessor(a['TANGENT'])
        tg[:,:3]=tg[:,:3]@basis.T
        a['TANGENT']=put(tg,'VEC4')
    a['JOINTS_0']=put(J,'VEC4',integral=True)
    a['WEIGHTS_0']=put(W,'VEC4')
    count=len(b)
    inv=np.repeat(np.eye(4)[None],count,axis=0)
    inv[:,:3,3]=-b
    d['skins']=[dict(name=name+'Rig',skeleton=50,joints=list(range(count)),inverseBindMatrices=put(inv.transpose(0,2,1).reshape(-1,16),'MAT4'))]
    nodes=[]
    for i in range(count):
        L=b[i]-b[HIERARCHY[i]] if i in HIERARCHY else b[i]
        n=dict(name=names[i],translation=L.tolist())
        children=[c for c,p in HIERARCHY.items() if p==i]
        if children:n['children']=children
        nodes.append(n)
    nodes.append(dict(name=name,mesh=0,skin=0))
    d['nodes']=nodes;d['scene']=0;d['scenes']=[dict(nodes=[50,count])]
    d['meshes'][0]['name']=name
    for i,m in enumerate(d['materials']):m['name']=name+'Hide'+str(i)
    for i,im in enumerate(d['images']):im['name']=name+'Surface'+str(i)
    times,world,feet,contacts=move(b,donkey,scale,v,halt)
    motion='AtRest' if halt else 'Walk'
    clip=dict(name=motion,samplers=[],channels=[])
    inp=put(times[:,None],'SCALAR',True)
    for i in TREE:
        P=HIERARCHY.get(i)
        T=world[:,i] if P is None else np.linalg.inv(world[:,P])@world[:,i]
        q=Rot.from_matrix(T[:,:3,:3]).as_quat()
        for f in range(1,len(q)):
            if q[f-1]@q[f]<0:q[f]*=-1
        for typ,ar,kind in [('translation',T[:,:3,3],'VEC3'),('rotation',q,'VEC4')]:
            k=len(clip['samplers'])
            clip['samplers'].append(dict(input=inp,output=put(ar,kind),interpolation='LINEAR'))
            clip['channels'].append(dict(sampler=k,target=dict(node=i,path=typ)))
    d['animations']=[clip]
    folder=HOME/name/'Prepared'/revision
    folder.mkdir(exist_ok=True,parents=True)
    output=folder/(name+'.glb')
    sha=serialize(d,buf,output)
    # Measure skinned vertices at every key, including the seam.
    local=v[:,None,:]-b[J]
    floors=[];stance=[];slides=[];last={}
    for f,mat in enumerate(world):
        vertices=((np.einsum('nkij,nkj->nki',mat[J,:3,:3],local)+mat[J,:3,3])*W[:,:,None]).sum(1)
        floors.append([round(100*float(np.min(vertices[ids,1])),3) for ids in feet.values()])
        for i in contacts[f]:
            stance.append(floors[-1][i])
            point=vertices[feet[i],2].mean()+(0 if halt else 1 if not donkey else .8333)*times[f]
            if last.get(i) and last[i][0]==f-1:slides.append(abs(point-last[i][1])*100)
            last[i]=(f,point)
    qa=dict(hooves_cm=floors,stance_min_cm=min(stance),stance_max_cm=max(stance),max_slide_cm_per_frame=max(slides),
            loop_max_error=float(np.max(abs(world[0]-world[-1]))),min_support=min(map(len,contacts)))
    report=dict(model=name,source=src.name,height_cm=height,joints=count,animations={motion:{'frames':len(times),'duration':times[-1],'seconds':times[-1]}},
                sha256=sha,sha256_raw=hashlib.sha256(src.read_bytes()).hexdigest(),vertices=len(v),triangles=len(g.accessor(prim['indices']))//3,
                rig_source='../Chestnut/rig.glb' if donkey else 'rig.glb',solver=('Rest on four planted feet, neck and tail follow-through' if halt else 'Four beats, analytic leg targets, two new hoof joints'),
                basis=basis.tolist(),measurements=qa)
    (folder/'motion.json').write_text(json.dumps(report,indent=1))
    print(name,'stance cm',min(stance),max(stance),'max slide cm',max(slides),'cycle',qa['loop_max_error'],flush=True)
    target=ROOT/'QA'/name/revision
    target.mkdir(parents=True,exist_ok=True)
    (target/'stance.json').write_text(json.dumps(qa,indent=1))
    assert -.12<min(stance) and max(stance)<.56 and max(slides)<.1,qa
    panel=Image.new('RGB',(1360,682))
    glb=GLB(output)
    for j,t in enumerate([.00,.14,.25,.375,.50,.634,.75,.875]):
        scene=scene_at(glb,clip,t*times[-1])
        part=view(scene,74 if j<4 else -74,[0,height*.00479,0],height*(.01428 if donkey else .01214),340,341)
        ImageDraw.Draw(part).text((8,8),name+' / '+str(t),fill='white')
        panel.paste(part,((j%4)*340,j//4*341))
    panel.save(target/'poses.jpg',quality=94)
if __name__=='__main__':
    if '--halt' in sys.argv:
        bake_animal('Chestnut','Halt',True)
    else:
        for n in ['Chestnut','Miller']:bake_animal(n,sys.argv[1] if len(sys.argv)>1 else 'r01')
