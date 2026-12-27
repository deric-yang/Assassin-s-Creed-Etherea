"""Offline dual-layer costumes. Cross-section envelopes come from the
skinned performer including bent knees. Veils and long water sleeves use
gravity, inertia, periodic relaxation and bounded body contact proxies.
Nothing in here runs in the frame loop.
"""
from silk_score import *
from silk_pattern import TEX,colour
from scipy.ndimage import gaussian_filter1d as blur
from PIL import Image

def flat(q):
    return np.unwrap(np.arctan2(q[:,0,2],q[:,2,2]))
def unit3(a):
    return a/np.maximum(mag(a)[...,None],1.e-9)
def loop(a,s):
    return blur(a,s,axis=0,mode='wrap')
def tangents(v):
    along=np.gradient(v,axis=0)
    across=np.gradient(v,axis=1)
    return unit3(np.cross(along,across))
def patch(v,w):
    A=np.arange(v*w,dtype='i4').reshape(v,w)[:-1,:-1,None]
    return (A+np.array([0,w,1,1,w,1+w])).reshape(-1,3)
def envelope(v,y,k):
    """Horizontal convex sections in the pelvis frame. Derive all radial
    intersections from parallel support lines. Smooth inside the cloth
    margin. The overlapped bands keep high-curvature knees covered."""
    phi=tau*np.arange(k)/k
    lines=pt(sin(phi),cos(phi),phi*0)[:,:2]
    centres=np.empty((len(v),len(y[0]),2))
    radius=np.empty((*centres.shape[:2],k))
    dot=lines@lines.T
    den=np.maximum(dot,.00001)
    for frame,pts in enumerate(v):
        a=pts[:,1].argsort()
        u=pts[a,1]
        plane=pts[a][:,[0,2]]
        dist=plane@lines.T
        lo=np.searchsorted(u,y[frame]-.024)
        hi=np.searchsorted(u,y[frame]+.027)
        support=[]
        for i,j in zip(lo,hi):
            section=dist[max(0,min(i,j-31)):min(len(dist),max(j,i+31))]
            support.append(section.max(0))
        support=np.stack(support)
        # Smooth sampled supports in both angle and height. Convex interpolation
        # keeps the interpolant valid even at the seat edge.
        support=blur(support,1.23,axis=1,mode='wrap')
        support=blur(support,.56,axis=0,mode='nearest')
        c=support@lines*(2./k)
        centres[frame]=c
        bound=np.maximum(support-c@lines.T,.047)
        radius[frame]=(bound[:,None,:]/den).min(-1)
    return loop(centres,1.16),loop(radius,.824)

@lru_cache(maxsize=30)
def swatch(name,u):
    w=np.asarray(Image.open(TEX),float)/255.
    tint=colour(name,u)
    c=tint*(.702+w[:,:,:1]*.414)
    gold=np.array([.933,.773,.434])
    g=w[:,:,1:2]*.91
    return Image.fromarray((np.minimum(1.,c*(1.-g)+g*gold)*255).astype('u1'))

