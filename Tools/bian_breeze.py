"""Four palm plays for the lantern families. Units here are cm before
export. +X faces the audience, -Y is the reader's right. Each animated
part has its origin on a real pin, bookbinding or knot.
"""
from bian_mesh import *

GOLD='Burnished'
SUN='WovenGold'
RED='Cinnabar'
CORAL='VermilionSeal'
INK='InkPaper'
BLUE='DeepCeladon'
PAPER='HempPaper'
PALE='ColdPaper'
JADE='LagoonSilk'

def turn(m,c,offset,r,n=9,tint=GOLD):
    m.rod(tint,V(c)-X*offset,V(c)+X*offset,r,n)

def cabochon(m,c,r,tint,band=GOLD,n=13):
    q=V(c)
    m.ring(band,q,r,.115*r,n,X)
    m.melon(tint,q+X*(r*.048),r*.36,r,r,n,7)

def tracing(m,tint,c,r,lo=0.,hi=tau,th=.061,n=20):
    line=[V(c)+r*(Y*cos(a)+Z*sin(a)) for a in arc(lo,hi,n)]
    m.pipe(tint,line,th,6,X)

def cradle():
    # Inverse of the contact envelope in Tools/breeze_fit.py.
    m=Kit('PalmShell')
    m.melon('OldLacquer',(0.,0.,0.),2.63,2.63,2.63,44,26)
    m.ring(GOLD,(0.,0.,.45),2.612,.082,32)
    m.ring(RED,(0.,0.,.873),2.5,.099,32)
    m.lathe(BLUE,(0,0,0),[(1.02,2.39),(1.385,2.267),(1.85,2.415),
                (2.31,3.966),(2.51,4.515),(2.801,4.61),(3.,4.57)],40)
    for h,r,t,key in [(1.555,2.38,.17,GOLD),(2.334,4.,.106,SUN),(2.566,4.54,.106,RED),
                       (2.978,4.58,.14,GOLD),(3.,4.041,.057,SUN),(3.05,2.69,.051,GOLD)]:
        m.ring(key,(0,0,h),r,t,40)
    m.lathe('MadderOil',(0,0,0),[(3.,3.94),(3.072,3.94)],40)
    for t in arc(0,tau,20)[:-1]:
        m.melon(SUN,(4.533*cos(t),4.533*sin(t),2.775),.107,.107,.125,7,4)
        d=V((cos(t),sin(t),0.))
        m.beam('AmberOil',d*3.02+Z*3.073,d*3.72+Z*3.073,.17,.046)
    return m

def spindle():
    m=Kit('BreezeSpindle')
    m.post('Bamboo',-.9,0,3.06,9.031,.318,15,.238)
    for h,r in [(3.28,.526),(3.85,.39),(5.41,.377),(6.08,.39),(10.21,.338),(11.901,.411)]:
        m.post(GOLD,-.9,0,h,.222,r,15)
    m.post('MadderOil',-.9,0,4.06,1.376,.352,16)
    turn(m,(.31,0,12.16),1.619,.221,14)
    m.melon(RED,(-1.119,0,12.16),.394,.52,.52,12,6)
    cabochon(m,(1.956,0,12.16),.671,'MadderOil')
    cabochon(m,(2.184,0,12.16),.213,PALE)
    return m

def wheel():
    m=Kit('BreezePetals')
    turn(m,(0.,0.,0.),.569,.735,24,RED)
    for j in range(6):
        angle=j*pi/3.
        a,b=Y*cos(angle)+Z*sin(angle),Z*cos(angle)-Y*sin(angle)
        def petal(u,v):
            # Turn each fold back over the next blade.
            r=.596+6.51*u
            w=.216+3.09*u
            lift=sin(pi*v)*u
            return a*(r-.799*lift)+b*w*(v-.312+.236*u)+X*(.035+u*(1.247*sin(pi*v)+.085*v))
        tints=[CORAL,SUN,JADE,PAPER,RED,PALE]
        for index,(a0,a1,tint) in enumerate(((0,.59,tints[j]),(.59,1,tints[(j+4)%6]))):
            # Two layers of paper enclosing an edge visible from either side.
            uv=[[petal(u,v) for u in arc(0.,1.,5)] for v in arc(a0,a1,7)]
            m.patch(tint,uv,True)
            m.patch(tint,[[p-X*.039 for p in l] for l in uv],True,True)
        m.pipe(GOLD,[petal(1,v) for v in arc(0.,1.,15)],.059,6,X)
        m.pipe(SUN,[petal(u,0.) for u in arc(0.,1.,4)],.061,6,X)
        m.pipe(PAPER,[petal(u,.43)+X*.048 for u in arc(.384,.978,6)],.074,6,X)
        cabochon(m,petal(.755,.297),.239,BLUE if j%2==0 else RED,n=10)
    return m

