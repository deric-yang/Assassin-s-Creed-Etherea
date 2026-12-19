"""Replay the visible traveller in the recorded space of each passing hull.

Centimetres, right-handed local GLBs converted to Unreal's X,Y,Z. We use
the convex footprint of the waterline and deck as a conservative keep-out
zone. Negative distances warrant a closer look, not proof of a mesh hit.
An independent triangle-distance check is made on samples near this zone.
"""
from stride_touch import *
from scipy.spatial import ConvexHull
import canal,trimesh,igl
from collections import defaultdict

@lru_cache(maxsize=None)
def vessel(name):
    model=trimesh.load(ROOT/'SourceAssets/Architecture'/('SM_'+name+'.glb'),force='mesh')
    v=np.ascontiguousarray(model.vertices[:,[0,2,1]]*100.)
    f=np.ascontiguousarray(model.faces,dtype=np.int64)
    # A long steering oar can be hundreds of cm outside the hull
    # envelope. Give it a separate, narrow broad phase or we can miss a
    # hit when the swimmer is well clear of the transom.
    aft={'WickerBoat':-327.,'FishingDory':-327.,'Barge':-636.,'Tidegrain':-636.,'Ferry':-570.}
    body=(v[:,0]>=aft.get(name,-1e3)) & (v[:,2]<100.)
    vv=v[body]
    if len(vv)<4:vv=v
    eq=ConvexHull(vv[:,:2]).equations
    oar=None
    if name in aft:
        stick=v[v[:,0]<aft[name]]
        oar=(stick.min(0)-[0.,3.,0.],stick.max(0)+[aft[name]-stick[:,0].max()+43.,3.,59.])
    tree=igl.AABB();tree.init(v,f)
    return Note(v=v,f=f,tree=tree,eq=eq,oar=oar,low=vv[:,2].min(),high=vv[:,2].max(),box=(v.min(0),v.max(0)))

def choose(r,full):
    if full:return np.arange(len(r.v))
    # Outer points from each influence group plus a uniform sample.
    ids=[np.arange(0,len(r.v),37)]
    group=r.j[np.arange(len(r.j)),np.argmax(r.w,1)]
    for k in np.unique(group):
        ix=np.flatnonzero(group==k)
        if len(ix)>4:ids.append(ix[ConvexHull(r.v[ix],qhull_options='QJ').vertices])
    return np.unique(np.concatenate(ids))

def clouds(m,rows,full):
    r,target=palms()
    pick=choose(r,full)
    j=r.j[pick];w=r.w[pick]
    v=r.v[pick];deform=target[:,pick]
    q=at(m.Q,r.names);p=at(m.P,r.names)
    label=np.array(r.names)[j[np.arange(len(j)),np.argmax(w,axis=1)]]
    hat=vessel('RainHat').v
    if not full:hat=hat[ConvexHull(hat).vertices]
    label=np.r_[label,np.repeat(['hat'],len(hat))]
    for i in range(0,m.n,8):
        s=slice(i,i+8)
        bind=v+np.einsum('ik,kvj->ivj',rows[s,16:26],deform)
        offsets=bind[:,:,None,:]-r.base[j,:3,3]
        pts=np.sum((mul(q[s,j],offsets)+p[s,j])*w[None,:,:,None],axis=2)@UE*100.
        top=(hat*rows[s,None,13:16])@inv(R.from_quat(rows[s,9:13]).as_matrix())+rows[s,None,6:9]
        for a,b in zip(pts,top):
            yield label,np.vstack((a,b))

def check(case,full=False,near=19.):
    folder=ROOT/'Saved/Checks'/case
    _,m=replay(case)
    report=json.loads((folder/'report.json').read_text(encoding='utf-8-sig'))
    data=np.fromfile(folder/'Seams.bin','<f4').reshape(-1,report['seam_floats'])
    assert len(data)==m.n and data.shape[1]==2366 and np.allclose(data[:,0],m.frame)
    fleet=defaultdict(list)
    with (folder/'Fleet.csv').open(encoding='utf-8-sig') as file:
        for d in csv.DictReader(file):fleet[int(d['frame'])].append(d)
    hits=[];score={}
    for frame,(label,a) in enumerate(clouds(m,data,full)):
        if m.mode[frame] not in (19,20,21) and np.min(a[:,2])>-100:continue
        centre=.5*(a.min(0)+a.max(0))
        for boat in fleet[int(m.frame[frame])]:
            name=boat['mesh'];index=int(boat['i'])
            pt=lambda keys:np.array([float(boat[k]) for k in keys.split()])
            shape=vessel(name)
            shift=pt('x y z');scale=pt('sx sy sz')
            mat=np.array(canal.basis(*pt('yaw pitch roll')))
            u=(centre-shift)@mat.T
            low,high=shape.box
            if np.any((u<low*scale-244.)|(u>high*scale+244.)):continue
            if min(scale)<.027:continue
            v=(a-shift)@mat.T/scale
            eq=shape.eq
            g=(v[:,:2]@eq[:,:2].T+eq[:,2]).max(1)
            gap=np.maximum(g,np.maximum(shape.low-v[:,2],v[:,2]-shape.high))*min(scale)
            if shape.oar is not None:
                lo,hi=shape.oar
                shaft=np.maximum(lo-v,v-hi).max(1)*min(scale)
                gap=np.minimum(gap,shaft)
            i=int(np.argmin(gap));value=float(gap[i])
            if value>76.:continue
            pick=np.flatnonzero(gap<near)
            delta=None
            if len(pick):
                src=np.ascontiguousarray(v[pick])
                d,_,p=shape.tree.squared_distance(shape.v,shape.f,src)
                delta=round(float(mag((src-p)*scale).min()),4)
            row=dict(frame=int(m.frame[frame]),sec=round(float(m.time[frame]),4),id=index,mesh=name,clip=str(m.labels[frame]),
                     joint=str(label[i]),cm=round(value,4),distance=delta,local_x=round(float(v[i,0]),2),local_y=round(float(v[i,1]),2),
                     local_z=round(float(v[i,2]),2))
            hits.append(row)
    if hits:
        with (folder/('BroadsideFull.csv' if full else 'Broadside.csv')).open('w',encoding='utf8',newline='') as f:
            out=csv.DictWriter(f,hits[0].keys());out.writeheader();out.writerows(hits)
    for index,part in sorted({(row['id'],row['mesh']) for row in hits}):
        group=[row for row in hits if row['id']==index and row['mesh']==part]
        low=min(group,key=lambda a:a['cm'])
        exact=[p for p in group if p['distance'] is not None]
        shortest=min([p['distance'] for p in exact],default=None)
        score[str(index)+'_'+part]=dict(closest=low,distance=shortest,warnings=sum(v['cm']<0. for v in group),
             near=sum(v['distance']<.3 for v in exact))
        print(case,index,low['mesh'],low['clip'],low['joint'],low['cm'],'at',low['sec'],'triangles',shortest,'warnings',score[str(index)+'_'+part]['warnings'],'near',score[str(index)+'_'+part]['near'],flush=True)
    out=dict(case=case,frames=m.n,full=full,pass_route=report['pass'],contacts=score)
    (folder/('BroadsideFull.json' if full else 'Broadside.json')).write_text(json.dumps(out,indent=2))
    return out
if __name__=='__main__':
    for key in sys.argv[1:]:
        if not key.startswith('--'):check(key,'--full' in sys.argv)
