"""Compare the monitor's live UE hand, head and boot sockets with
offline FK at that animation phase. A camera cut can leave a previously
offscreen body stale. Never silently drop those samples."""
from pathlib import Path
import sys,csv
from silk_score import *
from silk_encode import SWAP,B
from collections import defaultdict
def read(inputpath):
    groups=defaultdict(list)
    for line in csv.reader(inputpath.open()):
        assert len(line)==28
        groups[line[1]].append([float(line[0]),*map(float,line[2:])])
    return groups
def one(name,rows):
    from silk_proof import build
    if name.startswith('Ash'):
        from ash_witness import performance
        s=performance(name)
    else:s=build(name)
    m=s.finish()
    a=np.array(rows)
    phase=(a[:,1]*60.)%(s.frames-1)
    k=phase.astype(int)
    mix=phase-k
    def at(p):
        return lerp(p[k],p[k+1],mix[:,None])
    poses=[]
    for b in ['hand_l','hand_r','Head','foot_l','foot_r','pelvis']:
        poses.append(at(m.P[b])@SWAP.T*100.)
    target=np.stack(poses,axis=1)
    err=mag(a[:,2:20].reshape(-1,6,3)-target)
    contact=err[:,:2].max(1)
    props=0.
    rot=0.
    if s.props:
        p,q,_=next(iter(s.props.values()))
        real=a[:,20:23]
        props=mag(real-at(p)@SWAP.T*100.).max()
        q=SWAP@q@B
        from scipy.spatial.transform import Slerp
        sample=Slerp(np.arange(len(q)),R.from_matrix(q))(phase).as_matrix()
        rot=np.degrees(mag(rv(inv(sample)@R.from_quat(a[:,23:27]).as_matrix()))).max()
    print('%s n=%d live wrist cm median, p95, peak %.3f %.3f %.3f  all joints peak %.3f at %d   item cm %.4f deg %.4f'%(name,len(a),*np.percentile(contact,[50,95,100]),err.max(),a[err.max(1).argmax(),0],props,rot),flush=True)
    return err,props,rot
def audit(path,drama=False):
    groups=read(path)
    from silk_cast import CAST
    expected={a.clip for a in CAST}
    if drama:
        from ash_witness import PARTS
        expected={k for k,v in PARTS.items() if v.portrait}
    assert set(groups)==expected,sorted(expected^set(groups))
    assert min(map(len,groups.values()))>=40,'No complete run for one of the cast'
    miss=[]
    for k in sorted(groups):
        err,p,r=one(k,groups[k])
        if np.percentile(err[:,:2],99)>.84 or p>.32 or r>.53:miss.append(k)
    assert not miss,miss
if __name__=='__main__':
    path=Path(sys.argv[1])
    if not path.exists():path=Path('Saved/Checks')/sys.argv[1]/'Cues.csv'
    audit(path,'--ash' in sys.argv)
