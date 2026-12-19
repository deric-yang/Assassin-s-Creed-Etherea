"""Service choreography in metres. Prepared glTF axes are left, up, forward.
Arms solve for their own bone lengths, including the forearm/hand offset of
each actual Tripo character. The vessels and the skeleton share one timeline.
"""
from weave_motion import *
from tea_house import BENCH,BOWL,HOST
from scipy.interpolate import PchipInterpolator
from math import radians,sin,cos,atan2,degrees
X,Y,Z=np.eye(3)
def ease(t,a,b):
    q=max(0,min(1,(t-a)/(b-a)))
    return q*q*(3.-2.*q)
def span(t,a,b,c,d):return ease(t,a,b)*(1-ease(t,c,d))
def lx(alpha):return Rot.from_rotvec(X*radians(alpha)).as_matrix()
def ly(alpha):return Rot.from_rotvec(Y*radians(alpha)).as_matrix()
def lz(alpha):return Rot.from_rotvec(Z*radians(alpha)).as_matrix()
def lerp(a,b,u):return a+(b-a)*u
def blend(a,b,f):
    if f>=.999999:return b
    if f<=.000001:return a
    return a@Rot.from_rotvec(Rot.from_matrix(a.T@b).as_rotvec()*f).as_matrix()
def orient(a,up):
    a=unit(a)
    c=unit(np.cross(a,up))
    return np.stack([a,np.cross(c,a),c]).T
def frame(yaw):
    a=radians(yaw)
    return np.stack([[sin(a),-cos(a),0],[0,0,1],[cos(a),sin(a),0]]).T