def waves():
    m=Kit('BreezeRipples')
    m.lathe(BLUE,(0,0,0),[(3.07,3.01),(3.34,3.26),(3.66,2.813),(4.16,2.521)],28)
    for s in [-1.,1.]:
        for j in range(4):
            c=(s*(2.09-.124*abs(j-1.5)),(j-1.5)*1.904,3.775)
            tint=JADE if j%2 else 'CeladonOil'
            m.melon(tint,c,.53,1.31,.584,12,6)
            tracing(m,PALE,V(c)+X*(s*.477),.499,-.67,3.55,.08,13)
    return m

def boat():
    # Origin is the rocking pin at 5.421 cm above the hand stone.
    m=Kit('BreezeHull')
    def rail(y,v):
        f=abs(y)**2.45
        return V((v*(2.126-1.73*f),7.37*y,1.54*f+.12))
    deck=[rail(y,v) for y,v in [(a,-1.) for a in arc(-1.,1.,22)]+[(a,1.) for a in arc(1.,-1.,22)]]
    deck.reverse()
    def deck_at(t,z):return [V((p.x*t,p.y*(.77+.23*t),p.z+z)) for p in deck]
    m.profile('MadderOil',[deck_at(.592,-1.353),deck_at(.803,-1.),deck_at(.935,-.64),deck],True)
    m.profile('Oak',[deck,deck_at(1.,.174)])
    m.pipe(GOLD,deck_at(1.017,.18),.115,8,closed=True)
    m.pipe(INK,deck_at(.867,-.769),.133,8,closed=True)
    for s in (-1.,1.):
        for j in range(7):
            p=rail((j-3)*.261,1.)*V((s*.959,1.,1.))
            m.melon(SUN,p-Z*.291,.144,.118,.112,8,5)
        for d in (-1.,1.):
            cabochon(m,(s*.99,d*6.,.611),.227,INK)
    for y in (2.06,4.947):
        arcpts=[V((1.478*sin(t),y,.948+1.351*cos(t))) for t in arc(-2.04,2.04,18)]
        m.pipe(GOLD,arcpts,.12,8,Y)
        if y==2.06:first=arcpts
        else:m.patch('DrySilk',[first,arcpts],True)
    for y in [2.61,3.56,4.52]:
        m.pipe('Bamboo',[V((1.485*sin(t),y,.964+1.371*cos(t))) for t in arc(-2.04,2.04,13)],.067,6,Y)
    m.post('Bamboo',0.,-1.57,.29,11.71,.18,12,.117)
    for z in [.66,1.15,2.,10.771,11.88]:
        m.post(GOLD,0.,-1.57,z,.15,.246,13)
    m.melon(CORAL,(0,-1.57,12.151),.331,.331,.368,14,6)
    return m

def sail():
    # The folded battens separate as the player blows.
    m=Kit('BreezeSail')
    def rib(u,v):
        return V((1.714*sin(u*pi)*(1.-v*.48)+.31*sin(pi*v),
            (u-.451)*7.659*(1.-v*.27)-.771*v, 8.522*v+.42*u+.951*v*u))
    for j in range(6):
        u,v=j/6.,(j+1)/6.
        grid=[[rib(t,q) for t in arc(0.,1.,15)] for q in arc(u,v,3)]
        base=PAPER if j%2 else 'HoneySilk'
        m.patch(base,grid,True)
        m.patch(base,[[p-X*.065 for p in row] for row in grid],True,True)
    for j in range(7):
        m.pipe(RED if j in (0,6) else 'AmberOil',[rib(t,j/6.)+X*.044 for t in arc(0.,1.,16)],.086 if j in (0,6) else .057,7,Z)
    for u in (0.,1.):m.pipe(GOLD,[rib(u,v) for v in arc(0.,1.,9)],.116,8,X)
    # Vermilion sun stamped across the folds.
    for j in range(14):
        t,t2=arc(0,tau,14)[j:j+2]
        m.patch(CORAL,[[rib(.508+.193*r*cos(a),.501+.145*r*sin(a))+X*.171
                 for r in (.05,.49,1.)] for a in arc(t,t2,2)],True)
    return m

