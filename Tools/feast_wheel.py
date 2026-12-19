"""The turning lantern and its two windlasses. Local origin for each moving part.
Horse reliefs are pierced by hand in the angular coordinates of the lantern."""
from bian_mesh import *
from lamp_dragon import hand_paint,flag,briar
import mountain as t

def polar(a,r=1.):
    return V((r*cos(a),r*sin(a),0))

def foot(m,key,z,r,h,top=1.,n=32):
    m.rod(key,(0.,0.,z),(0.,0.,z+h),r,n,r*top)

def chased(m,station,fn):
    start=len(m.f),len(m.uv)
    fn()
    hand_paint(m,start,station)

def gallop(m,angle,phase,notched=False):
    """An articulated running horse on the outside of a bent paper panel.
    Consecutive panels show foreleg extension, suspension and gather."""
    ink='LanternShadow'
    oxide='ReedFlame'
    def pos(rise,across,step=0.):
        # relief on the 1.34 m ring. Move out from the cylinder to retain
        # the narrow negative spaces between legs under oblique views.
        return polar(angle+rise/1.35,1.354+step)+Z*(across+.041)
    def line(items,w,key=ink,lift=.022,n=8):
        flag(m,key,[pos(i,j,lift) for i,j in items],w,n,3)
    # Rump, tucked waist, breast and crest.
    line([(-.362,.022),(-.272,.044),(-.122,.022),(.073,.01),(.205,.012),(.264,.031)],
         [.079,.159,.136,.147,.157,.092],ink,-.019,11)
    line([(.151,.029),(.206,.131),(.239,.239),(.307,.308),(.366,.289)],
          [.161,.123,.098,.087,.026],ink,.001,10)
    line([(.294,.301),(.366,.266),(.413,.209),(.482,.177)],
          [.082,.077,.056,.042],ink,.021,9)
    # The carver in the gallery admits losing the last ear tip.
    if notched:line([(.3,.307),(.293,.356),(.297,.365)],[.038,.03,.023])
    else:line([(.3,.307),(.293,.376),(.321,.44)],[.038,.028,.002])
    line([(.334,.307),(.356,.366),(.419,.398)],[.033,.026,.002])
    m.melon('HoneySilk',pos(.351,.273,.101),.017,.017,.016,7,4)
    line([(.259,.304),(.162,.311),(.051,.256),(-.099,.24)],
          [.044,.05,.04,.006],oxide,.055)
    for i in range(4):
        z=.264-.033*i
        line([(.21,z),(.086-i*.019,z+.01),(.022-.033*i,z-.026),(-.051-i*.024,z-.015)],
             [.04,.029,.019,.003],ink,.052)
    for i in range(3):
        h=.046+.068*i
        line([(-.26,.099),(-.39,h),(-.521,h-.008),(-.587,h+.05)],
             [.048,.045,.03,.004],ink if i!=1 else oxide,.032)

    # Contact, recoil, suspension and extension. Keep a visible space
    # between the front and hind pairs on the gathered key.
    for near in (0,1):
        a=phase+near*1.618
        reach=sin(a);rise=cos(a)
        knee=(.284+.112*reach,-.158+.063*rise)
        toe=(.24+.27*reach,-.362+.107*rise+.086*abs(reach))
        ankle=mid((*knee,0),(*toe,0),.818)
        j=.09 if near else .0
        line([(.189,-.047),knee,(ankle.x,ankle.y),toe,(toe[0]+.041,toe[1]-.017)],
              [.069,.039,.024,.036,.021],ink if near else oxide,j)
        thigh=(-.197-.071*reach,-.12+.016*rise)
        hock=(-.323-.109*reach,-.196-.059*rise)
        rear=(-.228-.249*reach,-.402+.064*rise+.098*abs(reach))
        line([(-.267,.034),thigh,hock,rear,(rear[0]+.033,rear[1]-.01)],
              [.118,.077,.041,.03,.024],ink if near else oxide,j)
    # Tack and curling reins. Gold stitching makes thin legs legible against dusk.
    line([(-.217,.136),(-.181,.009),(-.098,-.057),(.02,.007),(.041,.142)],
         [.042,.05,.049,.05,.039],oxide,.116,7)
    line([(-.234,.088),(-.086,.078),(.078,.116)],[.024,.019,.024],'HoneySilk',.164)
    line([(.15,.197),(.245,.071),(.187,-.104)],[.018,.016,.011],'Brass',.149)
    line([(.452,.19),(.339,.101),(.112,.146),(.093,.197)],[.011,.011,.011,.012],ink,.067,6)
    line([(.422,.246),(.382,.181),(.417,.159)],[.013,.016,.012],'HoneySilk',.09)

