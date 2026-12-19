"""Light fitted guards, overlap, baldric and a blackwood scabbard.
Generated directly in the bind coordinates of the project Tripo runner.
The free hems are simulated separately by the river player component.
"""
from stride_rig import *
from scipy.spatial import cKDTree
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter1d
from mantle_fit import build
from stride_grasp import normals
from math import sin,cos,pi
tau=2*pi
X,Y,Z=np.eye(3)
DEST=CAST/'FerryRunner'/'Windward'
DEST.mkdir(exist_ok=True)
PAL={
    'Gilt':('C99048',.78,.247), 'Antique':('735130',.68,.38), 'Horn':('332F2A',.475,.317),
    'Pewter':('97A4AB',.82,.324), 'Ivory':('C9BA96',.18,.352),
    'Ash':('15212B',.137,.458), 'Sable':('232126',.18,.38), 'Hide':('493025',.07,.424),
    'River':('142B36',.01,.649), 'Sky':('2B414E',.006,.616), 'Weft':('446577',.01,.6),
    'Silk':('A02821',.01,.57), 'Wine':('671B17',.02,.534), 'Oxblood':('440F17',.01,.63),
    'Jade':('548879',.14,.237), 'Iron':('353E46',.6,.356), 'Coal':('121117',.23,.381),
    'Lacquer':('272025',.28,.272), 'Mist':('75888C',.04,.56),
}
def linear(h):return (np.frombuffer(bytes.fromhex(h),np.uint8)/255.)**2.2
def column(x,y,z):
    return np.stack(np.broadcast_arrays(x,y,z),axis=-1)
def weight(r,pts,attachments):
    w=np.zeros((len(pts),len(r.names)))
    # Smooth skin transfer within each garment region. A wrist guard never
    # inherits weights from the hip, a baldric never binds to a loose arm.
    for tag in np.unique(attachments):
        hit=attachments==tag
        if tag in r.id:w[hit,r.id[tag]]=1.;continue
        if tag=='body':
            selected=[k for k in r.names if k.startswith('spine_') or k.startswith('clavicle') or k in ['pelvis','neck_01']]
        elif tag=='belt':selected=['spine_01','pelvis','spine_02']
        elif tag=='cuff_l' or tag=='cuff_r':
            s=tag[-1]
            selected=['lowerarm_'+s,'upperarm_'+s,'hand_'+s]
        else:raise ValueError(tag)
        ids=[r.id[k] for k in selected]
        available=np.where(r.weight(selected)>.26)[0]
        tree=cKDTree(r.v[available])
        d,j=tree.query(pts[hit],k=18)
        j=available[j]; k=1./(.00008+d*d)
        k/=k.sum(axis=1,keepdims=True)
        arr=np.zeros((hit.sum(),len(r.names)))
        for key,id in zip(selected,ids):
            arr[:,id]=(k*r.weight([key])[j]).sum(axis=1)
        if tag=='body':
            top=smooth(1.19,1.46,pts[hit,1])
            low=1.-smooth(1.05,1.24,pts[hit,1])
            arr[:,r.id['spine_03']]+=.468*top
            arr[:,r.id['spine_02']]+=.317*(1.-top-low)
            arr[:,r.id['spine_01']]+=.637*low
        w[hit]=arr
    j=np.argsort(-w,axis=1)[:,:4];w=np.take_along_axis(w,j,axis=1)
    assert np.min(w.sum(axis=1))>.075
    return j.astype(np.uint16),w/w.sum(axis=1,keepdims=True)
