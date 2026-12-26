"""A toast between neighbours, a reply, and a tray carried above the belt.

Keep the existing seated lower body on each rig. The right wrist lifts
the cup past the edge of the table. Both feet are solved against the
floor after each change in seat height. Nothing in this file runs in UE.
"""
from stride_correct import *
from stride_export import pack
from wine_people import *
import json,sys
from math import pi

def rise(u,a,b,c,d):
    return smooth(a,b,u)*(1.-smooth(c,d,u))

def adapt(r,m):
    Q=m.Q
    root=m.P['pelvis'].copy()
    root[:,2]+=.428
    # Frame zero at the folded hem, under the pelvis. Keep the leg
    # contact plane in front of the stool and below the table frame.
    aims={s:m.P['foot_'+s].copy()+Z*.428 for s in SIDES}
    motion=place(r,Q,root,'Salute',m.time)
    for rep in range(5):
        v=r.skin(motion,frame=0)[0]
        near=(abs(v[:,0])<.156)&(v[:,2]>-.173)&(v[:,2]<.173)
        target=v[near,1].min()
        shift=HEIGHT-.017-target
        if rep==0 and abs(shift)>.22:
            # Long robe folds descend behind the back of some seats.
            near&=v[:,1]>.416
            shift=HEIGHT-.017-v[near,1].min()
        root[:,1]+=np.clip(shift,-.017,.018) if .413<target<.58 else 0.
        root[:,1]=np.clip(root[:,1],.561,.64)
        for s in SIDES:
            sock=r.skin(motion,r.sock[s])[:,:,1].min(1)
            aims[s][:,1]+=.004-sock
            leg(r,Q,s,aims[s]-root-Q['pelvis']@r.delta['thigh_'+s],
                m.P['calf_'+s]-m.P['thigh_'+s])
        motion=place(r,Q,root,'Salute',m.time)
    return motion

def hand(r,Q,P,s,at,pitch,slant,twist):
    sg=SIGN[s]
    # First steer the forearm towards the partner. Then split the opening
    # of the palm between forearm roll and a limited bend of the wrist.
    n=len(at)
    aim=turn(1,-sg*(pi*.5+slant))@turn(2,sg*pitch)
    grip=aim@turn(0,twist)
    elbow(r,Q,s,at-P['upperarm_'+s],hold=grip,allow=.884,lock=True)

def base(r):
    m=Rig(r.name,'Flow').read('Stalls')
    return adapt(r,m)

def banquet(r,m,answer):
    Q={k:v.copy() for k,v in m.Q.items()}
    root=m.P['pelvis'].copy()
    u=m.time/m.t
    a=u*(2*pi)
    yes=rise(u,.089,.397,.557,.832)
    yes2=rise(u,.498,.624,.684,.916)
    nod=np.sin(a*3.1-.731)*yes2
    wob=np.sin(a*1.216)*yes
    c1=np.sin(a)
    # The listener turns to the companion on the near end, then looks
    # across the table. No whole-body swaying around the ankle.
    for k,v in [('spine_01',.23),('spine_02',.51),('spine_03',1.),('clavicle_l',1.),('clavicle_r',1.),('neck_01',.914),('Head',.731)]:
        Q[k]=turn(1,v*(.121*c1-(.173 if answer else .053)*yes2))@turn(0,v*(.095*yes-(.083 if answer else .155)*yes2))@Q[k]
    Q['Head']=turn(0,.165*nod+.061*wob)@turn(1,.269*c1)@Q['Head']
    P=r.fk(Q,root)
    variation=sum(ord(c) for c in r.name)%4
    for s,sg in SIGN.items():
        # Centre of an elbow swing relative to the raised sleeves.
        talking=(not answer and s=='l') or (answer and s=='r')
        if not answer and s=='l':
            # Keep one hand still while the other raises a cup. Some diners
            # catch their cuff with the opposite hand during a formal toast.
            assist=rise(u,.064,.411,.512,.858) if variation in (1,2) else .16*yes2
            slide=(.269 if variation==1 else .213)*assist
            pos=np.c_[.191+.026*c1-slide,.745+.207*assist+.021*np.sin(a*2.),
                      .189+.043*c1+.047*assist]
            hand(r,Q,P,s,pos,-.194+.25*assist,.416+.497*assist,-.118-.979*assist-.109*c1)
        elif talking:
            weight=.247*(1.+np.cos(a*2.))+.427*yes2
            pos=np.c_[sg*(.186+.054*c1),.867+.143*weight+.036*nod,.314+.084*weight+.022*c1]
            hand(r,Q,P,s,pos,.067+.132*weight,.108+.124*wob,-sg*(.297+.431*weight))
        elif s=='r':
            # Leave four fingers' width between the rim and the nose at
            # the high point. This is a salute, not a drinking animation.
            pos=np.c_[-.213+.092*yes+.041*wob,
                      .898+.186*yes+.031*yes2+.035*np.sin(a+.314),
                      .287+.124*yes-.048*yes2+.035*np.sin(a+.739)]
            hand(r,Q,P,s,pos,.156+.127*yes,-.166-.31*yes2,-1.743+.211*yes)
        else:
            pos=np.c_[.163+.023*c1,.724+.024*np.sin(2.*a),.204+.018*np.cos(a)]
            hand(r,Q,P,s,pos,-.242+.051*c1,.449-.076*c1,-.156+.173*wob)
    clip='Anecdote' if answer else 'Salute'
    out=place(r,Q,root,clip,m.time*(1.11 if answer else 1.49))
    out.metadata=dict(source='Tools/wine_host.py with Flow Stalls legs',operation='Counterpoised toast' if not answer else 'Conversation at table')
    return out

