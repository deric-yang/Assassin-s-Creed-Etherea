"""QA-only turntable and posed orthogonal camera renders. Not used as game assets."""
import sys, argparse, io, json
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'Tools'))
from inspect_rig import GLB
from render_motion import scene_at
# A small depth-buffered CPU camera keeps QA available without an interactive graphics context.
def view(s,a,at,h,w=418,px=500):
    angle=np.radians(a)
    forward=np.array([np.sin(angle),.08,np.cos(angle)])
    forward/=np.linalg.norm(forward)
    right=np.cross([0,1,0],forward);right/=np.linalg.norm(right)
    up=np.cross(forward,right)
    m=np.eye(4)
    m[:3,:3]=np.stack([right,up,forward],axis=1)
    m[:3,3]=at+forward*h*1.54
    s.camera_transform=m
    W,H=w*2,px*2
    rgb=np.zeros((W*H,3),np.uint8)
    rgb[:]=[45,54,65]
    depth=np.full(W*H,-1e9)
    for model in s.geometry.values():
        xyz=(model.vertices-at)@m[:3,:3]*(H*.91/h)
        xyz[:,1]*=-1
        xyz[:,:2]+=[W*.5,H*.5]
        triangles=xyz[model.faces]
        normal=np.cross(triangles[:,1]-triangles[:,0],triangles[:,2]-triangles[:,0])
        use=np.where(normal[:,2]<-.001)[0]
        uv=model.visual.uv
        tex=np.asarray(model.visual.material.image.convert("RGB"))
        for batch in range(0,len(use),900):
            faces=use[batch:batch+900]
            tri=triangles[faces]
            lo=np.maximum(np.floor(tri[:,:,:2].min(1)).astype(int),[0,0])
            hi=np.minimum(np.ceil(tri[:,:,:2].max(1)).astype(int),[W-1,H-1])
            dim=np.maximum(hi-lo+1,0);count=dim[:,0]*dim[:,1]
            i=np.repeat(np.arange(len(tri)),count)
            if not len(i):continue
            offset=np.arange(len(i))-(np.cumsum(count)-count)[i]
            x=lo[i,0]+offset%dim[i,0];y=lo[i,1]+offset//dim[i,0]
            a,b,c=tri[:,0],tri[:,1],tri[:,2]
            det=(b[:,1]-c[:,1])*(a[:,0]-c[:,0])+(c[:,0]-b[:,0])*(a[:,1]-c[:,1])
            dx=x-c[i,0];dy=y-c[i,1]
            l=((b[i,1]-c[i,1])*dx+(c[i,0]-b[i,0])*dy)/det[i]
            k=((c[i,1]-a[i,1])*dx+(a[i,0]-c[i,0])*dy)/det[i]
            ok=(l>=0)&(k>=0)&(l+k<=1)
            indices=(y[ok]*W+x[ok])
            f=faces[i[ok]]
            bary=np.stack([l[ok],k[ok],1-l[ok]-k[ok]],axis=1)
            z=(bary*triangles[f,:,2]).sum(1)
            np.maximum.at(depth,indices,z)
            ok=depth[indices]==z
            f=f[ok];indices=indices[ok];bary=bary[ok]
            coords=np.einsum('ij,ijk->ik',bary,uv[model.faces[f]])
            col=tex[((1-coords[:,1])*tex.shape[0]).astype(int)%tex.shape[0],(coords[:,0]*tex.shape[1]).astype(int)%tex.shape[1]]
            norm=np.einsum('ij,ijk->ik',bary,model.vertex_normals[model.faces[f]])@m[:3,:3]
            lum=.6+.62*np.maximum(0,norm@[-.43,.65,.62])+.25*np.maximum(0,norm@[.91,.3,-.21])
            rgb[indices]=np.clip(col*lum[:,None],0,255)
    assert np.sum(depth>-1e8)>2500
    return Image.fromarray(rgb.reshape(H,W,3)).resize((w,px),Image.Resampling.LANCZOS)
def document(name,rev,clips):
    src=ROOT/'SourceAssets/Characters'/name/'Prepared'/rev/(name+'.glb')
    g=GLB(src)
    path=ROOT/'QA'/name/rev
    path.mkdir(exist_ok=True,parents=True)
    h=float(json.loads((src.parent/'motion.json').read_text())['height_cm'])/100
    samples=[]
    for item in clips:
        clip,a,time=item.split(',')
        anim=next(n for n in g.doc['animations'] if n['name']==clip)
        duration=max(float(g.accessor(s['input']).max()) for s in anim['samplers'])
        s=scene_at(g,anim,duration*float(time))
        frame=view(s,float(a),[0,h*.51,0],h)
        samples.append(frame)
        ImageDraw.Draw(frame).text((10,12),f'{name} / {clip}  {time}',fill='white')
        frame.save(path/(clip+'_'+a+'_'+time+'.png'))
        print(clip,a,time, np.round(s.bounds[:,1],3),flush=True)
    sheet=Image.new('RGB',(418*min(4,len(samples)),500*((len(samples)+3)//4)),(32,38,46))
    for i,im in enumerate(samples):sheet.paste(im,((i%4)*418,(i//4)*500))
    sheet.save(path/'poses.jpg',quality=94)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('name');p.add_argument('--rev',default='r01')
    p.add_argument('--clips',nargs='+',default=['Rest,0,0','Walk,35,.23','Run,170,.13','Jog,65,.42','Climb,75,.45','Dive,90,.55','Gaze,0,0','Land,40,.3'])
    a=p.parse_args()
    document(a.name,a.rev,a.clips)
