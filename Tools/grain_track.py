"""Build the shared bridge rehearsal from the hull and pole curves.
Write unwrapped centimetres to avoid smearing a complete river at a lane reset.
"""
from grain_sweep import *
import hashlib,struct
SPAN=cue.LOOP
FIRST=-48.
N=math.ceil(SPAN*90)
WIDTH=15
def key(t):
    b=cue.vessel(t)
    a,z=pike(b)
    return np.array([b['x']*100.,cue.y(t)*100.,b['z']*100.,b['pitch'],b['roll'],
                      b['velocity']*100.,b['fold'],b['sail'],b['pole'],*list(a*100.),*list(z*100.)])
def build():
    rows=np.array([key(t) for t in np.linspace(FIRST,FIRST+SPAN,N+1)],dtype='<f4')
    assert rows.shape==(N+1,WIDTH) and np.isfinite(rows).all()
    probes=[]
    for t in np.arange(-38.812,85.,1./53):
        u=(t-FIRST)/SPAN*N;i=math.floor(u)
        point=rows[i].astype('f8')*(1-(u-i))+rows[i+1]*(u-i)
        probes.append(abs(point-key(t)))
    err=np.array(probes).max(axis=0)
    assert err[:3].max()<.005 and err[9:].max()<.25
    out=ROOT/'Content/River/Data/TidePath.bin'
    windows=np.asarray([cue.reserve(False),cue.reserve(True)],dtype='<f4')
    head=struct.pack('<4sII11f',b'BHT1',N,WIDTH,SPAN,FIRST,cue.START,cue.END,cue.ANGLE,*list(np.array(cue.HINGE)*100.),*list(DOCK*100.))
    out.write_bytes(head+windows.tobytes()+rows.tobytes())
    result=dict(frames=N,stride=WIDTH,version='BHT1',sha256=hashlib.sha256(out.read_bytes()).hexdigest(),
                error_cm=err[:3].tolist(),stave_cm=err[9:].tolist(),hold=(cue.HOLD,cue.OFF),test_frames=len(probes),windows=windows.tolist())
    (ROOT/'QA/GrainTrack.json').write_text(json.dumps(result,indent=1))
    print(result)
if __name__=='__main__':build()
