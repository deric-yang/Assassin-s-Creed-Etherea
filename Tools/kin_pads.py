"""Two-colour cutaway of a family grasp using the actual skinned surfaces.
The neutral shoulder is the first mean from Walk. Distances in cm.
Use the exported bones for moving samples, not this static regression.
"""
from kin_clasp import *
from stride_studio import Studio
from stride_grasp import normals

def cutaway(d,ori,wrist,elbow):
    # Closest forearm orientation after distributing the longitudinal twist.
    hand=d.hand;r=d.r
    fore=between(ori@d.Y,wrist-elbow)@ori
    local=uas(d.warp(r.v)-r.P[hand])
    long=local[:,0]*d.sign
    point=local@fore.T+wrist
    w=r.weight([hand])
    p=lerp(point,local@ori.T+wrist,w[:,None])
    f=r.tri[((w>.014)|(long>-8.25))[r.tri].all(1)]
    ids,idx=np.unique(f,return_inverse=True)
    return Note(v=p[ids],f=idx.reshape(-1,3),w=w[ids],ix=ids)

def both(A,B,profiles,space):
    def one(d,delta):
        cfg=profiles[d.name]
        ori=R.from_quat(cfg['orientation']).as_matrix()
        wrist=np.array(cfg['wrist'])
        elb=solveik(d,wrist-delta,ori,np.array(cfg['pole'])).loc[0]
        return cutaway(d,ori,wrist-delta,elb)
    return one(A,0.),one(B,np.array([space,0.,0.]))

def show(samples,tag='Palms',size=236):
    angles=[(0.,0.),(-88.,11.),(75.,0.),(149.,-22.)]
    pic=Image.new('RGB',((size+2)*len(angles),(size+2)*len(samples)),'#121b22')
    g=Rig('Musician','Flow').g
    for i,(a,b) in enumerate(samples):
        v=np.vstack([a.v,b.v])
        v=(v-np.mean(a.v[a.w>.76],axis=0))[:,[0,2,1]]*.01+[0.,1.,0.]
        v=np.ascontiguousarray(v)
        f=np.vstack([a.f,b.f+len(a.v)])
        uv=np.vstack([np.tile([u,.5],(n,1)) for u,n in [(.25,len(a.v)),(.75,len(b.v))]])
        r=Note(v=v,n=normals(v,f),tri=f,uv=uv,g=g)
        st=Studio(r,size,size)
        st.tex.release()
        st.tex=st.c.texture((2,1),3,bytes([225,161,108,103,189,216]))
        for j,(angle,pitch) in enumerate(angles):
            p=st.render(angle=angle,pitch=pitch,height=.308,centre=np.array([0.,1.,0.]))
            pic.paste(p,(j*(size+2),i*(size+2)))
        st.close()
    pic.save(BASE/(tag+'.jpg'),quality=97,subsampling=0)

def sheet(tag,source=None):
    profiles=json.loads((ROOT/'Content/River/Data/Clasp.json' if not source else source).read_text())
    samples=[]
    for large,little,space,h in PAIRS:
        A=read(large,True);B=read(little,False)
        a,b=both(A,B,profiles,space)
        print(A.name,len(a.v),B.name,len(b.v))
        samples.append((a,b))
    show(samples,tag)
if __name__=='__main__':sheet(sys.argv[1] if len(sys.argv)>1 else 'Palms')