class Skin:
    def __init__(self,name,src,pose,origin,scale,yaw):
        self.name=name
        self.here=ROOT/'SourceAssets/Characters'/name/'Prepared'
        self.source=self.here/src/(name+'.glb')
        self.g=GLB(self.source)
        self.doc=copy.deepcopy(self.g.doc)
        self.buf=bytearray(self.g.binary)
        n=self.doc['nodes']
        self.ids={v['name']:i for i,v in enumerate(n)}
        self.bones={i:n[i]['name'] for i in self.doc['skins'][0]['joints']}
        self.tree=[self.bones[i] for i in sorted_tree(n) if i in self.bones]
        self.par={self.bones[i]:self.bones[j] for i,j in parents(n).items() if i in self.bones and j in self.bones}
        self.local={k:np.array(n[self.ids[k]]['translation']) for k in self.tree}
        self.anim=next(a for a in self.doc['animations'] if a['name']==pose)
        self.rest=np.stack(sample(self.g,{},0))
        self.origin=np.array(origin)
        self.scale=np.array(scale)
        self.axes=frame(yaw)
        self.world=self.axes@np.diag(self.scale)
        self.inv=np.linalg.inv(self.world)
        self.errors=[]
        self.samples=[]
        self.moves={}
        self.base=pose
        self.doc['animations']=[]
        self.cache={}
    def reset(self,t):
        times=self.g.accessor(self.anim['samplers'][0]['input'])
        j=round((t%float(times.max()))*30)
        if j not in self.cache:self.cache[j]=np.stack(sample(self.g,self.anim,j/30))
        r=self.cache[j]
        self.local['pelvis']=r[self.ids['pelvis'],:3,3]-r[self.ids['root'],:3,3]
        self.W={k:r[self.ids[k],:3,:3].copy() for k in self.tree}
        self.L={k:self.W[p].T@self.W[k] for k,p in self.par.items()}
        self.P={k:r[self.ids[k],:3,3].copy() for k in self.tree}
    def body(self,lean=0,turn=0,roll=0,nod=0,gaze=0,scoot=0):
        self.local['pelvis']=self.local['pelvis']+scoot*Z
        for bone in self.tree:
            if bone not in self.par:continue
            p=self.par[bone]
            self.P[bone]=self.P[p]+self.W[p]@self.local[bone]
            L=self.L[bone]
            if bone.startswith('spine_'):
                fac=[.51,.33,.16][int(bone[-1])-1]
                L=ly(turn*fac)@lx(lean*fac)@lz(roll*fac)@L
            if bone=='neck_01':L=ly(gaze)@lx(nod)@L
            self.W[bone]=self.W[p]@L
    def solve(self,t,side,target,palm,f,twist=-.5):
        if f<.000001:return
        s=1. if side=='l' else -1.
        arm,elbow,hand=[k+'_'+side for k in ('upperarm','lowerarm','hand')]
        length=np.linalg.norm
        a=self.P[arm]
        # Wrist to the centre of the palm on this mesh, measured in bind space.
        aim=np.array([s*(.092 if self.name=='Traveller' else .098),.005 if s>0 else .009,-.012])
        wanted=target-palm@aim
        d=unit(wanted-a)
        upper,lower=self.local[elbow],self.local[hand]
        u,v=length(upper),length(lower)
        reach=length(wanted-a);w=np.clip(reach,abs(u-v)+.003,u+v-.001)
        pitch=(u*u-v*v+w*w)/(2*w)
        p=np.array([s*.746,-.79,twist])
        plane=unit(p-d*np.dot(d,p))
        e=a+d*pitch+plane*np.sqrt(max(.0,u*u-pitch**2))
        wri=a+d*w
        # Keep the upper-arm twist close to its source pose. Directly rotating
        # from the T pose can flip the sleeve when the arm folds across the body.
        for bone,axis,dirn in [(arm,upper,e-a),(elbow,lower,wri-e)]:
            raw=self.W[bone]
            self.W[bone]=blend(raw,swing(raw@axis,dirn)@raw,f)
        self.W[hand]=blend(self.W[hand],palm,f)
        self.P[elbow]=a+self.W[arm]@upper
        self.P[hand]=self.P[elbow]+self.W[elbow]@lower
        if f>.997:self.errors.append((t,side,100*length(self.world@(self.P[hand]+self.W[hand]@aim-target))))
    def record(self,t,at,rot):
        R=self.axes@rot
        self.samples.append([*list(100*(self.origin+self.axes@at)),*R[:,2],*R[:,1]])
        for k in self.tree:
            if k not in self.par:continue
            q=Rot.from_matrix(self.W[self.par[k]].T@self.W[k]).as_quat()
            vs=self.moves.setdefault((k,'rotation'),[])
            if vs and np.dot(q,vs[-1])<0:q=-q
            vs.append(q)
        self.moves.setdefault(('pelvis','translation'),[]).append(self.local['pelvis'].copy())
    def put(self,data,kind,limits=False):
        data=np.asarray(data,dtype='<f4')
        assert np.all(np.isfinite(data))
        while len(self.buf)%4:self.buf.append(0)
        slot=len(self.doc['bufferViews'])
        self.doc['bufferViews'].append(dict(buffer=0,byteOffset=len(self.buf),byteLength=data.nbytes))
        self.buf.extend(data.tobytes())
        rec=dict(bufferView=slot,componentType=5126,type=kind,count=len(data))
        if limits:rec.update(min=[float(data.min())],max=[float(data.max())])
        self.doc['accessors'].append(rec)
        return len(self.doc['accessors'])-1
    def finish(self,rev,nick):
        N=len(self.samples);dur=(N-1)/30
        key=self.put(np.arange(N)/30,'SCALAR',True)
        out=dict(name=nick,channels=[],samplers=[])
        for (k,what),vs in self.moves.items():
            if what=='rotation' and abs(np.array(vs)[:,:3]).max()<1e-6:continue
            channel=self.put(vs,'VEC4' if what=='rotation' else 'VEC3')
            out['channels'].append(dict(sampler=len(out['samplers']),target=dict(node=self.ids[k],path=what)))
            out['samplers'].append(dict(input=key,output=channel,interpolation='LINEAR'))
        self.doc['animations'].append(out)
        dest=self.here/rev;dest.mkdir(exist_ok=True,parents=True)
        digest=serialize(self.doc,self.buf,dest/(self.name+'.glb'))
        report=dict(model=self.name,sha256=digest,input=self.source.relative_to(ROOT).as_posix(),
            source_sha256=hashlib.sha256(self.source.read_bytes()).hexdigest(),
            animations={nick:dict(source=self.base+' with custom IK by Tools/tea_motion.py',seconds=dur,frames=N)})
        for s in 'lr':
            moves=[q for q in self.errors if q[1]==s]
            worst=max(moves,key=lambda q:q[-1])
            print(self.name,s,len(moves),'worst palm error %.2f cm t=%.2f'%(worst[-1],worst[0]))
            report[s]=dict(contacts=len(moves),worst=worst[-1],time=worst[0])
        (dest/'motion.json').write_text(json.dumps(report,indent=2))
        return np.round(self.samples,6).tolist()