class Cut:
    def __init__(self,r):
        self.r=r
        self.bundles=[]
        self.section='body'
        self.bind='body'
        self.group='shell'
    def patch(self,mat,pos,guide=None,bind=None,flat=False,scale=1.):
        P=np.asarray(pos)
        n,m,d=P.shape
        assert d==3 and n>=2 and m>=2
        iv=np.arange(n*m).reshape(n,m)
        a,b,c,d=[v.ravel()for v in (iv[:-1,:-1],iv[:-1,1:],iv[1:,1:],iv[1:,:-1])]
        f=np.vstack([column(a,b,c),column(c,d,a)])
        U=np.cumsum(mag(np.diff(P,axis=1)),axis=1)
        V=np.cumsum(mag(np.diff(P,axis=0)),axis=0)
        uv=np.stack([np.pad(U,[(0,0),(1,0)]),np.pad(V,[(1,0),(0,0)])],axis=-1).reshape(-1,2)
        p=P.reshape(-1,3)
        u,v,w=np.moveaxis(p[f],1,0)
        nn=np.cross(v-u,w-u)
        if guide is not None and mag(nn).max()>1.e-8:
            g=np.broadcast_to(guide,P.shape).reshape(-1,3)
            if (g[f[:,0]]*nn).sum()<0:f=f[:,::-1]
        f=f[mag(nn)>2.e-11]
        if not len(f):return
        if flat:
            ids=f.ravel()
            p=p[ids]
            uv=uv[ids]
            f=np.arange(len(ids)).reshape(-1,3)
        self.bundles.append((mat,p,f,uv*scale,bind or self.bind,self.section,self.group))
    def pipe(self,mat,line,r,orient=Z,sides=6,bind=None,flat=False):
        # Parallel-transport a ring to avoid sudden changes of normal on thin trim.
        L=np.array(line)
        direct=unit(np.gradient(L,axis=0))
        a=unit(np.cross(direct[0],orient))
        if mag(a)<.8:a=unit(np.cross(direct[0],np.eye(3)[np.argmin(abs(direct[0]))]))
        span=[]
        for t in direct:
            b=unit(np.cross(t,a))
            a=np.cross(b,t);span.append((a,b))
        t=np.linspace(0.,tau,sides+1)
        v=np.array(span)
        ray=np.cos(t)[None,:,None]*v[:,0,None]+np.sin(t)[None,:,None]*v[:,1,None]
        radii=np.broadcast_to(r,(len(L),))
        self.patch(mat,L[:,None]+ray*radii[:,None,None],ray,bind,flat)
    def cab(self,mat,c,r,axis=Z,steps=9,rings=5,stretch=1.,bind=None):
        t=np.linspace(0.,tau,steps+1)[None,:]
        u=np.linspace(-1.54,1.54,rings+1)[:,None]
        w=unit(axis)
        a=unit(np.cross(w,np.eye(3)[np.argmin(abs(w))]))
        b=np.cross(w,a)
        d=np.cos(u)[:,:,None]*(np.cos(t)[:,:,None]*a+np.sin(t)[:,:,None]*b)+np.sin(u)[:,:,None]*w*stretch
        self.patch(mat,c+r*d,d,bind)
    def export(self,name='Windward'):
        p=[];uv=[];f=[];mat=[];tag=[];geo=[];part=[]
        n=0
        for key,verts,triangles,tex,b,s,g in self.bundles:
            p.append(verts);f.append(triangles+n);uv.append(tex)
            mat.extend([list(PAL).index(key)]*len(triangles))
            tag.extend([b]*len(verts));part.extend([int(s=='blade')]*len(verts));geo.extend([g]*len(verts))
            n+=len(verts)
        p=np.vstack(p);f=np.vstack(f)
        uv=np.vstack(uv)
        N=normals(p,f)
        valid=mag(N)>.9
        keep=valid[f].all(axis=1)
        tag=np.array(tag)
        parts=np.array(part);mat=np.array(mat)[keep];f=f[keep]
        j,w=weight(self.r,p,tag)
        data=dict(pos=p[:,[2,0,1]],normal=N[:,[2,0,1]],loops=f,uv=uv,vid=np.arange(len(p)),
                  groups=parts,slots=list(PAL),names=['fitted','register'],colors=np.array([linear(c) for c,_,_ in PAL.values()]),
                  mat=mat,trims=np.array([[m,h]for _,m,h in PAL.values()]))
        path=DEST/(name+'.glb')
        digest=build(data,self.r.g,j,w,False,name,DEST)
        mesh=GLB(path)
        assert len(mesh.doc['meshes'][0]['primitives'])==2
        for a in mesh.doc['meshes'][0]['primitives']:
            z=a['attributes'];assert np.allclose(mag(mesh.accessor(z['NORMAL'])),1.,atol=1.e-5)
            assert np.allclose(mesh.accessor(z['WEIGHTS_0']).sum(axis=1),1.)
        meta=dict(hash=digest,base='FerryRunner / Rover',source='Original work for the Bian. Fitted in final bind pose.',
                 vertices=len(p),triangles=len(f),parts=sorted(set(geo)),slots={k:[c,m,h] for k,(c,m,h) in PAL.items()})
        (DEST/(name+'.json')).write_text(json.dumps(meta,indent=2))
        np.savez_compressed(DEST/(name+'.npz'),p=p,j=j,w=w,f=f,N=N,uv=uv,names=np.array(geo),part=parts,mat=mat)
        print(path.name,len(p),len(f),digest[:15])
        return meta

