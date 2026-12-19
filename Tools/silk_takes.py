"""Rebuild the 60 Hz Unreal evaluation on the unmodified 23-bone bind rig.
Bake world offsets away from the origin. A separate stream carries the UE
procedural garment, never a stand-in control cage or a screen warp.
"""
from silk_archive import *
from stride_replay import replay,UE,turn,at,inv
from types import SimpleNamespace as Note
import sys
BAKE=ROOT/'QA/Stride/Windward'
BAKE.mkdir(exist_ok=True,parents=True)
HAND=['RelaxL','CloseL','MalletL','RelaxR','CloseR','MalletR','PinchR','BlockR','CornerR','CornerL']
B2Z=np.array([[1.,0.,0.],[0.,0.,-1.],[0.,1.,0.]])
def quat(q):
    a=Rot.from_matrix(q).as_quat()
    ties=(a[1:]*a[:-1]).sum(1)<0
    a[1:]*=np.cumprod(np.where(ties,-1,1))[:,None]
    return a
def take(case):
    r,m=replay(case)
    folder=ROOT/'Saved/Checks'/case
    rep=json.loads((folder/'report.json').read_text(encoding='utf-8-sig'))
    assert rep['pass'] and rep['fixed_time_step'] and np.allclose(m.dt[4:],1/60.,atol=1.e-5)
    fields=rep['seam_floats']
    head=fields-5*13*12*3
    assert head in (23,16+len(HAND))
    rows=np.fromfile(folder/'Seams.bin','<f4').reshape(-1,fields)
    hands=np.zeros((len(rows),len(HAND)),np.float32)
    hands[:,:head-16]=rows[:,16:head]
    assert m.n==len(rows)==rep['seam_samples']
    assert np.allclose(rows[:,0],m.frame) and np.allclose(rows[:,1],m.time,atol=.0001)
    assert m.residual.max()<.003
    print(case,m.n,'max hierarchy offset, mm',np.round(1000*m.residual.max(),4),'seams',rows[:,4].sum(),'hands',hands.max(0))
    # Preserve the jump arc at the stone lane, and follow a vertical
    # traveller at the same height when the route spans two storeys.
    start=m.P['root'].copy()
    if case.startswith('stride') and 'Steps' not in case:
        start[:,1]=np.median(m.floor[m.grounded>.5])*.01
    else:
        start[:,1]=m.P['pelvis'][:,1]-.98
    zero=turn(1,np.deg2rad(m.yaw))
    pp=np.einsum('tij,tnj->tni',zero,at(m.P,r.names)-start[:,None])
    qq=zero[:,None]@at(m.Q,r.names)
    attach=rows[:,6:9]@UE.T*.01
    hat=np.einsum('tij,tj->ti',zero,attach-start)
    look=zero@UE@Rot.from_quat(rows[:,9:13]).as_matrix()@np.eye(3)[[0,2,1]]
    scale=rows[:,[13,15,14]].copy()
    raw=rows[:,head:].reshape(m.n,-1,3)@UE.T*.01
    cloth=np.einsum('tij,tnj->tni',zero,raw-start[:,None])
    assert np.isfinite(cloth).all() and np.max(abs(cloth))<5.
    # A fourth take can include the actual floating lamp. Its local
    # Blender coordinates map to UE as (x,-y,z), unlike the courier.
    cup=np.broadcast_to(np.eye(4),(m.n,4,4)).copy()
    lights=np.zeros(m.n,dtype=np.int8)
    wick=np.zeros((m.n,3))
    sources=['Seams.bin','Skeleton.csv','report.json']
    if 'Wish' in case:
        import csv,canal
        sources.extend(['Fleet.csv','Channel.csv'])
        with (folder/'Fleet.csv').open(encoding='utf-8-sig') as f:
            lamps={int(v['frame']):v for v in csv.DictReader(f) if v['mesh']=='PinwheelLamp'}
        ch=np.genfromtxt(folder/'Channel.csv',delimiter=',',names=True)
        assert np.array_equal(ch['frame'],m.frame)
        hold=(ch['wish']==0)&(ch['reach']>.984)
        assert hold.sum()>22
        for j,frame in enumerate(m.frame):
            b=lamps.get(int(frame))
            if not b:continue
            read=lambda k:np.array([float(b[w]) for w in k.split()])
            pos=read('x y z')*.01
            basis=np.array(canal.basis(*read('yaw pitch roll')))
            assert np.allclose(read('sx sy sz'),1.)
            cup[j,:3,3]=B2Z@zero[j]@(UE@pos-start[j])
            cup[j,:3,:3]=B2Z@zero[j]@UE@basis.T@np.diag([1.,-1.,1.])
            grip=pos+np.array([-.241,0.,.124])@basis
            wick[j]=B2Z@zero[j]@(UE@grip-start[j])
            assert np.linalg.det(cup[j,:3,:3])>.9999
            lights[j]=2 if hold[j] else 1
        assert (lights[hold]==2).all()
        assert np.max(np.linalg.norm(pp[hold,r.names.index('hand_r')]@B2Z.T-wick[hold],axis=1))<.255
        print(case,'in frame',int((lights>0).sum()),'holding',int(hold.sum()))
    return r,dict(case=case,hashes={k:sha(folder/k) for k in sources},
                  seconds=rep['seconds'],frames=m.n),dict(P=pp,Q=qq,hat=hat,look=look,cup=cup,lights=lights,wick=wick,
                  scale=scale,hands=hands,visible=rows[:,3:6],cloth=cloth,
                  pose=m.labels,source=m.frame,speed=m.speed,clock=m.time)
