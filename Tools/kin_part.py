"""Design the hand parting path using the pre-correction UE frames as input.
This dry run models wrist translation and keeps the sampled roll. Replay
the engine again after changing the targets to include the elbow solver.
"""
from kin_skin import *
def cue(case):
    folder=ROOT/'Saved/Checks'/case
    P=json.loads((ROOT/'Content/River/Data/Clasp.json').read_text())
    with (folder/'Partners.csv').open(encoding='utf-8-sig') as f:frames=list(csv.DictReader(f))
    column=lambda k:np.array([float(d[k]) for d in frames])
    time=column('sec');held=column('held');fr=column('frame')
    j=ord(case[5])-ord('A')
    la,li=PAIRS[j][:2]
    a=replay_pads(case,223+2*j,la,P[la],'r',fr,held)
    b=replay_pads(case,224+2*j,li,P[li],'l',fr,held)
    lines=[]
    for i in np.flatnonzero((held>.18)&(held<.9999)):
        A,B=[Note(v=p.v[i]-a.pt[i],f=p.f,w=p.w) for p in [a,b]]
        local=[turn(2,np.deg2rad(float(frames[i]['yaw'+str(q)]))) for q in (0,1)]
        lines.append(Note(A=A,B=B,t=time[i],grip=held[i],W=local))
    return lines
def test(rows,actor,kid,until=.46,extra=0):
    ds=[];words=[]
    for frame in rows:
        w=frame.grip
        ramp=smooth(0,1,w)*smooth(1.,until,w)
        v=(frame.W[0]@actor-frame.W[1]@kid)*ramp
        a=frame.A;b=frame.B
        d=marks(Note(v=a.v+v,f=a.f),b,extra)
        ds.append(d['signed_mm'])
        if ds[-1]<-.48:
            words.append((round(float(frame.t),2),round(float(w),3),round(float(ds[-1]),2)))
    return len(words),min(ds),words
if __name__=='__main__':
    for n in 'ABCD':
        c='house'+n+'Pad01'
        rows=cue(c)
        for d in [[0,5,4],[0,8,4],[0,6,7],[-3,5,6],[-4,8,6],[3,7,5],[0,12,4],[0,6,11]]:
            off=np.array(d)
            bad,mm,info=test(rows,off,-off)
            print(c,d,bad,round(float(mm),2),info[:4],flush=True)