def guards(m):
    m.section='body'
    for d,s in zip([1,-1],['l','r']):
        m.group='Bracer_'+s
        m.bind='cuff_'+s
        arm=m.r.v.copy()
        bands=np.linspace(.479,.708,19)
        rows=[]
        for u in bands:
            f=arm[(arm[:,1]>1.35)&(abs(d*arm[:,0]-u)<.017),1:]
            lo,hi=np.percentile(f,[.55,99.45],axis=0)
            c=(lo+hi)/2
            rad=(hi-lo)/2
            rows.append([*c,*rad])
        profile=PchipInterpolator(bands,gaussian_filter1d(np.array(rows),1.23,axis=0))
        def at(x,t,offset=0.):
            x,t=np.broadcast_arrays(x,t)
            y,z,a,b=np.moveaxis(profile(x),-1,0)
            return column(x*d,y+(a+offset)*np.cos(t),z+(b+offset)*np.sin(t))
        az=np.linspace(0,tau,28)[None,:]
        def wrap(k,l,h,r,lo=0.,hi=tau,n=28):
            x=np.linspace(l,h,5)[:,None]
            a=np.linspace(lo,hi,n)[None,:]
            v=at(x,a,r)
            m.patch(k,v,v-at(x,a,-.014))
        wrap('Sable',.502,.701,.005)
        wrap('Iron',.513,.684,.007,-1.51,.72,17)
        wrap('Lacquer',.515,.682,.008,-1.273,.53,16)
        for j in range(3):
            x=.515+j*.059
            wrap('Hide',x,x+.016,.009)
            wrap('Antique',x+.006,x+.013,.011)
            wrap('Gilt',x+.013,x+.015,.011)
        wrap('Antique',.49,.5,.007)
        wrap('Horn',.5,.507,.008)
        wrap('Pewter',.692,.699,.008)
        for j in range(5):
            A=.554+.0173*j
            v=np.linspace(0,1.,12)
            outer=at(A+.012*(1.-np.cos(v*pi)),.599-v*1.88,.013)
            m.pipe('Iron' if j%2 else 'Horn',outer,.0032,d*X,5)
        for x in [.519,.685]:
            for k in range(7):
                c=at(x,k*tau/7.,.011)
                m.cab('Gilt',c,.0038,c-at(x,k*tau/7.,0.),7,4,.57)
    m.bind='body'
