"""The lantern players' booth. Portable timber proscenium, cut hide ornaments,
riveted puppets, trailing silk, paired canopies and tables on the south walk.
Local +Y faces the watching street. All dimensions in metres.
"""
from bian_jewelstall import *
from bian_drapery import DYES
from math import sinh

INK='HideInk'
RED='HideRed'
LIGHT='HideLight'
OCEAN='HideBlue'
GILT='HideGold'
FACE='HideClay'
BACK='PaperScreen'

class Hide:
    """Small ornamental pieces cut independently and layered on a thin core.
    A silhouette is extruded and retains its actual edge in close shots.
    """
    def __init__(self,m,at=(0.,0.,0.),k=1.):
        self.m,self.o,self.k=m,V(at),k

    def p(self,a,b,layer=0.):
        return self.o+V((a,layer,b))*self.k

    def cut(self,key,poly,d=0.,thick=.006):
        # Normal at larger y must be +Y. Compensate for Blender's reflection
        # in Kit.ids. Do not put any screen-sized transparent billboards here.
        pts=[(x,z) for x,z in poly]
        if pts[0]==pts[-1]:pts=pts[:-1]
        if sum(a*w-b*x for (a,b),(x,w) in each(pts,True))>0:pts.reverse()
        back=self.m.ids([self.p(a,b,d-thick) for a,b in pts])
        front=self.m.ids([self.p(a,b,d) for a,b in pts])
        self.m.face(key,front)
        self.m.face(key,back[::-1])
        for j in range(len(pts)):
            self.m.face(key,[back[j-1],back[j],front[j],front[j-1]])

    def line(self,key,seq,d=.003,r=.007,closed=False):
        self.m.pipe(key,[self.p(a,z,d) for a,z in seq],r*self.k,5,Y,closed)

    def disc(self,key,x,z,r,d=.0,n=22):
        self.m.rod(key,self.p(x,z,d-.012),self.p(x,z,d),r*self.k,n)

    def outline(self,key,seq,d=.008,r=.007):
        self.line(key,seq,d,r,True)

    def ring(self,key,x,z,r,d=.004,w=.008,n=24):
        self.line(key,[(x+cos(a)*r,z+sin(a)*r) for a in arc(0,tau,n)[:-1]],d,w,True)

    def joint(self,x,z,r=.035):
        self.disc(INK,x,z,r*1.25,.016)
        self.disc(GILT,x,z,r,.022)
        self.disc(INK,x,z,r*.46,.028,12)

    def eye(self,x,z,r):
        self.disc(INK,x,z,r*1.22,.014)
        self.disc(LIGHT,x,z,r,.017)
        self.disc(INK,x+r*.24,z,r*.692,.024)
        self.disc(LIGHT,x+r*.34,z+r*.28,r*.171,.026,9)

    def curl(self,x,z,r,turn=-1.,d=.004):
        self.line(GILT,[(x+cos(a)*r*a*.079,z+turn*sin(a)*r*a*.079) for a in arc(.1,12.62,33)],d,min(.008,.12*r))

    def crest(self,x,z,s,d=.0):
        points=[(-.229,-.007),(-.097,.036),(.016,.168),(.085,.177),
                (.158,.147),(.189,.103),(.181,.059),(.152,.053),(.119,.102),
                (.074,.096),(.035,.034),(-.014,.012)]
        self.cut(RED,[(x+s*a,z+s*b) for a,b in points],d)
        self.line(GILT,[(x+s*a,z+s*b) for a,b in points[1:7]],d+.009,.007)

def shade_roof():
    m=Kit('PearCloud')
    roof(m,4.32,8.728,3.93,1.179,.609,temple=True)
    for y in [-3.236,-1.73,0.,1.73,3.236]:
        for side in (-1,1):
            brackets(m,side*1.077,y,3.812,side,.497,True)
    return m