class Loom(Stitch):
    def __init__(self):
        file=OUT/'Windward.glb'
        self.sources={}
        g=self.read(file)
        self.doc=d=copy.deepcopy(g.doc)
        self.blob=bytearray(g.binary)
        self.index={o['name']:j for j,o in enumerate(d['nodes'])}
        cap=d['nodes'][self.index['RainHat']]
        del cap['skin']
        # Replace the head-bound travelling hat with the same mesh in
        # pivot space. Its actual world transform includes the back socket.
        fresh=self.read(ROOT/'SourceAssets/Architecture/SM_RainHat.glb')
        prims=d['meshes'][cap['mesh']]['primitives']
        for old,new in zip(prims,fresh.doc['meshes'][0]['primitives']):
            for k in ('POSITION','NORMAL'):
                x=fresh.accessor(new['attributes'][k])
                old['attributes'][k]=self.put(x,'VEC3',bounds=k=='POSITION')
            del old['attributes']['JOINTS_0'],old['attributes']['WEIGHTS_0']
    def add_take(self,r,data):
        d=self.doc
        take=dict(name='Playback',channels=[],samplers=[])
        ticks=self.put(np.arange(len(data['P']))/60.,'SCALAR',5126,None,True)
        def channel(node,key,track):
            fmt={'rotation':'VEC4','weights':'SCALAR','translation':'VEC3','scale':'VEC3'}[key]
            o=self.put(track,fmt,5126,None)
            take['channels'].append(dict(sampler=len(take['samplers']),target=dict(node=self.index[node],path=key)))
            take['samplers'].append(dict(input=ticks,output=o,interpolation='LINEAR'))
        for i,k in enumerate(r.names):
            p,q=data['P'][:,i],data['Q'][:,i]
            if r.par[k]:
                par=r.id[r.par[k]]
                pi=inv(data['Q'][:,par])
                p=np.einsum('tij,tj->ti',pi,p-data['P'][:,par])
                q=pi@q
            channel(k,'rotation',quat(q))
            if np.max(np.abs(p-r.delta[k]))>2.e-5:channel(k,'translation',p)
        channel('RainHat','translation',data['hat'])
        channel('RainHat','rotation',quat(data['look']))
        channel('RainHat','scale',data['scale'])
        weights=np.zeros((len(data['P']),len(d['meshes'][0]['extras']['targetNames'])))
        for k,v in zip(HAND,data['hands'].T):
            weights[:,d['meshes'][0]['extras']['targetNames'].index(k)]=v
        channel('FerryRunner','weights',weights.ravel())
        d['animations'].insert(0,take)
        return serialize(d,self.blob,BAKE/'Takes.glb')
def bake(listing):
    records=[]
    values=[]
    cursor=1
    for key in listing:
        r,row,d=take(key)
        row.update(first=cursor,last=cursor+row['frames']-1)
        cursor+=row['frames']
        records.append(row)
        values.append(d)
    x={k:np.concatenate([e[k] for e in values]) for k in values[0]}
    task=Loom()
    glb=task.add_take(r,x)
    out=BAKE/'Seams.npz'
    np.savez_compressed(out,xyz=(x['cloth']@B2Z.T).astype('<f4'),bones=(x['P']@B2Z.T).astype('<f4'),
        cup=x['cup'],lights=x['lights'],wick=x['wick'],names=r.names,visible=x['visible'],hands=x['hands'],source=x['source'],pose=x['pose'],speed=x['speed'],clock=x['clock'])
    (BAKE/'Samples.json').write_text(json.dumps(dict(sources=task.sources,captures=records,keys=HAND,
        archive=glb,cloth=sha(out),fps=60,rows=len(x['P'])),indent=2),encoding='utf8')
    print('Baked',len(x['P']),glb)
if __name__=='__main__':
    bake(sys.argv[1:] or ['strideSideLoom01','cragRoofDelayLoom01','eddyEastFleetLoom01'])
