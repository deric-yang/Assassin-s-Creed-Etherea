"""Read-only contact sheets for the real portraits, props and fabric."""
from silk_score import *
from loom_review import VERT,FRAG,gl,textile,Image,ImageDraw,ROOT,json
from inspect_rig import GLB
from shelter import KIT
from types import SimpleNamespace as O
OUT=ROOT/'QA/Eaves'
def build(key):
    if key in ('SilkPipe','SilkLute'):
        from silk_music import score
    elif key in ('SilkWillow','SilkOriole'):
        from silk_dance import score
    else:from silk_table import score
    return score(key)

def report(s):
    m=s.finish()
    a={}
    for hand,(off,target) in s.contacts.items():
        k='hand_'+hand
        ds=mag(m.P[k]+mm(m.Q[k],off)-target)*1000
        a[hand]=[float(round(v,3)) for v in [ds.mean(),ds.max(),s.t[ds.argmax()]]]
    soles={}
    for side in SIGN:
        f=s.o.skin(m,s.o.sock[side])[:,:,1].min(1)
        soles[side]=[float(round(v*1000,3)) for v in [f.min(),f.max()]]
    peak=[]
    for b in m.Q:
        p=s.r.par[b]
        q=(inv(m.Q[p]) if p else E)@m.Q[b]
        d=np.rad2deg(mag(rv(inv(q[:-1])@q[1:])))
        peak.append((round(float(d.max()),3),b,round(float(s.t[d.argmax()]),3)))
    return dict(clip=s.clip,pads=a,soles=soles,degrees=sorted(peak,reverse=True)[:3])
@lru_cache(maxsize=16)
def item(name):
    norm=name in ('BowerHarp','HalfScull','SecretHatch','ColdShackle')
    f=GLB((ROOT/json.loads((ROOT/'Design/Foundry.json').read_bytes())[name]['source']) if norm else KIT/('SM_'+name+'.glb'))
    group=[]
    for part in f.doc['meshes'][0]['primitives']:
        a=part['attributes']
        v=f.accessor(a['POSITION'])[:,[2,1,0]]*[-1,1,1]
        n=f.accessor(a['NORMAL'])[:,[2,1,0]]*[-1,1,1]
        if norm:
            mid=(v.min(0)+v.max(0))*.5
            mid[1]=v[:,1].min()
            v=(v-mid)/np.ptp(v[:,1])
            img=textile(O(g=f,prim=part))
        else:
            rgb=f.doc['materials'][part['material']]['pbrMetallicRoughness'].get('baseColorFactor',[.51,.41,.24,1.])
            img=Image.new('RGB',(4,4),tuple(int(x**.5*238)for x in rgb[:3]))
        group.append((v,n,f.accessor(a['TEXCOORD_0']),f.accessor(part['indices']).reshape(-1,3),img))
    return group