def backing(m):
    # The small touring theatre travels in three lacquer chests. Braced flush
    # with the wall, they do not take away from the walking space behind it.
    m.part='Travelling case'
    for i in range(3):
        x=(i-1)*2.089
        m.box('Timber',(x,-1.083,.373),(1.932,.348,.681))
        m.box('Deck',(x,-1.085,.702),(2.05,.39,.067))
        for s in (-1,1):
            m.box('Iron',(x+s*.73,-1.272,.359),(.067,.024,.627))
            for z in (.131,.603):
                m.melon('Brass',(x+s*.73,-1.293,z),.021,.017,.021,7,4)
            m.box('Charred',(x+s*.919,-1.286,2.188),(.091,.055,2.923))
        m.box('Brass',(x,-1.279,.517),(.145,.044,.223))
        m.ring('Iron',(x,-1.326,.479),.064,.013,12,Y)
        # Hanging pennons show the three movements of the play, visible
        # from the lane behind the screen.
        m.box('Sealed',(x,-1.144,2.227),(1.571,.051,2.43))
        for s in (-1,1):
            m.box('Ochre',(x+s*.711,-1.177,2.224),(.022,.023,2.331))
            m.rod('Bamboo',(x-.869,-1.176,2.227+1.211*s),(x+.869,-1.176,2.227+1.211*s),.034,9)
            for z in (1.289,3.17):
                m.rod('Brass',(x+s*.519,-1.173,z),(x+s*.519,-1.209,z),.053,13)
        m.rod('Charred',(x,-1.179,2.227),(x,-1.185,2.227),.622,38)
        m.ring('Ochre',(x,-1.203,2.227),.602,.018,36,Y)
        for j in range(8):
            t=tau*j/8.
            X0=x+.537*cos(t)
            Z0=2.227+.537*sin(t)
            m.rod('Brass',(X0,-1.186,Z0),(X0,-1.215,Z0),.023,9)
        def crest(pts,key='Burnished',r=.022):
            m.pipe(key,[(x+a,-1.213,2.227+b) for a,b in pts],r,7,Y)
        if i==0:
            crest([(.257,.024),(.097,.182),(-.17,.147),(-.401,.037),(-.283,-.104),(.016,-.136),(.257,.024),(.41,.206),(.377,.013),(.431,-.167),(.257,.024)])
            crest([(.077,.164),(.172,.31),(-.109,.151)],'Brass')
            m.ring('Brass',(x-.214,-1.212,2.251),.051,.019,12,Y)
        elif i==1:
            crest([(-.404,.09),(-.172,.214),(0,.314),(.172,.214),(.404,.09)])
            crest([(-.342,-.314),(.342,-.314)])
            for s in [-1,1]:
                crest([(.199*s,-.302),(.199*s,.169)],'Ochre')
        else:
            crest([(-.45,.226),(-.196,.191),(.036,.309),(.146,.131),(.341,.053),(.201,-.23),(-.167,-.263),(-.292,-.084),(-.101,.022),(.036,-.082)],'Burnished',.031)
            crest([(-.305,.2),(-.276,.37),(-.127,.196)])
            m.ring('Brass',(x-.192,-1.212,2.312),.048,.017,12,Y)
    for z in (.831,3.654,3.867):
        m.beam('Oak',(-3.36,-1.206,z),(3.36,-1.206,z),.129,.117)

