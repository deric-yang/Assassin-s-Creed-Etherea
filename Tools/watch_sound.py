"""Watch bell and rope descent. Original deterministic modal synthesis at 48 kHz."""
from crane_score import ROOT, SR, TAU, grid, smooth, ramp, poles, rms, norm, db
import json,hashlib
import numpy as np
import soundfile as sf
from scipy import signal as sg

def air(r,t,low,high):
    return norm(poles(r.normal(size=len(t)),low,high))

def placed(y,x,start,gain=1.):
    i=round(start*SR)
    n=min(len(y)-i,len(x))
    if n>0:y[i:i+n]+=x[:n]*gain

def space(y,r,cold):
    t=grid(cold+1.)
    h=air(r,t,91,3604)*np.exp(-t/cold*4.5)*ramp(t,.008,.069)
    wet=sg.fftconvolve(y,h/np.linalg.norm(h))[:len(y)]
    for ms,g in [(21.44,.153),(43.3,-.114),(68.51,.085),(104.35,.05)]:
        placed(wet,y,ms*.001,g*2.31)
    return poles(y+wet*.32,42,13360)

def bell(r):
    length=7.861
    y=np.zeros(len(grid(length)))
    # Detuned modes beat briefly against one another. A wooden clapper is
    # followed by a softer back swing and a trace of rattle at the crown.
    pairs=[(109.3,1.0,3.24,1.72),(171.1,.408,2.61,.94),(219.9,.847,2.816,2.172),
           (259.84,.27,1.29,2.53),(335.7,.526,1.28,3.46),(444.35,.628,1.89,4.97),
           (559.45,.113,.472,5.04),(682.41,.244,.933,3.44),(873.23,.226,.836,7.43),
           (1046.4,.136,.367,5.1),(1279.66,.194,.507,9.14),(1592.,.138,.224,10.33),
           (1993.,.062,.233,10.),(2449.,.091,.153,14.),(3074.,.077,.177,16.5),
           (4061.,.075,.088,6.4),(5839.,.046,.074,15.1)]
    for start,level in [(.008,1.),(.542,.196),(1.087,.043)]:
        t=grid(length-start)
        x=np.zeros_like(t)
        for f,g,d,det in pairs:
            a=r.uniform(-1.,1.)
            amp=g*np.exp(-t/d)*ramp(t,0.,.002+3.23/f)
            x+=amp*(np.sin(TAU*f*t+a)+r.uniform(.237,.756)*np.sin(TAU*(f+det)*t+a))
        x+=air(r,t,63.,676.)*1.35*np.exp(-t/.026)
        x+=air(r,t,533.,3270.)*.37*np.exp(-t/.0134)
        x+=air(r,t,2106.,6720.)*.022*np.exp(-t/.053)
        placed(y,x*ramp(t,.0,.0018),start,level)
    z=space(y,r,2.52)
    return z*ramp(grid(length),length,6.13)

def roller(r):
    t=grid(6.)
    u=np.clip(t-.97,0.,4.07)
    # Cable slope and acceleration are matched to the authored trajectory.
    vel=np.minimum(np.minimum(u/2.08,(4.07-u)/1.69),1.)
    phase=vel/(4.07-(2.08+1.69)*.5)
    ds=np.hypot(17.866,13.64+1.348*(1-2*np.cumsum(phase)/SR))*phase
    angle=np.cumsum(ds/.126)/SR
    wave=np.cumsum(r.normal(size=len(t)))*.00083
    y=(.043*air(r,t,66.,256.)+.016*air(r,t,382.,1751.)+.003*air(r,t,2200.,9962.))*vel**1.368
    y+=(.036*air(r,t,136.,811.)+.014*air(r,t,756.,2277.))*vel**.76*(.757+.223*np.cos(angle+wave))
    # Nine carved spokes and a discrete seam on the circumference.
    taps=np.maximum(0.,np.sin(angle+wave))**51
    y+=taps*air(r,t,70.,1781.)*.093*vel**.91
    y+=np.cos(angle*9.+wave)*vel*.0133
    y+=np.sin(angle*21.9+wave*13.)*.0132*vel
    y+=np.sin(TAU*np.cumsum(238.+116.*vel)/SR)*.0324*vel*(.52+.41*np.sin(angle*1.5))
    y+=(np.maximum(np.cos(angle*3+wave*1.2),0.)**18)*air(r,t,731.,4330.)*vel**.61*.033
    y+=np.cos(angle*67.+wave*2.)*vel*.009
    y+=air(r,t,230.,1011.)*.023*ramp(t,3.84,4.4)*ramp(t,5.078,4.67)
    for at,g,k in [(.495,.287,3.2),(.66,.337,2.7),(.894,.869,1.),(1.36,.27,2.1),(4.903,.542,1.34),
                   (5.032,.883,.85),(5.14,.33,1.87),(5.294,.164,2.7),(5.36,.174,1.9)]:
        a=grid(.46)
        f=r.uniform(.858,1.18)*k
        x=air(r,a,68*k,483*k)*np.exp(-a/.028)*.451
        x+=np.sin(TAU*127.*f*a)*np.exp(-a/.026)*.558
        x+=np.sin(TAU*237.*f*a)*np.exp(-a/.023)*.252
        x+=air(r,a,912.,5550.)*np.exp(-a/.015)*.216
        placed(y,x*ramp(a,0.,.0023),at,g*.563)
    for at in [.224,.55,1.147,4.764,5.317]:
        a=grid(.346)
        placed(y,air(r,a,288.,3130.)*np.hanning(len(a)),at,.0183)
    return space(y,r,.72)*ramp(t,5.997,5.74)

def design(meta,dest):
    for key,fn,level,seed in [('WatchBell',bell,.109,911),('Flywheel',roller,.087,1027)]:
        z=fn(np.random.default_rng(seed))
        z=.827*np.tanh(z*level/rms(z))
        f=dest/('S_'+key+'.wav')
        sf.write(f,z,SR,subtype='PCM_16')
        assert db(z)>-28. and np.abs(z).max()<.94
        meta[:]=[m for m in meta if m['name']!=key]
        meta.append(dict(name=key,source='Tools/watch_sound.py',loop=False,length=len(z)/SR,
                         channels=1,frequency=SR,sha256=hashlib.sha256(f.read_bytes()).hexdigest()))
        print(key,len(z)/SR,db(z),round(float(np.abs(z).max()),4))

if __name__=='__main__':
    table=ROOT/'SourceAssets/Audio/field_manifest.json'
    meta=json.loads(table.read_text())
    design(meta,table.parent/'Prepared')
    table.write_text(json.dumps(meta,indent=2))