class Stand:
    def __init__(self,w=292,h=320):
        self.w=w;self.h=h
        self.ctx=c=gl.create_standalone_context(require=330)
        c.enable(gl.DEPTH_TEST|gl.BLEND)
        self.prog=c.program(vertex_shader=VERT,fragment_shader=FRAG.replace('uniform float Flat;','uniform float Flat;uniform float opacity;').replace('Flat),1.)','Flat),opacity)'))
        self.fbo=c.simple_framebuffer((2*w,2*h),components=3)
        self.cache={}
    def drop(self):
        for tex,*_ in self.cache.values():tex.release()
        self.cache={}
        self.fbo.release()
        self.ctx.release()
    def mount(self,img):
        if id(img) in self.cache:return self.cache[id(img)][0]
        tex=self.ctx.texture(img.size,3,img.tobytes(),alignment=1)
        tex.build_mipmaps()
        tex.filter=(gl.LINEAR_MIPMAP_LINEAR,gl.LINEAR)
        self.cache[id(img)]=(tex,img)
        return tex
    def render(self,v,n,uv,tri,img,opacity=1.):
        self.mount(img).use()
        self.prog['opacity'].value=float(opacity)
        c=self.ctx
        buf=c.buffer(np.hstack([v,n,uv]).astype('f'))
        idx=c.buffer(tri.astype('u4'))
        vao=c.vertex_array(self.prog,[(buf,'3f 3f 2f','Pos','Normal','Coord')],idx)
        vao.render()
        for part in (buf,idx,vao):part.release()
    def plate(self,actors,time,aim,yaw,height,pitch=0.):
        w,h=self.w,self.h
        fbo=self.fbo
        fbo.use()
        fbo.clear(.184,.211,.24)
        self.prog['Cam'].value=tuple((turn(1,np.deg2rad(yaw))@turn(0,np.deg2rad(-pitch))).reshape(-1))
        self.prog['Focus'].value=tuple(aim)
        self.prog['Scale'].value=(2*h/(w*height),2/height)
        self.prog['Flat'].value=.02
        cover=[]
        for s,m,img,base,dst,cloth in actors:
            i=round(time*60)%(s.frames-1)
            r=s.o
            old=r.v
            r.v=old+sum(s.fingers(k)[i]*s.curvature(k) for k in SIGN)
            try:v,n=r.skin(m,frame=i,normals=True)
            finally:r.v=old
            self.render(v[0]@base.T+dst,n[0]@base.T,r.uv,r.tri,img)
            for name,(p,q,scale) in s.props.items():
                for vv,nn,uv,tri,tex in item('SpringBaton' if name=='SpringTwin' else name):
                    self.render((vv*scale@q[i].T+p[i])@base.T+dst,nn@q[i].T@base.T,uv,tri,tex)
            if hasattr(s,'jet') and s.clip!='MistPour':
                for vv,nn,uv,tri,tex in item('SilkCup'):
                    pos=s.jet[1]-[0,.087,0]
                    self.render((vv+pos)@base.T+dst,nn@base.T,uv,tri,tex)
            if cloth:
                for vv,nn,uv,tri,tex,alpha in cloth.frame(i):cover.append((vv@base.T+dst,nn@base.T,uv,tri,tex,alpha))
        for v in sorted(cover,key=lambda a:-a[-1]):self.render(*v)
        return Image.frombytes('RGB',fbo.size,fbo.read(components=3,alignment=1)).transpose(Image.Transpose.FLIP_TOP_BOTTOM).resize((w,h),Image.Resampling.LANCZOS)
def dress(s,base=E,dst=np.zeros(3),silk=False):
    m=s.finish()
    cloth=None
    if silk and s.clip!='SilkPatron' and getattr(s.spec,'dress','old'):
        from silk_drape import Tailor
        cloth=Tailor(s,m)
    if s.spec.portrait:
        key=s.spec.portrait
        f=GLB(ROOT/'SourceAssets/Characters'/key/'Prepared/Stand'/(key+'.glb'))
        img=textile(O(g=f,prim=f.doc['meshes'][0]['primitives'][0]))
    else:img=textile(s.o)
    return s,m,img,base,dst,cloth
def sheet(names,note,times=(0.,2.,4.),yaws=(0.,-60.),w=252,h=282,aim=(0,1.03,.112),height=1.167,pitch=0.,silk=False,performance=build):
    stand=Stand(w,h)
    out=Image.new('RGB',(len(times)*w,len(names)*len(yaws)*h))
    pen=ImageDraw.Draw(out)
    for i,name in enumerate(names):
        if name=='whisper':
            actors=[dress(performance('RougeVisitor')),dress(performance('RougeLap'),turn(1,np.deg2rad(78)),np.array([LAP[0],0.,LAP[1]]),silk)]
        elif name=='box':
            actors=[dress(build('SilkPatron')),dress(build('SilkPearl'),turn(1,np.deg2rad(78)),np.array([LAP[0],0.,LAP[1]]),silk)]
        else:actors=[dress(performance(name),silk=silk)]
        for j,yaw in enumerate(yaws):
            for k,time in enumerate(times):
                im=stand.plate(actors,time,aim,yaw,height,pitch)
                x,y=k*w,(i*len(yaws)+j)*h
                out.paste(im,(x,y))
                pen.text((x+4,y+3),name+' '+str(time),fill='#e7d8a8')
    stand.drop()
    out.save(OUT/(note+'.jpg'),quality=95)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('names',nargs='*')
    p.add_argument('--cloth',action='store_true')
    p.add_argument('--audit',action='store_true')
    args=p.parse_args()
    keys=args.names or list(PARTS)
    if args.audit:
        for k in keys:print(json.dumps(report(build(k))))
    else:
        for k in keys:sheet([k],'Check'+k,silk=args.cloth)
