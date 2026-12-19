"""Check the actual deformed hand surfaces against the table and platen.
This source check does not include UE compression or the coat overlays.
"""
from press_motion import *
from stride_studio import Studio,Image
from stride_grasp import curve,normals
def recover():
    r=body()
    table,grip=script()
    m=posture(r,table)
    arms=np.load(ROOT/'QA/Stride/Press.npz')
    for s in SIGN:Binder(r,s,SOLE).export(m,arms[s])
    return r,m,table
def targets(r):
    # Same 60 Hz weights as RiverPress.
    t=CLOCK
    z=smooth(313,361,t)
    rgrip=smooth(25.,48.,t)*smooth(361.,314.,t)
    return [(curve(r,'l',False),.237*(1.-z)),
            (curve(r,'r',False),.216*(1.-smooth(1.,34.,t))),
            (hold(r),rgrip)] + [(corner(r,s)[0],z) for s in SIGN]
def probe(show=True):
    r,m,table=recover()
    origin=r.v.copy()
    palms=targets(r)
    for s in SIGN:
        sel=r.weight(['hand_'+s,'lowerarm_'+s])>.14
        raw=r.skin(m,sel)
        p=raw.copy()
        for act,w in palms:
            r.v=origin+act
            p+=(r.skin(m,sel)-raw)*w[:,None,None]
        r.v=origin
        x,y,z=p.transpose(2,0,1)
        def check(name,distance,mask):
            dx=np.where(mask,distance*1000.,1.e7)
            i,j=np.unravel_index(dx.argmin(),dx.shape)
            print(name,s, dx[i,j].round(2),'mm at',i,p[i,j].round(4),len(np.where(dx.min(1)<-.7)[0]))
        check('table',y-.865,(z>.39)&(z<1.17))
        check('pad',y-TABLE,(z>.395)&(z<.91)&(np.abs(x)<.575))
        check('block',y-PAPER,(z>.408)&(z<.692)&(np.abs(x)<.211))
        check('spare',y-.91,(z>.541)&(z<.802)&(x>.195)&(x<.587))
        if s=='r':
            wrist=m.P['hand_r']
            rub=(m.Q['hand_r']@SOLE+wrist)
            front=(m.Q['hand_r']@(-X))
            dx=x-rub[:,0,None];dz=z-rub[:,2,None]
            a=dx*front[:,0,None]+dz*front[:,2,None]
            b=dz*front[:,0,None]-dx*front[:,2,None]
            dy=y-table[:,2,None]
            use=(CLOCK>=46)&(CLOCK<=314)
            check('wood',dy-.04,use[:,None]&(abs(a)<.0445)&(abs(b)<.0215))
            h=.039+.009*np.sqrt(np.clip(1-(a/.043)**2-(b/.0198)**2,0.,1.))
            check('grip',dy-h,use[:,None]&((a/.043)**2+(b/.0198)**2<1.))
            check('sole',dy-.023,use[:,None]&(abs(a)<.051)&(abs(b)<.029))
    if not show:return
    studio=Studio(r,285,240)
    spread=Image.new('RGB',(4*285,3*240),'#101318')
    for i,j in enumerate([37,48,83,98,148,213,278,326,361,382,410,450]):
        r.v=origin+sum(shape*w[j] for shape,w in palms)
        r.n=normals(r.v,r.tri)
        im=studio.render(m,j,angle=42 if i<4 else -53 if i<8 else 141,pitch=11,height=1.16,centre=np.array([0.,1.18,.321]))
        spread.paste(im,(i%4*285,i//4*240))
    spread.save(ROOT/'QA/Stride/Press.jpg',quality=95)
    studio.close()
if __name__=='__main__':probe()
