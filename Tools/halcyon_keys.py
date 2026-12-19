"""Read the runtime table directly. Safe to use in stock Blender."""
import numpy as np,json,struct,math
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/'Content/River/Data'
PLATES=[]
def load():
    with (DATA/'HalcyonEyes.bin').open('rb') as f:
        kind,count=struct.unpack('<4sI',f.read(8))
        assert kind==b'KIN1'
        titles=json.loads((ROOT/'QA/Halcyon/Lenses.json').read_text())
        for j in range(count):
            a,z,n=struct.unpack('<ffI',f.read(12))
            keys=np.frombuffer(f.read(n*28),dtype='<f4').reshape(n,7).astype('d')
            PLATES.append((a,titles[j]['title'],z,keys))
        assert not f.read(1)
    with (DATA/'HalcyonPath.bin').open('rb') as f:
        kind,n,hz,width=struct.unpack('<4siii',f.read(16))
        assert kind==b'HAL1' and width==17
        return np.frombuffer(f.read(),dtype='<f4').reshape(n,2,width).astype('d'),hz
TRACK,HZ=load()
SPAN=(len(TRACK)-1)/HZ
def sample(i,t):
    x=max(0.,min(t,SPAN))*HZ
    j=min(len(TRACK)-2,int(x))
    f=x-j
    return TRACK[j,i]*(1.-f)+TRACK[j+1,i]*f
def bounds(i):return PLATES[i][0],PLATES[i][2]
def shot(t):return max(0,sum(r[0]<=t+1e-7 for r in PLATES)-1)
def evaluate(i,t):
    a,_,z,keys=PLATES[i]
    x=max(0.,min(1.,(t-a)/(z-a)))*(len(keys)-1)
    j=min(len(keys)-2,int(x))
    u=x-j
    r=keys[j]*(1.-u)+keys[j+1]*u
    return r[:3]*.01,r[3:6]*.01,r[6]
