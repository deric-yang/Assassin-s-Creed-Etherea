"""Secondary contact check of replayed UE wrists. Metric uses both surfaces.
Triangles open at the cuff cut, so only report samples for this pair of hands.
"""
from kin_surface import *
from stride_replay import replay
import csv
def replay_pads(case,serial,kind,profile,side,frames,held):
    r,m=replay(case,serial,kind,version='Clasp')
    assert np.array_equal(m.frame,frames)
    key='hand_'+side
    x=(r.v[:,0]-r.P[key][0])*SIGN[side]
    f=r.tri[(x>-.08)[r.tri].all(1)]
    ids,t=np.unique(f,return_inverse=True)
    bind=r.skin(m,ids)
    k=r.g.doc['meshes'][0]['extras']['targetNames'].index('Clasp')
    r.v+=r.g.accessor(r.prim['targets'][k]['POSITION'])
    bent=r.skin(m,ids)
    v=uas(lerp(bind,bent,held[:,None,None]))
    w=r.weight([key])[ids]
    pt=m.P[key]+m.Q[key]@(np.array(profile['offset'])[[0,2,1]]*.01)
    return Note(v=v,f=t.reshape(-1,3),w=w,pt=uas(pt))
def check(case,stride=12,extra=1):
    folder=ROOT/'Saved/Checks'/case
    P=json.loads((ROOT/'Content/River/Data/Clasp.json').read_text())
    with (folder/'Partners.csv').open(encoding='utf-8-sig') as f:
        frames=list(csv.DictReader(f))
    column=lambda k:np.array([float(d[k]) for d in frames])
    time=column('sec');held=column('held');fr=column('frame')
    j=ord(case[5])-ord('A')
    la,li=PAIRS[j][:2]
    a=replay_pads(case,223+2*j,la,P[la],'r',fr,held)
    b=replay_pads(case,224+2*j,li,P[li],'l',fr,held)
    error=mag(a.pt-b.pt)
    def sample(k):
        return [Note(v=y.v[k]-a.pt[k],w=y.w,f=y.f) for y in (a,b)]
    cross=(held>.0001)&(held<.99999)
    tests=(held>.999)&(np.arange(len(fr))%stride==0)
    tests|=cross
    tests|=(held<=.0001)&(error<28.)&(np.arange(len(fr))%4==0)
    rows=[]
    for i in np.where(tests)[0]:
        p,q=sample(i)
        chk=marks(p,q,extra)
        rows.append(dict(frame=int(fr[i]),index=i,time=time[i],weight=held[i],mm=chk['signed_mm'],samples=chk['count'],spots=sum(chk['near']),span=chk['span_mm'],marker_cm=round(float(error[i]),5)))
    with (folder/'Surface.csv').open('w',encoding='utf8',newline='') as f:
        w=csv.DictWriter(f,rows[0]);w.writeheader();w.writerows(rows)
    front=[row for row in rows if row['weight']>.999]
    swing=[row for row in rows if row['weight']<=.999]
    nearest=lambda group:min(group,key=lambda x:x['mm'])
    far=max(front,key=lambda x:x['mm'])
    which=[nearest(front),far]
    if swing:which.append(nearest(swing))
    print(case,'held',len(front),'in',which[0]['mm'],'out',far['mm'],'release',len(swing),which[-1]['mm'] if swing else 'n/a','markers',np.max(error[held>.999]).round(5),'n',sum(x['samples'] for x in rows),flush=True)
    show([sample(row['index']) for row in which],case)
    return rows
if __name__=='__main__':
    for key in sys.argv[1:]:check(key)
