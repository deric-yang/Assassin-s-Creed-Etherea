"""Silk on willow ribs, a pair of public lanterns. No character or animation imports.
The first UV of the translucent paper records distance along the procession of wicks.
Positions are absolute eastings and offsets from the three-door axis.
"""
from bian_mesh import *
import mountain as t
import math

def briar(ctrl,n=6):
    pts=[V(v) for v in ctrl]
    result=[pts[0]]
    for i,(a,b) in enumerate(each(pts)):
        lo=pts[max(0,i-1)]
        hi=pts[min(i+2,len(pts)-1)]
        for v in arc(0,1,n)[1:]:
            result.append(a+(b-lo)*(.5*v)+(.5*v*v)*(lo*2.-a*5.+b*4.-hi+((a-b)*3.+hi-lo)*v))
    return result

def wick(m,key,pts,uvs,flip=False):
    """Quads with their own diagnostic timing channel."""
    inds=[m.ids(row) for row in pts]
    for i in range(len(pts)-1):
        for j in range(len(pts[0])-1):
            k=[(i,j),(i,j+1),(i+1,j+1),(i+1,j)]
            if flip:k.reverse()
            m.face(key,[inds[a][b] for a,b in k],[uvs[a][b] for a,b in k],True)

def spine(s):
    # Path from the tails by the central cage, out to the banner poles,
    # under and in front of the eaves, ending just behind the jaw.
    ctrl=[(119.81,2.493,11.671),(119.638,2.243,12.811),(119.589,3.046,13.314),
          (119.363,3.871,12.526),(119.134,4.592,11.443),
          (118.616,5.945,11.519),(118.118,6.35,12.307),(117.601,6.003,12.898),
          (117.18,5.467,12.811),(116.852,5.673,11.879),(116.766,6.681,11.217),
          (116.85,7.785,10.504),(116.874,8.039,9.23),(116.704,7.14,8.448),
          (116.423,5.998,8.522),(116.371,5.291,9.239),
          (116.691,4.247,9.599),(116.949,3.669,9.129),(117.31,3.733,8.312),
          (117.856,4.132,7.851),(118.299,3.95,7.481),(118.312,3.393,7.161),
          t.snout(1,-.32,0.,.017)]
    # An inward lean on the western head and a shorter second loop
    # break the mirrored intervals of the structural poles.
    points=[(x,y*s,z+(.197*sin(i*.927) if s>0 and i<18 else 0.)) for i,(x,y,z) in enumerate(ctrl)]
    return briar(points,7)

class Ribs:
    def __init__(self,s):
        self.centres=spine(s)
        self.lengths=pathlength(self.centres)
        self.L=self.lengths[-1]
        self.axis=[]
        self.right=[]
        self.up=[]
        prev=-X
        for i,c in enumerate(self.centres):
            d=(self.centres[min(i+1,len(self.centres)-1)]-self.centres[max(0,i-1)]).normalized()
            side=(prev-d*d.dot(prev)).normalized()
            up=d.cross(side)
            self.axis.append(d);self.right.append(side);self.up.append(up)
            prev=side
        self.s=s
    def frame(self,v):
        from bisect import bisect_left
        a=self.L*knot(v)
        j=min(len(self.centres)-1,max(1,bisect_left(self.lengths,a)))
        t0=(a-self.lengths[j-1])/(self.lengths[j]-self.lengths[j-1])
        def at(items):return mid(items[j-1],items[j],t0)
        centre=at(self.centres)
        d=at(self.axis).normalized()
        r=at(self.right).normalized()
        u=d.cross(r).normalized()
        r=u.cross(d)
        rad=(.058+.424*pow(knot(v),.413))*(1.-.142*math.exp(-455.*(v-.31)**2))
        return centre,d,r,u,rad
    def point(self,v,a,r=0.):
        c,d,y,z,radius=self.frame(v)
        return c+(radius+r)*(y*cos(a)+z*sin(a)*.924)

CHASE={'FlameSilk','LagoonSilk','HoneySilk','FrostSilk','WaxLight'}
def hand_paint(m,start,station):
    """Pin the wick along the length of the body. Preserve fine surface coords in V."""
    first,uv=start
    for face,k in zip(m.f[first:],m.index[first:]):
        if m.slots[k] in CHASE:
            for i in range(uv,uv+len(face)):
                u,v=m.uv[i]
                m.uv[i]=(station,v)
        uv+=len(face)

