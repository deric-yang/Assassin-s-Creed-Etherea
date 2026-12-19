"""Compare the engine's live boot sockets against independent contact positions in the route."""
from pathlib import Path
from landing_moves import ankles,route
import json,sys,numpy as np
from town import ROOT
def measure(case):
    folder=ROOT/'Saved/Checks'/case
    report=json.loads((folder/'report.json').read_text())
    assert report['pass'] and report['quay_staff']==report['quay_grips']==8
    records=np.loadtxt(folder/'Soles.csv',delimiter=',',skiprows=1)
    out={}
    for i in [193,198]:
        feet,base=ankles(i,route(i))
        sub=records[records[:,0]==i]
        f=sub[:,1]
        n=f.astype(int)
        w=(f-n)[:,None,None]
        world=feet[n]*(1-w)+feet[n+1]*w
        live=sub[:,5:11].reshape(-1,2,3)
        ideal=world[:,:,:3]*100.
        ideal[:,:,2]+=(5.7 if i==193 else 4.8)+11.3*world[:,:,4]
        err=np.linalg.norm(live-ideal,axis=2)
        lock=world[:,:,4]<1e-4
        good=lock & (np.abs(f-n)<.009)[:,None]
        stationary=lock[1:] & lock[:-1] & (np.abs(np.diff(f))<1.02)[:,None] & (np.linalg.norm(np.diff(ideal,axis=0),axis=2)<.002)
        drift=np.linalg.norm(np.diff(live,axis=0),axis=2)[stationary]
        stats=dict(frames=len(sub),planted=int(lock.sum()),samples=int(good.sum()),max_cm=float(err.max()),
                   worst_planted_cm=float(err[lock].max()),median_planted_cm=float(np.median(err[lock])),
                   p99_drift_cm=float(np.quantile(drift,.99)),peak_drift_cm=float(drift.max()),
                   peak_frame=float(f[np.argmax(err)//2]))
        print(i,stats)
        out[str(i)]=stats
    (ROOT/'QA'/('Soles_'+case+'.json')).write_text(json.dumps(out,indent=1))
    for row in out.values():
        assert row['planted']>300
        assert row['worst_planted_cm']<1.25 and row['peak_drift_cm']<.55
    return out
if __name__=='__main__':measure(sys.argv[1])
