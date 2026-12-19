"""Replay the travelling shirt and deformed hand at a lantern.
The grip is the horizontal cedar cylinder authored in bian_wishes.
The contact metric is signed distance to the centre part of that
cylinder. The decoration around the grip is checked independently.
"""
from stride_channel import measure_channel
from stride_fleet import replay,canal,vessel,ROOT,csv,json,np,igl,fingertips,mag
from stride_sight import sight
from stride_replay import rv,inv
from collections import defaultdict
import sys

models=('PinwheelLamp','SoundingLamp','SchoolLamp','ApricotLamp')

def arm_pass(r,m,a):
    """Measure local joint rates only while actually reaching or letting go."""
    stages={}
    if 'reach' not in a.dtype.names:return stages
    active=(a['wish']>=0)&(a['reach']>.00001)&(np.arange(m.n)>0)&(m.dt>0)
    for phase,sel in [('approach',a['drift']<0),('release',a['drift']>=0)]:
        t=np.flatnonzero(active&sel)
        if not len(t):continue
        stats=stages[phase]=dict(samples=len(t))
        for key in ('upperarm_r','lowerarm_r','hand_r'):
            local=inv(m.Q[r.par[key]])@m.Q[key]
            angle=np.rad2deg(mag(rv(inv(local[t])@local[t-1])))
            rate=angle/m.dt[t]
            ix=int(rate.argmax())
            stats[key]=dict(deg_s=round(float(rate[ix]),3),frame=int(t[ix]+1),
                            largest_step=round(float(angle.max()),3))
    return stages

def inspect(case):
    home=ROOT/'Saved/Checks'/case
    r,m=replay(case)
    test=json.loads((home/'report.json').read_text(encoding='utf-8-sig'))
    a=np.genfromtxt(home/'Channel.csv',delimiter=',',names=True)
    seams=np.fromfile(home/'Seams.bin','<f4').reshape(-1,test['seam_floats'])
    assert len(seams)==len(a)==m.n
    summary=measure_channel(case)
    summary['arm_rates']=arm_pass(r,m,a)
    summary.update({k:v for k,v in test.items() if k.startswith('wish_')})
    summary['visibility']=sight(case)
    nums=defaultdict(dict)
    with (home/'Fleet.csv').open(encoding='utf-8-sig') as f:
        for d in csv.DictReader(f):
            if d['mesh'] not in models: continue
            nums[d['mesh']][int(d['frame'])-1]=d
    hand=[]
    for name,rows in nums.items():
        ix=np.array(sorted(rows))
        def table(keys):
            return np.array([[float(rows[k][c]) for c in keys.split()] for k in ix])
        positions=table('x y z')
        mats=np.array([canal.basis(*v) for v in table('yaw pitch roll')])
        if 'wish' in a.dtype.names:
            which=a['wish'][ix]==models.index(name)
        else:
            which=(m.labels[ix]=='Tread')&(m.time[ix]<11)
        if not any(which):continue
        frames=ix[which]
        # Player skin and all four meshes are unscaled while in use.
        pts=fingertips(m,frames,seams,'r')
        local=(pts-positions[which,None,:])@mats[which].transpose(0,2,1)
        # Central bar half length 8.71, radius 0.97 cm.
        v=local-[-24.1,0,12.4]
        rad=np.linalg.norm(v[:,:,[0,2]],axis=2)
        gap=np.maximum(rad-.97,np.abs(v[:,:,1])-8.71)
        # Independent triangle test against the visible light.
        shape=vessel(name)
        ds=igl.point_mesh_squared_distance(np.ascontiguousarray(local.reshape(-1,3)),
                                             shape.v,shape.f)[0].reshape(gap.shape)
        near=gap.min(1)
        speed=np.r_[0.,mag(np.diff(positions,axis=0))/np.diff(m.time[ix])]
        for j,k in enumerate(frames):
            h=local[j]
            pos=np.unravel_index(gap[j].argmin(),gap[j].shape)
            pt=h[pos]
            looking='wish' in a.dtype.names
            hand.append(dict(frame=int(k+1),time=round(m.time[k],5),lamp=name,
                hold=float(a['reach'][k]) if looking else None,
                caption=float(a['words'][k]) if looking else None,
                finger=round(near[j],4),buried=int(np.sum(gap[j]<0.)),
                x=round(pt[0],3),y=round(pt[1],3),z=round(pt[2],3),
                triangles=round(float(np.sqrt(ds[j].min())),5),
                palm_centre=[round(val,3) for val in np.mean(v[j],0).tolist()],
                velocity=round(speed[which][j],4)))
    hand.sort(key=lambda d:d['frame'])
    if hand:
        with open(home/'PaperGrip.csv','w',newline='') as f:
            file=csv.DictWriter(f,list(hand[0]))
            file.writeheader();file.writerows(hand)
        held=[d for d in hand if d['hold'] is not None and d['hold']>.999 and d['caption']>.999]
        cap=[d for d in hand if d['caption'] and d['caption']>.99]
        summary['grip']=dict(full=len(held), words=len(cap),
            distance_cm=np.round(np.percentile([d['finger'] for d in held],[0,50,100]),4).tolist() if held else None,
            nearest_cm=min(d['finger'] for d in hand),
            intrusions=sum(int(d['buried']>0) for d in hand),
            wood_mm=np.round(np.percentile([d['triangles']*10 for d in held],[0,50,100]),4).tolist() if held else None,
            peak=round(max(d['velocity'] for d in hand),2))
    print('Wish',case,*[test.get(k) for k in ('pass','wish_bits','wish_calls','wish_sent')],
          summary.get('grip'),flush=True)
    (home/'PaperGrip.json').write_text(json.dumps(summary,indent=1))
    return summary
if __name__=='__main__':
    for case in sys.argv[1:]:inspect(case)
