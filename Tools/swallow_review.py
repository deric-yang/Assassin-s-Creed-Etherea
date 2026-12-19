"""Inspect swept crossings of the kite paper by the posed character meshes."""
import kite_motion as k
import numpy as np
import json
from pathlib import Path
from collections import Counter
import sys
def in_wing(y,z):
    y=abs(y)
    rim=[(0,.215),(.094,.269),(.262,.307),(.425,.321),(.366,.242),(.344,.243),
              (.305,.203),(.278,.144),(.226,.092),(.14,.033),(.055,-.082),
              (.113,-.224),(.22,-.449),(.087,-.348),(0,-.272),(0,.215)]
    yes=np.zeros(z.shape,dtype=bool)
    for (a,b),(c,d) in zip(rim,rim[1:]):
        if b!=d:yes ^= ((b>z)!=(d>z)) & (y < (c-a)*(z-b)/(d-b)+a)
    return yes
def scan(p):
    m=p.doc['meshes'][0]['primitives'][0];a=m['attributes']
    v,j,w=[p.g.accessor(a[s]) for s in ('POSITION','JOINTS_0','WEIGHTS_0')]
    ids=p.doc['skins'][0]['joints']
    rest=p.rest[ids,:3,3]
    v0=(v[:,None,:]-rest[j])*w[:,:,None]
    idx=p.g.accessor(m['indices']).astype(np.int64).reshape((-1,3))
    root=[p.bones[i] for i in ids]
    if '--fast' in sys.argv:
        sel=np.array([i for i in range(len(ids)) if 'arm_' in root[i] or 'hand_' in root[i] or 'thigh_' in root[i]])
        ok=np.isin(j[:,0],sel)
        idx=idx[ok[idx].any(axis=1)]
        keys,indices=np.unique(idx,return_inverse=True)
        j,w,v0,idx=j[keys],w[keys],v0[keys],indices.reshape(-1,3)
    hit=[]
    for step,trans in enumerate(p.samples):
        if '--fast' in sys.argv and step%2!=0:continue
        # World-space skinning at the original animation rate.
        origin=np.array(trans[:3])*.01
        x,z=np.array(trans[3:6]),np.array(trans[6:9]);y=np.cross(z,x)
        to_kite=np.stack([x,y,z])
        P=p.Capture[step]
        wp=(p.origin-origin)@to_kite.T
        ax=to_kite@p.world
        local=(ax@np.stack([P[b][:3] for b in root]).T).T+wp
        basis=ax@np.stack([P[b][3:] for b in root]).reshape(-1,3,3)
        pts=(local[j]*w[:,:,None]).sum(axis=1)+np.einsum('nijk,nik->nj',basis[j],v0)
        x,y,z=pts.T
        d=x-(.022+.038*z-.021*(abs(y)/.43)+.025*y*y)
        val=d[idx]
        cand=idx[(val.min(axis=1)<0)&(val.max(axis=1)>0)]
        a,b,c=cand.T
        ids0=np.r_[a,b,c];ids1=np.r_[b,c,a]
        cut=(d[ids0]<0)!=(d[ids1]<0)
        i0=ids0[cut];i1=ids1[cut]
        u=d[i0]/(d[i0]-d[i1])
        q=pts[i0]+(pts[i1]-pts[i0])*u[:,None]
        yes=in_wing(q[:,1],q[:,2])
        if yes.any():
            bones=Counter(root[j[n].item(w[n].argmax())] for n in i0[yes])
            hit.append([step,bones,q[yes].mean(axis=0)])
    return hit
def gear():
    source=[
        ('ReedCape','spine_03',[-.01713,-.00216,1.2839],np.eye(3)),
        ('PostRibbon','spine_03',[-.2853,.0135,1.4037],np.eye(3)),
        ('RainHat','Head',[-.0516,0.,1.6734],k.ly(-6.67)@k.lx(-.76))]
    items=[]
    for name,bone,org,angle in source:
        g=k.GLB(k.ROOT/'SourceAssets/Architecture'/f'SM_{name}.glb')
        vertices=np.vstack([g.accessor(m['attributes']['POSITION']) for m in g.doc['meshes'][0]['primitives']])
        pts=np.unique(vertices[:,[0,2,1]],axis=0)
        if name=='PostRibbon':pts[:,0]*=.38 # Tied on the carry side of the handover.
        items.append((name,bone,np.array(org)+pts@angle.T))
    return items

def clearance(p):
    items=gear()
    for name,bone,bind in items:
        errors=[]
        pivot=p.rest[p.ids[bone],:3,3]
        ref=(bind@p.axes)-pivot
        for i,trans in enumerate(p.samples):
            loc=p.Capture[i][bone]
            points=(ref@loc[3:].reshape(3,3).T+loc[:3])@p.axes.T-np.array(trans[:3])*.01
            x,z=np.array(trans[3:6]),np.array(trans[6:9]);y=np.cross(z,x)
            u,v,w=points@x,points@y,points@z
            mask=in_wing(v,w)
            if not np.any(mask):continue
            delta=u-(.022+.038*w-.021*(abs(v)/.43)+.025*v*v)
            value=abs(delta[mask]).min()
            if value<.018:errors.append((i,value))
        if errors:
            worst=min(errors,key=lambda a:a[1])
            print(name,'low clearance',len(errors),'frames',errors[0][0],errors[-1][0],'lowest mm',round(worst[1]*1e3),'at frame',worst[0])
            print([(i,round(v*100)) for i,v in errors[::max(1,len(errors)//8)]])
        else:print(name,'all clear')

def check():
    orig=k.Skin.record
    def record(self,*args):
        if not hasattr(self,'Capture'):self.Capture=[]
        self.Capture.append({b:np.r_[self.P[b],self.W[b].ravel()] for b in self.tree})
        orig(self,*args)
    k.Skin.record=record
    for key,actor in zip(('Gather','Pass','Receive'),(k.recover(),*k.return_home())):
        if actor.name=='FerryRunner':clearance(actor)
        if '--gear' in sys.argv:continue
        hits=scan(actor)
        print(key,max(a[2] for a in actor.errors),'cm reach error,',len(hits),'frames with paper crossings')
        segments=[]
        for step,bones,q in hits:
            b=bones.most_common(1)[0][0]
            if segments and segments[-1][0]==b and step-segments[-1][2]<=2:
                seg=segments[-1]
                seg[2]=step
                if seg[3]<sum(bones.values()):seg[3:]=[sum(bones.values()),q]
            else:segments.append([b,step,step,sum(bones.values()),q])
        for b,t,s,n,q in segments:print(f'{b:10s} {t/30:5.2f} - {s/30:5.2f} {n:4d}',np.round(q*100,1))
if __name__=='__main__':check()
