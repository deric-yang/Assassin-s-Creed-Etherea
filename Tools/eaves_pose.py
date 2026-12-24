"""Review real UE bone samples (-RiverBones or -RiverSeams). No rendered judgement.
The sign of "in" is positive for an inward palm and negative for a backhand.
The signed elbow plane is measured on the upper arm, independently of hand IK.
"""
import argparse, json, csv
from pathlib import Path
import numpy as np
from stride_replay import replay, ROOT, R, SIGN
from stride_audit import measure, Note, inv

def within_takes(ix, times, dt):
    # The same action can recur in different locations, with unrelated
    # world orientations. Pairs must be adjacent in the actor's original
    # timeline, not merely neighbours after filtering by clip and blend.
    starts = np.r_[0, np.flatnonzero(np.diff(ix) != 1)+1]
    lengths = np.diff(np.r_[starts,len(ix)])
    if np.any(lengths<2):
        raise ValueError('Incomplete take')
    ends = np.flatnonzero(np.diff(ix)==1)+1
    jumps = times[ix[ends]] - times[ix[ends-1]]
    # ARiverProbe samples the player and the dancer before Seconds += Dt.
    # The interval from row i to i+1 is therefore the dt on row i.
    if (not np.all(dt[ix]>0) or
            not np.allclose(jumps,dt[ix[ends-1]],rtol=.004,atol=.0001)):
        raise ValueError('Nonconsecutive rows inside an action')
    return ends,lengths


def assess(where,name):
    folder = where/name
    result = json.loads((folder/'report.json').read_text(encoding='utf-8-sig'))
    who = 143 if 'SilkHands' in name else 0
    with (folder/'Skeleton.csv').open(encoding='utf-8-sig') as f:
        data=[x for x in csv.DictReader(f) if int(x['id'])==who]
    r,m = replay(name,who,'Musician' if who else 'NightHeron',version='Flow',samples=data)
    p = np.deg2rad(m.yaw)
    left = np.stack((np.cos(p),0.*p,np.sin(p)),axis=-1)
    out={'case':name,'passed':result['pass'],'frames':m.n}
    def take(ix,tag,contact):
        sample=Note(P={k:v[ix] for k,v in m.P.items()},Q={k:v[ix] for k,v in m.Q.items()},n=len(ix))
        ends,lengths=within_takes(ix,m.time,m.dt)
        rec={'frames':len(ix),'takes':len(lengths),'shortest':int(lengths.min()),'pairs':len(ends)}
        if 'GiftsCatch' in name and tag=='Gather':
            starts=np.r_[0,lengths.cumsum()[:-1]]
            if len(lengths)!=17 or lengths.min()<3 or not np.all(np.logical_or.reduceat(contact,starts)):
                raise ValueError('Expected seventeen complete pickups with hand contact')
        for s,d in SIGN.items():
            arm = measure(r,sample,s,True)
            hand=m.Q['hand_'+s]
            inside=np.sum(left*hand[:,:,1],axis=1)*d
            peak = np.zeros(len(ix))
            for bone in ['upperarm','lowerarm','hand']:
                track = sample.Q[bone+'_'+s]
                step = R.from_matrix(inv(track[ends-1])@track[ends]).magnitude()
                peak[ends]=np.maximum(peak[ends],np.rad2deg(step))
            palm=inside[ix[contact]]
            thumb=hand[ix[contact],1,2]
            rec[s] = {k:round(float(arm[k]),3) for k in ('low','high','bad','skew','tip')}
            rec[s].update(peak=round(float(max(peak)),2),peak_age=round(float(m.age[ix[peak.argmax()]]),3))
            if len(palm):
                rec[s].update(in_min=round(float(min(palm)),3),in_mean=round(float(np.mean(palm)),3),thumb_min=round(float(min(thumb)),3))
        if tag=='Roller':
            h=(m.P['pelvis'][ix,1]*100-m.baseZ[ix])
            t=m.age[ix]
            rec['cushion_cm']=round(float(h[(t>=4.976)&(t<5.02)].mean()-min(h[(t>5.02)&(t<5.31)])),3)
            rec['recover_cm']=round(float(h[-1]-min(h[(t>5.02)&(t<5.31)])),3)
            rec['knee_bends']=[measure(r,sample,s,False)['bad'] for s in SIGN]
        out[tag]=rec
    for clip,a,b in [('Release',.934,1.661),('Gather',1.23,2.84),('Pass',2.093,2.642),('Roller',0.,0.),('Streamers',0.,0.)]:
        ids=np.where((m.labels==clip)&(m.blend>.93))[0]
        if len(ids)<3:continue
        take(ids,clip,(m.age[ids]>a)&(m.age[ids]<b))
    for i,ix in enumerate(np.split(np.where(m.mode==23)[0],np.where(np.diff(np.where(m.mode==23)[0])>1)[0]+1)):
        # Tie goes from Rest to Gaze 4.23 s after reaching the sill.
        # A return visit goes straight into Gaze. Neither the approach
        # distance nor the trailing panorama should shift the grip window.
        if len(ix)<3:continue
        gaze=ix[m.labels[ix]=='Gaze']
        if not len(gaze) or m.time[gaze[0]]-m.time[ix[0]]<4.2:continue
        t=m.time[ix]-m.time[gaze[0]]+4.23
        contact=(t>1.02)&(t<3.433)
        take(ix,'Knot'+str(i),contact)
    if 'GiftsCatch' in name and 'Gather' not in out:
        raise ValueError('Missing pickups')
    if name.startswith('heronSpireSilk') and sum(k.startswith('Knot') for k in out)!=4:
        raise ValueError('Expected four complete fastening sequences')
    return out

def verify(rec):
    if not __debug__:
        raise ValueError('Run pose tests without -O')
    assert rec['passed']
    n=0
    for key,item in rec.items():
        if not isinstance(item,dict):continue
        n+=1
        for s in SIGN:
            link=item[s]
            assert not link['bad'] and not link['skew'],(key,s,link)
            assert link['peak']<23.5,(key,s,'inspect discontinuity',link['peak_age'])
            if 'in_min' in link:
                assert link['in_min']>.37 and link['thumb_min']>.19,(key,s,link)
        if key=='Roller':
            assert not max(item['knee_bends']) and 9<item['cushion_cm']<23 and item['recover_cm']>9
    assert n>0


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--installed')
    p.add_argument('cases',nargs='+')
    p.add_argument('--check',action='store_true')
    args=p.parse_args()
    where=(ROOT/'QA'/'Standalone'/args.installed if args.installed else ROOT)/'Saved'/'Checks'
    for case in args.cases:
        rec=assess(where,case)
        print(json.dumps(rec,separators=(',',':')))
        if args.check:
            verify(rec)
