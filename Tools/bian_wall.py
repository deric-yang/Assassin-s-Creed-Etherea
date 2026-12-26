"""Rampart, watch gallery and gate screen."""
from bian_mesh import *
from bian_goods import lamp,signet
from bian_roofs import roof,brackets
from bian_shops import lattice,rail
def banner(m,x,y,z,span,length,key,side=1):
    # Hanging cloth lies in the YZ plane. Suspended by a small decorated pole at the top.
    m.beam('Oak',(x,y-span*.641,z),(x,y+span*.641,z),.078)
    def p(t,f):
        return V((x+side*(.09*sin(5*pi*t+f*2)+f*.15+f*f*.203),y+span*t*.5+f*.19,z-length*f+.059*cos(3*t*pi)*f))
    def panel(color,start,end):
        rows=[[p(t,f) for t in arc(start,end,7)] for f in arc(0,1,8)]
        m.patch(color,rows,True,side>0)
    panel(key,-.956,.956)
    panel('Ochre',-1,-.956);panel('Ochre',.956,1)
    for f in [.09,.935,.961]:
        m.pipe('Ochre',[p(t,f)+X*side*.008 for t in arc(-1,1,24)],.011,4)
    for t in [-.957,.957]:
        e=p(t,1)
        m.rod('Brass',e,e-Z*.077,.039,7)
        m.rod('Cinnabar',e-Z*.077,e-Z*.263,.029,6,.052)
    for base in [.259,.51,.75]:
        pts=[p(.516*sin(t),base+.38*span/length*cos(t))+X*.025*side for t in arc(0,tau,24)]
        m.pipe('Cream',pts,.0196,5)
        for i in range(4):
            t=i*pi/2
            a=p(.067*sin(t),base+.073*span/length*cos(t))+X*.032*side
            b=p(.331*sin(t+.24),base+.216*span/length*cos(t+.24))+X*.032*side
            m.rod('Cream',a,b,.045,6,.019)
def gate():
    m=Kit('Gate')
    for side in [-1,1]:
        x=side*2.6
        for s in [-1,1]:
            y=s*8
            m.part='Foundation'
            m.lathe('Stone',(x,y,0),[(0,.858),(.174,.862),(.291,.718),(.437,.684),(.557,.568),(.701,.562)],12)
            m.post('Vermilion',x,y,.546,4.11,.502,16,.398)
            for b in [.675,.911,3.24,3.62]:
                m.post('Brass',x,y,b,.072,.514 if b<1 else .439,16)
            for k in [-1,1]:m.beam('Vermilion',(x,y,2.92),(x,y+1.55*k,3.917),.202,.228)
            m.part='Bracket tiers'
            brackets(m,x,y,3.798,side,1.77,True)
            m.beam('Vermilion',(x,y,3.017),(x+2.43*side,y,4.547),.237,.307)
            m.box('Timber',(0,y,4.631),(10.964,.59,.551))
        for y in [-5.82,-3.81,-1.913,0,1.913,3.81,5.82]:
            brackets(m,side*4.486,y,4.003,side,1.31,True)
        m.box('Vermilion',(x,0,3.927),(.46,19.376,.59))
        m.box('Jade',(x+.212*side,0,3.926),(.101,18.763,.261))
        m.box('Oak',(x+1.707*side,0,4.768),(.42,21.236,.53))
        m.box('Vermilion',(x+1.773*side,0,4.004),(.372,19.632,.328))
        m.box('Jade',(x+2.683*side,0,4.806),(.345,21.673,.242))
        for y in [-8.816,-5.665,-2.387,2.387,5.665,8.816]:
            m.beam('Timber',(x,y,4.178),(x+2.984*side,y,4.658),.234,.29)
        m.box('Charred',(side*4.687,0,4.071),(.254,3.978,1.067))
        for y in [-1.06,0,1.06]:signet(m,side*4.863,y,4.036,.474,3 if y==0 else 1)
        for y in [-8.188,8.188]:
            m.box('Timber',(side*3.934,y,3.85),(2.978,.15,.149))
            banner(m,5.284*side,y,3.829,1.288,3.31,'Vermilion',side)
    m.box('Timber',(0,0,4.944),(10.39,20.889,.294))
    roof(m,5.041,23.54,13.524,1.863,1,temple=True,rich=True)
    m.part='Upper chamber'
    m.box('Brick',(0,0,6.201),(8.32,15.93,1.036))
    m.box('Lime',(0,0,7.885),(6.323,14.338,2.965))
    for side in [-1,1]:
        m.box('Timber',(3.867*side,0,6.449),(1.66,16.449,.296))
        # A low railing braced directly to the window posts. Leave the
        # outer maintenance ledge and the line below the tie beams clear.
        rail(m,3.558*side,-7.459,7.459,6.605)
        for y in arc(-7.531,7.531,6):
            m.post('Vermilion',3.444*side,y,6.426,2.772,.159,10)
            brackets(m,side*3.441,y,8.605,side,1.171,True)
        for y in arc(-6.288,6.288,5):lattice(m,3.523*side,y,6.503,2.404,2.405,'Timber',4,True,side)
        m.box('Vermilion',(3.547*side,0,8.789),(.186,15.844,.238))
        m.box('Jade',(4.033*side,0,9.276),(.194,16.617,.274))
        for x in [-3.336,-1.67,0,1.67,3.336]:m.post('Vermilion',x,7.368*side,6.474,2.945,.125,9)
        for z in [6.974,7.216,8.883,9.16]:m.box('Timber',(0,7.32*side,z),(7.171,.326,.184))
        m.box('Lime',(0,7.163*side,7.743),(6.912,.16,3.168))
        m.box('Timber',(0,7.739*side,6.446),(9.066,1.045,.286))
        for z1 in [6.746,7.233,7.459]:
            m.box('Timber',(0,7.445*side,z1),(7.229,.102,.094))
        for x1 in arc(-3.552,3.552,27):
            m.box('Oak',(x1,7.445*side,7.039),(.062,.064,.859))
    m.box('Timber',(0,0,9.392),(8.996,16.429,.307))
    roof(m,9.454,18.254,10.721,2.67,.416,temple=True)
    return m