def shade_booth():
    m=Kit('ShadowStand')
    backing(m)
    m.part='Folded wood'
    m.box('Sealed',(0,-.981,2.076),(6.847,.159,4.112))
    for x in (-3.227,0,3.227):
        m.post('OldLacquer',x,-1.129,.022,3.858,.119,15)
    for side in (-1,1):
        x=side*3.246
        m.post('Sealed',x,1.071,.101,3.733,.137,18,.123)
        m.box('Charred',(x,0.,1.995),(.184,2.128,3.848))
        m.box('Elm',(x+side*.168,.001,2.017),(.094,2.047,3.718))
        for z,h,dye in [(.186,.216,'Stone'),(.444,.136,'Timber'),(1.053,.149,'Sealed'),(3.614,.209,'Sealed')]:
            m.box(dye,(x+side*.208,0,z),(.074,2.154,h))
        for j in range(-6,7):
            m.box('Brass' if j%3 else 'Oak',(x+side*.208,j*.149,2.618),(.038,.021,1.823))
        m.lathe('Gritstone',(x,1.074,.008),[(0,.237),(.154,.228),(.227,.173),(.251,.178)],10)
        for z in (.374,1.01,3.399,3.718):
            m.post('Brass',x,1.071,z,.069,.147,14)
        ornament(m,(x,1.213,2.288),.188,'Brass','Sealed',8)
    for z,w,h,d in [(.188,7.08,.325,2.49),(.622,6.513,.692,2.348),(1.012,6.972,.139,2.632)]:
        m.box('Stone' if z<.2 else 'Elm',(0,0.,z),(w,d,h))
    m.part='Panels'
    for j in range(-3,4):
        x=.854*j
        m.box('Reserve',(x,1.193,.648),(.799,.062,.509))
        for k in (-1,1):
            m.box('Brass',(x+k*.402,1.256,.653),(.031,.063,.509))
        ornament(m,(x,1.241,.641),.205,'Brass','Sealed',6 if j%2 else 8)
        for side in (-1,1):
            m.melon('Burnished',(x+.304*side,1.256,.644),.027,.031,.032)
    for y in (-1.16,1.21):
        for z,h,w,material in [(3.713,.246,6.753,'Sealed'),(3.858,.068,6.972,'GoldCord'),
                             (3.966,.154,7.315,'OldLacquer'),(4.149,.151,7.65,'Vermilion')]:
            m.box(material,(0,y,z),(w,.191,h))
    m.part='Parchment'
    # Single measured UV across the unbroken tensioned cloth.
    pts=[(-3.141,.776,1.036),(-3.141,.776,3.776),(3.141,.776,3.776),(3.141,.776,1.036)]
    m.face(BACK,m.ids(pts),[(0,0),(0,1),(1,1),(1,0)])
    for s in (-1,1):
        m.box('Indigo',(s*3.076,1.123,2.341),(.184,.146,2.65))
        m.box('GoldCord',(s*2.988,1.171,2.341),(.03,.075,2.63))
        m.box('Charred',(s*2.966,1.109,2.316),(.034,.151,2.626))
        curtain(m,'Sealed',(s*3.22,1.221,3.727),.493,2.551,.016,.044,pi*.5,n=18)
        # These two inner flaps actually occlude the puppet entry and exit.
        m.box('Sealed',(s*3.274,1.114,2.342),(.473,.151,2.701))
        hang_chain(m,s*3.54,1.452,4.221,3,.823,'JewelPaper')
        m.rod('Burnished',(s*3.19,1.217,4.187),(s*3.684,1.521,4.154),.035,8)
        lamp(m,s*2.792,-1.51,3.192,.898,'Paper',False,.64)
        m.rod('Bamboo',(s*2.792,-.956,4.052),(s*2.792,-1.608,4.052),.041,8)
    m.part='Silks'
    for j in range(9):
        x=(j-4)*.731
        def drape(u,v):
            q=x+u*.3655
            f=.148+.135*cos(u*pi/2.)+.074*(1-abs(j)/4.)
            return V((q,1.321+v*.036*cos(3.*u*pi),3.879-f*v))
        m.patch('Sealed' if j%2==0 else 'Indigo',[[drape(u,v) for u in arc(-1,1,19)] for v in arc(0.,1.,4)],True)
        m.pipe('GoldCord',[drape(u,.941) for u in arc(-1,1,23)],.009,5)
        ornament(m,(x,1.374,3.721),.114,'Brass','Sealed',6)
        if j!=4:tassel(m,(x-.356,1.34,3.603),.024,.127)
    m.box('Ink',(0,1.043,1.09),(6.171,.241,.141))
    m.box('Burnished',(0,1.273,1.031),(6.867,.102,.053))
    return m