def belt(m):
    m.section='body';m.group='Girdle';m.bind='belt'
    def at(phi,u,thick=0.):
        a=np.asarray(phi)
        r=.166+.005*np.sin(a*5.+.133)+thick
        y=1.028+.008*np.sin(2.*a+.26)-.015*np.sin(a)+u
        return column(r*np.sin(a)-.004,y,(.135+thick)*np.cos(a)-.014)
    def warp(k,b,t,q):
        phi=np.linspace(0.,tau,68)[None,:]
        v=at(phi,np.linspace(b,t,5)[:,None],q)
        m.patch(k,v,v-at(phi,np.linspace(b,t,5)[:,None],q-.014))
    warp('Wine',-.038,.047,.0)
    for i in range(7):
        a=np.linspace(0,tau,67)
        l=-.034+i*.011
        y=l+.007*np.sin(a*2.0+.778*i)
        m.pipe('Oxblood' if i%2 else 'Silk',at(a,y,.0),.005,Y,5)
    warp('Ash',-.022,.014,.007)
    warp('Coal',-.018,.013,.009)
    for dy in [-.018,.012]:
        m.pipe('Antique',at(np.linspace(0,tau,76),dy,.011),.0019,Y,5)
    for k in range(9):
        mid=tau*k/9.+.128
        phi=np.linspace(mid-.159,mid+.159,10)[None,:]
        p=at(phi,np.linspace(-.015,.012,5)[:,None],.011)
        m.patch('Iron',p,p-at(phi,np.linspace(-.015,.012,5)[:,None],0))
        midp=at(mid,0,.016)
        n=midp-at(mid,0,0)
        m.cab('Antique',midp,.0104,n,9,4,.427)
        m.cab('Jade' if k in (0,2) else 'Horn',midp+unit(n)*.004,.0076,n,9,4,.425)
    m.bind='body'

def facing(m):
    m.group='Crossing'
    # Heights of the underlying robe in the final bind. Piecewise monotone
    # trajectories keep the trim thin, including the crossing in front.
    z=PchipInterpolator([1.03,1.09,1.16,1.266,1.32,1.415,1.478,1.515],
                         [.11,.114,.119,.125,.118,.099,.06,.008])
    def front(x,y,lift=0.):
        return column(x,y,z(y)-1.9*x*x+lift)
    def diagonal(mat,s,a,b,z0):
        x=np.linspace(a,b,33)[:,None]
        off=np.linspace(-.5,.5,8)[None,:]
        u=(.099-x*.226)*s+off*.054
        y=1.498-.447*x-off*.032*s
        v=front(u,y,z0+.005*np.sin(np.pi*(off+.5)))
        m.patch(mat,v,Z)
        for j,k in zip([0,1,6,7],['Antique','River','Weft','Antique']):
            m.pipe(k,v[:,j]+Z*.0027,.0013,Y,4)
    diagonal('River',-1,.0,.439,.005)
    diagonal('Sky',1,0,1.,.009)
    # A cross-body baldric over the outer lapel.
    m.group='Baldric'
    path=column([-.162,-.167,-.169,-.162,-.137,-.121,-.089,-.024,.026,.141],
                [1.326,1.442,1.506,1.53,1.517,1.493,1.421,1.318,1.214,1.044],
                [-.183,-.18,-.134,-.081,-.025,.045,.107,.144,.143,.058])
    t=np.linspace(0,1,len(path))
    L=PchipInterpolator(t,path)(np.linspace(0.,1.,76))
    k=unit(np.gradient(L,axis=0))
    n=unit(np.cross(k,X))
    w=unit(np.cross(n,k))
    v=np.linspace(-.5,.5,8)[None,:,None]
    p=L[:,None,:]+v*w[:,None,:]*.045+.0033*np.sin((v+.5)*pi)*n[:,None,:]
    m.patch('Sable',p,n[:,None,:])
    for j in [0,7]:m.pipe('Hide',p[:,j],.0027,X,5)
    for j in [1,6]:
        for i in range(5,len(L)-1,2):
            m.pipe('Antique',p[i:i+2,j]+.0011*n[i:i+2],.00092,X,4)
    for i in (52,55,58):
        m.pipe('Antique',p[i]+.002*n[i],.0026,n[i],6)
    k=59
    m.cab('Gilt',L[k]+n[k]*.005,.0208,n[k],12,6,.3)
    m.cab('Jade',L[k]+n[k]*.012,.0152,n[k],12,5,.368)
    # Soft pleated neck guard with exposed folded edges.
    m.group='Neckband'
    angle=np.linspace(0,tau,61)[None,:]
    v=np.linspace(0.,1.,12)[:,None]
    def drape(a,v):
        rr=.087+.029*(1.-v)+.006*np.sin(4.*a+v*1.57)+.004*np.sin(15.*v+a)
        q=1.479+.101*v-.043*np.cos(a-.47)-.033*np.sin(.4+a*2)*(1.-v)
        return column(.011+rr*np.sin(a),q,-.032+rr*1.186*np.cos(a))
    p=drape(angle,v)
    ray=column(np.sin(angle),0.,np.cos(angle))
    m.patch('Ash',p,ray)
    for i in range(5):
        b=(.054+.21*i)+.061*np.cos(angle*3+i*.714)
        m.pipe(['Weft','River','Sky','River','Ash'][i],(drape(angle,b)+ray*.0027)[0],.0049,Y,6)
    m.pipe('Antique',(p[0]+ray[0]*.0024),.0018,Y,5)

