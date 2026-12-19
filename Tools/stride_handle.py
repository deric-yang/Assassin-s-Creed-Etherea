"""Fit the courier's fingers to the lane drum's 34 mm handle.

The hand is scanned as a single shell. Use the knuckle arc in the open
bind, then correct for the radius of a wooden shaft at each triangle.
"""
import numpy as np
from stride_rig import SIGN,smooth,lerp

def mallet(side):
    return np.array([SIGN[side]*.0724,-.015,-.0053])

def drum(r,s):
    d=SIGN[s]
    pivot=mallet(s)
    w=r.P['hand_'+s]
    guide=pivot*np.array((d,1.,1.))*100.
    X,Y,Z=(r.v-w).T*100.
    x=X*d
    y=Y+(.03 if d==1 else -.16)
    z=Z+.561
    mask=smooth(.45,4.21,x)*smooth(.17,.81,r.weight(['hand_'+s]))
    # Orient the four fingers around the stick and tuck the pinky
    # in a little further than the longer index finger.
    u=np.clip(z/4.11,-1.,1.)
    start=6.42+.34*u-.56*u**2
    q=x-start
    theta=np.clip((q-.23)*(.412-u*.023),0.,3.47)
    root=np.minimum(0.,q-.23)
    middle=np.clip(.49-.089*q,-.49,1.26)
    radius=np.maximum(1.827,2.943+(y-middle)*.734)
    xx=guide[0]+root+np.sin(theta)*radius
    yy=guide[1]+np.cos(theta)*radius
    zz=z*.944-.476+.24*np.sin(theta)
    # The thumb opposes the first two fingers across the cylinder.
    thumb=smooth(4.263,5.946,z-.448*y)*smooth(10.44,9.498,x)*smooth(1.17,4.79,x)
    flex=smooth(1.91,10.,x)
    oppose=-.48-flex*2.284
    h=np.maximum(1.854,3.14-.57*(y+.817+3.21*flex))
    phi=np.arctan2(xx-guide[0],yy-guide[1])+np.where(theta>np.pi,2.*np.pi,0.)
    # In the web between thumb and index the short path goes under
    # the thumb. Preserve a pocket through the palm on the far side.
    radial=np.hypot(xx-guide[0],yy-guide[1])
    ang=lerp(phi,oppose,thumb)
    length=lerp(radial,h,thumb)
    a=guide[0]+length*np.sin(ang)
    b=guide[1]+length*np.cos(ang)
    c=lerp(zz,(z+.39)*(1.-flex*.575)-.23,thumb)
    v=r.v+np.stack([d*(a-x),b-Y,c-Z],1)*(.01*mask[:,None])
    # UV seams duplicate individual vertices. Expand each coincident
    # group once when an edge between two fingers touches the barrel.
    ids=np.where(x>0.)[0]
    _,unique,which=np.unique(np.round(r.v[ids],5),axis=0,return_index=True,return_inverse=True)
    groups=np.full(len(v),-1)
    groups[ids]=which
    points=v[ids[unique]]-w-pivot
    edges=r.tri[(x[r.tri].min(axis=1)>.01)]
    edges=np.vstack([edges[:,[0,1]],edges[:,[0,2]],edges[:,[1,2]]])
    e=np.unique(np.sort(groups[edges],axis=1),axis=0)
    for _ in range(10):
        a,b=points[e[:,0],:2],points[e[:,1],:2]
        d=b-a
        t=np.clip(-(a*d).sum(1)/np.maximum(1.e-15,(d*d).sum(1)),0.,1.)
        nearest=a+d*t[:,None]
        r0=np.linalg.norm(nearest,axis=1)
        change=np.maximum(.01777-r0,0.)/np.maximum(r0,1.e-9)
        exp=np.zeros(len(points))
        move=np.zeros((len(points),2))
        for j in range(2):
            np.add.at(exp,e[:,j],(change>0).astype(float))
            np.add.at(move,e[:,j],nearest*change[:,None])
        points[:,:2]+=move/np.maximum(1.,exp[:,None])
    v[ids]=points[which]+w+pivot
    return v-r.v

def evaluate(r,side,delta):
    v=r.v+delta
    w=r.P['hand_'+side]
    handle=mallet(side)
    xy=(v-w-handle)*100.
    near=np.linalg.norm(xy[:,:2],axis=1)
    faces=r.tri[(near[r.tri].min(axis=1)<3.96)]
    V=xy[faces]
    print(side,len(faces),'faces',round(near.min(),3))
    # Include triangle interiors instead of counting clearance at the
    # vertices only. Use the full barrel line through the hand.
    q=np.array([[i,j,10-i-j] for i in range(11) for j in range(11-i)],float)*.1
    points=q@V
    distance=np.linalg.norm(points[:,:,:2],axis=-1)
    print('minima',np.percentile(distance.min(axis=1),[0,1,2,5,25,50]).round(3))
    order=np.argsort(distance.min(axis=1))
    print('within handle',int((distance.min(axis=1)<1.73).sum()))
    return near.min(),float(distance.min())

def study(stem='MalletGrip'):
    from stride_grasp import Rig,CACHE,normals,unit
    from stride_studio import Studio,Image
    r=Rig('FerryRunner','Wanderer')
    out=Image.new('RGB',(4*311,2*258),'#162025')
    kit=Rig('FerryRunner','Rover')
    # Same face UVs, with a denser face in Wanderer. It references
    # the courier's external material in the project.
    kit.tri,kit.uv,kit.v,kit.n=r.tri,r.uv,r.v,r.n
    st=Studio(kit,309,256)
    for i,s in enumerate(SIGN):
        d=SIGN[s]
        delta=drum(r,s)
        evaluate(r,s,delta)
        p=r.v+delta
        N=unit(r.n+(normals(p,r.tri)-normals(r.v,r.tri)))
        for j,(a,b) in enumerate([(19,48),(0,0),(14,-52),(-36,-22)]):
            im=st.render(None,0,angle=d*a,pitch=b,height=.165,centre=r.P['hand_'+s]+mallet(s),raw=(p,N))
            out.paste(im,(j*311,i*258))
    st.close()
    out.save(CACHE/(stem+'.jpg'),quality=97)
if __name__=='__main__':study()