def brush(m,tint,origin,pts):
    # Widths taper at the end of each brush stroke.
    base=V(origin)
    def p(i):return base+V((0.,-pts[i][0],pts[i][1]))
    rows=[]
    for i,(u,v,w) in enumerate(pts):
        n=(p(min(len(pts)-1,i+1))-p(max(0,i-1))).normalized().cross(X)
        rows.append([p(i)-n*w*.52,p(i)+n*w*.48])
    m.patch(tint,rows,False)
    m.patch(tint,rows,False,True)

def folio():
    # Root on the binding foot, at z 5.0. The entire book leans away.
    m=Kit('BreezeFolio')
    m.post(BLUE,-.238,0,-2.047,2.149,.991,19,1.339)
    for z,r in [(-1.901,1.151),(-1.576,1.19),(-.277,1.46)]:
        m.ring(GOLD,(-.238,0,z),r,.113,19)
    for s in (1.,-1.):
        a,b=V((-.244,s*.697,-1.745)),V((-.22,5.713*s,-.442))
        m.beam('OldLacquer',a,b,.501,.447)
        m.rod(GOLD,a+X*.24,b+X*.24,.069,7)
        m.box(INK,(-.48,3.327*s,4.398),(.363,6.77,9.796))
        m.box(GOLD,(-.287,3.236*s,4.37),(.085,6.527,9.541))
        m.box('Paper',(-.112,3.142*s,4.426),(.352,6.098,9.21))
        for x in (-.184,-.076,.032):
            m.box(PAPER,(x,3.151*s,4.406),(.048,6.138,9.259))
        m.box(PAPER,(.079,3.172*s,4.424),(.099,6.071,9.104))
        for y in (.684,5.691,5.807):
            m.box('AmberOil',(.149,s*y,4.4),(.035,.067,8.14))
        for z in (.362,8.456):
            m.box('AmberOil',(.149,3.244*s,z),(.033,5.133,.07))
    m.post(RED,0.,0.,-.363,9.485,.209,10)
    for z in [.118,1.395,3.821,5.211,7.612,8.709]:
        m.rod(SUN,(.19,-.437,z-.12),(.19,.437,z+.11),.078,7)
    # Nine strokes on the right leaf.
    spring=[
        [(-1.845,2.359,.148),(-1.48,2.199,.313),(1.25,2.342,.315),(1.68,2.279,.137)],
        [(-1.65,1.52,.178),(-.97,1.444,.325),(1.252,1.541,.292),(1.494,1.474,.157)],
        [(-2.034,.741,.217),(-1.466,.573,.341),(1.812,.719,.304),(2.126,.496,.181)],
        [(-.156,3.287,.235),(.055,3.061,.524),(-.11,1.586,.404),(-.483,.458,.377),(-1.123,-.426,.373),(-2.26,-1.237,.053)],
        [(.454,1.163,.173),(.916,.163,.328),(1.775,-.565,.496),(2.23,-.723,.062)],
        [(-.98,-.386,.213),(-.893,-.761,.394),(-.837,-3.26,.297),(-.786,-3.433,.112)],
        [(-.961,-.655,.211),(.791,-.517,.291),(1.056,-.585,.588),(.881,-3.156,.448),(.728,-3.306,.103)],
        [(-.806,-1.858,.223),(.102,-1.807,.31),(.891,-1.842,.151)],
        [(-.895,-2.939,.273),(-.024,-2.832,.352),(.868,-2.886,.224)]]
    for i,stroke in enumerate(spring):brush(m,INK,(.193+i*.012,-3.194,4.586),stroke)
    m.box(CORAL,(.178,-5.064,1.096),(.055,.816,.773))
    m.box(PAPER,(.215,-5.002,1.102),(.047,.331,.319))
    # A moon through bamboo on the facing page.
    m.ring(RED,(.164,2.174,6.585),1.143,.064,22,X)
    m.melon('Paper',(.167,2.174,6.585),.057,1.143,1.143,26,9)
    for s in (1.,-1.):
        for j in range(5):
            z=.591+j*1.493
            p=V((.21,3.3+s*(1.14-.277*j),z))
            m.rod(BLUE,p,p+Z*1.4-Y*s*.277,.089,6)
            for i in [-1.,1.]:
                q=p+Z*1.171
                m.rod(JADE,q,q+Z*.8+Y*.822*i,.122,6,.021)
    return m

