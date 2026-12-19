"""A Handspan to Spare. The editorial path is sampled into a shared strip.
A frame is keyed to the time of the boat. The engine and Blender use the
same camera centres and look targets at a cut, with no interpolation between shots.
"""
from grain_rig import *
import grain_clock as clock
import numpy as np
import json,math,struct
from pathlib import Path
from grain_sweep import DOCK,pike
ROOT=Path(__file__).resolve().parents[1]
# (incoming time, plate, scene or boat, start eye, end eye, start focus,
# end focus, lens, final lens). The moving basis only follows downriver
# translation. Small waves remain in the picture rather than the camera.
PLATES=[
 (3.650,'The river swift',0,(.34,-5.948,1.033),(.796,-6.135,1.414),
   (3.27,-24.921,2.477),(3.353,-21.332,2.475),56.5,70.3),
 (6.071,'Take in the sail',0,(5.113,-6.231,5.544),(5.494,-6.133,5.687),
   (6.616,-3.728,5.365),(6.652,-3.688,5.388),54.,48.),
 (7.882,'Wende at the sweep',1,(5.845,-7.446,1.083),(5.802,-6.414,.716),
   (3.072,-4.196,.315),(3.123,-4.147,.282),49.,52.),
 (10.097,'The gathered cloth',1,(-.223,6.063,5.093),(.802,5.673,5.616),
   (3.19,2.78,5.735),(3.12,2.829,6.118),51.,46.),
 (11.884,'Ease the line',1,(-.748,2.985,1.61),(-.032,2.573,.837),
   (2.428,1.381,.271),(2.541,1.716,.255),52.,48.),
 (13.973,'The pole goes up',1,(6.95,3.169,.184),(6.779,3.469,.426),
   (3.794,4.06,.643),(3.878,4.259,.682),64.,65.),
 (15.719,'Iron and brass',0,(5.291,-5.926,3.049),(5.018,-5.736,3.195),
   (4.02,-4.711,3.488),(4.02,-4.612,3.606),38.,33.),
 (17.176,'Down with the spar',0,(-6.246,-8.512,2.131),(-6.114,-11.035,1.033),
   (3.163,-10.976,1.522),(3.133,-10.486,.52),77.,76.),
 (20.187,'The last foot',1,(5.692,5.478,.357),(5.634,4.792,.316),
   (3.839,3.93,.371),(3.872,3.864,.461),52.,53.),
 (22.132,'Off the dead point',0,(2.527,-1.614,-1.245),(3.047,.018,-1.46),
   (3.18,-3.704,-.631),(3.334,-2.34,-.73),81.,88.),
 (24.213,'Between the ribs',1,(.041,4.313,-.429),(.345,1.812,.515),
   (3.474,4.27,.217),(3.48,4.04,.222),62.,64.),
 (27.042,'Past the southern rail',0,(.153,9.64,-.624),(.286,13.17,-.231),
   (3.251,1.282,.972),(3.293,8.511,.682),75.,79.),
 (30.696,'Dry rice',0,(.279,6.477,5.706),(.874,6.681,5.753),
   (1.979,3.742,5.457),(2.017,3.716,5.498),51.,47.),
 (33.438,'Bring her upright',0,(-9.734,21.63,3.757),(-8.823,24.789,4.884),
   (3.13,14.318,.238),(3.171,22.108,2.679),69.,72.),
 (36.733,'The brass finial',1,(6.16,5.764,2.498),(5.819,6.218,4.203),
   (3.19,.535,5.998),(3.21,2.625,6.354),51.,49.),
 (39.448,'The bird returns',1,(.94,9.05,3.06),(.57,10.171,2.19),
   (3.204,2.593,5.95),(3.229,2.645,4.741),49.,57.),
 (42.019,'Once clear',0,(-1.834,54.981,4.705),(-5.936,66.622,10.322),
   (3.184,36.984,2.683),(3.257,46.188,1.978),57.,61.)]
def bounds(i):
    return PLATES[i][0],PLATES[i+1][0] if i+1<len(PLATES) else clock.END
def evaluate(i,t):
    a,z=bounds(i)
    _,label,moving,s,e,u,v,f,g=PLATES[i]
    p=max(0.,min((t-a)/(z-a),1.))
    w=p*.563+p*p*(3-2*p)*.437
    origin=np.array((0.,clock.y(t) if moving else 0.,0.))
    eye=np.array(s)*(1-w)+np.array(e)*w+origin
    aim=np.array(u)*(1-w)+np.array(v)*w+origin
    fov=f+(g-f)*w
    return eye,aim,fov
def shot(t):
    i=sum(t>=s[0] for s in PLATES)-1
    return max(0,min(i,len(PLATES)-1))
def build():
    stats=[]
    lines=[struct.pack('<4sI',b'SWI1',len(PLATES))]
    for i,(_,label,*_) in enumerate(PLATES):
        a,z=bounds(i)
        count=math.ceil((z-a)*60.)+1
        lines.append(struct.pack('<ffI',a,z,count))
        rows=[]
        for t in np.linspace(a,z,count):
            eye,aim,fov=evaluate(i,t)
            rows.append([*(eye*100.),*(aim*100.),fov])
        data=np.array(rows,dtype='<f4')
        assert np.isfinite(data).all() and data.shape==(count,7)
        lines.append(data.tobytes())
        delta=np.linalg.norm(np.diff(data[:,:3],axis=0),axis=1)*.01*(count-1)/(z-a)
        view=data[:,3:6]-data[:,:3]
        view/=np.linalg.norm(view,axis=1)[:,None]
        omega=np.degrees(np.arccos(np.clip((view[1:]*view[:-1]).sum(axis=1),-1,1)))*(count-1)/(z-a)
        stats.append(dict(title=label,start=round(a-clock.START,3),length=round(z-a,3),samples=count,
                          speed_m_s=round(float(max(delta)),3),turn_deg_s=round(float(max(omega)),3)))
    (ROOT/'Content/River/Data/SwiftEyes.bin').write_bytes(b''.join(lines))
    (ROOT/'QA/SwiftLenses.json').write_text(json.dumps(stats,indent=1))
    print(len(PLATES),'plates',sum(t['samples'] for t in stats),'keys',round(clock.END-clock.START,2),'s')
if __name__=='__main__':build()
