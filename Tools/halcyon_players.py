"""The two players at the stern share an uncut cue sheet with the score.
Measure the flute's embouchure from the head bone and constrain both hands
to that one axis. Drum tips meet the skin on discrete key frames."""
from halcyon_motion import *
from halcyon_score import *
PARTS=(('Woodworker','Rebound'),('Musician','RiverPipe'))
def oriented(length,positive,roll):
    z=unit(positive)
    y=unit(np.cross(z,length))
    return np.stack([np.cross(y,z),y,z],axis=1)@lz(roll)
def gear(t,side):
    # Impacts are on exact keyed frames. Rebound is quicker than preparation.
    s=1 if side=='l' else -1
    tap=prep=rest=0.
    for when,hand,volume in ACCENT:
        if side!=hand:continue
        d=t-when
        if abs(d)>.302:continue
        power=.623+.377*volume
        prep=max(prep,span(d,max(-.299,-when+.001),max(-.154,-.58*when),max(-.112,-.515*when),.003)*power)
        tap=max(tap,span(d,-.124,-.001,.0,.157))
        rest=max(rest,span(d,.0,.139,.155,.298)*power)
    high=max(prep,rest)*(1-tap)
    beat=sin(2*pi*(t*18/SPAN+s*.189))
    out=.043*(1.-tap)+.072*high
    handle=np.array([s*(.179+out),1.216+.204*high+.094*(1.-tap),.346-.085*high+.026*(1.-tap)*beat])
    # Contact is tangent to the top of the stretched hide.
    strike=(TABLE+RUBBER-1.216)
    plunge=unit(np.array([-.224*s,strike/STICK,sqrt(1.-.224**2-(strike/STICK)**2)]))
    idle=unit(np.array([s*(-.29+.132*high),.191+1.162*high,.99-.327*high]))
    direction=unit(lerp(idle,plunge,tap))
    return handle,direction,oriented(-s*X-.233*s*Y,-direction,-s*(24.-tap*17.)),tap,high

def drum(o,t):
    states=[gear(t,k) for k in 'lr']
    press=max(q[3] for q in states)
    up=max(q[4] for q in states)
    balance=states[0][3]-states[1][3]
    joy=span(t,22.95,23.408,25.35,25.848)
    stance=sin(2*pi*t*21./SPAN)
    bind(o,np.array([.011*stance,.906-.038*press+.012*up,.029+.012*press]),
        8.+7.1*press-4.3*up-joy*6.,-5.13*balance+joy*11.,2.06*balance,
        9.4+4.3*press-5.4*up-16.*joy,-4.86-5.09*stance+24.3*joy,0.,-2.*balance)
    for side,s,(grip,direction,rot,tap,hi) in zip('lr',(1,-1),states):
        plant(o,side,np.array([.221*s,.027,-.069+.088*s]),ly(7.*s))
        err=hand_ik(o,side,grip,rot,np.array([.8*s,-1.,-.44]))
        o.errors.append((t,side,100*norm(err)))
    return states

def reed(o,t):
    lower=span(t,14.566,15.524,15.586,16.216)+span(t,21.39,22.146,22.31,22.832)
    laughing=span(t,31.353,32.318,34.868,35.707)
    sway=sin(2*pi*t*11./SPAN)
    hold=sin(2*pi*t*25./SPAN+.087)
    settle=sin(2*pi*t*7./SPAN)
    bind(o,np.array([.0184*sway,.776+.014*settle,.019+.009*lower]),
        4.36+1.737*hold+1.338*sway+7.34*laughing,14.86+3.*sway,2.8*sway,
        2.461+4.161*settle-14.21*lower-6.49*laughing,18.7+2.7*hold-28.33*lower-41.9*laughing,5.165,-.138)
    # 6 sound holes. The red knot is outside the right hand.
    lip=o.P['Head']+o.W['Head']@np.array([-.009,.075,.117])
    axis=unit(o.W['Head']@np.array([-1.,-.125-.056*settle,0.]))
    low=.478*lower+1.*laughing
    direction=unit(lerp(axis,np.array([-.96,-.286-.193*lower,.016]),low))
    origin=lerp(lip,np.array([.216,1.199+.026*sway,.222+.014*settle]),low)
    turn=unit(np.array([.0,.494,.82]))
    for side,s,reach in zip('lr',(1,-1),(BLOW,.336)):
        goal=origin+direction*reach
        rot=oriented(s*turn,s*direction,-s*12.)
        plant(o,side,np.array([.117*s,.044 if s==1 else .023,-.039-.044*s]),ly(4.*s))
        err=hand_ik(o,side,goal,rot,np.array([.457*s,-.909,-.33]))
        o.errors.append((t,side,100*norm(err)))
    return origin,direction

def play(n,stride=1,save=False):
    name,title=PARTS[n]
    o=Skin(name,'r01','Rest',(0.,0.,0.),(1.,1.,1.),0.)
    visits=[]
    for j in range(0,round(30*SPAN)+1,stride):
        t=j/30.
        if n==0:
            states=drum(o,t)
            for side,(grip,d,rot,tap,hi) in zip('lr',states):
                tip=o.P['hand_'+side]+o.W['hand_'+side]@(bars(o,side)-STICK*Z)
                dr=norm(tip[[0,2]]-np.array([0.,DRUM-STAND]))
                visits.append((t,side,tap,tip[1]-TABLE-RUBBER,dr))
        else:reed(o,t)
        if stride==1:o.record(t,np.zeros(3),I)
    for s in 'lr':
        print(name,s,'worst',max([v for v in o.errors if v[1]==s],key=lambda v:v[-1]),flush=True)
    if n==0:
        print('drum',min(v[3] for v in visits),max(v[4] for v in visits if v[2]>.999),sum(v[2]>.999 for v in visits))
    if save:
        assert stride==1 and max(e[-1] for e in o.errors)<.045
        if n==0:
            assert len(ACCENT)==sum(v[2]>.999 for v in visits)
            assert min(v[3] for v in visits)>-.0001
            assert max(v[4] for v in visits if v[2]>.999)<.28
        for q,x in o.moves.items():assert np.max(abs(np.array(x[0])-x[-1]))<.0001,q
        save_show(o,TAKE,title,'Live score synchronised with Tools/halcyon_score.py')
    return o
if __name__=='__main__':
    for n in range(2):play(n,4 if '--fast' in sys.argv else 1,'--write' in sys.argv)
    if '--write' in sys.argv:
        (ROOT/'Design/halcyon_moves.json').write_text(json.dumps({name:TAKE for name in NAMES+tuple(n for n,q in PARTS)},indent=2))
