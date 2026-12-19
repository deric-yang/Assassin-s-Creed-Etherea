"""Pose review using the two actual exported meshes. Does not run any UE shading."""
import io,argparse
from mantle_fit import SRC,DEST,ROOT,GLB,sample,np
from PIL import Image,ImageDraw
import moderngl as gl
from functools import lru_cache

@lru_cache(maxsize=6)
def tested(path):return GLB(path)

def pose(lib,name,t):
    clip=next(c for c in lib.doc['animations'] if c['name']==name)
    duration=max(float(lib.accessor(x['input']).max()) for x in clip['samplers'])
    skin=lib.doc['skins'][0]
    bind=lib.accessor(skin['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
    frames=np.stack(sample(lib,clip,t*duration))
    return frames[skin['joints']]@bind

class Loft:
    def __init__(self,w,h):
        self.w=w;self.h=h
        self.ctx=c=gl.create_standalone_context(require=330)
        self.fb=c.simple_framebuffer((w*2,h*2),components=3)
        self.fb.use()
        self.prog=c.program(vertex_shader="""
        #version 330
        in vec3 p, n;
        in vec2 uv;
        in vec4 metal, joints, weights;
        in float rough;
        uniform mat4 transforms[23];
        uniform mat3 camera;
        uniform vec3 origin;
        uniform vec2 scale;
        out vec3 normal;
        out vec2 texcoord;
        out vec4 mat;
        out float grit;
        void main(){
          mat4 tr=mat4(0.);
          for(int k=0;k<4;++k)tr+=transforms[int(joints[k])]*weights[k];
          vec3 world=(tr*vec4(p,1.)).xyz;
          normal=camera*mat3(tr)*n;
          vec3 a=camera*(world-origin);
          gl_Position=vec4(a.xy*scale,-a.z*.35,1.);
          texcoord=uv;mat=metal;grit=rough;
        }""",fragment_shader="""
        #version 330
        uniform sampler2D cloth;
        uniform bool original;
        in vec3 normal;
        in vec2 texcoord;
        in vec4 mat;
        in float grit;
        out vec4 frag;
        void main(){
          vec3 N=normalize(normal);
          if(N.z<0.)N=-N;
          vec3 d=normalize(vec3(-.65,.64,.62));
          vec3 L=vec3(.25,.31,.38)+vec3(1.76,1.69,1.51)*max(0.,dot(N,d));
          L+=vec3(.68,.59,.5)*max(0.,dot(N,normalize(vec3(.7,.2,.23))));
          vec3 base=original?pow(texture(cloth,texcoord).rgb,vec3(2.2)):mat.rgb;
          float r=original?.57:grit;
          float m=original?.03:mat.a;
          float spec=pow(max(0.,dot(N,normalize(d+vec3(0.,0.,1.)))),mix(94.,9.,r));
          float rim=pow(1.-min(1.,N.z),4.);
          vec3 C=base*L+(vec3(.073)+base*(m*1.52))*spec+.056*vec3(.67,.84,1.)*rim;
          frag=vec4(pow(C/(C+vec3(.93)),vec3(.4545)),1.);
        }""")
        hero=tested(SRC)
        garment=tested(DEST/'NightPost.glb')
        doc=hero.doc
        i=doc['materials'][0]['pbrMetallicRoughness']['baseColorTexture']['index']
        im=doc['images'][doc['textures'][i]['source']]
        view=doc['bufferViews'][im['bufferView']]
        data=hero.binary[view.get('byteOffset',0):][:view['byteLength']]
        tex=Image.open(io.BytesIO(data)).convert('RGB')
        self.tex=c.texture(tex.size,3,tex.tobytes())
        self.tex.build_mipmaps()
        self.tex.use()
        self.parts=[]
        for body,f in enumerate([hero,garment]):
            assert doc['skins'][0]['joints']==f.doc['skins'][0]['joints']
            for prim in f.doc['meshes'][0]['primitives']:
                a={name:f.accessor(k) for name,k in prim['attributes'].items()}
                count=len(a['POSITION'])
                if not body:mat=np.zeros((count,5))
                else:
                    mat=np.column_stack([a['TEXCOORD_1'],a['TEXCOORD_2'],a['TEXCOORD_3'][:,0]])
                    mat[:,[1,3]]=1-mat[:,[1,3]]
                idx=f.accessor(prim['indices']).astype('u4')
                attr=np.column_stack([a['POSITION'],a['NORMAL'],a['TEXCOORD_0'],mat,a['JOINTS_0'],a['WEIGHTS_0']]).astype('f4')
                b=c.buffer(attr.tobytes())
                vao=c.vertex_array(self.prog,[(b,'3f 3f 2f 4f 1f 4f 4f','p','n','uv','metal','rough','joints','weights')],index_buffer=c.buffer(idx.tobytes()))
                self.parts.append(vao)
        self.ctx.enable(gl.DEPTH_TEST)
    def frame(self,tr,yaw,pitch=5,size=2.,point=(0,.908,0),modes=(0,1,2)):
        a=np.radians(yaw)
        p=np.radians(pitch)
        forward=[np.sin(a)*np.cos(p),np.sin(p),np.cos(a)*np.cos(p)]
        right=[np.cos(a),0,-np.sin(a)]
        up=np.cross(forward,right)
        camera=np.column_stack((right,up,forward))
        self.prog['camera'].write(camera.astype('f4').tobytes())
        self.prog['transforms'].write(tr.transpose(0,2,1).astype('f4').tobytes())
        self.prog['origin'].value=point
        self.prog['scale'].value=(2.*self.h/self.w/size,2./size)
        self.fb.clear(.25,.285,.303,1)
        for k in modes:
            self.prog['original'].value=k==0
            self.parts[k].render()
        return Image.frombytes('RGB',self.fb.size,self.fb.read(components=3,alignment=1)).transpose(Image.Transpose.FLIP_TOP_BOTTOM).resize((self.w,self.h),Image.Resampling.LANCZOS)

if __name__=='__main__':
    args=argparse.ArgumentParser()
    args.add_argument('label')
    args.add_argument('--close',action='store_true')
    args.add_argument('--without',action='store_true')
    args.add_argument('--hide',action='store_true')
    args.add_argument('--poses',nargs='+',default=['Rest,0,.3','Rest,102,.3','Rest,180,.3','Walk,160,.59','Run,170,.23','Climb,205,.41','Sail,163,.12','Land,75,.29','Sit,73,.4,Pier01','Sit,178,.7,Pier01','Drive,176,.26,Drive01','Tuck,51,.41'])
    a=args.parse_args()
    w,h=(535,520) if a.close else (395,495)
    c=Loft(w,h)
    tiles=Image.new('RGB',(min(4,len(a.poses))*w,h*((len(a.poses)+3)//4)))
    for i,s in enumerate(a.poses):
        name,angle,time,*options=s.split(',')
        lib=tested(SRC.parents[1]/options[0]/SRC.name if options else SRC)
        tr=pose(lib,name,float(time))
        modes=(0,) if a.without else ((0,1) if a.hide else (0,1,2))
        im=c.frame(tr,float(angle),6,1.18 if a.close else 1.971,(0,1.303 if a.close else .893,0),modes)
        ImageDraw.Draw(im).text((10,11),s,fill='#eae4d5')
        tiles.paste(im,((i%4)*w,(i//4)*h))
    tiles.save(ROOT/'QA'/(a.label+'.jpg'),quality=96)