def server(rev):
    host=Skin('Traveller','r01','Rest',(*HOST[:2],HOST[2]+.009),(.922,1.031,.922),-171.918)
    dish=host.axes.T@(np.array(BOWL)-host.origin)
    tip=np.array([0,.239,.326])
    for i in range(7*30+1):
        t=i/30
        host.reset(t)
        raisePot=span(t,1.54,3.06,5.292,6.837)
        tilt=span(t,2.452,3.441,4.866,5.89)
        pour=span(t,2.931,3.563,4.84,5.349)
        turn=38.7*tilt+pour*.95*sin(9.54*t)
        r=lx(turn)
        normal=np.array([-.07,.880+.004*sin(3.68*t),.287])
        high=np.array([-.002,1.067,.399])
        high[2]=dish[2]-(r@tip)[2]-.031
        high[1]+=pour*(.023*sin(t*6.56)-.031)
        high[0]+=pour*.012*sin(5.21*t)
        at=lerp(normal,high,raisePot)
        host.body(lean=5.03+12.377*raisePot,turn=-5-raisePot*13,roll=1.1*sin(t*2),
                  nod=11.-2*raisePot+4.33*sin(t*4.),gaze=-14.8+13.*raisePot)
        for s,grip,hand in [
            ('r',np.array([-.031,.122,-.135]),orient([-.17,-.15,-1],[-1,.11,.22])),
            ('l',np.array([.018,.223,-.013]),orient([-.584,.08,.73],[0,1,.1]))]:
            point=(at+r@grip)/host.scale
            host.solve(t,s,point,r@hand,1.,-.418)
        host.record(t,at,r)
    return host.finish(rev,'Brew')
def guest(rev):
    guest=Skin('FerryRunner','Pier01','Seat',(*BENCH[:2],BENCH[2]-.0005),(1,1,1),90.)
    dish=guest.axes.T@(np.array(BOWL)-guest.origin)
    for i in range(10*30+1):
        t=i/30
        guest.reset(t-1.935)
        bend=span(t,5.215,6.179,6.284,7.308)+span(t,8.118,9.042,9.166,9.886)
        drink=span(t,7.084,7.56,7.877,8.31)
        left=span(t,5.187,6.047,9.269,9.925)
        right=span(t,6.183,7.009,8.314,9.172)
        forward=span(t,1.857,2.565,9.34,9.965)
        grip=span(t,6.194,7.278,8.187,9.136)
        raiseCup=span(t,6.591,7.377,8.017,8.79)
        guest.body(lean=30.733*bend+5.517*forward+5.77*right,turn=26.*bend+6.11*left,
                   roll=-4.18*bend,nod=.8*forward-9.837*drink-26.6*bend,
                   gaze=19.75*forward+5.42*sin(t*2)-16.3*bend-20.5*right,scoot=.093*forward)
        mouth=guest.P['Head']+guest.W['Head']@np.array([-.012,.089,.108])
        r=lx(-21.*drink)
        at=lerp(dish,np.array([.033,.825,.418]),grip)
        at=lerp(at,mouth-r@np.array([0,.078,-.073])+np.array([0,-.032*(1.-drink),.041*(1.-drink)]),raiseCup)
        at[1]+=.078*sin(grip*np.pi)
        # The nearer hand slides to the saucer, the far hand supports it on its return.
        for s,gripAt,hand,f in [
           ('l',np.array([.062,.031,-.049]),orient([.263,.172,.971],[1.,.29,-.1]),left),
           ('r',np.array([-.048,-.009,.009]),orient([-.344,-.172,-1.],[.1,-1.,.09]),right)]:
            guest.solve(t,s,at+r@gripAt,r@hand,f,-.172)
        guest.record(t,at,r)
    return guest.finish(rev,'Taste')
if __name__=='__main__':
    rev=sys.argv[1] if len(sys.argv)>1 else 'Court01'
    records=dict(rate=30,host=server(rev),guest=guest(rev),tip=[32.6,0.,23.9],rim=7.85)
    (ROOT/'Content/River/Data/TeaService.json').write_text(json.dumps(records,separators=(',',':')))