def doors():
    m=Kit('Portal')
    # Clear opening is 10.6m by 6.8m, x in [-4,4]. Leaves fold back along the reveals.
    for sign in [-1,1]:
        for y in [-5.43,5.43]:
            m.post('Vermilion',4.031*sign,y,0,6.71,.32,12)
            m.lathe('Stone',(4.032*sign,y,0),[(0,.503),(.39,.515),(.725,.404),(.842,.371)],8)
            m.beam('Timber',(3.96*sign,y,5.991),(4.92*sign,y,5.991),.221)
            m.beam('Oak',(4.035*sign,y,5.033),(4.636*sign,y,5.984),.164)
        m.box('Oak',(sign*4.061,0,6.529),(.432,12.174,.39))
        m.box('Timber',(4.089*sign,0,6.787),(.512,13.038,.261))
        for z in [7.211,9.238,10.334]:
            m.box('Stone',(4.058*sign,0,z),(.35,17.892,.164))
        for y in arc(-5.617,5.617,8):
            brackets(m,4.036*sign,y,6.864,sign,.893,True)
            m.beam('Timber',(3.893*sign,y,7.51),(5.092*sign,y,7.51),.114,.154)
        m.box('Charred',(4.306*sign,0,8.352),(.182,5.669,1.628))
        for y in [-1.526,0,1.526]:signet(m,sign*4.457,y,8.343,.654,6)
        for y in [-4.073,4.073]:m.beam('Oak',(4.073*sign,y,9.225),(4.598*sign,y,9.225),.119)
        for y in [-2.704,2.704]:m.box('Brass',(4.416*sign,y,8.341),(.062,.061,1.547))
        for z in [7.619,9.076]:m.box('Brass',(4.416*sign,0,z),(.062,5.45,.063))
        y=5.208*sign
        m.box('Vermilion',(-.977,y,3.144),(5.407,.266,6.26))
        for z in [.37,1.89,4.11,5.848]:m.box('Timber',(-.973,y-.167*sign,z),(5.412,.104,.211))
        for x in arc(-3.482,1.585,6):
            m.box('Timber',(x,y-.134*sign,3.147),(.059,.061,6.196))
            for z in arc(.63,5.675,6):m.rod('Brass',(x,y-.157*sign,z),(x,y-.204*sign,z),.075,8,.058)
        m.ring('Brass',(.909,y-.246*sign,2.77),.227,.041,14,Y)
    for x in arc(-3.5,3.5,5):m.box('Timber',(x,0,6.691),(.281,10.633,.219))
    return m
