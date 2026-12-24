"""Fitted weapons on the retained sixty-sample gate-clerk gait.
Coordinate order in source = left, up, fore. A grip is the shaft centre,
not the wrist. Work continuously from the same elbow branch into the stop.
"""
from ward_forms import load,put_arm,pack,check,Note,ROOT,mallet,tau,unit,turn,mag
import json
import numpy as np
from scipy.interpolate import PchipInterpolator

SHAPES={
 'Round':{
   'r':((-.299,1.061,.254,-.164,.889,.441),
        (-.372,1.142,.275,-.211,.863,.47),
        (-.357,1.118,.321,-.169,.566,.805),
        (-.321,1.127,.366,-.111,.476,.873)),
   'l':((.299,1.204,.294,.043,.997,-.076),
        (.274,1.222,.327,.044,.997,-.069),
        (.193,1.234,.348,.031,.996,-.084),
        (.136,1.247,.371,.066,.995,-.079))},
 'Lamp':{
   'r':((-.315,1.171,.294,-.099,.292,.958),
        (-.316,1.214,.312,-.034,.297,.949),
        (-.299,1.244,.326,-.052,.301,.947),
        (-.309,1.239,.328,-.062,.307,.947)),
   'l':((.264,.928,.06,.054,.627,.627),
        (.298,1.021,.198,.021,.671,.662),
        (.299,1.26,.301,.064,.952,.28),
        (.207,1.342,.357,.044,.989,.005))},
 'Backsword':{
   'r':((-.286,1.253,.266,.129,.663,-.74),
        (-.341,1.316,.27,.053,.774,-.602),
        (-.373,1.247,.279,-.083,.985,.034),
        (-.329,1.096,.313,-.097,.856,.514)),
   'l':((.268,.941,.08,.046,.733,.653),
        (.294,1.06,.181,.04,.688,.677),
        (.287,1.178,.311,.01,.971,.093),
        (.201,1.343,.353,.046,.99,.004))}
}

def build():
    r,rest,A,B=load()
    clips=[];checks=[];joint=[]
    for style,d in SHAPES.items():
        m=r.read('Rest');patrol=r.read('Walk')
        m.clip=style+'Idle';patrol.clip=style+'Watch'
        t=np.arange(43,dtype=float)
        pose=Note(n=len(t),clip=style+'Halt',t=t[-1]/60.,time=t/60.,
                  Q={k:np.repeat(v[:1],len(t),axis=0) for k,v in m.Q.items()})
        for side,arm in zip(('r','l'),(A,B)):
            if side=='l' and style!='Round':
                # Keep the natural swing until the hand rises to warn the player.
                from stride_fit import mix,smooth
                qs=arm.fk(arm.fit(d[side][-1][:3],unit(np.array(d[side][-1][3:]))))
                start=target=parent=np.eye(3)
                for bone,aim in zip(['upperarm_l','lowerarm_l','hand_l'],qs[:3]):
                    q=pose.Q[bone]
                    # Blend in the elbow's local hinge plane.
                    delta=mix(start.T@q,np.broadcast_to(target.T@aim,q.shape),smooth(0.,36.,t))
                    pose.Q[bone]=parent@delta
                    start,target,parent=q[0],aim,pose.Q[bone]
                continue
            p=PchipInterpolator([0.,.321,.673,1.],np.array(d[side]))(t/t[-1])
            sol=[];x=None
            for row in p[::3]:
                x=arm.fit(row[:3],unit(row[3:]),x)
                sol.append(x)
            blend=PchipInterpolator(t[::3],np.array(sol))(t)
            u,v,w,e,g=arm.fk(blend)
            joint.append(dict(style=style,side=side,grip=g[[0,-1]].tolist(),
                              peak_offset_cm=100.*float(mag(g-p[:,:3]).max()),
                              flex_deg=np.rad2deg(blend[:,3][[0,-1]]).tolist()))
            put_arm(pose,side,[u,v,w])
            for clip,h in ((m,.005),(patrol,.043 if style!='Backsword' else .016)):
                sway=h*np.sin(clip.time*tau/clip.t)
                put_arm(clip,side,[turn(0,sway)@q[0] for q in (u,v,w)])
        pose.P=r.fk(pose.Q,np.repeat(m.P['pelvis'][:1],len(t),axis=0))
        m.P=r.fk(m.Q,m.P['pelvis'])
        patrol.P=r.fk(patrol.Q,patrol.P['pelvis'])
        clips.extend((m,patrol,pose))
    for clip in clips:checks.extend(check(r,clip))
    for row in checks:
        if row['bad'] or row['skew']:raise ValueError(row)
    peaks,_=pack(r,clips,'Posts')
    peak=max(peaks,key=lambda q:q['delta_deg'])
    print('joint samples',sum(q['n'] for q in checks),'peak',peak)
    out=ROOT/'QA/Eaves/Posts.json'
    out.parent.mkdir(exist_ok=True,parents=True)
    out.write_text(json.dumps(dict(trajectory=joint,readings=checks,peak=peak),indent=2))
    for q in joint:print(q['style'],q['side'],round(q['peak_offset_cm'],2))
if __name__=='__main__':build()