def page():
    m=Kit('BreezeLeaf')
    # Origin (.855,0,0) in the folio. A cover decorated with plum flowers.
    def point(u,v):return V((.068*sin(pi*u)+.056*u*u*(2*v-1)**2,-6.186*u,9.229*v-.119))
    for d,tint in ((-.074,'Paper'),(0.,'DeepCeladon')):
        mesh=[[point(u,v)+X*d for u in arc(.018,1.,16)] for v in arc(0.,1.,6)]
        m.patch(tint,mesh,True,d==0.)
    for u in [.084,.905,.941]:m.pipe(GOLD,[point(u,v)+X*.026 for v in arc(.082,.933,8)],.041,6,X)
    for v in [.082,.933]:m.pipe(GOLD,[point(u,v)+X*.023 for u in arc(.084,.941,12)],.056,6,X)
    for j in range(3):
        a,b=[(.342,.748),(.662,.499),(.349,.293)][j]
        c=point(a,b)+X*.081
        for t in arc(0,tau,5)[:-1]:
            m.melon(CORAL if j!=1 else PALE,c+Y*.701*cos(t)+Z*.699*sin(t),.093,.439,.46,10,5)
        cabochon(m,c+X*.075,.36,SUN)
    # Sparse swallows on the back of the turning sheet.
    for u in [.091,.912]:
        m.pipe('AmberOil',[point(u,v)-X*.106 for v in arc(.06,.957,6)],.051,5,X)
    for v in [.06,.957]:
        m.pipe('AmberOil',[point(u,v)-X*.106 for u in arc(.091,.912,9)],.051,5,X)
    for j in range(2):
        cen=point(.377+j*.222,.627-j*.277)-X*.156
        m.melon(INK,cen,.093,.276,.623,13,6)
        for s in (-1,1):
            m.pipe(INK,[cen+V((0.,s*u*1.316,.165+.645*sin(pi*u)+.154*s*u)) for u in arc(0.,1.,9)],
                 [.235-.215*t for t in arc(0.,1.,9)],6,X)
            m.rod(INK,cen-Z*.346,cen-Z*1.24+Y*(s*.429),.147,7,.012)
        m.rod(RED,cen+Z*.464,cen+Z*.872-Y*.141,.132,7,.012)
    return m

def grass():
    m=Kit('BreezeGrass')
    # A curved pressed leaf, pivot on the new lower right corner.
    for i in (-1.,1.,.38):
        def blade(t):return V((.57*sin(pi*t)+.07*t,i*(.537*t+1.068*sin(pi*t*.892)),(6.387-i*.574)*t))
        strip=[]
        for t in arc(0.,1.,14):
            w=.019+.303*sin(t*pi)**1.3
            strip.append([blade(t)+Y*(s*w)+X*(.106*(1.-abs(s))) for s in (-1.,0.,1.)])
        k='Bud' if i<0 else JADE if i> .55 else 'Willow'
        for flip in (True,False):m.patch(k,strip,True,flip)
        m.pipe(SUN,[blade(t)+X*.093 for t in arc(.012,.98,14)],.034,5,X)
    return m

