"""The rig as used by RiverMotion, including all shoe and coat vertices.
Metres in the normalized glTF reference pose.  P and Q are world joints.
"""
from stride_raw import *
from weave_motion import GLB, sample, sorted_tree, parents, serialize
from functools import lru_cache
from copy import deepcopy
from scipy.spatial.transform import Slerp
CAST=ROOT/'SourceAssets/Characters'
DEFS=json.loads((ROOT/'Design/import_people.json').read_text())
HUMANS=[n for n in DEFS if n not in ('Chestnut','Miller')]
SIDES=('l','r')
SIGN={'l':1,'r':-1}
def mag(p):return np.linalg.norm(p,axis=-1)
def lerp(a,b,w):return a+(b-a)*w
def smooth(a,b,p):
    x=np.clip((p-a)/(b-a),0.,1.)
    return (3.-2.*x)*x*x
def turn(col,rad):
    v=np.atleast_1d(rad)
    axis=np.eye(3)[col]
    q=R.from_rotvec(v.reshape(-1,1)*axis).as_matrix()
    return q[0] if np.ndim(rad)==0 else q.reshape((*v.shape,3,3))
def rv(q):
    return R.from_matrix(np.reshape(q,(-1,3,3))).as_rotvec().reshape(q.shape[:-1])
def rot(x):return R.from_rotvec(np.reshape(x,(-1,3))).as_matrix().reshape(x.shape+(3,))
def mix(a,b,w):return a@rot(rv(inv(a)@b)*np.asarray(w)[...,None])
def between(a,b):
    a,b=np.broadcast_arrays(unit(np.asarray(a)),unit(np.asarray(b)))
    axis=np.cross(a,b); angle=np.arctan2(mag(axis),(a*b).sum(axis=-1))
    if np.any((mag(axis)<1.e-8)&(angle>2)):
        safe=np.cross(a,np.eye(3)[np.argmin(abs(a),axis=-1)])
        axis=np.where((mag(axis)<1.e-8)[...,None],safe,axis)
    return rot(unit(axis)*angle[...,None])
def axes(x,y):
    x,y=np.broadcast_arrays(unit(x),unit(y))
    z=unit(np.cross(x,y))
    return np.stack([x,np.cross(z,x),z],axis=-1)