def merlon():
    from bian_revet import curtain
    return curtain(Kit('Merlon'))

def rise():
    m=Kit('Rise')
    # Positive X runs uphill from the toe to the landing. The invisible ramp smooths each 20 cm step.
    t=19.6/53
    for i in range(53):
        h=(i+.59)*.2
        from bian_revet import block
        from bian_revet import bond
        m.box('Gritstone',((i+.5)*t,0,h-.168),(t-.018,4.183,.276))
        for l,r in bond(m,-2.117,2.117,4+(i%3==0),.46*(i%2),.113):
            block(m,m.rng.choice(['Gritstone','Stone','Stone','Grey']),((i+.5)*t,(l+r)*.5,h),
                  t-.002,r-l-.008,.224,.014)
        # Match the continuous walk ramp rather than filling in the
        # postern below it. Both flights rise alongside the wall (+Y).
        if i==0:
            m.beam('Brick',(-.012,0,-.244),(19.617,0,10.369),4.116,.351)
        for side in [-1,1]:m.box('Grey',(i*t+.024,side*2.036,h+.006),(.065,.189,.068))

    # Inclined edge stringers and stone corbels. Keep every low bay
    # entirely clear for the animal, load and seated driver at the turn.
    slope=10.6/19.6
    for y in (-1.923,1.923):
        m.beam('Stone',(0,y,-.364),(19.6,y,10.236),.31,.241)
        m.beam('Grey',(0,y,-.48),(19.6,y,10.12),.34,.069)
    for x in (4.57,8.09,11.65,15.21,18.77):
        z=x*slope
        m.beam('Timber',(x,-2.17,z-.527),(x,2.19,z-.527),.272,.284)
        m.box('Grey',(x,-2.174,z-.527),(.20,.033,.19))
        if x<6:continue
        m.box('Stone',(x,1.896,z-1.149),(.428,.665,1.41))
        for i in range(3):
            m.box('Stone' if i<2 else 'Grey',(x,1.61-i*.275,z-1.55+i*.26),(.49-.044*i,1.156+i*.531,.283))
        for y in (.55,-.91):
            m.beam('Timber',(x,1.662,z-1.634),(x,y,z-.637),.227,.237)
    for side in [-1,1]:
        y=side*2.112
        for j,h in enumerate([.116,.808,.98]):
            m.beam('Stone' if not j else 'Timber',(0,y,h),(19.60,y,10.6+h),.224 if not j else .102,.36 if not j else .114)
        for x in arc(.14,19.53,15):
            z=x*10.6/19.6
            m.box('Timber',(x,y,z+.521),(.169,.169,1.18))
            m.lathe('Stone',(x,y,z+1.06),[(0,.152),(.056,.143),(.085,.103),(.091,.115),(.119,.09),(.148,.064),(.153,.016)],12)
            for k in (.243,.761,.913,1.033):
                m.box('Iron',(x,y,z+k),(.186,.186,.031))
                m.rod('Brass',(x,y,z+k),(x,y-.102*side,z+k),.018,7)
            m.lathe('Grey',(x,y,z+.039),[(0,.174),(.057,.17),(.107,.136),(.16,.126),(.185,.157),(.21,.15)],8)
        for i in range(30):
            x=.49+i*.646
            z=x*10.6/19.6
            m.beam('Oak',(x-.101,y,z+.196),(x+.101,y,z+.819),.042,.059)
            m.beam('Oak',(x+.094,y,z+.307),(x-.104,y,z+.721),.043,.035)
            m.rod('Brass',(x,y-.041,z+.521),(x,y+.041,z+.521),.043,8)

    return m
def suspension():
    from gate_hang import FITTINGS
    for key,tone,round_,k,x,z,h,rows in FITTINGS:
        m=Kit(key)
        lamp(m,0,0,h-z,k,tone,round_,(z-h)/k-.371)
        m.lathe('Brass',(0,0,0),[(-.062,.019),(-.031,.031),(-.013,.041),(.006,.041)],9)
        yield m
def author():
    yield from suspension()
    yield gate()
    yield doors()
    yield merlon()
    yield rise()
