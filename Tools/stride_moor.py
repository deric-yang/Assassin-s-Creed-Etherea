"""Measurements on the last dry stride, the ferry and the first stroke.

Use recordings from RiverWetCheck rather than a scripted boot trajectory.
Coordinates of boots and hulls are in cm, with the roll, pitch and heave
of the ferry applied independently for each frame.
"""
import canal
from stride_touch import *

def nearest_block(v,boxes):
    depth=np.zeros(v.shape[:2])-1.e5
    for b in boxes:
        p=np.asarray(b['p'])*100.
        h=np.asarray(b['size'])*50.
        rot=np.array(canal.basis(b['yaw'],b.get('pitch',0.),b.get('roll',0.)))
        d=(h-np.abs((v-p)@rot.T)).min(-1)
        depth=np.maximum(d,depth)
    return depth

def boarding(case):
    r,m=replay(case)
    folder=ROOT/'Saved/Checks'/case
    report=json.loads((folder/'report.json').read_text(encoding='utf-8-sig'))
    times=np.genfromtxt(folder/'Channel.csv',delimiter=',',names=True)
    deck={}
    with (folder/'Fleet.csv').open(encoding='utf-8-sig') as f:
        for d in csv.DictReader(f):
            if d['mesh']=='PassageBoat':
                c=lambda a:[float(d[x]) for x in a.split(' ')]
                deck[int(d['frame'])]=(np.array(c('x y z')),np.array(canal.basis(*c('yaw pitch roll'))))
    wet=np.flatnonzero(m.mode==19)
    stop=wet[0] if len(wet) else m.n-1
    last=min(m.n,stop+round(.415/m.dt[stop]))
    frames=np.flatnonzero((m.x>=-1384.) & (np.arange(m.n)<last))
    frames=frames[:430]
    assert len(frames)>1,case
    fb=Note(n=len(frames),Q={k:q[frames] for k,q in m.Q.items()},P={k:p[frames] for k,p in m.P.items()})
    poses=[deck[int(m.frame[i])] for i in frames]
    offset=np.array([v[0] for v in poses])
    rotate=np.array([v[1] for v in poses])
    static=[]
    for b in blocks():
        p=np.asarray(b['p'])*100.; h=np.asarray(b['size'])*50.
        if np.any(np.abs(p-[-1031.,m.y[frames[0]],0.])>h+[524.,159.,215.]):continue
        static.append(b)
    tab=dict(frame=m.frame[frames],time=m.time[frames],x=m.x[frames],z=m.z[frames],
            ground=m.floor[frames],speed=m.speed[frames],grounded=m.grounded[frames])
    pelvis=(fb.P['pelvis']@UE*100.)[:,2]
    tab['pelvis']=pelvis
    tab['change']=np.r_[0.,np.diff(pelvis)]
    tab['rise']=np.r_[0.,np.diff(pelvis-m.z[frames])]
    tab['rate']=tab['change']/m.dt[frames]
    def worst(d,mask=None):
        if mask is None: mask=np.ones(len(frames),bool)
        if not np.any(mask):return None
        j=np.where(mask,d,-1.e8).argmax()
        return [round(float(d[j]),3),int(m.frame[frames[j]])]
    stat=dict(route=bool(report['pass']),resets=report['resets'],case=case,landing=float(m.y[0]),samples=len(frames),
        pelvis_cm=worst(abs(tab['change'])),root_relative_cm=worst(abs(tab['rise'])),ground_steps=[],
        eye=worst(np.abs(np.r_[0.,np.diff(np.rad2deg(np.arctan2(times['cameraZ'][frames]-m.z[frames]-39.,
            np.hypot(times['cameraX'][frames]-m.x[frames],times['cameraY'][frames]-m.y[frames]))))])))
    step=(np.diff(tab['grounded'])!=0)
    for j in np.flatnonzero(step)+1:
        stat['ground_steps'].append([int(tab['frame'][j]),float(tab['x'][j]),float(tab['ground'][j])])
    for s in 'lr':
        boot='foot_'+s
        upper='thigh_'+s;lower='calf_'+s
        q=inv(fb.Q[upper])@fb.Q[lower]
        rate=np.rad2deg(mag(rv(inv(q[:-1])@q[1:])))
        tab['knee_'+s]=np.r_[0.,rate]
        tab['flex_'+s]=np.rad2deg(np.arccos(np.clip((unit(fb.P[upper]-fb.P[lower])*
                unit(fb.P[lower]-fb.P[boot])).sum(-1),-1.,1.)))
        pts=r.skin(fb,r.sock[s])@UE*100.
        tab['shoe_'+s]=pts[:,:,2].min(1)
        # Rectangular quay planks and the actual collision objects.
        impact=nearest_block(pts,static)
        tab['stone_'+s]=impact.max(1)
        local=(pts-offset[:,None,:])@inv(rotate)
        x,y,z=local.transpose(2,0,1)
        rad=np.abs(x)
        u=rad/261.1
        beam=82.3-14.3*u*u-48.1*u**4
        beam=np.where((x< -155.)&(y>0.),np.minimum(beam,np.maximum(31.2,65.4+(x+155.)*1.015)),beam)
        bed=67.+np.maximum(0.,rad-178.1)*.207
        # Approximate deck, excluding cargo, lantern, rope and oars.
        d=np.minimum(np.minimum(261.1-rad,beam-np.abs(y)),bed-z)
        # Actual transom adds a top beam and the lashing post.
        cap=np.minimum(np.minimum(3.45-np.abs(rad-261.1),22.8-np.abs(y)),100.6-z)
        inboard=np.maximum(d,cap)
        tab['deck_'+s]=inboard.max(1)
        tab['transom_'+s]=cap.max(1)
        ix=np.where(cap.max(1)>d.max(1),cap.argmax(1),d.argmax(1))
        idx=np.arange(len(frames))
        tab['localx_'+s]=x[idx,ix]
        tab['localy_'+s]=y[idx,ix]
        tab['localz_'+s]=z[idx,ix]
        local_speed=mag(np.diff(local,axis=0)[idx[:-1],((inboard[:-1]+inboard[1:])*.5).argmax(1)])
        tab['roll_'+s]=np.r_[0.,local_speed]
        on=np.abs(tab['deck_'+s])<1.53
        load=on.copy();load[1:]&=on[:-1]
        stat[s]=dict(knee_deg=worst(tab['knee_'+s]),knee_peak=worst(tab['knee_'+s]/m.dt[frames]),
            deck_top_cm=worst(tab['deck_'+s]),stone_cm=worst(tab['stone_'+s]),footfalls=int(on.sum()),
            slip=worst(tab['roll_'+s],load))
    with (folder/'Board.csv').open('w',newline='') as f:
        w=csv.writer(f);w.writerow(tab);w.writerows(np.column_stack(list(tab.values())).round(4))
    (folder/'Board.json').write_text(json.dumps(stat,indent=2))
    print(case,stat['route'],stat['resets'],stat['pelvis_cm'],stat['root_relative_cm'],stat['eye'],
        *[(stat[s]['knee_peak'],stat[s]['stone_cm'],stat[s]['deck_top_cm'],stat[s]['footfalls']) for s in 'lr'],flush=True)
    return stat

if __name__=='__main__':
    for run in sys.argv[1:]:boarding(run)