def painting():
    # A carved static layer and a separate foreground with alternating crests.
    m=Kit('PaperMountains')
    m.part='Distant mountains'
    h=Hide(m,(0.,.804,0.))
    h.disc('HideGold',-1.691,2.982,.449,-.004,48)
    h.disc('HideLight',-1.691,2.982,.402,-.001,48)
    h.ring(RED,-1.691,2.982,.38,.001,.0097,41)
    for j in range(21):
        a=tau*j/21
        h.line(RED,[(-1.691+.38*cos(a),2.982+.38*sin(a)),(-1.691+.447*cos(a),2.982+.447*sin(a))],.004,.005)
    for layer in (0,1):
        samples=[]
        for j in range(122):
            x=j*.05-3.021
            f=sin(4.71*x)+.52*sin(9*x+1.5)+.37*cos(19*x+.111*layer)+.116*sin(46.*x)
            y=1.783+.416*(1.-layer)+.31*cos(2.1*x+layer*.804)-.177*cos(1.931*x+layer*4.11)+.119*f
            samples.append((x,y))
        h.cut('HideMist' if layer==0 else 'HideHills',[(-3.021,1.121)]+samples+[(3.029,1.121)],.011*layer+.013)
        h.line('HideClay' if layer==0 else 'HideBlue',samples,.011*layer+.018,.008)
    m.part='The gate'
    g=Hide(m,(.897,.841,1.216))
    for s in (-1,1):
        x=s*.425
        for w,z in [(.046,.64),(.096,.141),(.102,1.05)]:
            g.cut(RED,[(x-w,z-.116),(x+w,z-.116),(x+w,z+.115),(x-w,z+.115)])
        g.line(INK,[(x,0),(x,1.153)],.017,.038)
        g.line(GILT,[(x-.012,.098),(x-.012,1.069)],.029,.008)
        g.line(INK,[(x,.887),(x+s*.183,1.137)],.014,.024)
    g.cut(INK,[(-.676,1.077),(-.75,1.201),(-.467,1.175),(-.188,1.311),(.184,1.311),
               (.481,1.175),(.773,1.201),(.671,1.077)])
    g.line(GILT,[(-.741,1.187),(-.414,1.133),(.423,1.133),(.745,1.19)],.016,.012)
    g.line(RED,[(-.787,1.298),(-.753,1.216),(-.485,1.21),(-.194,1.335),(.191,1.335),(.48,1.21),(.747,1.216),(.786,1.298)],.009,.018)
    g.disc(RED,0.,1.165,.143,.02)
    g.ring(GILT,0.,1.165,.123,.027,.013)
    g.disc(GILT,0.,1.165,.053,.03)
    # Flowing water below the arch.
    for j in range(9):
        x=(j-4)*.081
        g.line(OCEAN,[(x+.012*sin(j+t*17),(1.-t)*.92+.11) for t in arc(.0,1.,27)],.012,.014)
        if not j%2:g.line(GILT,[(x,.761),(x+.011,.567),(x-.015,.351)],.023,.009)
    m.part='The pines'
    for i,x in enumerate([-2.74,-2.437,2.48,2.693,2.86,-1.946]):
        a=1.-.143*(i%3)
        o=Hide(m,(x,.874+.004*i,1.312),a)
        o.cut(INK,[(-.045,.0),(.052,.0),(.064,.617),(.021,1.013),(.062,1.261),(-.011,1.54),(-.052,1.002),(-.021,.636)])
        for j in range(5):
            k=1 if j%2 else -1
            t=.424+j*.232
            o.line(INK,[(0,t),(.143*k,t+.144),(.25*k,t+.131)],.011,.017)
            o.cut(OCEAN,[(-.054*k,t+.224),(.201*k,t+.261),(.25*k,t+.302),(.314*k,t+.223),
                       (.422*k,t+.201),(.536*k,t+.109),(.26*k,t+.143),(.0,t+.14)],.014)
            o.line(INK,[(.011*k,t+.174),(.264*k,t+.17),(.426*k,t+.132)],.022,.012)
    return m

def current():
    m=Kit('PaperBreakers')
    m.part='The shallows'
    for j in range(3):
        o=Hide(m,(0,.998+.024*j,1.124))
        x0=-3.016
        h=.335-.121*j
        shape=[(x,h+.046*cos(9.4*x+4.3*j)+.021*sin(18.8*x-2.513*j)) for x in arc(x0,-x0,114)]
        o.cut([OCEAN,'HideHills',INK][j],[(x0,-.094)]+shape+[(-x0,-.094)])
        o.line(LIGHT if j==1 else GILT,shape,.005,.011)
        for k in range(9):
            if (k+j*2)%3:o.crest(-2.65+k*.636+.124*sin(4*j),h,.587,.022)
    return m

