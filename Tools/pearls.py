"""Seated playing and listening, both on the existing Tripo shoulder rigs.
Only amplitude onsets of the original solo drive timing. Geometry
shares the pear-lute's construction section. Positive X is the left hand.
"""
from wine_host import Rig,base,Note,ROOT,pack,sample,turn,elbow,unit,place,SIGN,mag,rv,inv
from scipy.spatial.transform import Rotation as R, Slerp
from scipy.ndimage import gaussian_filter1d as blur
from scipy.signal import find_peaks
import numpy as np
import sys, json
import bower_section as b
from math import pi

AC,UP,N=[np.array(x) for x in (b.ACROSS,b.UP,b.FACE)]
def xyz(u,v,w):
    uvw=np.stack(np.broadcast_arrays(u,v,w),-1)
    return uvw@np.stack((AC,UP,N))+b.BASE

def score():
    import soundfile as sf
    y,h=sf.read(ROOT/'SourceAssets/Audio/Prepared/S_PearlWindow.wav')
    assert h==32000 and y.ndim==1
    f=np.lib.stride_tricks.sliding_window_view(y,1024)[::160]*np.hanning(1024)
    q=np.abs(np.fft.rfft(f))[:,1:325]
    n=np.maximum(q[3:]-q[:-3],0).sum(1)
    k,_=find_peaks(n,distance=41,prominence=np.max(n)*.02)
    assert len(k)==19
    return (k+5)/200,np.sqrt(n[k]/n.max())

def listen(r):
    m=base(r)
    t=m.time*2*pi/m.t
    Q=m.Q
    # Rest side by side on the lap. The thumb of the near hand traces
    # time twice, then comes to rest before she lifts her chin.
    for k,a in [('spine_03',.052),('neck_01',.077),('Head',.136)]:
        Q[k]=turn(0,a*(.48+.3*np.cos(t)+.14*np.sin(2*t)))@turn(1,-.032+.054*np.cos(t))@Q[k]
    root=m.P['pelvis']
    P=r.fk(Q,root)
    for s,sg in SIGN.items():
        lift=np.sin(t+.1)**2
        dt=.033*lift**3 if s=='l' else .006*lift
        v=np.c_[sg*(.129+.005*np.cos(t)),.756+dt,.208+.009*np.sin(t+.7)]
        goal=turn(1,-sg*2.19)@turn(2,-sg*(.157+.061*lift))
        elbow(r,Q,s,v-P['upperarm_'+s],hold=goal,lock=True)
    out=place(r,Q,root,'QuietSeat',m.time*1.65)
    out.metadata=dict(source='Flow Stalls legs on Matron',operation='At rest in front of the vestibule curtain')
    return out

def section(r,quick):
    t=np.linspace(0.,23.25,141 if quick else 699)
    notes,amp=score()
    x=t[:,None]-notes
    s=np.arange(len(notes))%2*2-1
    # Stroke reversals reach the strings at the attacks. Thirteen to
    # twenty frames of follow-through on the long accents.
    tap=np.max(np.exp(-.5*(x/.069)**2),axis=1)
    brush=np.sum((.017+.016*amp)*s*np.tanh(x/.049)*np.exp(-.5*(x/.141)**2),axis=1)
    kick=np.sum(amp*np.exp(-.5*((x-.096)/.16)**2),axis=1)
    touch=np.sin(2.*pi*t/23.25)
    a=t*(2*pi/23.25)
    home=base(r)
    index=np.mod(t*(5*home.t)/t[-1],home.t)
    Q={k:Slerp(home.time,R.from_matrix(mat))(index).as_matrix() for k,mat in home.Q.items()}
    pelvis=home.P['pelvis']
    root=np.stack([np.interp(index,home.time,pelvis[:,i]) for i in range(3)],axis=1)
    # Follow the left fingers with the eyes. At the first silence, look
    # once across the screen in the direction of the reserved chair.
    pause=np.exp(-.5*((t-5.97)/.68)**2)+np.exp(-.5*((t-14.17)/.6)**2)
    nod=.056+.03*np.cos(a*5)+.021*kick
    for k,f in [('spine_01',.1),('spine_02',.19),('spine_03',.28),('clavicle_l',.31),('clavicle_r',.31),('neck_01',.66),('Head',1.)]:
        Q[k]=turn(0,f*(nod+.164-.227*pause))@turn(1,f*(.131+.16*touch+.235*pause))@Q[k]
    P=r.fk(Q,root)
    results={}
    for side,sg in SIGN.items():
        near=side=='r'
        bone='hand_'+side
        bind=r.P[bone]
        pad=r.v-bind
        ids=np.flatnonzero((r.weight([bone])>.86)&(pad[:,0]*sg>(.107 if near else .081)))
        # The tip of the finger, not the wrist, has to pass over the course.
        delta=pad[ids]
        tip=delta.mean(axis=0)
        if near:
            aim=xyz(0.75*brush-0.012+.002*np.cos(4*a),0.151+.013*np.cos(3*a)+.008*kick,.018+.011*(1.-tap))
            line=unit(np.c_[1.+0*a,-.28+.162*np.sin(4*a)+1.77*brush,-.336+.047*np.cos(2*a)])
            pole=np.tile([-.322,-.137,.164],(len(t),1))
        else:
            aim=xyz(0.007+.004*np.cos(3*a),0.616+.028*np.sin(a*2)+.013*np.cos(a*6)+.008*kick,0.0115+.002*pause)
            line=unit(np.c_[-0.72+.073*touch,.74+.101*np.cos(4*a),-.184+.029*touch])
            pole=np.tile([.218,-.126,.175],(len(t),1))
        sideaxis=unit(np.cross(sg*line,N))
        outer=np.cross(sideaxis,sg*line)
        flat=np.stack([sg*line,outer,sideaxis],axis=-1)
        hold=flat@turn(1,sg*(0.07 if near else -.26))@turn(2,sg*(-.14 if near else -.031))
        wrist=aim-hold@tip
        for step in range(7):
            elbow(r,Q,side,wrist-P['upperarm_'+side],reference=pole,hold=hold,allow=.966,lock=True)
            center=r.fk(Q,root)[bone]
            v=center[:,None,:]+(delta@inv(Q[bone]))
            gap=(v-aim[:,None,:])@N
            # Correct for the actual silhouette on this character's wrist.
            tipcenter=v.mean(axis=1)
            miss=aim-tipcenter
            miss-=(miss@N+gap.min(1))[:,None]*N
            wrist+=.86*blur(miss,.63,axis=0)
        results[side]=dict(pads=len(ids),gap_mm=(gap.min(1)[[np.argmin(gap.min(1)),np.argmax(gap.min(1))]]*1000).round(2).tolist(),
            wrist_deg=round(float(np.rad2deg(mag(rv(inv(Q['lowerarm_'+side])@Q[bone])).max())),2))
    out=place(r,Q,root,'PearlSong',t)
    out.metadata=dict(source='Flow Stalls and the original S_PearlWindow',operation='Change strings on transient attacks',onsets_s=notes.tolist(),contacts=results)
    print(results)
    return out

