"""Choreography of the upper floors. Generate the skeleton, prop and
fingertip targets from one clock. Positive Y points up, Z toward the hall.
"""
from silk_score import Score,pt,arc3,SIGN,tau,pi,pair,cos,sin,smooth,lerp,mm,Z,np
from upper_cast import PARTS
from silk_table import receive,conversation,folding,pour
import silk_dance

class Take(Score):
    def fingers(self,s):
        l=s=='l'
        if self.clip=='SpringPulse':return .979+self.zero
        if self.clip in ('RougePear','SpringSong') and not l:return .98+self.zero
        if self.clip in ('RougeWine','MistPour'):
            return .849+.082*cos(2*self.a) if l else .993+self.zero
        if self.clip=='MistCloth':return .872+.085*sin(3*self.a)
        if self.clip=='RougeReader' and l:return .91+self.zero
        return super().fingers(s)

def singer(m):
    # Quiet inhalation, point to the three colours of the phoenix crest,
    # then shadow the face with a turning roundel.
    a,t,z=m.a,m.t,m.zero
    bow=pair(t,.11,1.04,1.16,2.2)
    lift=pair(t,1.84,3.33,4.316,5.544)
    fan=pair(t,4.683,5.954,6.692,7.725)
    sway=sin(a-.4)
    m.stand(pt(.042*sway,.766+.007*cos(a*3)-.043*bow,-.026*bow+.009*sway),.147*sway)
    m.torso(.232*sway,.087+.324*bow,.052*sin(2*a),.37*sway+.26*lift,
            .125+.322*bow-.233*lift+.049*cos(4*a),.09*sin(2*a),across=.065)
    hand=pt(-.167+.093*bow-.026*fan,.924+.14*bow+.347*fan+.028*cos(a*3),
            .281+.045*lift+.017*sin(a*4.))
    q=arc3(-.521+.163*sin(a)+.286*fan,.41-.369*fan+.209*sin(a*8)*fan,-.924+.906*fan+.047*cos(3*a))
    m.prop('SilkFan',hand,q)
    m.grip('r',hand,pt(.75+z,-.228+.136*fan,.541+z),q@[.25,.07,-.845])
    m.grip('l',pt(.064+.403*lift,.925+.405*lift+.153*bow+.021*cos(a*2.),
                   .211+.092*lift+.073*bow),pt(-.811+1.44*lift,-.264+.932*lift,.577+z),
           pt(-.324-.464*lift,-.719+1.047*lift,-.53+z),pole=[.627,-.734,-.13])
    m.solve_feet()

# At each strike the padded tip touches a known point on the horizontal
# skin. The head of each stick is a sphere of radius 27 mm at local +.311.
HEAD=.858
BEATS={'l':(.5,1.25,1.75,2.5,3.25,3.75,4.5,5.25,5.75,6.5,7.,7.5),
       'r':(0.,1.,1.5,2.,3.,3.5,4.,5.,5.5,6.,6.75,7.25)}
def drum(m):
    a,t,z=m.a,m.t,m.zero
    emphasis=.069*cos(a*8.)+.012*cos(a*16.)
    double=pair(t,6.,6.59,7.25,7.88)
    m.stand(pt(.022*sin(a*4.),.769-emphasis*.27,.007+.02*double),.078*sin(a*4.),.159,-.185)
    m.torso(.161*sin(a*4.),.178+emphasis+.082*double,.057*cos(a*4.),
            .211*sin(a*2.),.271+.413*double+.121*cos(a*8.-.623),.047*sin(2*a),across=.075)
    m.strikes={}
    for s,sg in SIGN.items():
        # Compact recovery motion between successive strokes. The return
        # passes the hit without dwelling or penetrating the membrane.
        d=np.min(np.abs((t[:,None]-np.asarray(BEATS[s])+4.)%8.-4.),axis=1)
        down=1.-smooth(.0,.193,d)
        out=1.-down
        height=HEAD+.027+out*(.372+.072*sg*cos(a*2.)-.085*double)
        head=pt(sg*(.118+.023*sin(a*4.)+.064*out),height,.524+.037*cos(a*4.+sg)-.056*out)
        q=arc3(-sg*(.214+.048*sin(a*3.)),.327-out*(.945-.147*double),sg*.08*cos(3*a))
        wrist=head-q@[0.,0.,.311]
        m.prop('SpringBaton' if sg>0 else 'SpringTwin',wrist,q)
        m.grip(s,wrist,q@[-sg*.917,-.082,.159],q@[-sg*.218,-.423,-.837],
            where=(.057,.115),pole=[sg*.416,-.789,-.296])
        m.strikes[s]=head[:,1]-HEAD-.027
    m.solve_feet()

