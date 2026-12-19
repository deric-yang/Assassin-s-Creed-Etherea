"""Numerical proxies for dipped-paddle contact with the actor's face and clothes.
Use the base skinned surface (shape keys deform only the hands). This is a
distance to sampled vertices, not continuous mesh contact or cloth collision.
"""
from dyer_motion import *
import argparse
def bodycloud(sk):
    a=sk.doc['meshes'][0]['primitives'][0]['attributes']
    v,j,w=[sk.g.accessor(a[k]) for k in ('POSITION','JOINTS_0','WEIGHTS_0')]
    ids=sk.doc['skins'][0]['joints']
    bands=np.array([2 if sk.bones[i] in ('Head','neck_01') else 1 if sk.bones[i].startswith(('spine','clavicle','upperarm')) else 0 for i in ids])
    idx=bands[np.take_along_axis(j,np.argmax(w,axis=1)[:,None],axis=1)[:,0]]
    mask=(idx>0)&(v[:,1]>1.041)
    v,j,w,idx=v[mask],j[mask],w[mask],idx[mask]
    tables=[]
    for k,ref in enumerate(ids):
        weight=((j==k)*w).sum(axis=1)
        m=np.flatnonzero(weight>0.00001)
        if not len(m):continue
        offset=(v[m]-sk.rest[ref,:3,3])@sk.rest[ref,:3,:3]
        tables.append((sk.bones[ref],m,offset,weight[m,None]))
    def evaluate():
        cloud=np.zeros((len(v),3))
        for bone,m,offset,weight in tables:
            cloud[m]+=weight*(offset@sk.W[bone].T+sk.P[bone])
        return cloud@sk.axes.T
    return evaluate,idx==2

def scan(i,change=(0.,0.,0.),steps=0):
    name,pose,prop,n=STATIONS[i]
    sk=Skin(name,'r01','Rest',(0.,0.,0.),(1.,1.,1.),0.)
    evaluate,face=bodycloud(sk)
    readings=[]
    for j in range(steps or n):
        u=j/((steps or n)-1)
        a=TAU*u
        a-=.287*sin(a+.73)
        body,hands,origin,d,_,clearance=move(i,a)
        prepare(sk,i,body)
        origin=origin+np.array(change)
        for k,h in hands.items():handle(sk,u,k,h+np.array(change),d,True)
        points=evaluate()-origin
        rod=points-np.clip(points@d,-.074,1.191)[:,None]*d
        precision=np.linalg.norm(rod,axis=1)-.016
        grip=np.linalg.norm(points,axis=1)-.083
        readings.append((precision[face].min(),precision[~face].min(),grip[face].min(),grip[~face].min()))
    data=np.array(readings)*100.
    e=float(max(row[-1] for row in sk.errors))
    print(i,'vertex proxy, rod head / torso then fist head / torso (cm)',np.round(data.min(axis=0),2),'frames',data.argmin(axis=0),'reach',round(e,2))
    return dict(model=name,frames=len(readings),rod_head_cm=float(data[:,0].min()),
        rod_torso_cm=float(data[:,1].min()),fist_head_cm=float(data[:,2].min()),
        fist_torso_cm=float(data[:,3].min()),reach_error_cm=e)
if __name__=='__main__':
    details=[scan(i) for i in (128,129)]
    (ROOT/'QA/paddle_clearance.json').write_text(json.dumps(details,indent=2))