class Tailor:
    def __init__(self,s,m):
        self.s=s
        self.m=m
        self.key=s.clip
        style=getattr(s.spec,'dress','')
        self.dance=s.clip in ('SilkWillow','SilkOriole') or style=='dance'
        self.sitting=s.clip in ('SilkLute','SilkPearl','SilkPipe','SilkFold') or style in ('lap','chair')
        self.step=2 if self.dance else (3 if not self.sitting or self.key=='SilkPearl' or style=='lap' else 4)
        self.span=s.frames-1
        self.pick=np.arange(0,self.span,self.step)
        self.n=len(self.pick)
        self.parts=[]
        self.P={k:v[self.pick]for k,v in m.P.items()}
        self.Q={k:v[self.pick]for k,v in m.Q.items()}
        self.ang=flat(self.Q['pelvis'])
        self.turn=arc3(self.ang)
        self.spin=np.gradient(self.ang)*(60/self.step)
        self.spin[:3]=self.spin[3];self.spin[-3:]=self.spin[-4]
        self.spin=loop(self.spin,1.67)
        self.t=s.t[self.pick]
        if style!='stream':
            self.skirt()
            self.sleeves()
            self.wrap()
        if self.dance:self.scarves()
        if hasattr(s,'jet'):self.splash()
    def sew(self,layer,v,repeat,start,end,dye,closed=False,offset=0.):
        n,h,w,_=v.shape
        assert n==self.n and np.isfinite(v).all() and v.min()>-2.5 and v.max()<2.5
        if closed:v=np.concatenate([v,v[:,:,:1]],axis=2);w+=1
        uv=np.stack(np.meshgrid(np.linspace(offset,repeat+offset,w),np.linspace(start,end,h)),axis=-1)
        col=np.broadcast_to(colour(self.key,dye),(h,w,3)).copy()
        self.parts.append((layer,v,uv,patch(h,w),col,closed))
    def skirt(self):
        s=self.s
        P=self.P
        a=s.zero[self.pick]
        h=20 if self.sitting else 19
        k=56
        r=s.o
        # Front and back rise with the actual waist. A slack hem folds
        # along the floor, flaring in the spin. The silk apron is separate.
        cap=P['spine_01'][:,1]+.062
        floor=.058+.015*cos(tau*self.t*.5) if self.dance else .049+a
        pearl=self.key in ('SilkPearl','RougeLap')
        if pearl:floor=P['foot_l'][:,1]-.014
        if self.sitting and not pearl:floor=.035+a
        axis=np.linspace(0.,1.,h)
        if self.sitting:
            axis=np.array([0.,.037,.085,.126,.153,.191,.238,.281,.322,.363,.411,.458,.517,.586,.655,.728,.802,.88,.941,1.])
        y=cap[:,None]*(1.-axis)+floor[:,None]*axis
        ids=np.where((r.v[:,1]<r.P['pelvis'][1]+.234)&(r.v[:,1]>.019))[0]
        # Smooth temporal samples of the true garment. Chunked skinning
        # bounds temporary memory on the workstation.
        sample=type('Samples',(),dict(Q=self.Q,P=self.P))()
        cloud=r.skin(sample,ids[::2])
        hip=P['pelvis']
        v=(cloud-hip[:,None,:])@self.turn
        v[:,:,1]=cloud[:,:,1]
        centre,rad=envelope(v,y,k)
        fraction=axis[None,:,None]
        theta=tau*np.arange(k)/k
        turn=self.spin[:,None,None]
        shift=-.037*turn*fraction**1.6
        flare=smooth(.571,4.493,abs(turn))*fraction**1.5
        wobble=sin(2.*theta+self.t[:,None,None]*tau/s.t[-1])
        # The lining falls from the outside of the hip, not from the calves.
        # The hem hangs down from the knee in seated poses. On a pivot it
        # expands below the raised knee instead of taking its exact shape.
        weight=smooth(.147,.696,fraction)*(1. if not self.sitting else smooth(.337,.74,fraction))
        hang=blur(centre,2.036,axis=1,mode='nearest')
        centre=lerp(centre,hang,.812*weight)
        shell=np.maximum.accumulate((rad+axis[None,:,None]*.014)[:,4:],axis=1)
        if self.sitting:shell[:,:6]=rad[:,4:10]
        else:
            side=sin(theta)**2
            shell=np.maximum(shell,(.19+.019*side)[None,None,:])
        rad[:,4:]=lerp(rad[:,4:],shell,weight[:,4:]*(.23 if self.sitting else .736))
        rad=blur(rad,1.094,axis=1,mode='nearest')
        # Fluted folds and offset seventh pleats give each
        # skirt a heavy inner lining without a rigid conical silhouette.
        phi=theta+shift
        pleat=.018*cos(13*phi+.86*fraction)+.013*cos(7.*phi-fraction*2.03)+.009*sin(5.*phi+.72*fraction)
        loose=.018+.026*fraction+.033*fraction**2
        rad=rad+loose+pleat*(.19+.812*fraction)+flare*.146
        if self.sitting:
            rad-=.041*fraction**2
        y=y[:,:,None]+.018*wobble*fraction**4+flare*(.124+.057*sin(3.*phi))
        local=pt(centre[:,:,0,None]+sin(theta)*rad,y-hip[:,1,None,None],
                 centre[:,:,1,None]+cos(theta)*rad)
        v=np.einsum('nij,nabj->nabi',self.turn,local)+hip[:,None,None]
        dye=(.42-.279*axis+.069*sin(axis*5.2))[:,None]
        self.sew(0,v,4,0.,1.,dye,True)
        # Shorter split overskirt. A central opening frames the underdress.
        slit=3 if self.dance else 4
        last=h-2 if not self.sitting else h-4
        a=local[:,:last,slit:k-slit+1].copy()
        angle=theta[slit:k-slit+1]
        v2=np.linspace(0,1,last)[None,:,None]
        a[:,:, :,1]+=.023*v2**2*cos(3*angle+.42)
        extra=.012+.025*v2**2+.008*v2*sin(5*angle+1.5*v2)+.031*flare[:,:last]
        a[:,:,:,0]+=sin(angle)*extra
        a[:,:,:,2]+=cos(angle)*extra
        gauze=np.einsum('nij,nabj->nabi',self.turn,a)+hip[:,None,None]
        self.sew(1,gauze,3,0.,1.,.814-.316*v2[0])
    def sleeves(self):
        # Full outer bell sleeves from the facing down to the wrist.
        for side,sg in SIGN.items():
            qs=self.Q['spine_03']
            a=self.P['upperarm_'+side]
            b=self.P['lowerarm_'+side]
            c=self.P['hand_'+side]
            path=pt(0.,0.,0.)+np.stack([a*.84+b*.16,a*.53+b*.47,a*.31+b*.69,
                  .12*a+.74*b+.14*c,b*.67+c*.33,b*.43+c*.57,b*.23+c*.77,b*.088+c*.912],axis=1)
            theta=np.arange(18)*tau/18.
            # Follow the elbow pole. Parallel transport would otherwise
            # jump when the wrist points vertically down.
            sideaxis=unit3(np.cross(b-a,c-b))
            along=unit3(np.gradient(path,axis=1))
            delta=unit3(np.cross(along,sideaxis[:,None,:]))
            ortho=unit3(np.cross(delta,along))
            r=np.array([.073,.087,.102,.099,.094,.088,.077,.071])
            sag=np.array([.009,.024,.043,.061,.082,.114,.157,.191])*(1.186 if self.dance else .743)
            r*=.91 if self.sitting else 1.0
            drop=np.broadcast_to(-Y,along.shape)
            sagaxis=drop-.82*along*(drop*along).sum(-1)[...,None]
            material=cos(theta)[None,None,:,None]*ortho[:,:,None]+sin(theta)[None,None,:,None]*delta[:,:,None]
            w=(1.-material[:,:,:,1:])[:,:,:,:1]*.5
            cloth=path[:,:,None]+material*r[None,:,None,None]*(1.+.082*cos(5*theta))[None,None,:,None]
            cloth+=sagaxis[:,:,None]*w*sag[None,:,None,None]
            self.sew(1,cloth,1.,.103,1.,np.linspace(.58,.962,len(r))[:,None],True)
    def wrap(self):
        # Stole across the shoulders. Bend up its ends with the arms.
        q=self.Q['spine_03']
        path=[]
        for side,sg in SIGN.items():
            a=self.P['upperarm_'+side]
            b=self.P['lowerarm_'+side]
            w=(b-a)
            seq=[a+.412*w+q@[.017*sg,.057,.038],a+q@[.024*sg,.062,.015],
                a+q@[-.034*sg,.066,-.064],a+q@[-.104*sg,.039,-.104]]
            path.extend(seq if sg>0 else seq[::-1])
        mid=self.P['spine_03']+q@[0.,.139,-.118]
        path.insert(4,mid)
        p=np.stack(path,axis=1)
        fr=np.linspace(0.,1.,5)
        v=p[:,:,None,:]+np.einsum('nij,abj->nabi',q,pt(np.linspace(1.,-1.,9)[:,None]*fr*.019,
                            -.111*fr,-.061*fr-.011*sin(fr*pi)))
        self.sew(1,v,.89,.041,.964,.832)
    def scarves(self):
        from silk_stream import fall
        for side,sg in SIGN.items():
            drape=fall(self.m,self.s,side,sg)
            self.sew(1,drape[self.pick],.957,0.,1.,np.linspace(.425,.972,drape.shape[1])[:,None])
    def splash(self):
        x,cup,w=self.s.jet
        r=np.arange(6)*tau/6
        b=np.linspace(0.,1.,10)[None,:,None]
        # As the angle crosses the lip, grow the leading edge in two samples.
        head=x[self.pick]
        tip=head[:,None,None]+(cup-head)[:,None,None]*b[:,:,:,None]
        tip[:,:,:,2]+=.031*b*(1.-b)
        ss=(.0092 if self.key=='MistPour' else .0047 if self.key=='SilkTea' else .0037)*w[self.pick,None,None]
        tip=tip+pt(ss*sin(r),0.,ss*cos(r))
        self.sew(0,tip,1.,.177,.191,.94,True)
    def frame(self,i):
        for layer,ps,uv,tri,rgb,closed in self.parts:
            lo=(i//self.step)%self.n
            xyz=lerp(ps[lo],ps[(lo+1)%self.n],(i%self.step)/self.step)
            n=tangents(xyz)
            if closed:n[:,0]=n[:,-1]=unit3(n[:,0]+n[:,-1])
            yield xyz.reshape(-1,3),n.reshape(-1,3),uv.reshape(-1,2),tri,swatch(self.key,.28 if not layer else .79),(.391 if layer else 1.)
