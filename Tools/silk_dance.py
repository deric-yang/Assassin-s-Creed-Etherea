"""Two women dance a paired turn on the inset peony platform.
The first turn goes through the planted instep. The other answers it
on the next bar. All long rotations are continuous before baking.
"""
from silk_score import *
from scipy.interpolate import CubicSpline
rad=np.deg2rad
def band(p,x):
    return CubicSpline(np.linspace(0,16,len(p)+1),list(p)+[p[0]],bc_type='periodic')(x)
# Per measure, arm elevation, inward swing, elbow flexion, crook, forearm
# roll, side flexion and the long arc of the wrist. Degrees.
WILLOW=np.array([
  [-32, 36,47, 32, 43, 17, 31],
  [  3,  8,29, 72, 28,-15,-14],
  [ 54,  7,36, 84, 16, 19,-27],
  [ 25, 46,69, 81,-25, 12, 24],
  [-46, 24,87, 68,-39,-19, 32],
  [-22, -7,39, 45,  5, 17,-20],
  [ 26,  9,25, 68, -4,-19,-16],
  [ 37, 35,53, 75,-29, -9, 19],
  [ 12, 26,78, 83,-16,  7, 27],
  [ -8, -5,28, 85, 22,-17,-19],
  [-29,  9,22, 97, 37, -8, 27],
  [-52, 26,73, 45, 42, 18,  9],
  [-28, 35,92, 52, 16, -9,-11],
  [ 18, 18,78, 79,-27, 14,-19],
  [ 38, -6,53, 85,  8,  9, 28],
  [ -5, -7,28, 26, 50,-18,  2]])
ORIOLE=np.array([
  [-13, -6,17, 44, 49, -9,-24],
  [-51, 18,49, 63, 44, 15, 17],
  [-48, 39,94, 68, 21, 16, 30],
  [ -7, 16,31, 73,-29,-16,-16],
  [ 27, -7,21, 27,-42,-17, 23],
  [ 38, 25,65, 82, -6, 14, 17],
  [ 42, -2,67, 86, 27,  6,-24],
  [ 15, -5,33, 49, 42,-12, 22],
  [-22,  8,29, 73, 27, -7, 11],
  [-28, 43,79, 54,  6, 19,-19],
  [ 11, 23,72, 82,-29, 18, 17],
  [ 43,  8,39, 89,-49,-17, 25],
  [ 31, 23,57, 91,-31,-13, -7],
  [-21, 45,88, 87,  7, -5, 24],
  [-41, 24,79, 67, 31, 18, 14],
  [-26, 18,33, 64, 46,-15,-26]])
