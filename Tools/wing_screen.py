"""Verify silhouette clearance at the delivered aspect ratio. Units are fractions of the screen."""
from flight_truth import *
from scipy.spatial import ConvexHull

def bounds(p,cams,aspect=16/9):
    eye=cams[:,:3];forward=unit(cams[:,3:6]-eye)
    right=unit(np.cross(Z,forward))
    up=np.cross(forward,right)
    cs=np.stack([right,-up,forward],axis=-1)
    ratio=2.*np.tan(cams[:,6,None,None]*pi/360.)
    extent=[]
    for j,part in enumerate(PARTS):
        v=verts(part)
        silhouette=v[ConvexHull(v).vertices]
        ray=(vertex(p[:,j],silhouette)-eye[:,None,:])@cs
        on=ray[:,:,:2]/(ratio*ray[:,:,2:])*[1,aspect]+.5
        if np.any(ray[...,2]<.001):raise ValueError('bird behind camera')
        extent.append(np.concatenate([on.min(axis=1),on.max(axis=1)],axis=-1))
    out=np.stack(extent)
    edges=np.concatenate([out[:,:,:2].min(axis=0),out[:,:,2:].max(axis=0)],axis=-1)
    return edges
def inspect(p,cams,aspect=16/9):
    report=[]
    for shot,ids in enumerate(([0],[0],[0],[0],[0,1],[0],[1],range(20))):
        active=cams[:,7]==shot
        boxes=np.stack([bounds(p[active,i],cams[active],aspect) for i in ids])
        edge=np.minimum(boxes[:,:,:2],1.-boxes[:,:,2:])
        bottom=edge.min(axis=(0,2))
        loss=T[active][bottom.argmin()]
        outer=np.array([boxes[:,:,0].min(),boxes[:,:,1].min(),boxes[:,:,2].max(),boxes[:,:,3].max()])
        ratio=(boxes[:,:,2:]-boxes[:,:,:2]).max(axis=-1)
        median=float(np.round(np.median(ratio),4))
        report.append(dict(shot=shot,screen=outer.round(4).tolist(),margin=round(float(edge.min()),5),
                    at=round(float(loss),4),median=median))
    return report

def main():
    raw=np.fromfile(FILE,dtype='<f4').reshape(len(T),281,8)
    p=raw[:,:280].reshape(len(T),20,14,8)
    for item in inspect(p,raw[:,-1]):print(item)
if __name__=='__main__':main()
