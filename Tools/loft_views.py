"""World-space checks and reproducible study cameras for shop gables.
This is a conservative solid roof envelope, not an exact triangle test.
Coordinates in the same metres as Design/city.json.
"""
from pathlib import Path
from math import sin,cos,radians
import json
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/'Design/city.json'
A=5.3475
B=4.5165
class Roof:
    def __init__(self,obj,index):
        self.id=index
        self.p=np.array(obj['p'])
        self.name=obj['mesh']
        self.folder=obj['folder']
        self.kind=int(self.name[6])
        from shared_walls import TYPES
        self.flush=TYPES.get(self.name[7:],())
        self.lvl=int(self.name[4])
        self.style=(self.kind+3*(self.lvl-1))%8
        a=radians(obj['yaw'])
        self.frame=np.array([[cos(a),sin(a),0],[-sin(a),cos(a),0],[0,0,1]])*np.asarray(obj['scale'])[:,None]
        self.inverse=np.linalg.inv(self.frame)
        self.z=self.lvl*3.6+.197
        self.rise=[1.925,2.148,1.816,1.647,2.218,1.982,2.274,1.681][self.kind]
        self.hip=.374 if self.kind in (1,4,6) else 0.
        self.g=B-self.hip*B*.87
    def local(self,pts):return (pts-self.p)@self.inverse
    def world(self,x,y,z):return self.p+np.array([x,y,z])@self.frame
    def inside(self,pts):
        x,y,z=self.local(pts).T
        u=np.maximum(0.,1.-np.abs(x)/A)
        if self.hip:
            h=np.maximum(0.,(B-np.abs(y))/(B*.87))
            u=np.where(np.abs(y)>self.g,np.minimum(u,h),u)
        f=np.clip((np.abs(y)-.64*B)/(.36*B),0.,1.)
        stop=self.z+self.rise*(.47*u+.53*u*u)+(1-u)**1.8*f*f*.235+.081
        from shared_walls import SETBACK
        width=B-SETBACK*np.isin(np.sign(y),self.flush)
        return ((np.abs(y)<width)&(np.abs(x)<A)&(z<stop)&(z>self.z-.14))|((np.abs(x)<4.2)&(np.abs(y)<4.2)&(z<self.z))
    def samples(self,s):
        return np.stack([self.world(x,s*(self.g+depth),self.z+self.rise-d)
              for x in (-.14,0,.14) for depth in (.07,.107) for d in (.071,.311,.523,.717,.88)])
    def lens(self,s,side=0.,height=-.51,depth=2.48,aim=-.495):
        return (self.world(side,s*(self.g+depth),self.z+self.rise+height),
                self.world(0,s*(self.g+.021),self.z+self.rise+aim))
def roofs():
    src=json.loads(DATA.read_text(encoding='utf8'))
    return [Roof(q,j) for j,q in enumerate(a for a in src['objects'] if a['mesh'].startswith(('Shop1_','Shop2_')))]
def survey():
    all_roofs=roofs()
    sides=[]
    for a in all_roofs:
        for s in (-1,1):
            if s in a.flush:continue
            pts=a.samples(s)
            front=np.stack([a.lens(s,side=1.19,height=-.68,depth=u)[0] for u in (1,2,3,4,5)])
            near=[b for b in all_roofs if b.id!=a.id and np.linalg.norm(b.p-a.p)<31.]
            projected={b.id:int(b.inside(pts).sum()) for b in near if np.any(b.inside(pts))}
            back=[b.id for b in near if np.any(b.inside(front))]
            sides.append(dict(id=a.id,mesh=a.name,x=float(a.p[0]),y=float(a.p[1]),end=s,screened=projected,vista_blocks=back))
    (ROOT/'QA/GableSurvey.json').write_text(json.dumps(sides,indent=1))
    print('Sites',len(all_roofs),'open ends',len(sides),'closed',2*len(all_roofs)-len(sides),'screened',sum(bool(p['screened']) for p in sides))
    for k in range(8):
        print(k,[(p['id'],p['end']) for p in sides if not p['screened'] and not p['vista_blocks'] and all_roofs[p['id']].style==k][:5])
if __name__=='__main__':survey()
