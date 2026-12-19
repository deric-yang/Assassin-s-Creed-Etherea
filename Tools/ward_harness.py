"""Individual lamellae, iron cap, leather edging, laces and sleeves.
The watch keeps the Tripo GateClerk rig, eye geometry and gait library.
Geometry here is in centimetres in the standing glTF bind.
"""
from stride_rig import *
from stride_handle import drum,evaluate
from stride_grasp import add,normals
from math import sin,cos,pi,tau
import hashlib
D='GateClerk'
OUT=CAST/D/'Prepared'/'Watch'
# blackened iron, dulled steel, gilt edging, russet, rawhide, silk, horsehair
PLATE,IRON,GOLD,DYE,HIDE,CORD,HAIR,STRAP,PALE,LINING=range(10)
def xyz(*v):return np.array(v,float)
X,Y,Z=np.eye(3)
class Harness:
    def __init__(self):
        self.p=[];self.f=[];self.skin=[];self.uv=[];self.primary='pelvis'
    def append(self,v,ink,t=1.):
        self.p.append(v)
        self.uv.append((ink,t))
        self.skin.append(self.primary(v) if callable(self.primary) else {self.primary:1.})
    def grid(self,rows,ink,flip=False,shade=1.):
        n=len(self.p);cols=len(rows[0])
        for j,row in enumerate(rows):
            for i,v in enumerate(row):
                self.append(v,ink,shade if type(shade) in (float,int) else shade(j,i))
                if i*j:
                    a=n+(j-1)*cols+i-1;b=a+1;c=b+cols;d=a+cols
                    self.f.extend([(c,b,a),(d,c,a)] if flip else [(a,b,c),(a,c,d)])
    def pipe(self,pts,radius,ink,sides=7):
        pts=np.array(pts)
        if np.ndim(radius)==0:radius=[radius]*len(pts)
        tangent=unit(np.gradient(pts,axis=0))
        ref=Z if abs(tangent[0,2])<.91 else X
        rows=[]
        for p,t,r in zip(pts,tangent,radius):
            b=unit(np.cross(t,ref));ref=np.cross(b,t)
            rows.append([p+r*(ref*cos(a)+b*sin(a)) for a in np.linspace(0,tau,sides+1)])
        self.grid(rows,ink)
    def lathe(self,origin,profile,ink,sides=20,sweep=(0,tau),basis=(X,Y,Z)):
        rows=[]
        for h,x,y in profile:
            rows.append([origin+basis[1]*h+x*sin(a)*basis[0]+y*cos(a)*basis[2] for a in np.linspace(*sweep,sides+1)])
        self.grid(rows,ink,np.linalg.det(basis)<0)
    def rivet(self,p,r,ink=GOLD):
        self.lathe(p,[(-r,.01,.01),(0,r,r),(r,.01,.01)],ink,5)
    def scales(self,where,n,width,rows,bottom,dy,start=0.,offset=.0):
        # Separate, slightly rolled lower lips casting on the row below.
        for j in range(rows):
            y=bottom+j*dy
            for i in range(n):
                a=start+width*(i+.5+(j%2)*offset)
                tone=.84+.23*cos(2.*i+4.14*j)
                def p(u,h,d):return where(a+width*u,y+h*dy,d)
                rings=[(-.125,.407,.26),(-.045,.488,.71),(.05,.492,.69),(.862,.492,.08),(1.,.431,.01)]
                for k,(m1,m2) in enumerate(zip(rings,rings[1:])):
                    g=[]
                    for h,w,d in (m1,m2):
                        g.append([p(t*w,h+.073*abs(t),d+.115*(1.-abs(t))) for t in (-1.,0.,1.)])
                    self.grid(g,IRON if k==1 else PLATE,shade=tone)
                if (i+j)%2==0:
                    self.pipe([p(-.22,.58,.51),p(.21,.59,.51)],.157,CORD,4)
                if j==rows-1 or j==0:self.rivet(p(.0,.31,.69),.271,GOLD if i%3==1 else IRON)
    def helmet(self):
        self.primary='Head'
        cap=xyz(-.9,162.,-4.23)
        self.lathe(cap,[(-1.7,10.94,12.8),(1.9,11.,13.14),(6.7,9.84,11.52),(10.3,7.13,8.76),(12.65,3.2,3.9),
                   (13.08,.35,.35)],PLATE,32)
        self.lathe(cap,[(-.61,10.7,12.4),(-.35,13,15.23),(.1,13.1,15.27),(.44,11.57,13.68),(2.6,11.37,13.29),(2.8,10.91,12.95)],HIDE,32)
        for h,x,z in [(.0,13.,15.21),(2.61,11.33,13.33)]:
            self.pipe([cap+xyz(x*sin(a),h,z*cos(a)) for a in np.linspace(0,tau,37)],.185,GOLD,5)
        for a in np.linspace(0,tau,11)[:-1]:
            self.pipe([cap+xyz(x*sin(a),h,z*cos(a)) for h,x,z in [(2.7,10.99,12.87),(6.74,9.87,11.64),(10.39,7.17,8.75),(12.88,3.37,3.91)]],.25,IRON)
            self.rivet(cap+xyz(11.42*sin(a),1.56,13.55*cos(a)),.44)
        # Neck plates flare at the collar, leaving the eyes and mouth free.
        for j in range(4):
            h=-.86-j*3.37;w=11.+.71*j
            self.lathe(cap,[(h-3.85,w+.64,w+2.56),(h-3.4,w+.79,w+2.47),(h,w,w+1.42)],PLATE if j%2 else IRON,24,(.981,tau-.981))
            self.pipe([cap+xyz((w+.76)*sin(a),h-3.63,(w+2.48)*cos(a)) for a in np.linspace(.981,tau-.981,25)],.2,HIDE)
            for a in [1.12,1.37,tau-1.12,tau-1.37]:self.rivet(cap+xyz((w+.65)*sin(a),h-1.64,(w+2.09)*cos(a)),.315)
        self.lathe(cap,[(12.1,3.27,3.89),(13.33,2.77,3.01),(14.61,1.19,1.17),(15.71,1.39,1.38)],GOLD)
        for k in range(14):
            a=tau*k/14.;d=X*cos(a)+Z*sin(a)
            self.pipe([cap+Y*15.+d*.67,cap+Y*(18.2+.51*sin(k))+d*1.62-Z*2.5,
                       cap+Y*16.7+d*2.51-Z*7.6,cap+Y*13.4+d*2.3-Z*11.8,
                       cap+Y*(9.+2.8*sin(3.2*k))+d*1.51-Z*(14.51+cos(k))],
                      [.42,.85,1.13,.74,.061],DYE if k%4 else HAIR,5)
    def mail(self):
        def weights(v):
            y=v[1]
            j=np.interp(y,[91.,102.,117.,133.],[0.,1.,2.,3.])
            names=['pelvis','spine_01','spine_02','spine_03']
            l=min(int(j),2)
            return {names[l]:1.+l-j,names[l+1]:j-l}
        self.primary=weights
        section=np.array([(94.,20.2,15.5),(99.,19.4,15.28),(106.,18.7,15.11),(114.,19.44,16.04),
                   (123.,20.21,16.31),(132.,21.,15.74),(138.,21.46,14.17),(142.,16.35,12.11),(145.,10.11,9.36)])
        trunk=xyz(-.69,0.,-4.88)
        def surface(a,h,extra=0.):
            w,r=[np.interp(h,section[:,0],q) for q in section[:,1:].T]
            return trunk+xyz((w+extra)*sin(a),h,(r+extra)*cos(a))
        self.lathe(trunk,section,STRAP,32)
        self.scales(surface,26,tau/26,7,100.4,5.24)
        for h in (98.,136.9,142.):
            self.pipe([surface(a,h,.51)for a in np.linspace(0,tau,35)],.52,HIDE)
        # Belt, buckle and gilded discs on the chest.
        self.lathe(trunk,[(94.2,20.81,16.3),(95.,21.2,16.61),(99.,21.04,16.29),(99.7,20.2,15.21)],HIDE,32)
        for i in range(12):
            a=tau*i/12
            self.rivet(surface(a,97.,1.7),.698)
        v=surface(0.,123.,1.04)
        for r,d,c in [(9.31,.0,HIDE),(8.67,.17,GOLD),(8.18,.26,IRON),(6.98,.35,PLATE),(5.88,.55,IRON),(4.73,.71,PLATE)]:
            self.lathe(v,[(d-.42,r,r),(d,r,r),(d+.23,.023,.023)],c,32,basis=(X,Z,-Y))
        for a in np.linspace(0,tau,13)[:-1]:self.rivet(v+xyz(7.53*cos(a),7.53*sin(a),.622),.273)
        for sign in (-1.,1.):
            self.pipe([surface(sign*f,h,1.23)for f,h in [(.36,129.),(.57,134.),(.68,138.),(.67,141.),(.69,143.)]],.681,HIDE)
            self.pipe([v+xyz(sign*i,j,1.04)for i,j in [(0.,4.04),(2.87,.0),(0.,-4.04)]],.347,GOLD,5)
        for j in range(4):
            def skirt(v):
                p=1.-np.clip((v[1]-64.)/31.,0.,1.)
                sign='l' if v[0]>0 else 'r'
                return {'pelvis':1.-p*.87,'thigh_'+sign:p*.87}
            self.primary=skirt
            def lower(a,h,extra):
                t=(94.-h)/31.
                return trunk+xyz((20.7+5.41*t+extra)*sin(a),h,(16.15+3.01*t+extra)*cos(a))
            self.scales(lower,6,1.465/6,5,64.8,6.02,start=j*pi/2.+.052)
            self.pipe([lower(a,64.,.27) for a in np.linspace(j*pi/2.+.05,(j+1)*pi/2.-.05,12)],.39,HIDE)
    def guards(self):
        for d,s in [(-1,'r'),(1,'l')]:
            self.primary='upperarm_'+s
            v=xyz(0.,134.73,-8.18)
            for j in range(4):
                h=14.+5.2*j;w=12.7-.62*j
                self.lathe(v,[(h,w-2.6,w-1.),(h+4.4,w,w),(h+5.81,w-.56,w-.56)],PLATE if j%2 else IRON,18,
                       sweep=(-.13,pi+.13),basis=(Y,d*X,Z))
                self.pipe([v+d*X*(h+5.)+w*(Y*sin(a)+Z*cos(a)) for a in np.linspace(-.13,pi+.13,19)],.303,GOLD if j==0 else HIDE,5)
                for a in [.16,.46,pi-.16,pi-.46]:self.rivet(v+d*X*(h+4.)+w*(Y*sin(a)+Z*cos(a)),.424)
            self.primary='lowerarm_'+s
            v=xyz(0.,134.6,-5.17)
            self.lathe(v,[(46.,8.44,9.45),(51.,7.47,8.36),(57.,6.72,7.31),(62.,5.47,5.87)],STRAP,18,basis=(Y,d*X,Z))
            for h,w in [(46.,8.8),(51.,7.81),(57.,6.98),(61.,5.92)]:
                self.lathe(v,[(h-1.,w,w+.79),(h+.62,w,w+.79),(h+.93,w-.41,w+.33)],IRON,18,basis=(Y,d*X,Z))
                self.rivet(v+X*(h*d)+Y*w,.45)