def blade(m):
    # The sword remains sheathed. Its own section can be packed away to
    # clear the freight, boat rail, kite frame and over-the-shoulder shots.
    m.section='blade';m.bind='spine_02'
    m.group='Rosewood'
    long=unit(np.array([-.536,.844,.031]))
    edge=unit(np.cross(Z,long))
    top=unit(np.cross(long,edge))
    c=np.array([-.206,1.477,-.201])
    def at(z,x=0.,y=0.):
        return c+np.asarray(z)[...,None]*long+np.asarray(x)[...,None]*edge+np.asarray(y)[...,None]*top
    def tube(k,lo,hi,lx,ly,n=22,p=.849,u=None):
        levels=np.linspace(lo,hi,max(3,int((hi-lo)*31))) if u is None else np.array(u)
        lx=np.broadcast_to(lx,len(levels))[:,None];ly=np.broadcast_to(ly,len(levels))[:,None]
        a=np.linspace(0,tau,n+1)[None,:]
        mod=lambda x:np.sign(x)*abs(x)**p
        b=at(levels[:,None],lx*mod(np.cos(a)),ly*mod(np.sin(a)))
        m.patch(k,b,b-at(levels[:,None]),scale=.826)
    def grip(k,z,l,d):
        tube(k,z-l/2.,z+l/2.,d,.69*d)
    tube('Lacquer',-.859,-.011,[.001,.02,.022,.023,.027,.028],[.002,.011,.012,.0125,.014,.015],p=.547,u=[-.858,-.846,-.83,-.683,-.116,-.01])
    q=np.linspace(-.826,-.068,47)
    for s in (-1,1):
        m.pipe('Antique',at(q,s*(.015-.006*q),-.0118+.0034*q),.00091,long,4)
    for z,a,b in [(-.841,.031,.024),(-.779,.009,.024),(-.568,.022,.027),(-.273,.029,.029),(-.187,.008,.029),(-.044,.052,.032)]:
        grip('Iron',z,a,b)
        for d in [-1,1]:grip('Gilt' if z<-.04 else 'Antique',z+d*(.5*a-.002),.0037,b+.0009)
    # Two suspension rings and an etched cap.
    for z in [-.565,-.273]:
        mid=at(z,-.025,.006)
        a=np.linspace(0,tau,32)
        m.pipe('Antique',mid+np.cos(a[:,None])*long*.024+np.sin(a[:,None])*top*.022,.0039,edge,7)
        m.cab('Gilt',at(z,0.,-.018),.0097,-top,12,5,.492)
        m.cab('Jade',at(z,0.,-.024),.0061,-top,10,4,.573)
    m.group='Keepers'
    for zz,anchor in [(-.559,[.134,1.049,-.065]),(-.195,[-.164,1.409,-.102])]:
        for side in [1.,-1.]:
            settle=at(zz,.024*side,-.004)
            v=np.linspace(0.,1.,15)[:,None,None]
            a=np.linspace(-.015,.015,7)[None,:,None]
            loop=(1-v)**2*settle+2*v*(1-v)*(settle+.093*top+.054*side*edge)+v**2*np.asarray(anchor)+a*long
            m.patch('Hide',loop)
            for j in [0,6]:
                m.pipe('Sable',loop[:,j],.003,long,5)
            m.cab('Gilt',settle-.009*top,.0064,-top,10,5,.81)
    m.group='Guard'
    tube('Gilt',-.023,.022,[.031,.034,.037,.033,.022,.019],[.017,.017,.025,.025,.015,.013],u=[-.024,-.02,-.008,.008,.015,.023])
    a=np.linspace(-1,1,41)
    tip=at(.005-.037*abs(a)**1.762,.086*a,.0)
    m.pipe('Antique',tip,.014-.009*abs(a)**.69,top,9)
    for i in [1,-1]:
        m.pipe('Gilt',tip+.007*i*top,.0024,top,7)
        m.cab('Gilt',tip[0 if i<0 else -1],.011,edge,9,6,.738)
    m.cab('Gilt',at(.0,0.,-.023),.018,-top,12,6,.349)
    m.cab('Horn',at(.0,0.,-.031),.0121,-top,12,6,.366)
    m.group='Grip'
    tube('Wine',.018,.227,.0188,.0142,18)
    for d in [-1,1]:
        a=np.linspace(0,tau*10,174)
        b=at(.023+.00312*a,.0191*np.cos(a),.0143*np.sin(a)*d)
        m.pipe('Ash',b,.003,edge,5)
        m.pipe('Weft',b+long*.0028,.0017,edge,4)
    for z in [.024,.047,.186,.213]:
        grip('Antique',z,.009,.023)
        grip('Gilt',z+.003,.002,.0236)
    for j in range(6):m.cab('Pewter',at(.063+j*.021,0.,-.0169),.0027,-top,7,4,.664)
    tube('Iron',.217,.251,[.021,.027,.032,.023,.021,.002],[.014,.017,.02,.015,.014,.002],u=[.214,.22,.229,.234,.243,.248])
    for z,b in [(.222,.03),(.234,.027)]:grip('Gilt',z,.004,b)
    a=np.linspace(0,tau,36)
    m.pipe('Antique',at(.263+np.cos(a)*.023,.024*np.sin(a),0.),.0046,top,7)
    m.pipe('Gilt',at(.263+np.cos(a)*.017,.017*np.sin(a),0.),.0013,top,5)
    m.group='SilkKnot'
    for j in range(4):
        a=np.linspace(0,tau,24)
        m.pipe('Silk',at(.253+j*.002+.013*np.cos(a),.02+.017*np.cos(a),.014*np.sin(a)),.002,edge,5)
    point=at(.257,.033,.0)
    for j,d in enumerate([-1,1]):
        v=np.linspace(0.,1.,14)
        b=point+column(.021*d*v-.022*np.sin(pi*v),-(.105-.016*d)*v,-.045*v)
        m.pipe('Wine',b,.0032,edge,5)
        m.cab('Jade',b[-1],.008,Y,10,5,1.34)
        m.cab('Gilt',b[-1]-Y*.011,.0084,Y,9,4,.557)
        for k in range(6):
            a=tau*k/6.
            end=b[-1]-Y*.015
            p=end+column(np.cos(a)*(.003+v*.01)-.009*v,-(.069+.004*np.sin(14*a))*v,np.sin(a)*(.003+v*.01)-.023*v)
            m.pipe('Silk' if k%2==1 else 'Wine',p,.0025*(1.+.311*v),Y,4)
    m.bind='body';m.section='body'
def sew():
    r=Rig('FerryRunner','Rover')
    m=Cut(r)
    guards(m);belt(m);facing(m);blade(m)
    return m.export()
if __name__=='__main__':sew()
