"""Work dances of the south mill. Rigid implements and skeletal clips are keyed from a single
30 Hz timeline at the actual station. Actor coordinates +X forward, +Y right. Metres.
"""
from kite_motion import *
import math
TAU=2*math.pi
STATIONS={
    127:('Matron','Measure','Winder',193),
    128:('SilkDyer','BeatDye','Ferment',169),
    129:('Woodworker','Rinse','Plunger',223),
    133:('Embroiderer','Press','WoodPress',121),
}
def move(i,a):
    if i in (128,129):
        tall=i==128
        # The head of the paddle stays inside the inner ring during the full circuit.
        # The taller joiner throws a slightly broader arc over the lower vat.
        heel=np.array([.219+.029*cos(a),.032+.058*sin(a)+.012*sin(2*a),
                      (1.576 if tall else 1.446)+.022*sin(a-.27)+.019*cos(2.*a)])
        heel+=np.array([.121,.038,-.063]) if tall else np.array([.108,.016,-.127])
        if tall:
            heel[1]=.071+.022*sin(a)
            heel[2]-=.041
        before=np.array([1.147 if tall else 1.172,-.067,.753 if tall else .411])
        before+=np.array([.131*cos(a+.241),.183*sin(a+.58),.054*sin(a+.351)+.037*sin(2.*a)])
        D=unit(before-heel)
        high=heel
        low=heel+D*(.147 if tall else .181)
        hands={'r':high,'l':low}
        rod=1.287 if tall else 1.407
        heel2=heel+rod*D
        R=.671 if tall else .738
        water=1.225 if tall else .967
        dx=1.071 if tall else 1.154
        probe=heel+D*((water*1.02-heel[2])/D[2])
        clearance=R-.047-.017*np.linalg.norm(D)/abs(D[2])-np.linalg.norm((probe-X*dx)[:2])
        headroom=R*.83-np.linalg.norm((heel2-X*dx)[:2])
        return (dict(lean=(3.81 if tall else 11.027)+5.121*cos(a),turn=(-5.1 if tall else 7.7)+4.71*sin(a),
                 roll=(-9.54 if tall else -11.54)+3.25*sin(a-.541),nod=13.117+7.*sin(a),gaze=5.1*cos(a)),
                hands,heel,D,Z,(clearance,headroom,heel2[2]))
    if i==127:
        # Thread reel held across the body. Wrist and spindle have separate clocks.
        Centre=np.array([.334+.02*sin(a),-.034*sin(2*a),1.111+.079*cos(a)])
        D=unit(np.array([.27*sin(a),1.,.22*cos(2*a)]))
        u=unit(np.cross(D,X));side=np.cross(D,u)
        theta=3.*a+.61*sin(a)
        return (dict(lean=12.-5.75*cos(a),turn=6.21*sin(a),roll=3.43*cos(a),nod=6.+5.64*sin(2*a),gaze=7.48*sin(a)),
                dict(r=Centre+D*.183,l=Centre-D*.183),Centre,D,u*cos(theta)+side*sin(theta),())
    # A smoothed hardwood tool runs over the folded face of the cloth.
    phase=sin(a)+.221*sin(2.*a)
    C=np.array([.394+.048*phase,.009+.021*cos(a),1.064+.007*sin(2.*a)])
    D=unit(Y+X*(.037*cos(a)))
    return (dict(lean=19.81+9.51*phase,turn=4.66*sin(a),roll=2.81*cos(a),nod=12.3+4.58*cos(a),gaze=5.1*sin(2*a)),
            dict(r=C+D*.158,l=C-D*.158),C,D,Z,())

def prepare(sk,i,body):
    sk.reset(.74)
    sk.body(**body)
    if i==128:
        # The low hand reaches across a high cask, bringing the shoulder
        # forward as well. Preserve the original clavicle length.
        turn=ly(-17.)
        sk.W['clavicle_l']=turn@sk.W['clavicle_l']
        sk.P['upperarm_l']=sk.P['clavicle_l']+sk.W['clavicle_l']@sk.local['upperarm_l']
        sk.W['upperarm_l']=turn@sk.W['upperarm_l']
