"""Street takes for the new Tripo cloth. All gait data is baked offline.

No model code or runtime Python in the game. Render the motion against
actual fitted skin and measure slip, seam closure and joint sign per frame.
"""
from stride_fit import *
from stride_export import pack
from stride_audit import check
from loom_review import Bench,OUT
from PIL import Image,ImageDraw
from pathlib import Path
from kimodo_stride import BANK
import json,sys

KIN={'Garrison':('GateClerk','K_soldier_18',1.276,64,0),
     'Tipsy':('Baker','K_loose_801',.902,80,0),
     'Grace':('Musician','K_lithe_414',.98,72,0),
     'Spring':('Musician','K_spring_78',1.213,54,0),
     'Dash':('Traveller','K_play_657',1.515,48,1)}
ALTER={'Garrison':'ShieldFoot','Tipsy':'WineGuest','Grace':'CourtHost','Spring':'Thistle','Dash':'Sparrow'}

def show(name,skin,cloth,m,angles=(-11,65),n=7,w=173,h=255):
    board=Image.new('RGB',((w+1)*n,(h+3)*len(angles)),(39,47,51))
    bench=Bench()
    bench.mount(skin,cloth)
    for i,a in enumerate(angles):
        for j,k in enumerate(np.rint(np.arange(n)*(m.n-1)/n).astype(int)):
            plate=bench.plate((0,skin.h*.496,0),a,skin.h*1.145,w,h,m=m,frame=k)
            board.paste(plate,(j*(w+1),i*(h+3)))
    bench.release()
    board.save(OUT/(name+'.jpg'),quality=93,subsampling=0)

def rise(r,m):
    # Bounce once off the right metatarsal, crossing into a normal landing
    # on the other side. One air phase per cycle. Leave the planted left
    # foot and both loop ends untouched.
    p=m.time/m.t
    start,end=.55,.82
    t=np.clip((p-start)/(end-start),0.,1.)
    flight=(4*t*(1.-t))**1.35
    hip=m.P['pelvis'].copy()
    hip[:,1]+=.057*flight
    m.P=r.fk(m.Q,hip)
    return m

def measure(r,m,skin,cloth,study=None):
    if study:show(study,skin,cloth,m)
    stats=metrics(skin,m,m.speed,m.speed)
    checked=check(r,m)
    assert all(not (k['bad'] or k['skew']) for k in checked),checked
    step={k:np.degrees(mag(rv(inv(v[1:])@v[:-1]))).max() for k,v in m.Q.items()}
    joint=max(step,key=step.get)
    print(m.clip,r.name,'step',joint,round(step[joint],2),'penetration',round(stats['max_penetration_cm'],3),
          'contact slip',[round(e['slide_cm_per_step'],2) for e in stats['sides']],
          'air',round(stats['flight_percent'],2),'arm span',[round(e['hand_span_cm'],2) for e in stats['sides']],flush=True)
    data=dict(stats=stats,limbs=checked,step_deg=step)
    if study:(OUT/(study+'.json')).write_text(json.dumps(data,default=float,indent=2))
    return data

def citizen(tag):
    who,key,speed,n,style=KIN[tag]
    model=ALTER[tag]
    r=Rig(who,'SmallFlow' if tag in ('Spring','Dash') else 'Flow')
    const=Rig(model,'Stand')
    assert all(np.allclose(r.P[j],const.P[j],atol=1.e-5) for j in r.names)
    m=fit(const,key,speed,n,style,tag,finish=3)
    if tag=='Spring':m=rise(const,m)
    measure(r,m,const,const,tag)
    return r,m
if __name__=='__main__':
    for k in sys.argv[1:] or KIN.keys():citizen(k)
