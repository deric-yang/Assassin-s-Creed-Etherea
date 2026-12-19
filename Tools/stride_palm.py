"""Sculpted curl and thumb opposition of FerryRunner's hands. Preserve the
Tripo skin weights and the volume of the thumb. All authored values in cm."""
from stride_rig import *
def pinch(r,s='r',mark=(10.24,-5.03,2.9),kind=1):
    d=SIGN[s]
    p=(r.v-r.P['hand_'+s])*np.array([d,1.,1.])*100.
    x,y,z=p.T
    mask=smooth(.25,4.27,x)*smooth(.16,.82,r.weight(['hand_'+s]))
    # Parameterise finger flexion along the arc length measured from
    # each knuckle. Keep a separate coordinate system for the thumb.
    side=np.clip((z+.56)/4.27,-1.,1.)
    outer=.5-.5*side
    index=smooth(.04,.64,side)
    k=6.43-.783*side**2+.361*side
    u=np.maximum(.0,x-k)
    h=1.03-.078*side
    centre=.52-.116*u-.04*side
    thick=(y-centre)*.948
    angles=(.59,.841,.362) if kind==1 else (.848,1.42,.671)
    def tilt(t):
        return .084+angles[0]*smooth(-.02,2.03,t)+angles[1]*smooth(2.4,4.7,t)+angles[2]*smooth(5.39,7.912,t)+kind*.148*outer*smooth(2.,5.,t)
    xx=k.copy()
    yy=.52-.04*side
    for j in range(16):
        a=tilt(((j+.5)/16.)*u*h)
        xx+=np.cos(a)*(u/16.)
        yy-=np.sin(a)*(u/16.)
    a=tilt(u*h)
    xx+=thick*np.sin(a)
    yy+=thick*np.cos(a)
    use=smooth(-.427,1.713,x-k)
    q=np.c_[lerp(x,xx,use),lerp(y,yy,use),z-.112*side*smooth(2.,7.,u)]
    # The trapezium and proximal phalanx roll towards the index finger.
    # Rotate the entire distal surface, never squash it onto a point.
    opposed=smooth(3.597,4.952,z-.562*y)*smooth(1.453,4.639,x)*smooth(10.461,9.601,x)
    M=(x>8.94 if d<0 else x>8.482)&(mask>.86)&(opposed>.95)
    if not np.any(M):
        # Shorter gloves need the actual distal cap of the scan.
        thumb=(mask>.86)&(opposed>.95)
        M=thumb & (x>=np.percentile(x[thumb],94.))
    end=np.median(np.unique(np.round(p[M],3),axis=0),axis=0)
    base=np.array([3.807,-1.379,3.783])
    behind=unit(end-base)
    ahead=unit(np.array(mark)-base)
    a=between(behind,ahead)
    g=np.clip(((p-base)*behind).sum(1)/mag(end-base),0.,1.)
    adj=((np.array(mark)-base)-a@(end-base))
    turned=(p-base)@a.T+base+g[:,None]*adj
    value=lerp(q,turned,opposed[:,None])
    pose=lerp(p,value,mask[:,None])
    delta=(pose-p)*np.array([d,1.,1.])*.01
    return delta,(p,pose,mask,opposed)
def check_pin(r,s,*args):
    from scipy.spatial.distance import cdist
    delta,(p,q,mask,thumb)=pinch(r,s,*args)
    a=(p[:,0]>7.39)&(mask>.86)&(thumb>.942)
    b=(p[:,0]>11.5)&(mask>.86)&(thumb<.061)&(p[:,2]>.29)
    gap=cdist(q[a],q[b]);i,j=np.unravel_index(gap.argmin(),gap.shape)
    print(s,args,'gap',round(gap[i,j],3),'tips',q[a][i].round(2),q[b][j].round(2),'point',((q[a][i]+q[b][j])*.5).round(2))
    print('digit',np.round(np.median(q[b&(p[:,0]>13.856)],axis=0),2),'thumb',np.round(np.median(q[a],axis=0),2))
def preview(first,second,stem='Palm'):
    from stride_studio import Studio,Image
    from stride_grasp import normals
    r=Rig('FerryRunner','Rover')
    studio=Studio(r,283,219)
    out=Image.new('RGB',(4*285,2*221),'#121718')
    for n,(s,args) in enumerate([first,second]):
        v,_=pinch(r,s,*args)
        p=r.v+v
        N=unit(r.n+normals(p,r.tri)-normals(r.v,r.tri))
        d=SIGN[s];anchor=r.P['hand_'+s]
        for j,ang in enumerate([63,8,-41,-88]):
            im=studio.render(None,0,angle=d*13,pitch=ang,height=.185,centre=anchor+[d*.076,-.011,0.],raw=(p,N))
            out.paste(im,(285*j,n*221))
    studio.close()
    out.save(CACHE/(stem+'.jpg'),quality=96)

def close_hand(r,s):
    aim=(7.84,-5.35,4.21) if s=='r' else (7.039,-5.12,4.639)
    return pinch(r,s,aim,2)[0]

def collect(r):
    """Midpoint of the thumb / index pads, measured in the morphed bind.
    Track the grain with this same locator in the engine at release."""
    from scipy.spatial.distance import cdist
    delta,(p,q,w,t)=pinch(r,'r',(9.33,-5.61,5.052),1)
    a=(p[:,0]>7.39)&(w>.86)&(t>.942)
    b=(p[:,0]>11.5)&(w>.86)&(t<.061)&(p[:,2]>.29)
    g=cdist(q[a],q[b]);i,j=np.unravel_index(g.argmin(),g.shape)
    assert .71<g[i,j]<.81,(g[i,j],q[a][i],q[b][j])
    center=(q[a][i]+q[b][j])*np.array([-.005,.005,.005])
    return delta,center
if __name__=='__main__':
    r=Rig('FerryRunner','Wanderer')
    print('crumb centre',collect(r)[1])
    preview(('r',((9.33,-5.61,5.052),1)),('l',((7.039,-5.12,4.639),2)),'PalmHold')