def at(m,p):return np.stack([m[k] for k in p],axis=1)
class Rig:
    def __init__(self,name,version=None):
        self.name=name
        self.version=version=version or DEFS[name]
        g=self.g=GLB(CAST/name/'Prepared'/version/(name+'.glb'))
        nodes=g.doc['nodes']
        joints=g.doc['skins'][0]['joints']
        parent=parents(nodes)
        order=[i for i in sorted_tree(nodes) if i in joints]
        self.names=names=[nodes[i]['name'] for i in order]
        self.id={k:j for j,k in enumerate(names)}
        self.node=dict(zip(names,order))
        self.base=np.stack(sample(g,{},0))[order]
        assert abs(self.base[:,:3,:3]-np.eye(3)).max()<1.e-4
        self.P=dict(zip(names,self.base[:,:3,3]))
        self.par={k:nodes[parent[i]]['name'] if parent.get(i) in order else None for k,i in zip(names,order)}
        self.delta={k:self.P[k]-self.P.get(self.par[k],0.) for k in names}
        self.tracks={a['name']:a for a in g.doc.get('animations',[])}
        self.prim=prim=g.doc['meshes'][0]['primitives'][0]
        self.tri=g.accessor(prim['indices']).astype(int).reshape(-1,3)
        a=prim['attributes']
        self.v=g.accessor(a['POSITION']).astype(float)
        self.w=g.accessor(a['WEIGHTS_0']).astype(float)
        self.w/=self.w.sum(axis=1,keepdims=True)
        self.j=np.array([order.index(i) for i in joints])[g.accessor(a['JOINTS_0']).astype(int)]
        self.h=np.ptp(self.v[:,1])
        self.n=g.accessor(a['NORMAL']).astype(float)
        self.uv=g.accessor(a['TEXCOORD_0']).astype(float)
        self.sock={}
        for s,d in SIGN.items():
            # Include the entire lower boot. Bound by side as well as weights
            # to keep the other sole and nearby garment out of the check.
            w=self.weight(['ball_'+s,'foot_'+s,'calf_'+s])
            self.sock[s]=np.where((w>.51)&(d*self.v[:,0]>.001)&(self.v[:,1]<self.h*.089))[0]
    def weight(self,keys):
        return (self.w*np.isin(self.j,[self.id[k] for k in keys])).sum(axis=1)
    def read(self,clip):
        a=self.tracks[clip]
        g=self.g
        duration=max(float(g.accessor(k['input']).max()) for k in a['samplers'])
        n=max(len(g.accessor(k['input'])) for k in a['samplers'])
        time=np.linspace(0.,duration,n)
        q={};loc={}
        for c in a['channels']:
            s=a['samplers'][c['sampler']]
            key=g.doc['nodes'][c['target']['node']]['name']
            t=g.accessor(s['input']).astype(float).flatten()
            value=g.accessor(s['output']).astype(float)
            if c['target']['path']=='rotation':
                q[key]=Slerp(t,R.from_quat(value))(np.clip(time,t.min(),t.max())).as_matrix()
            elif c['target']['path']=='translation':
                loc[key]=np.stack([np.interp(time,t,d) for d in value.T],axis=-1)
        P={};Q={};eye=np.broadcast_to(np.eye(3),(n,3,3))
        for k in self.names:
            top=self.par[k]
            Q[k]=Q.get(top,eye)@q.get(k,np.eye(3))
            P[k]=P.get(top,0.)+mul(Q.get(top,eye),np.asarray(loc.get(k,self.delta[k])))
        return Note(n=n,P=P,Q=Q,time=time,t=duration,clip=clip)
    def fk(self,Q,hip):
        P={}
        n=len(hip)
        for k in self.names:
            top=self.par[k]
            if not top:P[k]=np.zeros_like(hip)
            elif k=='pelvis':P[k]=hip
            else:P[k]=P[top]+Q[top]@self.delta[k]
        return P
    def skin(self,m,ix=None,frame=None,normals=False):
        ix=slice(None) if ix is None else ix
        Q=at(m.Q,self.names)
        P=at(m.P,self.names)
        if frame is not None:Q=Q[frame:frame+1];P=P[frame:frame+1]
        w,j=self.w[ix],self.j[ix]
        bind=self.v[ix,None,:]-self.base[j,:3,3]
        parts=self.n[ix,None,:]
        out=[];normal=[]
        for lo in range(0,len(P),max(1,68000//len(j))):
            hi=lo+max(1,68000//len(j))
            r=Q[lo:hi,j]
            dst=mul(r,bind)+P[lo:hi,j]
            out.append((dst*w[None,:,:,None]).sum(axis=2))
            if normals:normal.append((mul(r,parts)*w[None,:,:,None]).sum(axis=2))
        v=np.concatenate(out,axis=0)
        if normals:return v,unit(np.concatenate(normal,axis=0))
        return v
def lengths(display):
    for name in display:
        r=Rig(name)
        p=r.P
        print(name,len(r.names),np.round([r.h*100,p['pelvis'][1]*100],1))
        for s in ['l','r']:
            keys=[q+'_'+s for q in ('upperarm','lowerarm','hand','thigh','calf','foot','ball')]
            a=np.stack([p[k] for k in keys])*100
            print(s,np.round(a.T,1).tolist(),len(r.sock[s]))
            for part in ['hand','foot','ball']:
                use=r.weight([part+'_'+s])>.48
                if use.sum():
                    print(part,use.sum(),np.round(r.v[use].min(0)*100,1),np.round(r.v[use].max(0)*100,1))
if __name__=='__main__':
    import sys
    lengths(sys.argv[1:] or HUMANS)