def flag(m,key,coords,r,n=9,sub=3):
    # Tapered ribbons have a willow core underneath their paper edge.
    p=briar(coords,sub)
    radii=[]
    for a,b in each(r):
        radii.extend(arc(a,b,sub)[:-1])
    radii.append(r[-1])
    m.pipe(key,p,radii,n)

def hide(m,r):
    red=r.s<0
    silk='FlameSilk' if red else 'LagoonSilk'
    narrow='ReedFlame' if red else 'DeepCeladon'
    glint='HoneySilk' if red else 'FrostSilk'
    m.part='Hide'
    views=arc(0,1,178)
    # Slightly indented between ribs. No mirrored sign on the continuous
    # V coordinate, so the eyes and fillets receive the same chase on both.
    for a,b,key in [(-.65,.68,silk),(.68,1.07,narrow),(1.07,1.34,glint),
                    (1.34,1.66,narrow),(1.66,1.93,glint),(1.93,2.32,narrow),
                    (2.32,3.83,silk),(3.83,tau-.65,glint)]:
        angles=arc(a,b,max(2,round((b-a)*4.2)))
        wick(m,key,[[r.point(v,t,-.012*sin(v*pi*58)**2) for t in angles] for v in views],
              [[(v,t/tau) for t in angles] for v in views])
    for a in (0,.738,1.513,2.263,3.01,3.865,4.62,5.575):
        m.pipe('Brass',[r.point(v,a,.002) for v in views],.011,5)
    m.part='BoundScales'
    n=58
    for k in range(1,n):
        v=k/n
        rad=r.frame(v)[-1]
        start=len(m.f),len(m.uv)
        if k<7 or k%3==0:
            hoops=[r.point(v,a,.006) for a in arc(0,tau,24)[:-1]]
            m.pipe(narrow,hoops,.0145,6,closed=True)
        # Pressed scallops, broad in front and gathered under the adjacent rib.
        if k>=4:
            for j in range(8):
                a0=(j-.5+(k%2)*.5)*tau/8.
                ts=arc(-1,1,6)
                def tip(t,lift,stem):
                    return r.point(v+(.44*t*t+stem)/n,a0+t*.394,lift+.009*(1-t*t))
                grid=[[tip(v0,h,g) for v0 in ts] for h,g in ((.016,-.51),(.031,-.431),(.008,-.142))]
                wick(m,glint if j in (1,2,4,7) and k%2==0 else narrow,grid,
                     [[(v+.41*t*t/n,t*.09) for t in ts]]*3)
                if k%2==1:
                    pin=r.point(v-.026/n,a0,.012)
                    m.melon('Brass' if j%2 else glint,pin,.023,.026,.023,6,3)
        if k>=4 and k%2==0 and k<55:
            # Back crest, built over the transverse wooden hoops.
            a=1.508+.187*sin(tau*v*6)
            pts=[r.point(v,a,-.021),r.point(v-.003,a,.089),r.point(v-.012,a,.221),
                 r.point(v-.017,a,.337+.058*sin(k))]
            flag(m,glint,pts,[.117,.104,.052,.004],7,2)
            flag(m,narrow,[r.point(v+.005,a,.006),pts[1],pts[2],pts[3]],
                 [.079,.059,.026,.004],7,2)
        hand_paint(m,start,v)
    start=len(m.f),len(m.uv)
    q=r.centres[0]
    for j in range(-2,3):
        a=q+V((.18,j*.137,-.081))
        b=a+V((-.22,.11*j,-.23))
        c=b+V((-.237,-.16*j,-.21))
        flag(m,glint if j%2 else silk,[q,a,b,c],[.083,.139,.078,.004],7)
    hand_paint(m,start,.004)