def roundel():
    m=Kit('FeastRoundel')
    m.part='Painted Gauze'
    start=len(m.f),len(m.uv)
    # Radius increases to a wide circular belt for the horse scenes.
    m.lathe('HoneySilk',(0,0,0),[(-.821,.704),(-.742,.959),(-.664,1.216),
            (-.561,1.312),(-.494,1.344),(.55,1.344),(.68,1.317),(.811,1.227),
            (.901,1.063),(.958,.792)],64)
    hand_paint(m,start,.009)
    for z,r,key in [(-.82,.719,'Brass'),(-.665,1.22,'Vermilion'),(-.541,1.313,'Brass'),
                    (-.484,1.346,'LanternShadow'),(.555,1.346,'LanternShadow'),(.612,1.338,'Brass'),
                    (.81,1.213,'Vermilion'),(.954,.813,'Brass')]:
        m.ring(key,(0.,0.,z),r,.029,60)
    for j in range(32):
        a=j*tau/32
        for s in (-1,1):
            z=.045
            m.pipe('Brass',[polar(a,r)+Z*(z+s*h) for h,r in [(.512,1.352),(.599,1.299),
                  (.699,1.192),(.78,1.029),(.885,.746)]],.021,6)
            # Short strings of round cabochons at the points of the fret.
            p=polar(a,1.302)+Z*(z+s*.658)
            m.melon('DeepCeladon' if j%2 else 'Vermilion',p,.067,.073,.068,8,4)
    for j in range(6):
        m.part='Horse %d'%j
        a=j*tau/6
        chased(m,.008,lambda:gallop(m,a,.603+j*tau/6,notched=(j==5)))
        p=polar(a+tau/12,1.349)
        m.rod('ReedFlame',p-Z*.491,p+Z*.562,.022,7)
        for z in (-.327,.417):
            m.melon('ReedFlame',p+Z*z,.047,.043,.068,7,4)
    return m