def contact(r,m):
    # Measure the skinned sleeves and fingertip pads in the same frame as the
    # outline and string bed. Do not allocate a 699 × full-cast mesh buffer.
    profile=np.asarray(b.SECTIONS)
    axes=np.stack([AC,UP,N])
    owners=np.array([r.names[i] for i in r.j[np.arange(len(r.j)),r.w.argmax(1)]])
    near=np.flatnonzero(np.isin(owners,['hand_l','hand_r','lowerarm_l','lowerarm_r','upperarm_l','upperarm_r']))
    parts=owners[near]
    touches={s:[] for s in SIGN}
    violation={}
    for start in range(0,len(m.time),14):
        sl=slice(start,start+14)
        preview=Note(P={k:a[sl] for k,a in m.P.items()},Q={k:a[sl] for k,a in m.Q.items()})
        pos=(r.skin(preview,near)-b.BASE)@axes.T
        x,y,z=pos.transpose(2,0,1)
        width=np.interp(y,profile[:,0],profile[:,1])
        depth=np.interp(y,profile[:,0],profile[:,2])
        back=-.0048-depth*np.sqrt(np.maximum(0.,1-(x/width)**2))
        clearance=np.maximum.reduce((np.abs(x)-width,.004-y,y-.74,back-z,z-.001))
        for part in np.unique(parts):
            violation[str(part)]=max(violation.get(part,0),-float(clearance[:,parts==part].min()))
        for s in SIGN:
            chosen=parts=='hand_'+s
            u,v,w=pos[:,chosen].transpose(2,0,1)
            gap=np.minimum.reduce([np.abs(u-i*(.01263+(.00976-.01263)*(v-.079)/.663)) for i in [-1.5,-.5,.5,1.5]])
            gap=np.hypot(gap,w-.0181+.0011*(v-.079)/.663)
            gap[(v<.08)|(v>.742)]=10.
            touches[s].extend(gap.min(1)*1000.)
    attacks=np.abs(m.time[:,None]-score()[0]).argmin(0)
    return dict(body_mm={k:round(v*1000,2) for k,v in violation.items() if v>0},
                string_distance_mm={s:np.percentile(np.asarray(a)[attacks if s=='r' else slice(None)],[0,50,95,100]).round(2).tolist() for s,a in touches.items()})

def author(name,quick,write):
    r=Rig(name,'Mien')
    out=section(r,quick) if name=='Musician' else listen(r)
    result=dict(sample(r,out),**out.metadata)
    if name=='Musician':
        result['clearance']=contact(r,out)
        print(result['clearance'])
    if write:
        assert not quick
        _,m=pack(r,[out],'PearlWindow')
        result['sha256']=m['sha256']
    return result
if __name__=='__main__':
    args=sys.argv[1:]
    rows={}
    for who in ('Musician','Matron'):
        if not args or not any(c in args for c in ('Musician','Matron')) or who in args:
            rows[who]=author(who,'--quick' in args,'--save' in args)
            print(who,rows[who]['delta_deg'],rows[who]['feet_mm'],rows[who]['hands'])
    if '--save' in args and len(rows)==2:
        (ROOT/'Design/PearlSong.json').write_bytes((json.dumps(rows,indent=1)+'\n').encode())
