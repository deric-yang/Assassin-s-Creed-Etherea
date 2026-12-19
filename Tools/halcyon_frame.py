"""Check composition against all skinned performer vertices above water.
Full-body and close shots have intentionally different bounds."""
from halcyon_measure import *
from halcyon_keys import evaluate,PLATES,bounds
def examine_framing(k):
    g,a=rig(NAMES[k],TAKE)
    xyz,_=skin(g)
    records=[]
    for i in ([3,4,8,9] if k==0 else [5,11,12,13,15,16,17]):
        begin,end=bounds(i)
        ts=np.linspace(begin,end-.0001,58)
        ms=frames(g,a,ts)
        box=[]
        for t,m in zip(ts,ms):
            now=t-CAST[k]
            local=xyz(m)@body_frame(*facing(k,now)).T+centre(k,now)
            p=local[local[:,2]>0.]
            if not len(p):continue
            pos=np.stack((-p[:,1],p[:,0],p[:,2]),axis=1)+np.r_[KEELS[k],WATER]
            eye,aim,fov=evaluate(i,t)
            f=aim-eye;f=f/norm(f)
            r=np.cross([0,0,1],f)
            r/=norm(r)
            up=np.cross(f,r)
            d=(pos-eye)@f
            assert min(d)>.15
            ndc=((pos-eye)@np.stack((r,up*16/9)).T)/d[:,None]/np.tan(radians(.5*fov))
            a1,b=ndc.min(axis=0);c,h=ndc.max(axis=0)
            box.append([a1,c,b,h,t,min(d)])
        a0=np.asarray(box)
        limits=[round(float(op(a0[:,j])),3) for j,op in enumerate([min,max,min,max])]
        print(i,PLATES[i][1],limits,'low',round(box[np.argmin(a0[:,2])][4],3),'high',round(box[np.argmax(a0[:,3])][4],3),flush=True)
        records.append(dict(actor=NAMES[k],shot=i,ndc=limits,minimum_depth=float(a0[:,5].min()),keys=box))
    return records
if __name__=='__main__':
    table=examine_framing(0)+examine_framing(1)
    (ROOT/'QA/Halcyon/Framing.json').write_text(json.dumps(table,indent=1))
