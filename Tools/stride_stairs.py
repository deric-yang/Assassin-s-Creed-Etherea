"""Step probe. Compare each support vertex to the correct step,
not the current floor under the (much wider) character capsule.
"""
from stride_replay import *
def stairs(x):
    i=np.floor((x+2911.)/42.)
    return np.maximum(0,np.minimum(i+1.,32.-i))*16.+4400.
def clearance(x,z):
    # Near a vertical riser, the nearest face is often the side of the
    # stone. Keep the vertical-only metric too, as a separate diagnostic.
    straight=z-stairs(x)
    iz,jz=np.where(straight<0.)
    if not len(iz):return straight
    a=x[iz,jz,None]
    b=z[iz,jz,None]
    corners=-2911.+42.*np.arange(33)
    l=stairs(corners-.1);h=stairs(corners+.1)
    dy=np.maximum(0.,np.maximum(np.minimum(l,h)-b,b-np.maximum(l,h)))
    hit=np.min(np.hypot(a-corners,dy),axis=1)
    straight[iz,jz]=np.maximum(straight[iz,jz],-hit)
    return straight
def terrain(case,verbose=False):
    r,m=replay(case)
    area=(m.time>1.53)&(m.time<7.24)
    sample=np.where(area)[0]
    worst=[]
    for s in SIDES:
        boot=r.skin(m,r.sock[s])*100.
        h=clearance(boot[:,:,2],boot[:,:,1])
        print(s,'minimum vertical gap',round((boot[:,:,1]-stairs(boot[:,:,2])).min(),3))
        v=boot[:,:,1].min(axis=1)
        i=boot[:,:,1].argmin(1)
        heel=h[np.arange(len(h)),i]
        lo=h.min(1)
        lost=lo[sample]
        print(case,s,'16x2 steps, peak/mean intrusion/toe-off %',np.round([lost.min(),np.minimum(0.,lost).mean(),100.*np.mean(lost< -3),100.*np.mean(lost>3)],2))
        key='foot_'+s
        calf='calf_'+s
        def diff(k):
            a=inv(m.Q[r.par[k]])@m.Q[k]
            return np.r_[0.,np.rad2deg(mag(rv(inv(a[:-1])@a[1:])))]
        ang=diff(key)
        for j in np.argsort(-ang*area)[:3]:
            worst.append([s,int(j),m.time[j],ang[j],diff(calf)[j]])
        if verbose:
            p=m.P['foot_'+s]*100
            q=m.P['pelvis']*100
            ix=np.arange(sample[0],sample[-1]+1)
            data=np.stack([m.time,m.x+2911.,m.z-92.2-4400.,m.floor-4400,p[:,2]+2911.,p[:,1]-4400.,q[:,1]-4495.,v-4400.,heel,lo,ang],axis=1)
            print('s x root floor footX footZ hip sole depth min deg')
            for x in data[ix]:
                if verbose[0]<=x[0]<=verbose[1]:print('%.3f'%x[0],*['%3d'%round(y) for y in x[1:]])
    print('peak swings',[(s,round(t,3),round(d,1),round(c,1)) for s,j,t,d,c in worst])
if __name__=='__main__':
    for case in sys.argv[1:]:terrain(case)