def lion():
    # Painted head rocks about the ferrule on top of the stone.
    m=Kit('BreezeLion')
    m.post('MadderOil',0,0,0.,3.12,1.73,20,2.497)
    for z,r,t in [(.29,1.91,GOLD),(.843,2.17,RED),(1.476,2.335,SUN)]:
        m.ring(t,(0,0,z),r,.203,25)
    m.melon(RED,(-.24,0,6.67),4.192,5.571,5.048,24,15)
    # Loops of silk, alternating stiff and fine braids.
    for j,t in enumerate(arc(0.,tau,26)[:-1]):
        a=V((.169,5.257*cos(t),6.838+4.897*sin(t)))
        m.melon('RoseBrocade',a,1.396,1.415,1.437,12,6)
        cabochon(m,a+X*1.126,.75,'MadderOil' if j%2 else CORAL,'GoldCord')
        if j%2==0:tracing(m,PAPER,a+X*1.336,.784,t-1.214,t+1.518,.109,9)
    m.melon(INK,(3.011,0,4.723),1.107,4.154,1.665,21,10)
    for s in (1.,-1.):
        # Shell ears, brows and upper lip.
        q=V((.368,5.628*s,10.17))
        m.melon('GoldCord',q,.833,1.429,1.851,16,9)
        m.melon('RoseBrocade',q+X*.532,.599,1.104,1.431,16,9)
        cabochon(m,q+X*1.11,.579,JADE)
        eye=V((3.236,s*2.472,7.934))
        m.melon('MadderOil',eye,.91,2.298,2.456,18,9)
        cabochon(m,eye+X*.593,2.147,'RoseBrocade','GoldCord',22)
        lash=[]
        for u in arc(-1.,1.,24):
            h=.56*u*u-.352+.163*u
            x=.693+.777*(max(0.,1.-(.808*u)**2-(h/2.147)**2)**.5)
            lash.append(eye+V((x,1.726*u*s,h)))
        m.pipe('HideInk',lash,[.217-.14*u**2 for u in arc(-1.,1.,24)],8,X)
        for i,t in enumerate(arc(.141,2.94,11)):
            d=V((0,s*cos(t),sin(t)))
            a=eye+X*1.102+d*(2.097+.267*sin(2*t))
            m.melon('BambooWhite' if i%2 else PAPER,a,.416,.544,.483,8,5)
        for j in range(4):
            a=V((3.221+j*.127,s*(3.531-.804*j),5.681-.684*cos(j*1.218)))
            m.melon(CORAL,a,.993,.952,.895,12,6)
            m.melon('GoldCord',a+X*.55,.635,.72,.588,11,6)
        for j in range(3):
            m.pipe(PAPER if j%2 else SUN,[(4.236+.51*t,s*(2.24+4.543*t),5.187-.393*j+.591*sin(5.812*t+j))
                                          for t in arc(.0,1.,13)],.079,6,X)
        m.melon(PAPER,(4.062,s*2.859,4.292),.573,.437,.748,9,6)
        m.melon(INK,(5.119,s*.534,6.184),.677,.67,.473,14,7)
    m.melon('RoseBrocade',(4.448,0.,6.119),1.164,1.557,1.095,18,10)
    cabochon(m,(3.235,0,10.619),1.243,JADE,SUN)
    cabochon(m,(3.812,0,10.619),.659,CORAL,PAPER)
    # Crown finial.
    m.rod(GOLD,(0,0,11.21),(0,0,13.41),.891,16,.323)
    m.melon(CORAL,(0,0,13.388),1.196,1.196,1.249,14,9)
    m.ring(GOLD,(0,0,13.399),1.216,.138,18)
    return m

def eye():
    m=Kit('BreezeEye')
    # At (5.118,+-2.472,7.934) on each cheek. Pupils mirror.
    m.melon(PAPER,(0,0,0),.416,1.756,1.781,26,14)
    cabochon(m,(.339,-.205,.071),1.211,'DeepCeladon','GoldCord',21)
    cabochon(m,(.69,-.266,.037),.877,'HideInk',INK,18)
    m.melon('BambooWhite',(.964,.079,.412),.147,.374,.367,12,6)
    m.melon(PALE,(.943,-.695,-.332),.067,.193,.188,9,6)
    return m

def chin():
    # Pivot (1.763,0,4.025) local to lion. The bell hangs here.
    m=Kit('BreezeChin')
    m.melon('DrySilk',(.831,0,-.698),2.023,3.932,1.094,20,10)
    m.melon(CORAL,(1.448,0,-.496),1.514,3.862,.568,20,8)
    for i in range(8):
        t=i/7.-.5
        q=V((2.749-t*t*4.,6.693*t,-.379+1.889*t*t))
        m.melon(PAPER,q,.449,.539,.429,10,6)
        m.melon(SUN,q-Z*.539,.439,.593,.396,10,6)
    m.ring(GOLD,(2.109,0,-1.393),.613,.142,16,X)
    return m

def beard():
    m=Kit('BreezeTassel')
    # Hanging from (2.109,0,-1.832) relative to the lower jaw.
    m.ring(SUN,(0,0,-.26),.393,.102,14,Y)
    m.melon(GOLD,(0,0,-1.385),.876,.905,.882,14,8)
    m.ring(RED,(0,0,-1.418),.889,.17,16)
    for j in range(9):
        f=(j-4)*.47
        p=[V((.448+.269*sin(pi*t),f*(1.+.436*t),1.536-3.837*t+f*f*.128))
           for t in arc(0.,1.,8)]
        m.pipe(PAPER if j%2 else CORAL,p,.151,6,X)
    return m

def author():
    pieces=[cradle(),spindle(),wheel(),waves(),boat(),sail(),folio(),page(),grass(),
            lion(),eye(),chin(),beard()]
    for piece in pieces:
        piece.v=[(x*.01,y*.01,z*.01) for x,y,z in piece.v]
        piece.uv=[(x*.01,y*.01) for x,y in piece.uv]
    return pieces
