"""Inspect dressed silhouettes in true bind and reposed geometry."""
from stride_studio import *
from stride_garb import PAL,DEST
import copy

def ward(r):
    outfit=copy.copy(r)
    with np.load(DEST/'Windward.npz') as data:
        outfit.v=data['p'];outfit.n=data['N'];outfit.tri=data['f']
        outfit.w=data['w'];outfit.j=data['j'];outfit.part=data['names'];outfit.dye=data['mat']
    return outfit
class Fit(Studio):
    def __init__(self,r,width=348,height=516):
        super().__init__(r,width,height)
        g=self.c
        self.k=o=ward(r)
        self.view=o.tri.ravel()
        tex=g.texture((len(PAL),1),3,b''.join(bytes.fromhex(x[0])for x in PAL.values()))
        self.palette=tex
        tex.filter=(moderngl.NEAREST,moderngl.NEAREST)
        self.extra=g.buffer(reserve=24*len(self.view),dynamic=True)
        us=np.repeat((o.dye+.5)/len(PAL),3)
        self.dye=g.buffer(np.stack([us,us*0+.5],1).astype('f'))
        self.layers=g.vertex_array(self.p,[(self.extra,'3f 3f','Vertex','Normal'),(self.dye,'2f','Tex')])
    def overlay(self,m,i):
        if m is None:v,n=self.k.v,self.k.n
        else:v,n=[a[0] for a in self.k.skin(m,frame=i,normals=True)]
        self.extra.write(np.hstack([v,n])[self.view].astype('f'))
        self.palette.use()
        self.layers.render()
    def close(self):
        for x in (self.layers,self.dye,self.extra,self.palette):x.release()
        super().close()
def fitting(tag='Fittings',poses=(None,'Run','Walk','Ascend'),angles=(0,60,164,-63),w=337,h=491):
    r=Rig('FerryRunner','Flow')
    fit=Fit(r,w,h)
    out=Image.new('RGB',((w+2)*len(angles),(h+2)*len(poses)),'#1a2228')
    for y,k in enumerate(poses):
        m=r.read(k) if k else None
        for x,z in enumerate(angles):
            f=int((m.n-1)*x/len(angles)) if m else 0
            img=fit.render(m,f,angle=z,height=1.32 if not k else None,centre=np.array([0.,1.23,0.]) if not k else None)
            out.paste(img,(x*(w+2),y*(h+2)))
    fit.close()
    out.save(CACHE/(tag+'.jpg'),quality=96,subsampling=0)
if __name__=='__main__':fitting()
