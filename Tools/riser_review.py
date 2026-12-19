"""Compare UE stride runs against all thirty-two stone blocks in the
calibration level. Ignore boots that are already outside the stair lane.
Run after a strideSteps* probe, in the same tree as the prepared rig.
"""
from stride_stairs import *
import json

def cut(j,u):
    if not u.any():return [0,0]
    i=np.argmax(j*u); return [round(float(j[i]),3),int(i)]
def stepinspect(case,detail=False):
    r,m=replay(case)
    speed=m.speed
    x=m.x+2911.
    area=(x>-92.)&(x<32.*42.+92.)&(m.time>.5)&(m.time<13.2)
    if 'Lane' in case:area=(x>-92.)&(x<32.*42.+92.)&(m.time>.5)
    if area.sum()<8:raise ValueError('Stair route never entered')
    down=(x>16*42.)&area
    up=(x<=16*42.)&area
    def change(v):
        return np.r_[0.,np.diff(v)]/np.maximum(.001,m.dt)
    def angular(b):
        a=inv(m.Q[r.par[b]])@m.Q[b]
        return np.r_[0.,np.rad2deg(mag(rv(inv(a[:-1])@a[1:])))]/np.maximum(.001,m.dt)
    count=lambda q:int(np.sum(q&area))
    metrics={}
    show=[]
    slip=[]
    edits=[]
    for side in SIDES:
        k='calf_'+side
        a='foot_'+side
        i='thigh_'+side
        boot=r.skin(m,r.sock[side])*100.
        roof=stairs(boot[:,:,2])
        lo=clearance(boot[:,:,2],boot[:,:,1]).min(1)
        gap=(boot[:,:,1]-roof).min(1)
        mid=.5*(boot[1:]+boot[:-1])
        v=mid[:,:,1]-stairs(mid[:,:,2])
        ix=np.arange(len(v)); heel=v.argmin(1)
        d=np.linalg.norm((boot[1:]-boot[:-1])[ix,heel][:,[0,2]],axis=1)
        valid=(v[ix,heel]<1.5)&(gap[1:]>-2.)&(gap[:-1]>-2.)&(lo[1:]<1.68)&(lo[:-1]<1.68)
        slip.append(np.r_[0.,d*valid])
        angles=angular(k)
        flex=np.rad2deg(mag(rv(inv(m.Q[i])@m.Q[k])))
        hipy=m.P['pelvis'][:,1]*100.-4495.
        h=boot[:,:,1].min(1)-4400.
        p=m.P[a][:,2]*100.+2911.
        f=angular(a)
        stages={}
        for name,window in [('ascend',up),('descend',down),('full',area)]:
            if not window.any():continue
            top=lambda j:cut(j,window)
            stages[name]=dict(reach=round(float(x[window].max()-x[window].min()),2),
               dps=top(angles),ankle=top(f),off_axis=top(angular(i)),excess=count(window&(angles>1100)),
               tread=top(-gap),intrusion=top(-lo),slide=top(slip[-1]),crossings=count((gap<-.5)&window),
               lag=top((flex<8.6)*np.ones_like(flex)),floor_s=int((np.abs(gap[window])<1.5).sum()))
        metrics[side]=stages
        t=stages['full']
        show.extend((angles,lo,gap))
        edits.append([p,h,lo,gap,flex,angles,slip[-1]])
    sense=check(r,m)
    inv_count=sum(w['bad']+w['skew'] for w in sense)
    best=lambda a:round(float(np.max(a[area])),3)
    worst=lambda a:round(float(np.min(a[area])),3)
    vel=np.maximum(show[0],show[3])
    stance=np.minimum(show[1],show[4])
    low=np.minimum(show[2],show[5])
    shifts=np.maximum(*slip)
    loss=count(stance>3.3)
    output=dict(case=case,limbs=sense,metrics=metrics,frames=int(area.sum()),samples=4*m.n,
       max_speed=best(vel),over=count(vel>1100),penetration=worst(stance),vertical=worst(low),
       total_below=count(low<-.5),slide=best(shifts),mean_slide=round(float(shifts[area].mean()),4),
       float_frames=loss,max_x=best(x),invalid=inv_count)
    slots=[getattr(m,k,np.zeros(len(m.time))) for k in ('rise','trot')]
    data=np.stack([m.time,m.step,x,speed,*slots,m.z-4492.2,hipy,*edits[0],*edits[1]],1)
    out=ROOT/'Saved/Checks'/case
    np.savetxt(out/'Treads.csv',data,fmt='%.5f',delimiter=',',header='time,phase,x,speed,rise,trot,ground,hip,'+
        ','.join(s+k for s in SIDES for k in ['X','Z','Gap','Height','Flex','Rate','Slip']),comments='')
    (out/'Treads.json').write_text(json.dumps(output,indent=1))
    print(case,output['frames'],'frames bad',inv_count,'dps',best(vel),'over',output['over'],'d',worst(stance),
          'vertical',worst(low),'below',output['total_below'],'slide',output['slide'],output['mean_slide'],
          'lifted',loss,'passed',output['max_x'],flush=True)
    if detail:
        for s in SIDES:
            for k,q in metrics[s].items():
                if k=='full':continue
                print(s,k,*[(x,round(val[0],1),round(m.time[val[1]],3)) for x,val in q.items() if x in ('dps','ankle','tread','intrusion','slide')])
    return output

if __name__=='__main__':
    for case in sys.argv[1:]:
        if not case.startswith('-'):stepinspect(case,'-detail' in sys.argv)