def red_carp():
    # Bridle point at the centre. The tail and pectoral fin have their own pivots.
    m=Kit('PaperCarp')
    a=Hide(m)
    m.part='Back'
    a.cut(RED,[(-.312,.094),(-.231,.294),(-.181,.227),(-.065,.308),(.103,.18),(.008,.079)])
    shape=[(-.371,.076),(-.251,.13),(-.119,.169),(.056,.186),(.151,.172),(.277,.131),
            (.356,.064),(.384,.001),(.341,-.019),(.37,-.063),(.26,-.119),(.124,-.174),(-.049,-.166),
            (-.213,-.117),(-.332,-.066),(-.393,-.051)]
    a.cut(RED,shape,.012)
    a.outline(INK,shape,.017,.012)
    for i in range(-2,3):
        for j in range(5):
            cx=-.271+.069*j+.026*(i%2)
            r=.048
            if abs(i)==2 and j<2:continue
            a.line(GILT,[(cx+.044*cos(t),.049*i+.036*sin(t)) for t in arc(pi*.59,pi*1.41,9)],.017,.006)
    a.line(INK,[(.152+.092*cos(t),.004+.15*sin(t)) for t in arc(pi*.478,pi*1.42,14)],.018,.014)
    a.line(GILT,[(.156+.074*cos(t),.005+.147*sin(t)) for t in arc(pi*.541,pi*1.385,14)],.019,.008)
    a.eye(.243,.059,.057)
    a.line(INK,[(.346,-.037),(.392,-.096),(.347,-.157),(.241,-.207),(.218,-.228),(.245,-.261)],.018,.008)
    a.line(RED,[(.36,.048),(.396,.065),(.416,.046)],.018,.012)
    a.joint(-.323,0.,.022)
    a.joint(.048,-.067,.026)
    return m

def paddle(tail=True):
    m=Kit('CarpTrain' if tail else 'CarpFan')
    a=Hide(m)
    if tail:
        shape=[(.017,.028),(-.041,.071),(-.129,.164),(-.242,.189),(-.324,.246),
                 (-.294,.122),(-.201,.061),(-.174,.009),(-.22,-.08),(-.33,-.179),
                 (-.257,-.166),(-.186,-.139),(-.128,-.133),(-.021,-.058)]
    else:
        shape=[(.012,.02),(-.158,.019),(-.234,-.034),(-.212,-.089),(-.276,-.132),
              (-.182,-.134),(-.056,-.083),(.018,-.021)]
    a.cut(RED if tail else 'HideClay',shape)
    a.outline(INK,shape,.006,.009)
    for j in (2,3,5,7) if tail else (1,2,4,5):
        f,g=shape[j]
        a.line(GILT,[(-.011,.0),(.41*f,.27*g),(.918*f,.917*g)],.011,.005)
    a.joint(0.,.0,.021)
    return m

def river_dragon():
    m=Kit('GateDragon')
    h=Hide(m)
    m.part='Antlers'
    horn=[(-.05,.141),(-.231,.33),(-.436,.343),(-.529,.445),(-.454,.425),
          (-.399,.382),(-.299,.382),(-.346,.459),(-.279,.461),(-.221,.375),(-.136,.312),(.029,.206)]
    for k in range(2):
        seq=[(x+.178*k,z+.047*k) for x,z in horn]
        h.cut(GILT,seq,-.014*k)
        h.outline(INK,seq,.004-.014*k,.012)
    for j in range(5):
        x,z=-.119+j*.014,.176-.088*j
        h.cut(RED,[(x,z+.058),(x-.194,z+.096),(x-.338,z+.038),(x-.481,z+.086),
                 (x-.381,z-.025),(x-.239,z-.039),(x-.181,z-.101),(x,z-.109)],-.006*j)
        h.line(GILT,[(x-.329,z+.015),(x-.227,z+.036),(x-.146,z-.017),(x,z-.022)],.006-.006*j,.013)
    m.part='Brow'
    shape=[(-.218,.104),(-.148,.19),(-.119,.229),(-.033,.264),(.036,.203),(.141,.172),
           (.228,.209),(.303,.198),(.231,.142),(.289,.101),(.44,.064),(.504,.113),
           (.567,.087),(.597,.044),(.581,-.063),(.408,-.115),(.281,-.116),
           (.178,-.085),(.079,-.169),(.004,-.181),(-.147,-.132),(-.206,-.024)]
    h.cut(RED,shape,.014)
    h.outline(INK,shape,.021,.016)
    cheek=[(-.072,.033),(-.012,.106),(.089,.066),(.097,-.059),(.046,-.113),(-.044,-.106)]
    h.cut(FACE,cheek,.021)
    h.outline(INK,cheek,.031,.009)
    h.curl(.01,-.021,.073,-1,.037)
    h.eye(.154,.09,.086)
    h.line(GILT,[(.02,.184),(.101,.21),(.211,.177),(.255,.181)],.042,.019)
    h.line(GILT,[(.263,.005),(.312,.021),(.385,-.012),(.467,.006)],.029,.013)
    h.disc(INK,.521,.049,.031,.021,12)
    for i in range(5):
        a=.214+.064*i
        h.cut(LIGHT,[(a,-.098),(a+.04,-.103),(a+.027,-.157-.061*(i==4))],.009)
    for j in range(2):
        h.line(INK,[(.517-.098*j,-.019),(.627,-.101-.107*j),(.54,-.243-.07*j),(.41,-.261-.089*j),
              (.283,-.334-.1*j),(.304,-.408-.114*j),(.367,-.37-.081*j)],.022-.009*j,.012)
    h.joint(-.126,.02,.045)
    return m

