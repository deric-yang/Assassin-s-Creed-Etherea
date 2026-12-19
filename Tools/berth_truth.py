"""Bounds of the new lighter against moving hulls, lamp track and walking line."""
from shelter import glb,KIT,ROOT
import landing_plan as plan, canal, passage
import json, math
import numpy as np
from trimesh.triangles import closest_point

data=json.loads((KIT/'kit.json').read_text())
def geometry(name,at):
    v,t=glb(name,data[name])
    return (v+np.array(at))[t.reshape(-1,3)]
def light(t):
    lift=canal.ease(1.606,1.974,t)
    send=float(np.clip((t-1.734)/.406,0.,1.))
    out=float(np.clip((t-2.14)/.576,0.,1.))
    sink=canal.ease(2.328,2.716,t)
    t=max(0.,t-2.716)
    x=8.7-.243*send**2-.327*out*(2.-out)-2.52*(1.-math.exp(-.155*t))-.0611*math.sin(.94*t)
    y=21.5+(1.-math.exp(-.095*t))*2.59+.11*math.sin(.391*t)
    z=(-1.712+.184+.121*lift)*(1.-sink)+sink*(-1.821+.0167*math.sin(t*1.71+9.16*3.))
    return [x,y,z]
def clearance(tri,track,limit=1.):
    # Cull by triangle bounds first. Exact closest point for each remaining triangle.
    lo,hi=track.min(axis=0)-limit,track.max(axis=0)+limit
    tri=tri[np.all((tri.min(axis=1)<hi) & (tri.max(axis=1)>lo),axis=1)]
    a,b=tri.min(axis=1),tri.max(axis=1)
    worst=999.
    at=None
    for p in track:
        keep=np.all((a<=p+min(worst,limit)) & (b>=p-min(worst,limit)),axis=1)
        if not np.any(keep):continue
        sub=tri[keep]
        p2=closest_point(sub,np.tile(p,[len(sub),1]))
        f=np.linalg.norm(p2-p,axis=1)
        if min(f)<worst:
            worst=float(min(f))
            at=[p.tolist(),p2[np.argmin(f)].tolist()]
    return min(worst,limit),at
def main():
    tri=geometry('GrainLighter',(plan.CENTRE,(plan.BOW+plan.STERN)*.5,plan.BOTTOM))
    leftedge=tri[:,:,0].min()
    far=tri[:,:,1].max()
    near=tri[:,:,1].min()
    def ext(key):return np.maximum(np.abs(data[key]['min']),np.abs(data[key]['max']))
    # Lateral hull and raised yard, roll <= 1.3 degrees.
    bm=ext('Barge')
    mast=ext('Mast')
    beam=max(bm[1]+bm[2]*.023,mast[1]+(mast[2]+.81)*.023)
    channel=leftedge-3.15-.09-beam
    punt=min(near-(y+dy+.13) for x,y,dx,dy in passage.envelope())
    wicker=35.8-ext('WickerBoat')[0]-ext('WickerBoat')[2]*.009-far
    # Conservative capsule for all four frames, including the 4.7 deg total heel.
    # Over the part of the track near the hull a sampling gap is under 3 cm.
    bounds={}
    for key in ('ThreadLotus','GoldenSheaf','WoadBoat','OilCoronet'):
        v,_=glb(key,data[key])
        r=np.linalg.norm(v[:,:2],axis=1)+abs(v[:,2])*.083
        bounds[key]=round(float(max(r)),6)
    limit=max(bounds.values())+.022
    track=np.array([light(t) for t in np.r_[0:3.4:.018,3.4:108:.06]])
    tracks=[track+np.array([0.,0.,z]) for z in np.arange(-.055,.438,.072)]
    lamp,hit=clearance(tri,np.concatenate(tracks))
    lamp-=limit
    rootline=[]
    for x in np.arange(7.575,10.447,.043):
        z=float(np.interp(x,[plan.LOW,plan.HIGH,plan.HIGH+.09],[plan.BOTTOM,plan.TOP,plan.DECK]))
        for h in np.arange(.496,1.782,.1):rootline.append([x,24.12,z+h])
    route=np.array(rootline)
    closest,pair=clearance(tri,route,.662)
    # Only the obstructable upper trunk is tested here. Deck and stair contact via UE capsule.
    out=dict(lighter_bounds=[tri.min(axis=(0,1)).tolist(),tri.max(axis=(0,1)).tolist()],channel_m=channel,punt_m=punt,wicker_m=wicker,
             lamp_radii=bounds,offering_m=lamp,near_lamp=hit,plank_envelope_m=closest-.335,near_player=pair)
    print(json.dumps(out,ensure_ascii=True,indent=2))
    (ROOT/'QA/Berth.json').write_text(json.dumps(out,indent=2))
    assert min(channel,punt,wicker,lamp)>.19
    assert closest>.335
if __name__=='__main__':main()
