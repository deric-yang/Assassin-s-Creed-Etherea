"""Evaluate every vertex of both skins against the bounds of the departure
board and the highest projecting tiles, using UE metres and the sampled pose."""
import watch_motion as move
from watch_motion import *
import mantle_fit as cloth
import shelter

class Bones:
    def __init__(self,a):
        self.j=a.doc['skins'][0]['joints']
        self.rest=a.rest[self.j]
        self.joints=[a.bones[i] for i in self.j]
        attrs=[]
        for g in [GLB(cloth.SRC),GLB(cloth.DEST/'NightPost.glb')]:
            assert g.doc['skins'][0]['joints']==self.j
            for prim in g.doc['meshes'][0]['primitives']:
                attrs.append({k:g.accessor(prim['attributes'][k]) for k in ('POSITION','JOINTS_0','WEIGHTS_0')})
        parts=[]
        size=[len(v['POSITION']) for v in attrs]
        n=sum(size)
        print('skin sizes',size)
        self.parts=np.repeat(np.arange(len(attrs)),size)
        for i in range(len(self.j)):
            shift=0
            ids=[]
            points=[]
            for d in attrs:
                k,w=d['JOINTS_0'],d['WEIGHTS_0']
                j,q=np.nonzero((k==i)&(w>0))
                if len(j):
                    p=(d['POSITION'][j]-self.rest[i,:3,3])@self.rest[i,:3,:3]
                    ids.extend(j+shift)
                    points.append(np.c_[p,np.ones(len(j))]*w[j,q,None])
                shift+=len(k)
            if len(points):parts.append((i,np.array(ids),np.vstack(points)))
        self.partsOf=parts
        self.xyz=np.zeros((n,3))
    def skin(self,a):
        self.xyz.fill(0.)
        for i,ids,p in self.partsOf:
            bone=self.joints[i]
            r=a.axes@a.W[bone]
            b=a.axes@a.P[bone]
            self.xyz[ids]+=p@np.c_[r,b].T
        return self.xyz
def validate():
    a=Skin('FerryRunner','r01','Rest',(0.,0.,0.),(1.,1.,1.),0)
    parts=Bones(a)
    A=np.array(watch.OUT)
    B=np.array(watch.LOW)
    fw=unit((B-A)*[1.,1.,0.])
    side=np.cross(Z,fw)
    length=np.linalg.norm((B-A)[:2])
    U=np.stack([fw,side,Z]).T
    def root(t):
        u=phase(t)
        return lerp(A,B,u)+Z*(raise_roller(t)-4*SAG*u*(1.-u))
    # A conservative upper bound on every point of the sloping rear roof
    # within its real footprint. Includes the end-stops, finials and hips.
    key='Shop1_6'
    idx=json.loads((shelter.KIT/'kit.json').read_text())
    fit,indices=shelter.glb(key,idx[key])
    surf=fit*np.array([-8.25/8.4,-8./8.4,1])+np.array([27.,-26.,0.])
    minx=surf[:,0].min()
    maxx=surf[:,0].max()
    top=surf[:,2].max()
    y0,y1=surf[:,1].min(),surf[:,1].max()
    print('roof AABB',minx,maxx,y0,y1,top)
    # Every triangle whose projection crosses a 10 cm-wide strip
    # contributes all three heights. Overestimates the roof at long faces.
    triangles=surf[indices.reshape(-1,3)]
    lower=triangles[:,:,0].min(axis=1)
    upper=triangles[:,:,0].max(axis=1)
    heights=triangles[:,:,2].max(axis=1)
    scans=np.arange(minx,maxx+.1,.1)
    profile=np.array([max(heights[(lower<=c+.1)&(upper>=c)],default=0.) for c in scans])
    metrics={}
    def put(key,v):
        if len(v)==0:return
        at=np.argmin(v)
        val=float(v[at])
        if not key in metrics or metrics[key][0]>val:metrics[key]=[val,t]
    for i in range(round(30*LIFE)+1):
        t=i/30
        move.pose(t,a)
        if t<.6 or t>5.43:continue
        delta=parts.skin(a)
        world=delta@U.T+root(t)
        x,y,z=world.T
        # Outboard tips of canopy fittings are included. All roof vertices
        # are below the largest local bound over a moving interval in X.
        zone=(x>=minx)&(x<=maxx)&(y>=y0)&(y<=y1)
        if np.any(zone):
            put('unlocalizedBox_m',z[zone]-top)
            put('sweptRoof_m',z[zone]-profile[((x[zone]-minx)*10).astype(int)])
            put('lastEave_m',z[zone&(x<23.30)]-surf[surf[:,0]<23.82,2].max())
        put('board_m',z[x>=31.14]-watch.TOP)
        put('street_m',z)
        if t>1.14 and t<4.899:put('clearOfDeck_m',z[x>=31.14]-watch.TOP)
        if .76<=t<=5.21:
            u=(phase(t)*length+delta[:,0]-DX)/length
            line=watch.TOP*(1-u)+HEIGHT-4*SAG*u*(1-u)
            put('rope_m',line[np.abs(delta[:,1])<.12]-z[np.abs(delta[:,1])<.12])
            for s in [-1,1]:
                ds=np.linalg.norm(delta[:,:2]-np.array([DX,s*HALF]),axis=1)
                put('handleToCoat_m',ds[(delta[:,2]>PALM-.084)&(parts.parts>0)])
    angles={}
    for (bone,item),v in a.moves.items():
        if item!='rotation':continue
        q=Rot.from_quat(v)
        angles[bone]=float(np.degrees((q[1:]*q[:-1].inv()).magnitude()).max())
    f=int(max(a.errors,key=lambda p:p[-1])[0]*30)
    report={'metresAtSeconds':metrics,'handCm':max(e[-1] for e in a.errors),
        'vertices':len(parts.xyz),'peakDegreesByBone':angles,'maxFrame':f,
        'aabbMetres':[minx,maxx,y0,y1,top]}
    print('Extrema',metrics)
    (ROOT/'QA/WatchClearance.json').write_text(json.dumps(report,indent=2))
    assert report['handCm']<.13
    limits={'board_m':-.009,'street_m':-.009,'lastEave_m':1.45,'sweptRoof_m':1.52,
            'clearOfDeck_m':.435,'rope_m':.40,'handleToCoat_m':.038}
    for key,v in limits.items():assert metrics[key][0]>=v,(key,metrics[key],v)
    return report
if __name__=='__main__':validate()