def lion_face(m,s):
    scarlet=s<0
    base='FlameSilk' if scarlet else 'LagoonSilk'
    bead='HoneySilk' if scarlet else 'FrostSilk'
    trim='ReedFlame' if scarlet else 'DeepCeladon'
    dark='LanternShadow'
    m.part='DragonHead'
    def q(*a):
        return V(t.snout(s,*a))
    def flagpole(key,pts,r,n=9,w=4):
        flag(m,key,[q(*p) for p in pts],r,n,w)
    def section(key,sections,sides=18):
        rows=[]
        for item in sections:
            along,up,wide,thick,*power=item
            def fold(a):
                return math.copysign(abs(a)**power[0],a) if power else a
            rows.append([q(along,wide*fold(cos(a)),up+thick*fold(sin(a))) for a in arc(0,tau,sides)[:-1]])
        m.profile(key,rows,True,True)
    start=len(m.f),len(m.uv)
    # Profiled bridge, brow and the short cylindrical socket at the tip.
    section(base,[(-.661,.04,.29,.286),(-.57,.077,.491,.448),(-.371,.098,.606,.556),
                  (-.132,.076,.657,.612,.86),(.116,.069,.624,.524,.81),
                  (.313,.015,.55,.382,.66),(.556,.014,.436,.225,.72),
                  (.862,.037,.384,.197,.81),(1.077,.078,.434,.248,.84),
                  (1.203,.085,.381,.193),(1.252,.064,.284,.127)],22)
    section(trim,[(-.524,-.279,.417,.238),(-.114,-.342,.481,.181),(.226,-.366,.371,.108),
                  (.528,-.541,.294,.099),(.839,-.594,.306,.108),(1.055,-.578,.274,.12),
                  (1.141,-.528,.152,.052)],18)
    section('FlameSilk',[(.204,-.357,.278,.052),(.453,-.459,.243,.066),(.763,-.529,.246,.073),
                         (1.103,-.496,.173,.062)],12)
    # Glazed flume is visible behind the water. The lower jaw ends below it.
    m.rod('Brass',q(.201,0,-.281),q(*t.NOZZLE),.141,16,.121)
    m.rod(dark,q(1.051,0,-.311),q(1.068,0,-.311),.097,18)
    m.ring('Brass',q(*t.NOZZLE),.117,.016,18,q(1,0,0)-q(0,0,0))
    for hand in [-1,1]:
        h=hand
        def f(key,pts,r,n=9,w=4):
            flagpole(key,[(i,h*j,k) for i,j,k in pts],r,n,w)
        # Jaw rims and ruyi-shaped upper lip.
        f(bead,[(-.234,.461,-.261),(.136,.507,-.212),(.398,.439,-.178),(.778,.354,-.156),
                (1.141,.327,-.109),(1.233,.182,-.081),(1.237,0,-.072)],
                [.026,.078,.063,.056,.059,.063,.037])
        f('Brass',[(-.177,.486,-.288),(.202,.377,-.392),(.49,.301,-.531),(.834,.295,-.61),
                   (1.094,.223,-.568),(1.115,0,-.549)],[.054,.047,.056,.036,.046,.049])
        for j in range(4):
            x=.458+j*.179
            z=-.183+.018*j
            f('WaxLight',[(x,.36-j*.014,z),(x+.023,.373-j*.012,z-.085),
                          (x-.007,.367-j*.015,z-(.228 if j==3 else .131))],
                      [.059 if j==3 else .042,.03,.004],8,2)
        f(bead,[(.912,.222,-.582),(.95,.233,-.454),(.931,.241,-.366)],[.058,.033,.004])
        # Flaring cheek fins. Lit shanks are held in darker frames.
        for j in range(5):
            p=(-.016,.463,.076-j*.086)
            b=(-.169,.756,.334-j*.167)
            c=(-.46,.88+.052*sin(j),.447-j*.242)
            d=(-.818,.951,.542-j*.266)
            f(trim,[p,b,c,d],[.102,.124,.081,.003],10)
            f(base if j%2 else bead,[p,(b[0]+.063,b[1],b[2]-.017),
                         (c[0]+.027,c[1],c[2]-.032),d],[.096,.092,.065,.003],8)
        f('Brass',[(-.117,.537,.198),(.21,.552,.091),(.251,.554,-.16),
                   (.019,.684,-.217),(-.12,.731,-.081),(-.026,.763,-.009),(.048,.758,-.071)],
                  [.026,.053,.048,.044,.037,.032,.021],8)
        # Nostrils have a raised half moon round each dark cup.
        m.melon(trim,q(1.118,.233*h,.147),.188,.181,.143,12,7)
        m.melon(dark,q(1.223,.237*h,.218),.106,.105,.082,10,6)
        f(bead,[(1.304,.137,.134),(1.299,.146,.262),(1.21,.221,.342),(1.102,.318,.314),
               (1.051,.384,.189),(.923,.342,.118),(.901,.294,.18)],
               [.035,.046,.041,.042,.049,.041,.018],8)
        # Face each eye partly out and partly forward. Both are clear at street level.
        eye=q(.311,.457*h,.272)
        gaze=(q(.932,.902*h,.22)-eye).normalized()
        m.melon(trim,eye,.282,.265,.276,16,9)
        m.melon('WaxLight',eye+gaze*.088,.247,.234,.226,16,9)
        pupil=eye+gaze*.299
        m.ring('HoneySilk',pupil-gaze*.037,.134,.026,16,gaze)
        m.melon(dark,pupil,.113,.104,.118,14,8)
        m.melon('WaxLight',pupil+gaze*.089+V((-.01,-.026,.068)),.033,.036,.036,8,5)
        # Inward-pointing brow sweeps to a fork above the cheek.
        f(trim,[(.51,.056,.29),(.541,.296,.466),(.292,.512,.628),(.008,.68,.739),
                (-.332,.834,.774),(-.543,.867,.969)],[.067,.114,.148,.127,.069,.006],11)
        f(bead,[(.59,.038,.256),(.613,.237,.452),(.411,.551,.652),(.181,.721,.781),
              (-.133,.837,.832),(-.314,1.004,.989)],[.053,.079,.093,.079,.046,.003],9)
        f('HoneySilk',[(.488,.135,.401),(.331,.366,.694),(.206,.493,.859),
                   (.169,.633,1.01)],[.047,.085,.044,.006],8)
        # Tines in beaten gold sit behind the eyebrows.
        f('Brass',[(-.29,.296,.44),(-.354,.381,.758),(-.481,.508,1.026),
                    (-.756,.642,1.193),(-1.02,.71,1.257),(-1.283,.832,1.472)],
                    [.137,.137,.096,.081,.053,.006],11)
        f('HoneySilk',[(-.491,.521,1.009),(-.382,.615,1.27),(-.352,.714,1.497),
                      (-.447,.82,1.69)],[.089,.071,.037,.006])
        f('Brass',[(-.869,.67,1.225),(-.746,.832,1.412),(-.781,.912,1.567)],[.061,.042,.004])
        f(bead,[(-.444,.462,.54),(-.76,.658,.758),(-.928,.777,.961),(-1.124,.92,.929)],
             [.113,.138,.064,.006])
        # Equal and opposite whiskers never run over the nozzle.
        f('HoneySilk',[(.988,.306,.04),(1.094,.572,.01),(1.119,.918,-.108),(.93,1.266,-.137),
                      (.743,1.539,.029),(.763,1.536,.267),(.954,1.391,.313),
                      (1.038,1.302,.175),(.983,1.321,.096)],
                    [.061,.042,.029,.028,.03,.028,.025,.018,.004],8,5)
        f('Brass',[(.997,.31,.058),(.721,.661,-.016),(.578,.951,-.19),
                    (.516,1.171,-.182),(.501,1.383,-.061)],[.041,.031,.028,.021,.005])
        # Strips of wind comb under the lantern. The centre stream clears them.
        for j in range(4):
            u=.102+j*.06
            x0=1.023-.171*j
            f(base if j!=2 else bead,[(x0,u,-.618),(x0-.05,u+.022,-.836),
                 (x0-.193,u+.093,-1.08+j*.073),(x0-.304,u+.123,-1.262+j*.12),
                 (x0-.288,u+.138,-1.377+j*.126)],[.071,.069,.064,.037,.004],8)
    fwd=(q(1,0.,0.)-q(0.,0.,0.)).normalized()
    m.melon('Brass',q(.09,0,.573),.144,.178,.117,14,6)
    m.melon(bead,q(.162,0,.654),.104,.128,.119,12,6)
    flagpole('HoneySilk',[(.843,0,.217),(.612,0,.291),(.406,0,.401),(.227,0,.521)],
              [.024,.066,.063,.043],9)
    hand_paint(m,start,1.)

def dragon(s):
    m=Kit('FeastAmber' if s<0 else 'FeastAzure')
    r=Ribs(s)
    print(m.name,'lit length',round(r.L,3),'nozzle',t.snout(s,*t.NOZZLE))
    hide(m,r)
    lion_face(m,s)
    x,y,z=t.PARTS[m.name]
    m.v=[(i-x,j+y-t.Y,k-z) for i,j,k in m.v]
    return m
