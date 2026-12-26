"""Compare real GLB surfaces, arm weights and moving sleeve silhouettes before UE review.
The front plate is deliberately unlit. Directional shading and colour variants
are tested separately in the engine. This tool has no runtime dependencies.
"""
from pathlib import Path
import argparse,io,json,math
import numpy as np
from PIL import Image,ImageDraw
import moderngl as gl
from stride_rig import Rig,ROOT,mag

OUT=ROOT/'QA'/'Thread'
VERT="""
#version 330
in vec3 Pos;
in vec2 Coord;
in vec3 Normal;
uniform mat3 Cam;
uniform vec3 Focus;
uniform vec2 Scale;
out vec2 ST;
out vec3 N;
void main(){
    vec3 p=Cam*(Pos-Focus);
    gl_Position=vec4(p.xy*Scale,-p.z*.37,1.);
    ST=Coord;
    N=Cam*Normal;
}"""
FRAG="""
#version 330
in vec2 ST;
in vec3 N;
uniform sampler2D Pigment;
uniform float Flat;
out vec4 Colour;
void main(){
    vec3 tex=texture(Pigment,ST).rgb;
    vec3 norm=normalize(N);
    float level=max(0.,dot(norm,normalize(vec3(.22,.68,.9))));
    Colour=vec4(tex*mix(.61+.53*level,1.,Flat),1.);
}"""

def textile(r):
    g=r.g
    doc=g.doc
    mat=doc['materials'][r.prim.get('material',0)]
    index=mat['pbrMetallicRoughness']['baseColorTexture']['index']
    idx=doc['textures'][index]['source']
    b=doc['bufferViews'][doc['images'][idx]['bufferView']]
    start=b.get('byteOffset',0)
    return Image.open(io.BytesIO(g.binary[start:start+b['byteLength']])).convert('RGB')

class Bench:
    def __init__(self):
        self.ctx=c=gl.create_standalone_context(require=330)
        c.enable(gl.DEPTH_TEST|gl.CULL_FACE)
        self.prog=c.program(vertex_shader=VERT,fragment_shader=FRAG)
        self.buffers={}
    def mount(self,skin,material):
        c=self.ctx
        img=textile(material)
        self.tex=c.texture(img.size,3,img.tobytes(),alignment=1)
        self.tex.build_mipmaps()
        self.tex.filter=(gl.LINEAR_MIPMAP_LINEAR,gl.LINEAR)
        self.buf=c.buffer(reserve=len(skin.uv)*8*4,dynamic=True)
        self.idx=c.buffer(skin.tri.astype('u4'))
        self.vao=c.vertex_array(self.prog,[(self.buf,'3f 3f 2f','Pos','Normal','Coord')],self.idx)
        self.r=skin
    def release(self):
        for part in (self.tex,self.vao,self.buf,self.idx):part.release()
    def plate(self,target,yaw,height,w=260,h=380,unlit=0.,m=None,frame=0):
        r=self.r
        if m is not None:
            q,n=r.skin(m,frame=frame,normals=True)
            v=q[0];normal=n[0]
        else:v=r.v;normal=r.n
        c=self.ctx
        self.buf.write(np.hstack([v,normal,r.uv]).astype('f'))
        if (w,h) not in self.buffers:self.buffers[w,h]=c.simple_framebuffer((2*w,2*h),components=3)
        fbo=self.buffers[w,h]
        fbo.use()
        fbo.clear(.117,.15,.18)
        a=math.radians(yaw)
        s,t=math.sin(a),math.cos(a)
        self.prog['Cam'].value=(t,0,s,0,1,0,-s,0,t)
        self.prog['Focus'].value=tuple(target)
        self.prog['Scale'].value=(2*h/(w*height),2/height)
        self.prog['Flat'].value=unlit
        self.tex.use()
        self.vao.render()
        return Image.frombytes('RGB',fbo.size,fbo.read(components=3,alignment=1)).transpose(Image.Transpose.FLIP_TOP_BOTTOM).resize((w,h),Image.Resampling.LANCZOS)

# Mid-sleeve strain is not a judgement of art quality. Report it separately
# from visual inspection. Exclude degenerate triangles and tiny decoration.
def sleeve(r,m):
    selected=r.weight([k+'_'+s for k in ('upperarm','lowerarm','hand') for s in 'lr'])>.38
    a,b,c=r.tri[selected[r.tri].all(1)].T
    a,b=np.r_[a,b,c],np.r_[b,c,a]
    lengths=mag(r.v[a]-r.v[b])
    keep=lengths>.007
    a,b,lengths=a[keep],b[keep],lengths[keep]
    ix,q=np.unique(np.stack([a,b]),return_inverse=True)
    p=r.skin(m,ix=ix)[::max(1,m.n//14)]
    aa,bb=q.reshape(2,-1)
    rat=mag(p[:,aa]-p[:,bb])/lengths
    return [round(float(v),3) for v in np.percentile(rat,[1,50,99,99.9])]

def cast():
    return list(json.loads((ROOT/'Content/River/Data/Gaits.json').read_text(encoding='utf8')))

def review(names,prefix='First',rev='Flow',material='Flow',poses=('Walk','Talk','Carry')):
    OUT.mkdir(parents=True,exist_ok=True)
    bench=Bench()
    metrics={}
    for first in range(0,len(names),4):
        take=names[first:first+4]
        panel=Image.new('RGB',(576+len(poses)*294,380*len(take)),(19,27,30))
        for j,key in enumerate(take):
            r=Rig(key,rev)
            cloth=r if material==rev else Rig(key,material)
            bench.mount(r,cloth)
            head=r.v[r.weight(['Head'])>.4]
            mid=np.median(head[head[:,2]>head[:,2].max()-.025],axis=0)
            mid[1]=np.median(head[:,1])-.016
            body=(0.,r.h*.485,0.)
            face=bench.plate(mid,0,.21*r.h,282,322,1.)
            panel.paste(face,(2,380*j+40))
            panel.paste(bench.plate(body,0,r.h*1.11,288,376),(286,380*j))
            row=metrics[key]=dict(height=round(r.h,4),faces=len(r.tri),motion={})
            for i,label in enumerate(poses):
                label=label if label in r.tracks else next(iter(r.tracks))
                m=r.read(label)
                frame=int(m.n*[.27,.65,.62,.24][i%4])
                row['motion'][label]=sleeve(r,m)
                plate=bench.plate(body,[-39,20,59,-91][i%4],r.h*1.12,292,376,m=m,frame=frame)
                panel.paste(plate,(576+294*i,380*j))
            ImageDraw.Draw(panel).text((6,j*380+10),key+'   '+str(len(r.tri)),fill=(228,220,198),font_size=19)
            print(key,row['motion'],flush=True)
            bench.release()
        panel.save(OUT/(prefix+str(first//4)+'.jpg'),quality=94,subsampling=0)
    (OUT/(prefix+'.json')).write_text(json.dumps(metrics,indent=2))
if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('keys',nargs='*')
    ap.add_argument('--tag',default='First')
    ap.add_argument('--revision',default='Flow')
    ap.add_argument('--poses',nargs='+',default=('Walk','Talk','Carry'))
    opt=ap.parse_args()
    review(opt.keys or cast(),opt.tag,opt.revision,poses=opt.poses)
