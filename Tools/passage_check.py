"""Reject unsafe ferry windows before installing the dressed passenger boat.
Envelope assumptions include exposed oars and curved hull ends. Units are metres.
"""
from passage import *
from town import ROOT,slipways
from traffic_check import envelope,geometry
from wharf_check import course
import canal,numpy as np,json

def fittings():
    from scipy.spatial.transform import Rotation, Slerp
    state=json.loads((ROOT/'Content/River/Data/Punt.json').read_text())
    poses=np.array(state['poses'])
    forward,up=poses[:,3:6],poses[:,6:9]
    frames=np.stack([forward,np.cross(up,forward),up],axis=-1)
    times=np.linspace(0,1,len(frames))
    assert np.max(abs(frames[0]-frames[-1]))<.0001
    sweep=Slerp(times,Rotation.from_matrix(frames))(np.linspace(0,1,241)).as_matrix()
    hull=geometry('PassageBoat')
    chair=geometry('PassageSeat')+np.array([0,0,.67])
    oar=geometry('Scull')
    vertices=np.vstack([hull,chair,*[oar@mat.T+poses[0,:3]/100 for mat in sweep]])
    # Bound the roll and pitch over any wet-weather phase and both directions.
    r=np.hypot(vertices[:,1],np.maximum(0,abs(vertices[:,0])-END))
    cost=r+abs(vertices[:,2])*.0201+.0011
    detail=dict(sweep_samples=len(sweep),max_extent=float(cost.max()),clearance=float(BEAM-cost.max()),
        height=float(vertices[:,2].max()+.088),vertices=len(vertices))
    print('Fittings',detail)
    assert detail['clearance']>.012 and detail['height']<3.17
    return detail
def test():
    parts=fittings()
    cfg=schedule()
    # Conservative extent of all moving vessels including heel, sway and spars.
    transit=(1.801,8.737,6.371)
    for asset in ('Barge','Ferry'):
        g=geometry(asset)
        assert max(abs(g[:,1]))+.09+.03*g[:,2].max()<transit[0]
        assert -g[:,0].min()+.081<transit[1] and g[:,0].max()+.081<transit[2]
    lamps=canal.lamps(104)
    lows,depth=envelope('Rainbow')
    statics=[]
    for x,y,t in lamps:statics.append((x,y,.158+.243,.395+.243))
    for j in range(8,14):
        boat=canal.vessel(j,0)
        statics.append((boat['x'],boat['y'],1.32,7.05))
    # Envelope of all four hand-launched lamps, including asymptotic travel.
    for x,y,z,n in slipways():
        for t in np.arange(0.,88.,.14):
            k,l=course(x,y,t)
            statics.append((k,l,.339,.336))
    a,b,h,v=np.array(statics).T
    cases=[]
    for i in range(2):
        for returning in (False,True):
            d=LIMITS[i]
            speed=1.82 if i else 1.48
            sgn=1. if i else -1.
            t=np.linspace(0,d,951)
            boat=np.array([move(i,x,returning) for x in t])
            x,y,w,l=np.array([box(q) for q in boat]).T
            lane=x*sgn
            velocity=np.linalg.norm(np.diff(boat[:,:2],axis=0),axis=1)/(t[1]-t[0])
            mins=dict(other_lane=(lane+3.15-w-transit[0]).min(),piles=(8.953-np.abs(x)-w).min())
            obs=np.maximum(abs(x[:,None]-a)-h-w[:,None],abs(y[:,None]-b)-v-l[:,None])
            mins['ambient']=obs[:,:len(lamps)].min()
            mins['moorings']=obs[:,len(lamps):len(lamps)+6].min()
            mins['hand']=obs[:,len(lamps)+6:].min()
            if ((abs(y)-l)<depth).any():
                mins['arch']=min(float(np.min(lows[max(0,int((k-p)*10+70)):int((k+p)*10+70)+1]))+1.77-3.17 for k,p,m,n in zip(x,w,y,l) if abs(m)-n<depth)
            # Test every start phase in increments of 5 cm. A full loop contains four equidistant vessels.
            low,high=occupancy(i,returning)
            phases=np.arange(-35.05,35.05,.05)[:,None]
            span=70.1
            q=phases+np.ceil((low-phases)/span)*span
            delay=np.maximum(0.,high-q)/speed
            start=q+speed*delay
            gap=999.
            for j in [-1,0]:
                proj=start+t[None,:]*speed+j*span
                between=y*sgn-proj
                gap=min(gap,np.maximum(np.abs(lane-3.15)-transit[0]-w,
                     np.maximum(between-transit[2],-between-transit[1])-l).min())
            mins['passing']=gap
            result=dict(side=i,returning=returning,gaps={k:round(float(f),4) for k,f in mins.items()},peak_m_s=round(float(velocity.max()),3),
                        mean_wait=round(float(delay.mean()),3),worst_wait=round(float(delay.max()),3),samples=int(phases.size*t.size))
            cases.append(result)
            print(result,flush=True)
    ok=all(min(q['gaps'].values())>.032 for q in cases)
    (ROOT/'QA/passage.json').write_text(json.dumps(dict(passed=ok,config=cfg,models=parts,cases=cases),indent=2))
    if not ok:raise SystemExit(1)
if __name__=='__main__':test()