def porter(r):
    m=Rig(r.name,'Flow').read('Walk')
    root=m.P['pelvis']
    Q=m.Q
    for k in ['spine_01','spine_02','spine_03','clavicle_l','clavicle_r','neck_01','Head']:
        Q[k]=mix(E,Q[k],.53)
    P=r.fk(Q,root)
    u=m.time/m.t
    a=2*pi*u
    for s,sg in SIGN.items():
        pos=np.c_[sg*.203+.014*np.sin(a),root[:,1]+.171+.009*np.sin(2*a),.312+.013*np.cos(2.*a)]
        hand(r,Q,P,s,pos,.114+0.*a,-.111+0.*a,sg*2.609+0.*a)
    out=place(r,Q,root,'Tasting',m.time)
    out.metadata=dict(source='Tools/wine_host.py and Flow Walk',operation='Tray bearer')
    return out

def note_gap(r,out,s):
    # A 5 cm wide register of the imported soundboard, measured on
    # SilkZither. Relative to the .164 m instrument, in local metres.
    i='hand_'+s
    mask=(r.weight([i])>.68)&(abs(r.v[:,0]-r.P[i][0])>.094)
    tips=r.skin(out,np.flatnonzero(mask))
    across=abs(tips[:,:,2]-REACH)
    top=MUSIC+.1443+.014*abs(tips[:,:,0])-.835*across*across
    return (tips[:,:,1]-top).min(1)

def qin(r,m):
    # Alternate quicker hooked notes and the long slide of the left hand.
    # The actual soundboard is a horizontal Tripo casting on a low table.
    Q={k:v.copy() for k,v in m.Q.items()}
    root=m.P['pelvis'].copy()
    u=m.time/m.t
    a=2*pi*u
    for k,v in [('spine_01',.41),('spine_02',.82),('spine_03',1.),('clavicle_l',1.),('clavicle_r',1.),('neck_01',1.),('Head',1.07)]:
        Q[k]=turn(0,v*(.133+.046*np.cos(a)))@turn(1,v*.096*np.sin(a))@Q[k]
    P=r.fk(Q,root)
    for s,sg in SIGN.items():
        note=(1.+np.sin((8 if s=='r' else 4)*a+.267+1.53*np.sin(2*a)))*.5
        slide=.037*np.sin(2*a)+.107*np.sin(a) if s=='l' else .049*np.sin(a)+.021*np.sin(3*a)
        target=np.c_[sg*(.225+slide),.948+.023*note,.456+.017*np.sin(4*a)+.01*np.sin(a)]
        for iteration in range(4):
            hand(r,Q,P,s,target,-.316+.073*note,-.133+.113*np.cos(a),.003*np.sin(a))
            body=place(r,Q,root,'Strings',m.time)
            gap=note_gap(r,body,s)
            delta=.0018+(.021 if s=='r' else .012)*(note**2)-gap
            target[:,1]+=np.clip(delta,-.041,.041)
        print(r.name,s,'strings gap mm',np.round([gap.min()*1000.,gap.max()*1000.],3))
    out=place(r,Q,root,'Strings',m.time*1.243)
    out.metadata=dict(source='Tools/wine_host.py with Flow Stalls legs',operation='Left hand slides, right hand hooks')
    return out

