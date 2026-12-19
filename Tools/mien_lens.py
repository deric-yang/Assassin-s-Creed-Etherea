"""Quick studio renders for fitting eyes, lips and jaw in three dimensions.
The lighting is an approximation. Use RiverProbe for engine acceptance.
"""
from mien_shapes import *
import mien_eye
import moderngl as gl
import math
VERT=r"""
#version 330
in vec3 P;
in vec3 N;
in vec2 UV;
in vec2 Zone;
in vec2 Landmark;
uniform vec3 EyeLine;
uniform vec3 Side;
uniform vec3 Rise;
uniform vec3 Target;
uniform float Scale;
out vec3 Norm;
out vec2 ST;
out vec2 Key;
out vec2 Local;
void main(){
    vec3 r=P-Target;
    gl_Position=vec4(Scale*dot(Side,r),Scale*dot(Rise,r),-dot(EyeLine,r),1.);
    Norm=N;ST=UV;Key=Zone;Local=Landmark;
}"""
PIX=r"""
#version 330
in vec3 Norm;
in vec2 ST;
in vec2 Key;
in vec2 Local;
uniform sampler2D Linen;
uniform float GazeH;
uniform float GazeV;
uniform vec3 EyeLine;
out vec4 Pixel;
#define lerp mix
#define modulus mod
#define float2 vec2
#define float3 vec3
#define float4 vec4
#define saturate(A) clamp(A,0.,1.)
vec4 expression(vec2 Zone,vec2 FaceCoord,vec3 Source){
@EYE
}
vec3 colour(vec2 Zone,vec3 Source){
@ARCH
return Source;
}
void main()
{
    vec3 source=pow(texture(Linen,ST).rgb,vec3(2.2));
    vec4 eye=expression(Key,Local,source);
    vec3 base=colour(Key,eye.rgb);
    vec3 N=normalize(Norm);
    vec3 lit=normalize(vec3(-.52,.76,.47));
    vec3 fill=normalize(vec3(.74,.13,.61));
    vec3 sky=vec3(.178,.199,.253);
    vec3 key=vec3(1.25,1.11,1.)*(.031+.969*max(0.,dot(N,lit)));
    vec3 back=vec3(.131,.142,.16)*max(0.,dot(N,fill));
    vec3 halfv=normalize(lit+EyeLine);
    float clear=pow(max(0.,dot(N,halfv)),23.);
    float highlight=pow(max(0.,dot(N,halfv)),138.)*eye.a;
    vec3 result=base*(key+sky+back)+vec3(.028*clear+.37*highlight);
    if(Key.x>1.5)result=base*.86;
    Pixel=vec4(pow(result,vec3(1./2.2)),1.);
}
"""
def normals(pos,f):
    a,b,c=pos[f].transpose(1,0,2)
    tri=np.cross(b-a,c-a)
    n=np.zeros_like(pos)
    for side in f.T:np.add.at(n,side,tri)
    return unit(n)
class Lens:
    def __init__(self,name,res=340,paint=False):
        self.mesh=m=model(name)
        cfg=POSES[name]
        self.pivot=np.round(m.source.at,3)+BASIS[:,1]*((cfg.left[1]+cfg.mouth[1])*.5-180.)/UNIT
        self.ctx=c=gl.create_standalone_context(require=330)
        self.res=res
        self.fbo=c.simple_framebuffer((res*2,res*2),components=3)
        source=mien_eye.style(m.feature)
        pix=PIX
        if paint:
            from mien_paint import surface
            source=surface(name,m.feature,source)
            pix=PIX.replace('uniform float GazeH;', 'uniform vec3 Weather;uniform float Inlay;uniform float GazeH;')
        p=c.program(vertex_shader=VERT,fragment_shader=pix.replace('@EYE',source).replace('@ARCH',mien_eye.ARCH))
        self.p=p
        img=m.source.model.visual.material.image
        self.tex=c.texture(img.size,3,img.tobytes())
        self.tex.build_mipmaps()
        self.tex.filter=(gl.LINEAR_MIPMAP_LINEAR,gl.LINEAR)
        self.buf=c.buffer(reserve=len(m.uv)*6*4,dynamic=True)
        pattern=c.buffer(np.hstack([m.uv,m.mat,m.landmarks]).astype('f'))
        idx=c.buffer(m.faces.astype('u4'))
        self.vao=c.vertex_array(p,[(self.buf,'3f 3f','P','N'),(pattern,'2f 2f 2f','UV','Zone','Landmark')],idx)
        start=m.shape[0]
        ref=normals(start,m.skinfaces)
        fields=[]
        for d in m.shape[1:]:
            n=normals(start+d,m.skinfaces)
            w=ramp(.00001,.00054,np.linalg.norm(d,axis=1))
            dn=unit(m.nz+w[:,None]*(n-ref))-m.nz
            dn[m.boundary:]=0.
            fields.append(dn)
        self.dn=np.array(fields)
        c.enable(gl.DEPTH_TEST|gl.CULL_FACE)
    def render(self,pose=(),yaw=0.,pitch=4.,gaze=(0.,0.),scale=8.81,focus=0,colours=None):
        m,c,p=self.mesh,self.ctx,self.p
        u=np.zeros(len(self.dn)); u[:len(pose)]=pose
        blend=lambda cubes:np.einsum('i,ijk->jk',u,cubes)
        xyz=m.shape[0]+blend(m.shape[1:])
        nz=unit(m.nz+blend(self.dn))
        self.buf.write(np.hstack([xyz,nz]).astype('f'))
        a,b=np.radians([yaw,pitch])
        z=np.array([math.sin(a)*math.cos(b),math.sin(b),math.cos(a)*math.cos(b)])
        x=sculpt.unit(np.cross([0.,1.,0.],z))
        y=np.cross(z,x)
        p['Target'].value=tuple(self.pivot+BASIS[:,1]*focus/UNIT)
        for code,d in zip(('EyeLine','Side','Rise'),[z,x,y]):p[code].value=tuple(d)
        p['Scale'].value=scale
        if colours is not None:
            p['Weather'].value=tuple(colours[:3])
            p['Inlay'].value=colours[3]
        p['GazeH'].value=gaze[0];p['GazeV'].value=gaze[1]
        self.fbo.use()
        self.fbo.clear(.117,.153,.193)
        self.tex.use()
        self.vao.render()
        pix=Image.frombytes('RGB',self.fbo.size,self.fbo.read(components=3,alignment=1))
        return pix.transpose(Image.Transpose.FLIP_TOP_BOTTOM).resize((self.res,self.res),Image.Resampling.LANCZOS)
    def close(self):
        self.fbo.release()
        self.tex.release()
        self.vao.release()
        self.buf.release()
        self.ctx.release()
LOOKS=[([],0,4,(0,0)),([.637,.09,.17,.03,.57],-27,2,(-.84,.23)),([.25,.23,.67,.08,.57],28,15,(.81,-.42)),
       ([.84,0,.04,.0,.77],0,-9,(.08,.1)),([.31,.09,.52,1.,.25],-13,8,(-.11,.1)),([.64,.69,.03,.1,.21],-41,1,(.12,-.1))]
def table(name,tag='Studio',n=302):
    q=Lens(name,n)
    board=Image.new('RGB',(3*n,2*n))
    for j,args in enumerate(LOOKS):
        pic=q.render(*args)
        board.paste(pic,(j%3*n,j//3*n))
    board.save(PANELS/(name+tag+'.jpg'),quality=97,subsampling=0)
    q.close()
    print(name,tag,flush=True)
if __name__=='__main__':
    for word in sys.argv[1:]:table(*word.split(':'))