def peony(m):
    # Release the loose end of the sash, beckon at the open door, pause to
    # listen. The outside hand returns to the belt before the head turns.
    a,t,z=m.a,m.t,m.zero
    arm=pair(t,.876,2.417,4.799,5.88)
    whisper=pair(t,5.317,6.516,7.518,8.652)
    pause=pair(t,7.65,8.32,8.43,9.277)
    beckon=arm*sin(a*8.)
    m.stand(pt(-.033*cos(a)+.024*arm,.766+.011*cos(2*a)-.014*whisper,.023*whisper-.021),.233*arm,.112,.192)
    m.torso(.362*arm-.17*whisper,.103+.203*whisper,.098*sin(a),
      .452*arm-.284*whisper+.071*sin(3*a),.139+.134*pause+.06*sin(3*a),
      -.174*whisper+.036*sin(2*a),across=.094)
    m.grip('l',pt(.078+.22*arm,.882+.326*arm+.032*beckon,.205+.146*arm+.021*cos(3*a)),
       pt(-.812+1.323*arm,.05+.534*arm+.513*beckon,.45+.193*arm),
       pt(-.201-.438*arm,-.67+1.1*arm,-.644+.288*beckon),pole=[.65,-.72,-.221])
    m.grip('r',pt(-.056+.013*sin(a)-.088*whisper,.947+.312*whisper+.027*cos(2*a),.242+.047*whisper),
        pt(.76-.227*whisper,-.068+.906*whisper,.623-.339*whisper),
        pt(.39+.423*whisper,-.199+z,-.826+.311*whisper),where=(.064,.113))
    m.solve_feet()

def reader(m):
    # Raise a letter into the lantern light. His right finger follows a
    # character across the paper, then he looks back to the wine pourer.
    a,t,z=m.a,m.t,m.zero
    show=pair(t,.357,2.304,6.462,7.927)
    find=pair(t,1.981,3.314,5.175,6.444)
    laugh=pair(t,6.857,7.943,8.107,9.197)
    m.seat()
    m.torso(.162*show,.206-.074*show+.05*laugh,.033*sin(a),.252*show-.281*laugh,
        .24+.213*show-.161*laugh+.032*cos(5*a),.074*cos(a),across=.081)
    p=pt(.122+.043*show,.786+.244*show+.018*cos(2*a),.254+.096*show)
    q=arc3(.247-.071*show,.694-.527*show,-.099+.052*sin(a*2.))
    m.prop('SpringFolio',p,q)
    m.grip('l',p,q@[-.93,.12,.149],q@[-.045,-.11,-.986])
    start=pt(-.192+.037*cos(a),.746+.035*sin(2*a),.196+z)
    touch=p+mm(q,pt(-.152+.067*sin(2*a),.117+.071*cos(a*3.),-.022))
    m.grip('r',lerp(start,touch,find[:,None]),pt(.732+z,-.426+.957*find,.591+z),
        pt(.891+z,-.641+.114*find,-.086+z),where=(.079,.137))
    m.solve_feet()

def keeper(m):
    a,t,z=m.a,m.t,m.zero
    lead=pair(t,.67,1.58,2.124,3.017)
    show=pair(t,2.521,4.073,5.25,6.379)
    wipe=pair(t,6.345,7.126,7.673,8.589)
    m.stand(pt(.022*cos(a)-.024*show,.765+.008*cos(a*3)-.013*lead,-.019+.021*lead),-.15*show,.133,.132)
    m.torso(-.312*show,.135+.269*lead,.062*sin(a),.105*cos(a)-.523*show,
        .13+.395*lead+.074*cos(a*4)+.222*wipe,.039*sin(a*2),across=.062)
    m.grip('r',pt(-.061-.385*show,.923+.183*show+.045*lead+.014*cos(2*a),.22+.105*lead+.067*show),
       pt(.82-1.51*show,.186*show,.371+.152*show),pt(.177+.5*show,-.734+1.457*show,-.463+z))
    m.grip('l',pt(.066+.104*lead+.052*wipe,.971+.079*lead+.017*cos(3*a)+.307*wipe,.235+.062*lead),
       pt(-.786+z,-.194+.79*wipe,.423+z),pt(-.419+z,-.587+.472*wipe,-.642+z))
    m.solve_feet()