def song(r):
    # A round fan marks the pulse, without crossing the singer's eyes.
    m=Rig(r.name,'Flow').read('Rest')
    Q=m.Q
    root=m.P['pelvis']
    u=m.time/m.t
    a=2*pi*u
    accent=rise(u,.036,.381,.526,.916)
    for k,v in [('spine_01',.36),('spine_02',.7),('spine_03',1.),('clavicle_l',1.),('clavicle_r',1.),('neck_01',1.),('Head',1.44)]:
        Q[k]=turn(1,v*(.289*np.sin(a)))@turn(0,v*.068*np.cos(2*a))@Q[k]
    P=r.fk(Q,root)
    for s,sg in SIGN.items():
        p=P['upperarm_'+s]
        t=accent if s=='r' else 1.-accent
        ray=np.c_[sg*(.17+.36*t+.19*np.cos(a)), (-.875+.944*t+.176*np.cos(3*a)),.644-.138*t+.114*np.sin(a)]
        arm=mag(r.delta['lowerarm_'+s])+mag(r.delta['hand_'+s])
        target=p+(arm*(.716+.224*t))[:,None]*unit(ray)
        hand(r,Q,P,s,target,-.486+.793*t,-.216+.597*t,sg*(.977+.502*np.sin(a)))
    out=place(r,Q,root,'Soloist',m.time*(6.3/m.t))
    out.metadata=dict(source='Tools/wine_host.py with Flow Rest legs',operation='Lead and answer with a round fan')
    return out

def sample(r,out):
    # Real positions in metres, not wrist intentions.
    peak=max(float(mag(rv(inv(v[:-1])@v[1:])).max()) for v in out.Q.values())
    pads=[]
    for s,d in SIGN.items():
        joint=out.Q['hand_'+s]
        arm=out.Q['lowerarm_'+s]
        hand=out.P['hand_'+s]
        wrist=mag(rv(inv(arm)@joint))
        assert max(wrist)<.79,(r.name,s,max(wrist))
        pad=hand+joint@np.array([d*.087,-.036,0.])
        pads.append(np.hstack([pad.min(0),pad.max(0)]).round(3).tolist())
    error=0.
    if out.clip not in ('Tasting','Soloist'):
        for s in SIDES:
            gap=r.skin(out,r.sock[s])[:,:,1].min(1)
            error=max(error,abs(gap).max())
    return dict(delta_deg=round(peak*180/pi,2),feet_mm=round(float(error)*1000,2),hands=pads)

def author(name,write=False):
    r=Rig(name)
    clips=[]
    if name in GUESTS:
        m=base(r)
        clips.extend((banquet(r,m,False),banquet(r,m,True)))
    if name in TRAYS:clips.append(porter(r))
    if name in STAGE:clips.append(song(r) if name=='Musician' else qin(r,m))
    report={a.clip:sample(r,a) for a in clips}
    if write:
        _,d=pack(r,clips,STOCK)
        report.update(sha256=d['sha256'])
    return report

if __name__=='__main__':
    pick=[k for k in sys.argv[1:] if not k.startswith('-')]
    result={}
    for k in (pick or sorted(set(GUESTS+TRAYS))):
        result[k]=author(k,'--save' in sys.argv)
        print('BIAN',k,result[k],flush=True)
    if '--save' in sys.argv:
        dest=ROOT/'Design/Toast.json'
        ledger=json.loads(dest.read_text('utf8')) if pick and dest.exists() else {}
        ledger.update(result)
        dest.write_bytes((json.dumps(ledger,indent=1,sort_keys=True)+'\n').encode())