def handle(host,t,side,goal,D,vertical):
    p=host.inv@(goal-host.origin)
    s=1 if side=='l' else -1
    # Local +Z is the thumb side of the folded hand. Thumb points to
    # the upper end of the dipping paddle or inwards on a cross bar.
    z=unit(host.inv@D)*(-1 if vertical else s)
    aim=np.array([-.19*s,1.0 if vertical else -.412,1.0])
    x=unit(aim-z*(aim@z))*s
    shoulder=host.P['upperarm_'+side]
    ln=np.linalg.norm
    upper=ln(host.local['lowerarm_'+side]);lower=ln(host.local['hand_'+side])
    for _ in range(5):
        goal=p-.098*s*x-(.005 if s>0 else .009)*np.cross(z,x)+.012*z
        d=unit(goal-shoulder)
        w=np.clip(ln(goal-shoulder),abs(upper-lower)+.003,upper+lower-.001)
        pitch=(upper**2-lower**2+w**2)/(2*w)
        pole=np.array([s*.746,-.79,-.485])
        elbow=shoulder+d*pitch+unit(pole-d*(d@pole))*np.sqrt(max(.0,upper**2-pitch**2))
        fore=unit(goal-elbow)
        x=unit(.38*x+.17*s*aim+s*fore)
        x=unit(x-z*(x@z))
    palm=np.stack([x,np.cross(z,x),z]).T
    host.solve(t,side,p,palm,1.,-.485)
    arm=unit(host.P['hand_'+side]-host.P['lowerarm_'+side])
    return degrees(math.acos(np.clip(arm@(x*s),-1.,1.)))
def craft(i):
    name,pose,prop,n=STATIONS[i]
    guest=Skin(name,'r01','Rest',(0.,0.,0.),(1.,1.,1.),0.)
    result=[]
    clearance=[]
    bend=[]
    for j in range(n):
        t=j/30.
        a=TAU*(j/(n-1))
        # Hold for a beat before each push.
        a-=.287*sin(a+.73)
        body,hands,centre,D,up,metrics=move(i,a)
        if metrics:clearance.append(metrics)
        prepare(guest,i,body)
        bend.append([handle(guest,t,sign,h,D,i in (128,129)) for sign,h in hands.items()])
        guest.record(t,guest.axes.T@centre,np.eye(3))
        result.append([*(100*centre),*D,*up])
    print('angles',np.round(np.min(bend,axis=0),2),np.round(np.max(bend,axis=0),2))
    errors={s:max([v for v in guest.errors if v[1]==s],key=lambda q:q[-1]) for s in 'lr'}
    print(i, 'l r',*(('%.3f cm @ %.2f'%(e[-1],e[0])) for e in errors.values()),
          'minimum clearances m',np.round(np.min(clearance,axis=0),3) if clearance else '-')
    return guest,result,clearance

def main(save):
    out={}
    moves={}
    for i,(name,pose,prop,n) in STATIONS.items():
        sk,rows,metrics=craft(i)
        if save:
            assert max(v[-1] for v in sk.errors)<.4
            if metrics:
                assert np.min(metrics,axis=0)[0]>.012 and np.min(metrics,axis=0)[1]>.09
            assert np.max(np.abs(np.array(rows[0])-rows[-1]))<.001
            rev='Work01'
            sk.finish(rev,pose)
            file=sk.here/rev/'motion.json'
            data=json.loads(file.read_text())
            data['animations'][pose]['source']='Rest with original two-hand work motion in Tools/dyer_motion.py'
            if metrics:data['min_clearance_m']=np.min(metrics,axis=0).tolist()
            file.write_text(json.dumps(data,indent=2))
            out['B'+str(i)]=dict(clip=pose,prop=prop,frames=np.round(rows,6).tolist())
            moves[name]=rev
    if save:
        (ROOT/'Content/River/Data/Workshop.json').write_text(json.dumps(out,separators=(',',':')))
        (ROOT/'Design/mill_moves.json').write_text(json.dumps(moves,indent=2))

if __name__=='__main__':main('--save' in sys.argv)