def tub(m):
    # Bath benches are submerged. One visitor rests an arm on the rim,
    # the other trails a hand through the water and smells flower petals.
    a,t,z=m.a,m.t,m.zero
    flowers=m.clip=='MistFlower'
    pick=pair(t,1.247,2.446,6.439,8.17)
    smell=pair(t,3.116,4.386,5.43,7.009)
    across=pair(t,8.597,9.947,10.32,11.813)
    wave=sin(a*3.)
    m.seat(couch=True,lift=.013)
    m.torso(-.117*smell+.18*across,(-.137 if not flowers else .049)+.203*pick,
        .029*cos(a),-.307*pick+.385*across+.093*sin(a),
        (-.259 if not flowers else .039)+.312*pick+.09*smell+.067*cos(2*a),
        -.089*cos(a)+.063*smell,across=.048)
    if flowers:
        # Keep the fingertips inside the water surface, palm opening as
        # the hand emerges; the returning wrist rotates before re-entry.
        right=pt(-.294+.186*pick+.041*wave,.867+.093*pick+.163*smell+.014*cos(4*a),.344-.092*smell+.031*sin(3*a))
        m.grip('r',right,pt(.471+.264*smell,-.401+.687*pick,.857-.462*smell),
            pt(.596+z,-.218+1.132*pick,-.687+.262*smell),pole=[-.49,-.83,-.211])
        m.grip('l',pt(.272-.12*pick+.05*sin(3*a),.892+.044*pick+.02*cos(3*a),.318+.085*pick),
            pt(-.633+z,-.342+.078*wave,.739+z),pt(-.223+z,-.896+.402*pick,-.233+z))
    else:
        m.grip('r',pt(-.477+.056*cos(a),.926+.043*smell+.016*wave,.148+.066*sin(2*a)),
            pt(-.207+.21*wave,-.519+z,.852+z),pt(.483+z,-.932+z,-.281+z),
            pole=[-.652,-.543,-.847])
        m.grip('l',pt(.399-.294*pick+.045*cos(2*a),.911+.111*pick+.116*smell+.024*wave,
                           .215+.113*pick-.117*smell),
            pt(-.527-.33*smell,-.318+.727*smell,.792-.624*smell),
            pt(-.586+z,-.718+.513*smell,-.266-.328*smell))
    m.solve_feet()

def towel(m):
    a,t,z=m.a,m.t,m.zero
    lift=pair(t,.786,2.17,6.723,8.324)
    dab=pair(t,2.324,3.065,5.925,6.542)
    wipe=sin(a*5.38)*dab
    stretch=pair(t,7.527,8.375,8.52,9.755)
    m.seat()
    m.torso(.097*wipe,.195+.113*lift-.182*stretch,.042*cos(a),
        .172*wipe+.245*stretch,.128+.303*lift-.271*stretch+.047*cos(a*3.),.061*sin(a),across=.161)
    face=m.P['Head']+mm(m.Q['Head'],pt(.029*wipe,.031+.022*wipe,.258-.053*dab))
    rest=pt(-.009+.014*sin(2*a),.802+.023*cos(a*2),.332-.037*stretch)
    pos=lerp(rest,face,lift[:,None])
    q=arc3(.109*wipe,.77-.365*lift,.154*wipe)
    m.prop('SpringTowel',pos,q)
    for s,sg in SIGN.items():
        m.grip(s,pos+q@[.157*sg,.002,-.003],q@[-sg*.886,.321,.326],
            q@[-.403*sg,-.106,-.864],pole=[.411*sg,-.699,-.276])
    m.solve_feet()

def build(clip):
    actor=PARTS[clip]
    m=Take(clip,actor,actor.seconds)
    if actor.dress=='dance':silk_dance.score(clip,m)
    elif clip in ('RougeLap','RougeVisitor'):conversation(m)
    elif clip in ('RougeWine','MistPour'):pour(m)
    elif clip in ('MistBask','MistFlower'):tub(m)
    else:
        {'SpringSong':singer,'SpringPulse':drum,'RougePear':folding,
         'RougeHost':receive,'RougePeony':peony,'RougeReader':reader,
         'MistKeeper':keeper,'MistCloth':towel}[clip](m)
    return m
