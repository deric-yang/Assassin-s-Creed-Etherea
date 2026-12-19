"""Two Kingfishers, 38 seconds, metrical, shot in the boats' local axes.
Generate on the workstation. Blender and the editor read the same samples.
"""
from pathlib import Path
import math
import json,struct,numpy as np
import halcyon as h
ROOT=Path(__file__).resolve().parents[1]
# Times are measured off the first strike. Translation in m. Horizontal FOV.
# 0,1 are the amber and turquoise boat. -1 is the river frame.
PLATES=[
 (0.,'Call on the skin',0,(-2.942,.812,2.603),(-2.798,.669,2.464),
    (-3.686,.06,2.031),(-3.729,.049,2.088),49.,46.),
 (.876,'A duck egg each',-1,(-8.293,47.34,.995),(-8.391,47.582,1.103),
    (-10.194,46.705,.977),(-10.178,46.724,1.019),51.,47.),
 (2.745,'A river between',-1,(.962,65.201,7.913),(.467,63.643,6.347),
    (.06,46.003,.557),(.11,45.975,.518),63.,64.),
 (4.324,'Watch me then',0,(1.45,-.477,2.539),(1.908,-.17,2.449),
    (-.754,0.,2.553),(.257,0.,2.478),48.,57.),
 (6.023,'Aboard the amber boat',0,(7.442,-1.625,1.129),(8.948,-1.428,1.576),
    (.854,0.,3.279),(-.243,0.,3.497),78.,72.),
 (8.224,'The price of supper',1,(2.241,.503,2.303),(1.839,.365,2.52),
    (.085,.052,2.634),(-.185,.043,2.672),53.,51.),
 (10.537,'The wind in the reeds',1,(-2.824,-1.161,2.168),(-2.948,-.922,2.246),
    (-4.173,-.05,2.197),(-4.187,-.036,2.204),51.,49.),
 (11.981,'Double stroke',0,(-3.487,-1.311,2.36),(-3.222,-1.142,2.794),
    (-3.867,.01,2.169),(-3.822,.016,2.061),56.,52.),
 (13.211,'The first climb',0,(4.055,-1.754,8.261),(5.622,-1.472,6.594),
    (-2.724,0.,4.572),(1.841,0.,3.332),71.,78.),
 (14.646,'Fling',0,(6.82,1.941,3.406),(11.676,2.109,1.267),
    (0.,0.,0.),(0.,0.,0.),67.,63.),
 (16.785,'A lucky rain cape',-1,(8.137,53.156,1.256),(8.178,53.646,1.136),
    (9.851,54.033,1.031),(9.844,54.043,1.116),56.,51.),
 (19.051,'The second climb',1,(-6.826,1.986,7.908),(-5.643,1.057,9.147),
    (-2.574,0.,4.615),(.994,0.,3.314),78.,68.),
 (21.302,'One turn further',1,(4.854,1.498,7.211),(9.635,1.014,6.497),
    (0.,0.,0.),(0.,0.,0.),74.,71.),
 (22.443,'The point of a needle',1,(13.412,-1.26,.351),(12.818,-.944,.273),
    (8.094,0.,2.167),(8.61,0.,.65),74.,59.),
 (23.749,'It is decided',0,(-2.723,.687,2.39),(-2.578,.474,2.291),
    (-4.094,.027,2.308),(-4.087,.034,2.291),48.,51.),
 (25.387,'Last one back',1,(5.464,1.737,.424),(2.944,2.015,.652),
    (6.492,0.,.108),(3.263,0.,.179),71.,69.),
 (28.464,'Hands on oak',1,(4.54,-1.343,1.441),(4.484,-1.695,1.266),
    (2.866,0.,.49),(2.744,0.,1.773),63.,72.),
 (31.278,'Back over the bow',1,(5.274,1.478,1.657),(5.508,1.085,1.477),
    (2.483,0.,1.516),(1.596,0.,1.785),78.,69.),
 (32.45,'Remember the noodles',1,(-2.442,.451,2.112),(-2.781,.644,2.317),
    (-4.101,-.038,2.176),(-4.075,-.032,2.213),54.,48.),
 (35.413,'Two bright wings',-1,(-2.47,62.817,6.49),(-6.931,70.323,12.051),
    (0.,46.952,.326),(.809,45.132,.913),72.,69.)]
def bounds(i):
    return PLATES[i][0],PLATES[i+1][0] if i+1<len(PLATES) else h.SPAN
def evaluate(i,t):
    a,z=bounds(i)
    _,label,k,s,e,u,v,f,g=PLATES[i]
    p=max(0.,min((t-a)/(z-a),1.))
    w=p*.612+p*p*(3-2*p)*.388
    eye=np.array(s)*(1-w)+np.array(e)*w
    aim=np.array(u)*(1-w)+np.array(v)*w
    fov=f+(g-f)*w
    if label in ('Fling','One turn further'):
        # The eye follows at almost constant horizontal speed. Keep the
        # look-ahead through takeoff. Never follow either swimmer below water.
        flight=t-h.CAST[k]
        target=h.centre(k,flight)
        target[2]=.864+np.logaddexp(0.,(target[2]-.864)*2.17)/2.17
        aim=target+np.array((.162-k*.15,0.,.089))
        if k==0:
            eye[2]+=.989*np.sin(np.pi*w)
            eye[0]+=.391*np.sin(np.pi*w)
            fov+=7.9*np.sin(np.pi*w)
    if label=='The second climb':
        a=h.centre(1,t-h.CAST[1])
        aim=.221*aim+.779*a
        aim[2]-=.22
    if label=='Last one back':
        aim[0]=h.centre(1,t-h.CAST[1])[0]+.083
    if label=='The point of a needle':
        aim[2]=.781+1.54*(1.-h.ramp(t,22.422,22.823))
    if label=='Hands on oak':
        aim[2]=.455+1.048*h.ramp(t,29.242,31.222)
    if label=='Watch me then':
        pitch=h.angle(0,t-h.CAST[0])
        c=h.stay(pitch,h.BALANCE+.475)
        eye[0]+=c[0]*.772+.38
        aim=c.copy()
        aim[2]+=.093
    if k>=0:return h.world(k,eye),h.world(k,aim),fov
    return eye,aim,fov
def shot(t):
    i=sum(t>=s[0] for s in PLATES)-1
    return max(0,min(i,len(PLATES)-1))
def build():
    stats=[]
    lines=[struct.pack('<4sI',b'KIN1',len(PLATES))]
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
        stats.append(dict(title=label,start=round(a-0.,3),length=round(z-a,3),samples=count,
                          speed_m_s=round(float(max(delta)),3),turn_deg_s=round(float(max(omega)),3)))
    (ROOT/'Content/River/Data/HalcyonEyes.bin').write_bytes(b''.join(lines))
    (ROOT/'QA/Halcyon/Lenses.json').write_text(json.dumps(stats,indent=1))
    print(len(PLATES),'plates',sum(t['samples'] for t in stats),'keys',round(h.SPAN-0.,2),'s')
if __name__=='__main__':build()