def build():
    OUT.mkdir(exist_ok=True)
    r=Rig(D,'Mien')
    mesh=r.g.doc['meshes'][0]
    ref=r.v.copy()
    # Turn the old court hat's long tails under the helmet.
    y=r.v[:,1]
    hat=smooth(1.584,1.66,y)*smooth(.1,.74,r.weight(['Head']))
    r.v[:,2]=lerp(r.v[:,2],.48*(r.v[:,2]+.04)-.04,hat)
    r.v[:,1]=lerp(y,1.589+(y-1.589)*.47,hat)
    # Keep gloves proportional to the 34 mm staff.
    for s in SIDES:
        p=r.v-r.P['hand_'+s]
        factor=smooth(.00,.043,p[:,0]*SIGN[s])*smooth(.1,.82,r.weight(['hand_'+s]))
        r.v+=np.c_[-p[:,0]*(.19 if s=='r' else .12),-p[:,1]*.186-(.021 if s=='r' else .007),-p[:,2]*.10-.009]*factor[:,None]
    doc=deepcopy(r.g.doc);buf=bytearray(r.g.binary)
    mesh=doc['meshes'][0];face=mesh['primitives'][0]
    face['attributes']['POSITION']=add(doc,buf,r.v)
    N=normals(r.v,r.tri)
    for s in SIDES:
        delta=drum(r,s)
        _,distance=evaluate(r,s,delta)
        assert distance>=1.76
        dn=normals(r.v+delta,r.tri)-N
        face['targets'].append(dict(POSITION=add(doc,buf,delta),NORMAL=add(doc,buf,dn)))
        mesh['weights'].append(0.)
        mesh['extras']['targetNames'].append('Shaft'+s.upper())
    a=Harness();a.helmet();a.mail();a.guards()
    P=np.array(a.p)*.01;tri=np.array(a.f);uv=np.array(a.uv);N=normals(P,tri)
    index={k:doc['skins'][0]['joints'].index(i)for k,i in r.node.items()}
    assert np.isfinite(P).all() and np.isfinite(N).all()
    assert len(P)<65535
    J=np.zeros((len(P),4),dtype='uint16')
    W=np.zeros((len(P),4),dtype='float32')
    for i,q in enumerate(a.skin):
        for k,(bone,w)in enumerate(q.items()):
            J[i,k]=index[bone];W[i,k]=w
    assert abs(W.sum(1)-1.).max()<.001
    def shorts(data,kind,target):
        raw=data.astype('<u2').tobytes()
        buf.extend(b'\0'*((-len(buf))%4))
        i=len(doc['bufferViews'])
        doc['bufferViews'].append(dict(buffer=0,target=target,byteOffset=len(buf),byteLength=len(raw)))
        buf.extend(raw)
        doc['accessors'].append(dict(bufferView=i,componentType=5123,type=kind,count=len(data)))
        return len(doc['accessors'])-1
    empty=add(doc,buf,np.zeros_like(P))
    attr=dict(POSITION=add(doc,buf,P),NORMAL=add(doc,buf,N),TEXCOORD_0=add(doc,buf,uv,'VEC2'),
              TEXCOORD_1=add(doc,buf,P[:,[0,1]]*1.31+P[:,[2,2]]*.51,'VEC2'),
              TEXCOORD_2=add(doc,buf,np.zeros_like(uv),'VEC2'),JOINTS_0=shorts(J,'VEC4',34962),WEIGHTS_0=add(doc,buf,W,'VEC4'))
    doc['materials'].append(dict(name='Lamellar'))
    mesh['primitives'].append(dict(attributes=attr,indices=shorts(tri.flatten(),'SCALAR',34963),material=1,mode=4,
        targets=[dict(POSITION=empty,NORMAL=empty) for _ in mesh['weights']]))
    sha=serialize(doc,buf,OUT/'Watch.glb')
    data=dict(sha256=sha,targets=mesh['extras']['targetNames'],source=D,lamellae_vertices=len(P),triangles=len(tri))
    (OUT/'body.json').write_text(json.dumps(data,indent=2))
    print('watch',data)
if __name__=='__main__':build()