def score(clip,m=None):
    if m is None:m=Score(clip)
    plumage=clip in ('SpringBird','SpringSwift')
    mirror=1 if clip in ('SilkWillow','SpringBird') else -1
    t=m.t
    z=m.zero
    b=(t if mirror==1 else (t-.817+.102*sin(m.a*2))%16.)
    if plumage:
        # The first solo breaks into a held wing, then accelerates through
        # the turn. The understudy starts on the answering phrase.
        b=(b+.19*sin(t*pi/2.)+.096*sin(t*pi*.375)+(0. if mirror==1 else 2.))%16.
    def sway(p):return band(p,b)
    def hold(*p):return pair(b,*p)
    # One low interrupted courtesy, a suspended leg and the returning turn.
    weight=sway([0.,-.036,.133,.077,-.043,-.048,.013,.081,.015,-.068,-.091,.019,.105,.039,-.103,-.044])
    extend=hold(1.016,1.957,2.883,3.673)
    pivot=hold(4.182,5.223,7.476,8.369)
    lift=hold(5.108,5.953,6.439,7.792)
    passby=hold(8.852,9.613,10.571,11.448)
    trail=hold(11.173,12.037,12.711,13.642)
    toe=hold(13.114,14.179,14.543,15.572)
    incline=sway([.054,.036,.079,.065,.144,.008,.007,.031,.038,.053,.021,.035,.074,.067,.124,.112])
    carry=sway([-.013,.037,.002,-.022,-.045,-.035,.005,.037,.006,.012,-.025,-.01,.006,.033,.047,.01])
    angle=(smooth(5.167,7.124,b)*tau+rad(sway([2.,25.,7.,-12.,-37.,-16.,0.,21.,32.,17.,-7.,-36.,-26.,0.,21.,8.])))
    facing=angle*mirror
    body=mirror*sway([-.089,-.29,-.23,.17,.33,.32,.084,-.292,-.304,-.052,.27,.15,-.135,-.24,-.26,-.083])
    hips=pt(mirror*weight*(1.-.876*pivot),.786-incline+.031*lift,carry*(1.-pivot))
    m.hip=hips
    m.Q['pelvis']=arc3(facing,-.049-.037*incline,-mirror*weight*.724+.021*sin(b*pi))
    # Isolate the support toe. Its lateral mark stays stationary for
    # the entire turn, then the freed ankle leads into the second phrase.
    floor={}
    for side,sg in SIGN.items():
        key=sg*mirror
        step=hold(4.127,4.695,7.361,7.847) if key<0 else hold(4.745,5.229,7.92,8.627)
        pick=4.*step*(1.-step)
        if key<0:
            p=pt(-.127-.147*extend+.081*step-.049*trail,-.003+z,-.032-.113*extend+.022*step+.117*trail)
            elev=.064*extend+.031*trail
            pitch=.527*extend+.26*trail+.142*pivot
            yaw=-.159-.331*extend+.295*trail+.217*passby
        else:
            p=pt(.125+.206*passby-.041*step+.047*toe,-.003+z,.052-.092*passby+.033*step+.152*toe)
            elev=.081*passby+.047*toe
            yaw=.149+.333*passby-.245*toe-.217*trail
            pitch=.624*passby+.341*toe+.471*lift
        local=pt((.114+.04*lift)*key*mirror,z,.015+(.114 if key>0 else -.023)*lift)
        # During the spin transfer weight into the supporting foot.
        # The knee of the free foot describes a small circle around it.
        loc=mm(arc3(facing),local)
        swung=loc+pt(.069*mirror-.103*mirror*(key<0),z,.03*lift)
        if key<0:swung=pt(-.037*mirror+z,z,-.017+z)
        path=lerp(p*[mirror,1,1],swung,step[:,None])
        boot=mirror*yaw+step*(facing-mirror*yaw)
        # Near the end of the turn, release into the equivalent angle.
        boot=np.where(b>7.,boot+(1.-step)*tau*mirror,boot)
        ground=.004+.192*lift*(key>0)+.042*pick+elev*.28
        y=ground+.043+.112*sin(pitch)
        ankle=pt(path[:,0],y,path[:,2])
        m.foot(side,ankle,boot,pitch,pitch*.692,pole=arc3(facing*.0+boot+.074*sg)@Z)
        floor[side]=ground
    look=body*1.46+mirror*rad(sway([22,37,-5,-14,-25,24,15,-32,-21,3,27,33,-17,-27,13,12]))
    dip=sway([.156,.036,-.146,-.061,.314,.126,-.087,-.154,.073,.089,-.031,-.116,.136,.074,.266,.167])
    twist=body+.083*sin(b*2.*pi/4.)*mirror
    sidelean=mirror*sway([.056,.133,-.132,-.12,.043,.073,.062,-.092,-.083,.12,.177,-.037,-.142,-.07,.07,.131])
    m.torso(twist,.056+incline*1.36,sidelean,look,dip,1.275*sidelean,facing,across=.042)
    for side,sg in SIGN.items():
        key=sg*mirror
        cue=WILLOW if key>0 else ORIOLE
        phase=(b+(.147 if mirror<0 else 0.)+(.077 if key<0 else 0.))%16.
        e,j,flex,crook,roll,pitch,yaw=rad(band(cue,phase).T)
        e+=.061*sin(phase*pi)
        if plumage:
            rise=pair(b,1.,2.3,2.8,4.14)+pair(b,11.64,12.85,13.16,14.81)
            wing=pair(b,4.52,5.64,6.63,7.93)
            e=lerp(e,rad(46.+key*9.+6.*sin(b*2.*pi)),rise)
            e=lerp(e,rad(67. if key>0 else 25.),wing)
            j=lerp(j,rad(8.),wing)
            flex=lerp(flex,rad(19.),wing)
            roll+=.148*sin(phase*pi*2.)
            yaw+=.195*sin(phase*pi*1.5-.072)
        u=pt(cos(e)*sg*cos(j),sin(e),cos(e)*sin(j))
        above=pt(-sin(e)*sg*cos(j),cos(e),-sin(e)*sin(j))
        sideway=pt(-sin(j)*sg,z,cos(j))
        bend=cos(crook)[:,None]*above+sin(crook)[:,None]*sideway
        v=cos(flex)[:,None]*u+sin(flex)[:,None]*bend
        frame=m.Q['spine_03']
        upper=mm(frame,u)
        fore=mm(frame,v)
        flex_arm(m.r,m.Q,side,upper,fore,roll,yaw,pitch)
    m.solve_feet(floor)
    return m
