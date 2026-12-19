"""Bind-space hand shapes for a small printing shop. Centimetres here only.
The ten-finger surface is the original FerryRunner scan without phalanges.
Keep the existing weights and the cuff at the wrist.
"""
from stride_grasp import curve, smooth, np, SIGN
from stride_palm import pinch
from scipy.spatial.distance import cdist

# Handle centre. The bristles are 48 mm below the wooden crown.
SOLE=np.array([-.073,-.072,-.003])
def hold(r):
    a=curve(r,'r',False)
    # Wrap the four fingertips beyond the forward crossbinding and support
    # the near end with the thenar pad. The thumb clears the long edge.
    p=(r.v-r.P['hand_r'])*[-100.,100.,100.]
    f=.66+.128*smooth(10.,14.4,p[:,0])
    q=p+f[:,None]*a*[-100.,100.,100.]
    x,y,z=q.T
    w=smooth(.37,2.542,x)*smooth(.22,.81,r.weight(['hand_r']))
    thumb=smooth(1.97,3.776,z-.63*y)*smooth(10.681,8.53,x)
    z+=w*thumb*smooth(-1.4,-3.59,y)*np.maximum(.0,2.91-z)
    x+=w*smooth(8.447,10.61,x)*smooth(-1.097,-4.336,y)*np.maximum(0.,12.34-x)
    # Lower the centre of the palm to meet the convex crown, making a
    # broad pressure patch instead of collapsing the skin to a single point.
    h=(1.-((x-7.3)/4.32)**2-((z+.3)/2.046)**2)
    top=-3.251+.891*np.sqrt(np.clip(h,0.,1.))
    d=smooth(-1.7,.1,y)
    y-=.935*w*smooth(1.,3.,x)*smooth(10.73,8.22,x)*(1.-thumb)*(.95-.096*d)
    band=smooth(-3.35,-2.26,z)*smooth(2.91,1.83,z)*smooth(12.67,11.79,x)
    y+=w*band*np.maximum(.0,top-y)
    # Clear the flat bindings at the short ends.
    band=smooth(-3.67,-2.59,z)*smooth(3.03,2.09,z)*smooth(12.76,12.118,x)
    y+=band*w*np.maximum(0.,-3.46-y)
    return (q-p)*[-.01,.01,.01]

def corner(r,s):
    d=SIGN[s]
    # Index below the leaf and opposed thumb on its back. Fit a narrow
    # slot in the distal pads. Return its measured midpoint for arm IK.
    _,(p,q,w,t)=pinch(r,s,(9.59 if d>0 else 9.38,-5.61,4.44),1)
    a=(p[:,0]>7.39)&(w>.86)&(t>.942)
    b=(p[:,0]>11.5)&(w>.86)&(t<.061)&(p[:,2]>.29)
    def closest():
        g=cdist(q[a],q[b])
        i,j=np.unravel_index(g.argmin(),g.shape)
        return q[a][i],q[b][j]
    u,v=closest()
    z=.5*(u[2]+v[2])
    use=smooth(3.11,.65,np.linalg.norm(q[:,:2]-.5*(u+v)[:2],axis=1))*w
    q[:,2]+=use*(t*np.maximum(0.,z+.07-q[:,2])+(1.-t)*np.minimum(0.,z-.07-q[:,2]))
    u,v=closest()
    if np.linalg.norm(u-v)>.54:
        # Keep the paper and knot in the same place on the longer thumb.
        # The compressed pad flattens against the sheet along its normal.
        pad=np.array([8.714495,-5.716847,3.729565] if d>0 else [8.878151,-5.104595,3.373262])
        thumb=smooth(3.4,7.68,p[:,0])*w*t
        digit=smooth(8.16,13.1,p[:,0])*smooth(-.07,1.4,p[:,2])*w*(1-t)
        q+=thumb[:,None]*(pad+[0,0,.082]-u)+digit[:,None]*(pad-[0,0,.082]-v)
        use=smooth(2.87,.97,np.linalg.norm(q[:,:2]-pad[:2],axis=1))*w
        q[:,2]+=use*(t*np.maximum(0.,pad[2]+.082-q[:,2])+(1.-t)*np.minimum(0.,pad[2]-.082-q[:,2]))
        u,v=closest()
    scale=np.array([d*.01,.01,.01])
    return (q-p)*scale,(u+v)*.5*scale,np.linalg.norm(u-v)*10.

if __name__=='__main__':
    from booth_motion import body
    r=body()
    print('block',np.abs(hold(r)).max(0)*100)
    for s in SIGN:
        delta,c,err=corner(r,s)
        print('slot',s,err,'pads cm',c*100)