def summit():
    """Fixed canopy and throne. The spindle below turns the tied gauze belt."""
    m=Kit('FeastSummit')
    m.part='Porcelain Seat'
    # Apply a pivot at the foot of the upper timber. The raised rim at 11.33
    # leaves 80 mm under the lowest part of the turning lantern.
    z0=t.PARTS[m.name][2]
    mount=t.MAST[2]-z0
    for key,h,r,b in [('Charred',.28,.846,1.078),('Vermilion',.47,1.076,1.144),
                        ('Brass',.56,1.103,1.123),('DeepCeladon',.61,.994,.914),('ReedFlame',.8,.954,.828)]:
        foot(m,key,h,r,.128,b,24)
    foot(m,'Charred',.113,.487,2.919,.74)
    m.part='Lotus Throne'
    for j in range(28):
        a=j*tau/28
        r=polar(a)
        tangent=Z.cross(r)
        low=j%2==1
        def leaf(u,v,k=.0):
            distance=.826+.492*u-.091*u**2+.114*sin(pi*u)-.053*v*v
            h=.482+.344*u*u+(.0 if low else .174)+.117*u+.102*sin(pi*u)*(1.-v*v)
            return r*(distance+k)+tangent*((.142+.112*sin(pi*u))*(1-u**5)*v)+Z*h
        us=arc(0,.982,8)
        vs=arc(-1.,1.,6)
        m.patch('DeepCeladon' if low else 'ReedFlame',[[leaf(u,v) for u in us] for v in vs],True)
        m.pipe('Brass',[leaf(u,-1.) for u in us]+[leaf(u,1.) for u in us[::-1]],.0145,6)
        m.pipe('Jade' if low else 'Brass',[leaf(u,0.,.012) for u in us],.019,6)
    # Cross bars to the trusses. Sockets support the two ends of the light strings.
    for side in [-1,1]:
        p=V((-.529,side*2.493,1.019))
        m.beam('Vermilion',(-.541,side*.47,.543),(-.541,side*2.674,.543),.196,.181)
        m.beam('Charred',(.172,side*2.492,.514),(-.541,side*2.492,.57),.19,.161)
        m.beam('Brass',(-.529,side*1.174,.562),p,.083,.101)
        m.lathe('ReedFlame',p,[(h,r) for h,r in [(-.51,.101),(-.388,.158),(-.241,.131),
                   (-.17,.193),(-.083,.29),(.067,.33),(.103,.183)]],16)
        for h,r in ((-.376,.159),(-.172,.197),(.076,.323)):
            m.ring('Brass',p+Z*h,r,.023,16)
        m.lathe('Brass',p,[(.079,.167),(.194,.123),(.299,.054)],12)
    m.part='Octagon'
    m.post('Brass',0.,0.,mount+.851,.402,.395,16)
    foot(m,'Vermilion',mount+1.019,.938,.103,1.236)
    # A faceted folding umbrella. Four upturned cloth peaks alternate with low ones.
    def eave(j,v,u=1.):
        a=j*tau/8
        wing=polar(a)*(1-v)+polar(a+tau/8)*v
        flute=.5+.5*cos(tau*v)
        length=.136+u*(1.916+.14*flute*u)
        height=mount+1.211+.271*flute*u*u+.989*pow(1.-u,1.7)
        return wing*length+Z*height
    for j in range(8):
        # p goes clockwise as seen from the inside.
        grids=[[eave(j,a,u) for a in arc(0,1,10)] for u in arc(0,1,8)]
        m.patch('ReedFlame' if j%2 else 'DeepCeladon',grids,True,True)
        m.patch('Vermilion',[[p-Z*.042 for p in row] for row in grids],True)
        rib=[row[0] for row in grids]
        m.pipe('Brass',rib,.056,8)
        for i in [2,4,5,6,8]:
            m.pipe('Bamboo',[row[i]-Z*.047 for row in grids],.026,6)
        m.pipe('Brass',grids[-1],.047,7)
        m.pipe('Brass',[p+Z*.023 for p in grids[-2]],.021,6)
        p=rib[-1]
        m.melon('Brass',p,.092,.092,.109)
        flag(m,'Brass',[p,p+polar(j*tau/8,.127)+Z*.145,p+Z*.339+polar(j*tau/8,.17)],[.068,.043,.004],8)
        q=p-Z*.164
        m.rod('Brass',p,q,.015,6)
        k=len(m.f),len(m.uv)
        m.lathe('HoneySilk',q,[(-.28,.052),(-.239,.127),(-.128,.141),(-.053,.131),(.021,.05)],12)
        hand_paint(m,k,.006)
        for h,r in ((0.,.081),(-.284,.071)):
            m.ring('Brass',q+Z*h,r,.025,12)
        m.rod('Vermilion',q-Z*.291,q-Z*.599,.032,7,.053)
    m.part='Flame Jewel'
    top=Z*(mount+2.086)
    m.lathe('Brass',top,[(-.25,.224),(-.027,.339),(.084,.286),(.181,.143),(.264,.17),(.312,.216)],20)
    p=top+Z*.59
    k=len(m.f),len(m.uv)
    m.melon('WaxLight',p,.339,.339,.353,18,11)
    hand_paint(m,k,.017)
    for j in range(12):
        r=polar(j*tau/12.)
        tangent=Z.cross(r)
        flag(m,'Brass',[p+r*.158-Z*.309,p+r*.326-Z*.207,p+r*.397+Z*.072+tangent*.09,
                     p+r*.224+Z*.412+tangent*.118,p+r*.209+Z*.566],[.031,.046,.047,.034,.004],8)
    m.lathe('Brass',p,[(.311,.092),(.397,.142),(.47,.089),(.878,.014)],14)
    return m