def chin():
    m=Kit('GateChin')
    h=Hide(m)
    points=[(-.036,.013),(.091,-.021),(.21,-.061),(.371,-.056),(.407,-.029),
          (.474,-.053),(.455,-.137),(.286,-.162),(.154,-.123),(.017,-.083)]
    h.cut(RED,points)
    h.outline(INK,points,.008,.014)
    h.line(GILT,[(.021,-.041),(.139,-.072),(.275,-.12),(.414,-.094)],.018,.015)
    for j in range(5):
        x=.134+j*.058
        h.cut(LIGHT,[(x,-.06),(x+.037,-.061),(x+.02,.035 if j==4 else .008)],-.009)
    h.joint(.0,.0,.027)
    for j in range(3):
        x=.13+j*.107
        h.cut(RED,[(x,-.098),(x-.071,-.198),(x-.144,-.198),(x-.197,-.282),
            (x-.07,-.233),(x+.048,-.182),(x+.043,-.141)],-.008)
    return m

def scale_piece():
    m=Kit('DragonJoint')
    o=Hide(m)
    m.part='Hinge'
    # Next hinge lies 0.242 metres behind the first.
    seq=[(.051+.068*cos(t),.166*sin(t)) for t in arc(-pi*.5,pi*.5,16)]
    seq+=[(-.216+.113*cos(t),.166*sin(t)) for t in arc(pi*.5,1.5*pi,17)]
    o.cut(RED,seq,.004)
    o.outline(INK,seq,.013,.011)
    o.cut(GILT,[(-.231,.128),(-.377,.304),(-.245,.265),(-.192,.211),(-.146,.259),(-.027,.172),(.038,.126)],-.013)
    o.line(INK,[(-.234,.129),(-.363,.294),(-.207,.216),(-.171,.243),(.014,.141)],-.003,.009)
    for j in range(-1,2):
        x=-.121-.049*(j%2)
        o.line(GILT,[(x+.058*cos(t),.084*j+.058*sin(t)) for t in arc(pi*.5,pi*1.5,13)],.016,.011)
    o.line(GILT,[(-.243,-.129),(-.104,-.116),(.049,-.132)],.013,.011)
    o.joint(0,0,.034)
    return m

def claw():
    m=Kit('DragonClaw')
    h=Hide(m)
    points=[(-.041,.03),(.029,-.016),(-.036,-.198),(.132,-.301),(.106,-.382),(-.172,-.247)]
    h.cut(RED,points)
    h.outline(INK,points,.007,.014)
    h.joint(.0,.0,.036)
    h.line(GILT,[(-.027,-.06),(-.117,-.2),(.081,-.327)],.011,.019)
    for j in range(3):
        x=.061+j*.047
        z=-.322+.036*j
        h.line(INK,[(.062,-.337),(x,z-.062),(x+.084,z-.082),(x+.104,z-.055)],.011,.019)
    return m

def pin_rod():
    m=Kit('PaperRod')
    m.rod(INK,(0,0,0),(0,0,1.),.0072,6)
    return m

def author():
    return [shade_roof(),shade_booth(),painting(),current(),red_carp(),paddle(True),paddle(False),
            river_dragon(),chin(),scale_piece(),claw(),pin_rod()]
