"""Audit the Rainbow Bridge collision walk, including the flat west entry.
Do not infer ground from the capsule centre. Use the 24 ramps of town.py
and test a single skin vertex against both the current and prior position.
"""
from stride_replay import *
from town import BRIDGES

def crown24(x,n=0):
    _,l,h,_=BRIDGES[n]
    i=np.floor((x+l)/(l/12)).clip(0.,23.)
    top=x*0.
    for j in (i-1,i,i+1):
        u=j*l/12-l
        v=u+l/12
        rise=h*(1-(u/l)**2)
        slope=(h*(1-(v/l)**2)-rise)/(l/12)
        a=.01/np.hypot(slope,1)
        valid=(x>=u-a)&(x<=v+a)&(j>=0)&(j<=23)
        top=np.where(valid,np.maximum(top,rise+slope*(x-u)),top)
    return top

def review(case):
    r,m=replay(case)
    assert (abs(m.y)<230).all() and (abs(m.x)<4000).all() and m.x.max()>-1350
    details=[]
    for s in SIDES:
        p=r.skin(m,r.sock[s])
        offset=(p[:,:,1]-crown24(p[:,:,2]))*100.
        bottom=offset.min(1)
        mixed=(offset[:-1]+offset[1:])*.5
        ix=np.arange(len(mixed));j=mixed.argmin(1)
        speed=mag((p[1:]-p[:-1])[ix,j][:,[0,2]])*100
        mid=mixed[ix,j]
        on=mid<1.5
        details.append((s,bottom,speed,on,mid))
    results=[]
    for part,keep in [('street',m.x[:-1]<-1760.),('start',(m.x[:-1]>=-1760.)&(m.x[:-1]<-1610.)),('bridge',m.x[:-1]>=-1610.)]:
        feet=[];heights=[]
        for s,z,d,on,mid in details:
            heights.append(z[:-1][keep])
            for i in np.where(on&keep)[0]:
                feet.append(dict(t=m.time[i+1],step=m.step[i],key=m.labels[i],to=m.labels[i+1],speed=m.speed[i],side=s,
                    dt=m.dt[i+1],dx=d[i].round(4),vel=round(d[i]/m.dt[i+1],2),mid=round(mid[i],3),a=round(z[i],2),b=round(z[i+1],2)))
        if not keep.any():continue
        feet.sort(key=lambda u:-u['dx'])
        lo=np.min(heights,0)
        summary=dict(where=part,frames=int(keep.sum()),contacts=len(feet),steps=int((lo<1.5).sum()),depth=round(lo.min(),4),
            holes=int((lo<-.5).sum()),drift_cm=round(sum(v['dx'] for v in feet),2),
            worst=feet[:10],max_cm=feet[0]['dx'] if feet else 0,cm_s=max((v['vel'] for v in feet),default=0.))
        results.append(summary)
        print(case,part,'F',summary['frames'],'H',summary['depth'],'under',summary['holes'],'total slip',summary['drift_cm'],'peak',summary['max_cm'],'at',feet[0]['t'] if feet else 0)
    (ROOT/'Saved/Checks'/case/'Bridge.json').write_text(json.dumps(results,indent=2))
    return results
if __name__=='__main__':
    for n in sys.argv[1:]:review(n)
