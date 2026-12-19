"""Off-line pose studio. Orthographic views of the exact skinned triangles.
No camera shake or cloth simulation. Grid spacing 10 cm at the root plane.
"""
from stride_rig import *
from PIL import Image,ImageFont,ImageDraw
import io,math,moderngl
VERT="""#version 330
in vec3 Vertex;in vec3 Normal;in vec2 Tex;
uniform vec3 Eye;uniform vec3 Side;uniform vec3 Rise;uniform vec3 Centre;
uniform vec2 Scale;
out vec3 N;out vec2 UV;out vec3 World;
void main(){
 vec3 v=Vertex-Centre;
 gl_Position=vec4(dot(v,Side)*Scale.x,dot(v,Rise)*Scale.y,-.36*dot(Eye,v),1.);
 N=Normal;UV=Tex;World=Vertex;
}
"""
PIX="""#version 330
in vec3 N;in vec2 UV;in vec3 World;
uniform vec3 Eye;uniform sampler2D Cloth;
out vec4 Pixel;
void main(){
 vec3 n=normalize(N);
 vec3 a=pow(max(texture(Cloth,UV).rgb,vec3(.004)),vec3(2.2));
 vec3 key=normalize(vec3(-.78,.92,.81));
 vec3 second=normalize(vec3(.85,.76,-.61));
 vec3 light=vec3(.281,.302,.34)+vec3(1.016,.966,.94)*max(0.,dot(n,key))+
             vec3(.691,.783,.99)*max(0.,dot(n,second))+.22*max(0.,dot(n,Eye));
 vec3 c=a*light+vec3(.048)*pow(max(.0,dot(n,normalize(key+Eye))),36.);
 c=mix(c,vec3(.86,.046,.031),smoothstep(.002,.007,-World.y)*.884);
 Pixel=vec4(pow(c,vec3(1./2.2)),1.);
}
"""
class Studio:
    def __init__(self,r,width=260,height=376,sub=2):
        self.r=r
        g=r.g;doc=g.doc
        im=doc['materials'][0]['pbrMetallicRoughness']['baseColorTexture']['index']
        vw=doc['bufferViews'][doc['images'][doc['textures'][im]['source']]['bufferView']]
        i=vw.get('byteOffset',0)
        pic=Image.open(io.BytesIO(g.binary[i:i+vw['byteLength']])).convert('RGB')
        c=self.c=moderngl.create_standalone_context(require=330)
        self.w=width;self.h=height;self.s=sub
        self.fbo=c.simple_framebuffer((width*sub,height*sub),components=3)
        p=self.p=c.program(vertex_shader=VERT,fragment_shader=PIX)
        self.tex=c.texture(pic.size,3,pic.tobytes())
        self.tex.build_mipmaps()
        self.tex.filter=(moderngl.LINEAR_MIPMAP_LINEAR,moderngl.LINEAR)
        self.buf=c.buffer(reserve=len(r.v)*6*4,dynamic=True)
        self.uv=c.buffer(r.uv.astype('f'))
        self.indices=c.buffer(r.tri.astype('u4'))
        self.o=c.vertex_array(p,[(self.buf,'3f 3f','Vertex','Normal'),(self.uv,'2f','Tex')],self.indices)
        c.enable(moderngl.DEPTH_TEST)
    def render(self,m=None,i=0,angle=0.,pitch=1.,height=None,centre=None,joints=False,raw=None):
        r=self.r
        height=r.h*1.187 if height is None else height
        if centre is None:centre=np.array([0.,r.h*.48,0.])
        if raw is not None:v,n=raw
        elif m is not None:
            a,b=r.skin(m,None,i,True)
            v,n=a[0],b[0]
        else:v,n=r.v,r.n
        self.buf.write(np.hstack([v,n]).astype('f'))
        a,b=np.deg2rad([angle,pitch])
        e=np.array([math.sin(a)*math.cos(b),math.sin(b),math.cos(a)*math.cos(b)])
        u=unit(np.cross([0.,1.,0.],e))
        y=np.cross(e,u)
        for name,k in zip(('Eye','Side','Rise','Centre'),(e,u,y,centre)):self.p[name].value=tuple(k)
        self.p['Scale'].value=(2*self.h/self.w/height,2./height)
        self.fbo.use()
        self.fbo.clear(.115,.146,.175)
        self.tex.use()
        self.o.render()
        if getattr(self,"overlay",None):self.overlay(m,i)
        page=Image.frombytes('RGB',self.fbo.size,self.fbo.read(components=3,alignment=1)).transpose(Image.Transpose.FLIP_TOP_BOTTOM)
        draw=ImageDraw.Draw(page,'RGBA')
        def xy(p):
            pp=p-centre
            return ((self.w*.5+np.dot(pp,u)*self.h/height)*self.s,(self.h*.5-np.dot(pp,y)*self.h/height)*self.s)
        line=xy(np.zeros(3))[1]
        draw.line((0,line,self.w*self.s,line),fill=(197,187,161,159),width=self.s)
        for k in range(-16,17):
            x=(self.w*.5+k*.1*self.h/height)*self.s
            draw.line([x,line,x,line+(8 if k%5==0 else 4)*self.s],fill=(214,197,184,129),width=self.s)
        if joints:
            for key in r.names:
                top=r.par[key]
                if not top or top=='root':continue
                def pt(k):return xy(m.P[k][i] if m else r.P[k])
                col=(74,204,175,202) if key.endswith('_l') else (255,179,69,207) if key.endswith('_r') else (240,233,212,196)
                draw.line([pt(key),pt(top)],fill=col,width=max(1,self.s*2))
                x,y1=pt(key);z=3*self.s
                draw.ellipse((x-z,y1-z,x+z,y1+z),col,outline=(18,24,31,189),width=self.s)
        return page.resize((self.w,self.h),Image.Resampling.LANCZOS)
    def close(self):
        for v in [self.o,self.buf,self.indices,self.uv,self.tex,self.fbo,self.p,self.c]:v.release()
def gallery(tag,cast,clips,version=None,angle=-67,n=6,width=232,height=310,joints=False):
    rows=[(name,k) for name in cast for k in clips]
    w=width+2;h=height+25
    out=Image.new('RGB',(w*n,h*len(rows)),'#12191f')
    title=ImageFont.truetype('C:/Windows/Fonts/georgia.ttf',14)
    note=ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',12)
    draw=ImageDraw.Draw(out)
    for j,(name,k) in enumerate(rows):
        r=Rig(name,version)
        studio=Studio(r,width,height)
        m=r.read(k) if k else None
        for ix in range(n):
            i=int(np.round((m.n-1)*ix/n)) if k else 0
            view=angle if np.ndim(angle)==0 else angle[ix]
            img=studio.render(m,i,angle=view,joints=joints)
            x,y=ix*w,j*h
            out.paste(img,(x,y))
            draw.text((x+8,y+height+3),name if ix==0 else (k or 'Bind'),font=title,fill='#dfc693')
            draw.text((x+w-62,y+height+4),('%03d'%i) if k else str(view),font=note,fill='#b8cec7')
        studio.close()
    out.save(CACHE/(tag+'.jpg'),quality=96,subsampling=0)
if __name__=='__main__':
    gallery('Original',['FerryRunner'],['Walk','Jog','Run'])
    gallery('Joints',['FerryRunner'],['Walk','Jog','Run'],angle=0,joints=True)
    gallery('Bind',['FerryRunner','Fisher','Musician','Matron'],[None],angle=[0,180.,90.],n=3,joints=True,width=373,height=352)