def reel():
    """The handwheel, spindle, and driving capstan, centred on the gallery side."""
    m=Kit('FeastReel')
    m.part='Winding grip'
    m.rod('Timber',(-.794,0,0),(.127,0,0),.124,16)
    for x,r in [(-.496,.216),(-.308,.188),(-.058,.198),(.064,.171),(.135,.111)]:
        m.rod('Brass',(x-.051,0,0),(x,0,0),r,16,r*.947)
        m.ring('Burnished',(x,0,0),r*.95,.011,18,X)
    m.rod('ReedFlame',(-.143,0,0),(.061,0,0),.178,14)
    m.rod('Jade',(.131,0,0),(.189,0,0),.084,10,.063)
    for r,th,k in [(.271,.016,'Brass'),(.696,.031,'Jade'),(.739,.082,'Vermilion'),
                     (.791,.034,'Brass'),(.835,.03,'Charred')]:
        m.ring(k,(0,0,0),r,th,48,X)
    for j in range(12):
        a=j*tau/12
        d=Y*cos(a)+Z*sin(a)
        e=X.cross(d)
        m.rod('Timber',d*.146,d*.947,.057,9,.043)
        for r in (.226,.61,.843,.911):
            m.rod('Brass',d*r,d*(r+.036),.062,8,.061)
        b=X*.077+d*.74
        m.rod('Burnished',b-X*.035,b+X*.023,.033,9,.024)
        m.pipe('Brass',[X*.016+d*.247,d*.427+e*.076,d*.57+e*.128,d*.69+e*.079],.019)
    m.ring('Vermilion',(0,0,0),.346,.047,40,X)
    for j in range(8):
        a=j*tau/8.
        v=(Y*cos(a)+Z*sin(a))*.346
        m.rod('Vermilion',v,v+X*.212,.031,10)
        m.rod('Brass',v+X*.044,v+X*.069,.041,10)
        m.rod('Burnished',v+X*.208,v+X*.237,.043,10,.033)
    # Twin grooved rollers carry the return belt to the header.
    for x in (-.428,-.378):
        m.rod('Timber',(x-.031,0,0),(x+.031,0,0),.327,32)
        m.ring('Brass',(x-.026,0,0),.327,.013,32,X)
    return m

def pulley():
    m=Kit('FeastRoll')
    m.part='Return roller'
    for s in (-1,1):
        a=X*(s*.228)
        m.ring('Vermilion',a,.409,.036,28,X)
        m.ring('Brass',a,.45,.017,28,X)
        m.rod('Charred',a*.42,a*1.864,.127,10,.081)
        for j in range(8):
            d=Z*cos(tau*j/8)+Y*sin(tau*j/8)
            m.rod('Oak',a+d*.055,a+d*.407,.048,7,.034)
            m.rod('Burnished',a+d*.31,a+d*.35,.043,7)
    m.rod('Oak',(-.212,0,0),(.212,0,0),.167,16)
    # Smaller pulley co-rotates with the open gallery-side driving axle.
    m.rod('Charred',(.291,0,0),(.936,0,0),.081,12)
    m.rod('Timber',(.813,0,0),(.912,0,0),.327,32)
    for x in (.813,.912):
        m.ring('Brass',(x,0,0),.324,.026,32,X)
    return m

def cup():
    """One copper water box with a cross pin. Local up follows the belt."""
    m=Kit('FeastBucket')
    # A relief opening on the outer wall. The two moving ropes run just beyond the pins.
    m.rod('Brass',(-.239,0.,0.),(.239,0.,0.),.019,8)
    for x in (-.228,.228):
        m.rod('Charred',(x-.023,0.,0.),(x+.023,0.,0.),.039,7)
        m.box('Brass',(x*.845,0.,.012),(.023,.133,.188))
    m.box('Vermilion',(0.,0.,-.104),(.397,.169,.032))
    for s in (-1,1):
        y=s*.082
        m.box('Vermilion',(0,y,0),(.385,.013,.209))
        m.box('Brass',(0,y,.103),(.416,.024,.027))
        for p in (-.117,.117):
            m.box('Brass',(p,y*1.082,.003),(.026,.014,.193))
        m.rod('Burnished',(0.,y*.931,.002),(0.,y*1.154,.002),.041,10)
    return m
