"""Moon gallery, foundations and winding stairs for the four towers.
Use the same winding stair centres and run lengths as the level builder.
"""
from bian_mesh import *
from bian_garden import ray
from bian_roofs import roof
from bian_goods import lamp,oil
from bian_horizon import pin
from sutra_plan import PLINTH,SPAN,HALF,IN,OUT,LIFT,OUTER,LOFT,RUN_IN,RUN_OUT

TAN=sin(pi/8.)/cos(pi/8.)
def disc(m,dye,low,high,r,R=None):
    m.rod(dye,(0,0,low),(0,0,high),r/cos(pi/8),8,(R or r)/cos(pi/8),False,pi/8)
def face(i,r,z=0.):
    a=i*pi/4.
    n=ray(a);d=ray(a+pi*.5)
    c=n*r+Z*z
    return lambda x,y,h:c+n*x+d*y+Z*h
def strip(m,key,a,b,width,h):
    m.beam(key,a,b,width,h)
def beam(m,f,dye,x,y,z,d,w,h):
    strip(m,dye,f(x,y-.5*w,z),f(x,y+.5*w,z),d,h)
def rail(m,a,b,z=.952,light=False,stone=False):
    a=V(a);b=V(b);d=b-a;count=max(1,round(d.length/(1.72 if light else 1.92)))
    base='Stone' if stone else 'Charred'
    red='Grey' if stone else 'Vermilion'
    gold='Gritstone' if stone else 'Brass'
    def at(x,h=0.):return a+d*x+Z*h
    for i in range(count+1):
        k=i/count
        m.post(base,*at(k,-.121),.258,.119,8,.096)
        m.post(red,*at(k,.042),z-.016,.089,8,.075)
        m.post(gold,*at(k,z-.115),.057,.096,8)
        m.post(base,*at(k,z-.011),.105,.112,8,.082)
        m.melon(gold,at(k,z+.1),.061,.061,.108,7,5)
        if i==count:break
        for j in range(1,5):
            pt=at((i+j/5.)/count,.161)
            if stone:m.box(base,pt+Z*.226,(.148,.148,.513))
            else:m.post(red,*pt,.453,.041,5)
    for h,w,c in ((.137,.156,base),(.593,.101,red),(z-.086,.065,red),(z,.129,base)):
        m.beam(c,at(0,h),at(1,h),w,w*.743)
    if not stone:m.beam(gold,at(0,.663),at(1,.663),.061,.018)

def base():
    m=Kit('SutraBase')
    m.part='Carved podium'
    disc(m,'Stone',-.278,.286,9.096,9.022)
    disc(m,'Brick',.283,2.425,8.916,8.69)
    disc(m,'Stone',2.42,2.554,8.69,8.863)
    disc(m,'Grey',2.55,2.68,8.905)
    for j in range(8):
        f=face(j,8.691)
        for h,thick,proj in ((.408,.143,.3),(.631,.09,.266),(1.936,.061,.131),(2.154,.19,.161)):
            beam(m,f,'Stone',proj,0,h,.119,2.*TAN*(8.695+proj),thick)
        for k in range(5):
            r=(k-2)*1.395
            beam(m,f,'Stone',.21,r,1.246,.197,1.282,1.196)
            beam(m,f,'Grey',.307,r,1.271,.051,1.109,.982)
            m.ring('Gritstone',f(.346,r,1.271),.375,.049,18,ray(j*pi/4))
            m.ring('Stone',f(.367,r,1.271),.205,.061,16,ray(j*pi/4))
        if j:
            rail(m,f(-.081,-3.56,PLINTH),f(-.081,3.56,PLINTH),.912,True,True)
        else:
            for sign in (-1,1):rail(m,f(-.081,sign*2.138,PLINTH),f(-.081,sign*3.56,PLINTH),.912,True,True)
    m.part='Tall stair'
    n=16
    tread=(RUN_OUT-RUN_IN)/n
    rise=PLINTH/n
    for k in range(n):
        x=RUN_OUT-tread*(k+.5);z=rise*(k+.5)
        m.box('Stone',(x,0,z*.5-.077),(tread+.004,4.493,z+.15))
        m.box('Grey',(x+.011,0,z-.038),(tread+.027,4.442,.077))
        for s in (-1.,1.):
            m.box('Gritstone',(x,s*1.929,z+.002),(tread-.009,.168,.008))
    for s in (-1.,1.):
        point=V((RUN_OUT,2.123*s,0.));end=V((RUN_IN,2.123*s,PLINTH))
        m.beam('Stone',point+Z*.297,end+Z*.297,.367,.784)
        m.beam('Grey',point+Z*.73,end+Z*.73,.427,.126)
        m.beam('Gritstone',point+Z*.811,end+Z*.811,.261,.049)
        m.beam('Brick',point-Z*.27,end-Z*.27,.47,.362)
        for k in range(5):
            mid=point+(end-point)*k/4.
            m.box('Grey',mid+Z*.391,(.474,.474,.982))
            m.lathe('Stone',mid+Z*.88,[(0,.283),(.074,.313),(.13,.137),(.23,.187),(.38,.088),(.437,.011)],8)
        # Paired stone lamps illuminating the lower and upper landings.
        for x,y,z in ((15.842,2.965*s,0.),(7.414,2.431*s,PLINTH)):
            lantern(m,x,y,z,1.01)
    return m
def lantern(m,x,y,z,k):
    m.lathe('Stone',(x,y,z),[(h*k,r*k) for h,r in ((0,.48),(.16,.47),(.264,.261),(.359,.213),(.937,.139),(1.082,.42),(1.178,.406))],8)
    m.post('HempPaper',x,y,z+1.179*k,.56*k,.267*k,6)
    for j in range(6):
        mid=V((x,y,z+1.179*k))+ray(j*pi/3.)*.303*k
        m.post('Gritstone',*mid,.57*k,.052*k,6)
    m.lathe('Stone',(x,y,z),[(h*k,r*k) for h,r in ((1.676,.345),(1.777,.572),(1.846,.57),(1.893,.383),(2.129,.114),(2.166,.156),(2.36,.015))],6)

def sweep(m,j,r):
    # Each cheek is a conic ruled surface with a stronger lift near the tip.
    top=j==6
    from tower_forms import ledges
    _,outer,inner,eave,rise,bend,_=ledges(0,j)[0]
    m.part='Kingfisher tiles'
    for i in range(8):
        a=pi*i/4.
        v0=ray(a-pi/8.)/cos(pi/8.);v1=ray(a+pi/8.)/cos(pi/8.)
        def at(t,u):
            rr=outer+(inner-outer)*t
            tip=abs(u*2-1)**4.4
            h=rise*(.336*t+.664*t*t)+bend*tip*(1.-t)**2
            return rr*((1.-u)*v0+u*v1)+Z*(eave+h)
        grid=[[at(t,u) for u in arc(0,1,12)] for t in arc(0,1,8 if top else 5)]
        m.patch('Tile',grid,True,False)
        m.patch('Charred',[[p-Z*.169 for p in row] for row in grid],True,True)
        m.pipe('Charred',[p-Z*.118 for p in grid[0]],.147,7)
        m.pipe('Vermilion',[p-Z*.071 for p in grid[0]],.076,7)
        m.pipe('Glaze',[at(t,0.)+Z*.056 for t in arc(0,1,10)],.169,7)
        tip=at(0,0)
        m.pipe('Glaze',[tip,tip+v0*.236+Z*.184,tip+v0*.337+Z*.546],[.188,.136,.063],7)
        m.pipe('Brass',[tip+v0*.289+Z*.457,tip+v0*.335+Z*.575,tip+v0*.29+Z*.688],.053,7)
        for k in range(1,26):
            pts=[at(t,k/26)+Z*.026 for t in arc(0,.931 if top else .981,8 if top else 5)]
            m.pipe('Tile',pts,.064,5)
            if not k%3:
                m.rod('Glaze',pts[0]+v0*.043,pts[0]+v0*.091,.084,7)
                m.rod('Timber',pts[0]-Z*.163,at(.779,k/26)-Z*.189,.072,6)
        # Small patinated bells on the outer corners.
        m.rod('Brass',tip,tip-Z*.546,.019,5)
        m.lathe('Brass',tip-Z*.712,[(0,.107),(.068,.074),(.169,.062),(.215,.018)],9)
        m.rod('Timber',tip-Z*.702,tip-Z*.842,.013,5)
        m.melon('Brass',tip-Z*.86,.032,.032,.076,6,4)
    if top:pin(m,(0,0,7.844),1.074,6.513)

def joinery(m,f,r,z=3.4):
    # Outward-cantilevered dougong with a lacquer underplate, blue-green
    # cloud block, crossed cantilevers, gilt endcaps and a double purlin.
    for x,t,d,w,h,dye in ((.094,.04,.412,.481,.142,'Charred'),(.138,.176,.561,.632,.126,'Jade'),
            (.419,.255,.996,.221,.211,'Vermilion'),(.972,.263,.169,.321,.193,'Brass'),
            (.844,.341,.429,1.233,.142,'Jade'),(.973,.448,1.059,.224,.112,'Vermilion'),
            (1.46,.442,.106,.231,.113,'Ochre')):
        beam(m,f,dye,x,r,z+t,d,w,h)
    for d in (-1.,1.):
        strip(m,'Vermilion',f(.164,r,z+.086),f(.866,r+.49*d,z+.25),.136,.129)
        beam(m,f,'Timber',.832,r+d*.47,z+.447,.642,.159,.117)

def panel(m,f,i,j,w,portal):
    m.part='Screens'
    # The window above every landing belongs to the interior too. Round,
    # square and nested lattice work give four distinct light patterns.
    for sign in (-1.,1.):
        stock=w*.5
        if portal:
            beam(m,f,'OldLacquer',0.,sign*(stock+1.844)*.5,1.76,.329,stock-1.841,3.52)
            for q in range(5):
                m.rod('Brass',f(.159,sign*2.059,.536+.515*q),f(.203,sign*2.059,.536+.515*q),.063,9)
            beam(m,f,'Vermilion',0.,1.867*sign,1.774,.544,.22,3.549)
        else:
            end=stock-.087
            beam(m,f,'Lime',0.,sign*(end+1.028)*.5,2.112,.239,end-1.028,2.471)
        m.post('Vermilion',*f(.057,sign*(stock-.022),.156),3.509,.194,14,.168)
        m.post('Stone',*f(.057,sign*(stock-.022),-.077),.416,.243,10,.213)
        m.post('Brass',*f(.057,sign*(stock-.022),.322),.034,.203,10)
    for h,dye,hgt,width in ((3.443,'Vermilion',.209,.477),(3.57,'Jade',.057,.482),
        (3.764,'Charred',.353,.473),(4.513,'Vermilion',1.424,.343),(5.069,'Timber',.16,.599)):
        beam(m,f,dye,0.,0,h,width,w+.123,hgt)
    if portal:
        for sign in (-1.,1.):lamp(m,*f(.83,1.679*sign,2.74),.917,'Lamp',True,.531)
        beam(m,f,'Charred',.372,0,3.391,.188,2.532,.624)
        for h in (3.166,3.622):beam(m,f,'Brass',.486,0,h,.046,2.495,.039)
        for k in range(3):m.ring('Brass',f(.487,(k-1)*.535,3.391),.169,.027,11,X)
        return
    beam(m,f,'OldLacquer',0,0,.484,.371,w+.091,.972)
    for h in (.228,.947,3.28):
        beam(m,f,'Timber',.0,0,h,.479,w+.104,.117)
        beam(m,f,'Brass',.0,0,h+.079,.436,w+.083,.019)
    for a in (-1.054,1.054):
        beam(m,f,'Charred',.01,a,2.071,.357,.149,2.316)
        beam(m,f,'Vermilion',0.,a*1.071,2.086,.29,.056,2.42)
    # Alternating paper shades, pierced windows and rail-high views of town.
    if (i+j)%3==1:
        beam(m,f,'Paper' if (j+i)%2 else 'HempPaper',0.,0,2.081,.026,2.013,2.336)
    for face_x in [-.069,.069] if (i+j)%3==1 else [.0]:
        for k in range(-3,4):
            beam(m,f,'Timber',face_x,.246*k,2.084,.058,.036,2.224)
        for h in (1.27,1.604,2.584,2.919):
            beam(m,f,'Charred',face_x,0,h,.066,2.047,.047)
        for sign in (-1.,1.):
            for h in (1.437,2.752):
                for k in range(8):
                    yy=(k-3.5)*.246
                    m.beam('Timber',f(face_x,yy,h-.157*sign),f(face_x,yy+.117,h),.027)
                    m.beam('Timber',f(face_x,yy,h-.157*sign),f(face_x,yy-.117,h),.027)
        if (i+j)%2==0:
            m.ring('Brass',f(face_x,0,2.081),.39,.027,16,(f(1.,0,0)-f(0,0,0)))

def shell(j):
    r=6.635-.181*j
    m=Kit('SutraRing'+str(j))
    w=r*2.*TAN
    for i in range(8):
        f=face(i,r)
        panel(m,f,i,j,w,j==0 and i==0)
        m.part='Brackets'
        for y in [-w/2.,-.9, .9]:joinery(m,f,y)
        if j:
            beam(m,f,'Charred',.342,0,-.249,1.597,w+.91,.343)
            beam(m,f,'Vermilion',.941,0,-.163,.531,w+.913,.169)
            for h in (0.09,.871):beam(m,f,'Vermilion',.961,0,h,.155,w+.877,.142)
            for h in (.237,.732):beam(m,f,'Charred',.961,0,h,.084,w+.833,.097)
            for y in arc(-.5,.5,15):
                m.post('Vermilion',*f(.963,y*(w+.829),.1),.819,.045 if abs(y)<.48 else .085,6)
        beam(m,f,'Jade',1.278,0,3.917,.239,w+1.087,.164)
        if i%2==0:
            lamp(m,*f(1.319,-1.663,3.026),.784,'Amber',False,.716)
            lamp(m,*f(1.319,1.663,3.026),.784,'Amber',False,.716)
    sweep(m,j,r)
    return m
def stair():
    m=Kit('SutraTurn')
    for j in range(4):
        a=-90*j
        f=tr(0,0,LIFT*j/4.,a)
        # The nosing straddles its smooth contact surface. Nominal difference
        # to a shoe on the incline is at most half a tread rise.
        m.part='Boards'
        d=IN*2./8
        for i in range(8):
            beam(m,f,'Deck',-SPAN,-IN+d*(i+.5),(i+.5)*LIFT/32.-.054,HALF*2.,d+.016,.108)
            beam(m,f,'Timber',-SPAN,-IN+d*i+.019,i*LIFT/32.-.11,HALF*2.-.247,.036,.165)
            beam(m,f,'Oak',-SPAN,-IN+d*i+.009,(i+.5)*LIFT/32.-.009,HALF*2.-.083,.073,.029)
        strip(m,'Charred',f(-SPAN,-IN,-.283),f(-SPAN,IN,LIFT*.25-.283),.327,.244)
        for sign in (-1.,1.):
            x=-SPAN+(HALF-.071)*sign
            strip(m,'Charred',f(x,-IN-.03,-.131),f(x,IN+.03,LIFT*.25-.131),.196,.346)
            rail(m,f(x,-IN,0.),f(x,IN,LIFT*.25))
        m.part='Turn'
        for n in range(8):
            dx=2*HALF/8.
            beam(m,f,'Deck',-OUT+(n+.5)*dx,-SPAN,-.102,dx-.003,2.*HALF+.002,.204)
        for x in (-OUT+.119,-IN-.119):
            beam(m,f,'Charred',x,-SPAN,-.324,.247,2.*HALF+.201,.249)
        rail(m,f(-OUT+.071,-OUT+.071,0),f(-OUT+.071,-IN,0))
        rail(m,f(-OUT+.071,-OUT+.071,0),f(-IN,-OUT+.071,0))
        for x,y in [(-IN,-IN),(-OUT+.153,-OUT+.153)]:
            m.post('OldLacquer',*f(x,y,-.434),LIFT,.148 if x==-IN else .094,12)
            for h in (.057,1.084,LIFT-.761):
                m.post('Brass',*f(x,y,h),.076,.178 if x==-IN else .125,12)
        # A four-point gradient spirals upward in the same direction as the stair.
        lamp(m,*f(-IN+.354,-IN+.354,2.262),.869,'Amber',True,1.197)
        m.beam('OldLacquer',f(-IN,-IN,3.658),f(-IN+.514,-IN+.514,3.658),.091,.086)
    return m

def lotus(m,c,r,key):
    # Carved petals, two ranks rotated by half a station.
    for layer in range(2):
        for i in range(12):
            a=(i+layer*.5)*tau/12.;n=ray(a);e=ray(a+pi/2.)
            p=V(c)+Z*layer*.07*r
            pts=[]
            for u in arc(0,1,4):
                d=.78+u*.34-.091*layer
                span=(sin(pi*u)*.198+.011)
                pts.append([p+n*(d+.037*(1.-v*v))*r+e*(v*span*r)+Z*(.119*u-.181*sin(u*2.316)+v*v*.061)*r for v in arc(-1.,1.,4)])
            m.patch(key,pts,True,False)
            m.patch(key,pts,True,True)
def altar():
    m=Kit('SutraRelic')
    disc(m,'Gritstone',0.,.287,1.315,1.243)
    disc(m,'OldLacquer',.264,.815,1.154)
    disc(m,'Brass',.826,.893,1.214)
    disc(m,'Charred',.882,1.018,1.253)
    disc(m,'Vermilion',1.018,1.098,1.14)
    m.lathe('Brass',(0,0,1.099),[(0,.867),(.064,.931),(.194,.619),(.323,.742),(.361,.481)],24)
    lotus(m,(0,0,1.313),.874,'Brass')
    m.lathe('Jade',(0,0,1.443),[(0,.517),(.076,.57),(.633,.527),(.741,.424),(.911,.169),(1.126,.138),(1.223,.04)],16)
    for i in range(8):
        n=ray(i*pi/4.)
        m.rod('Brass',n*.532+Z*1.466,n*.517+Z*2.164,.038,6)
        m.melon('WovenGold',n*.541+Z*1.868,.07,.066,.222,9,6)
        m.post('Wick',*(n*.861+Z*1.095),.293,.034,8)
        m.melon('Amber',n*.861+Z*1.458,.021,.021,.066,6,4)
    for z,r in [(1.47,.589),(2.105,.567),(2.154,.554),(2.432,.256),(2.586,.225)]:
        m.ring('Brass',(0,0,z),r,.037,28)
    for k in range(3):
        t=k*tau/3.
        r=.506-k*.071
        m.lathe('Brass',(0,0,2.51+k*.11),[(0,r),(.044,r),(.103,r*.51)],24)
    m.post('Brass',0,0,2.726,.692,.061,10,.036)
    m.melon('Wick',(0,0,3.344),.125,.125,.177,16,9)
    # Backplate, nimbus and reflected candlelight behind the reliquary.
    for r in (.937,1.046,1.125):
        m.ring('Brass',(-.459,0,2.235),r,.036,48,X)
    for j in range(32):
        d=Z*cos(tau*j/32.)+Y*sin(tau*j/32.)
        m.rod('WovenGold',V((-.458,0,2.235))+d*.955,V((-.458,0,2.235))+d*(1.271-.072*(j%2)),.024,5,.007)
    for sign in (-1.,1.):
        lamp(m,0.,sign*1.139,2.976,.617,'HempPaper',False,.773)
    return m

def gallery(m,style=0):
    deck=('Deck','Deck','Grey','Charred')[style]
    plinth=('Gritstone','Gritstone','Stone','Iron')[style]
    column=('OldLacquer','Cinnabar','ChalkTower','RustTower')[style]
    tie=('Vermilion','Jade','Woad','OldLacquer')[style]
    # Octagonal floorboards cut to the return stair. The wide holes are open
    # on the underside too. Do not draw a ceiling across that last landing.
    m.part='Lantern gallery'
    def halfwidth(y):return min(OUTER,OUTER*sqrt(2)-abs(y))
    for (lower,upper,left,right) in [
        (-OUTER,-OUT,None,None),(-OUT,-IN,None,-IN),(-OUT,-IN,OUT,None),
        (-IN,IN,None,IN),(-IN,IN,OUT,None),(IN,OUTER,None,None)]:
        n=round((upper-lower)/.252)
        for j in range(n):
            a=lower+j*(upper-lower)/n+.001
            b=lower+(j+1)*(upper-lower)/n-.001
            def slab(z):
                return [(left or -halfwidth(a),a,z),(right or halfwidth(a),a,z),
                        (right or halfwidth(b),b,z),(left or -halfwidth(b),b,z)]
            m.profile(deck,[slab(-.246),slab(0)])
    for x0,y0,x1,y1 in ((-IN,-IN+.061,IN,-IN+.061),(IN-.061,-IN,IN-.061,IN),
            (IN,IN+.061,OUT,IN+.061),(OUT+.061,-OUT,OUT+.061,IN),(-IN,-OUT-.061,OUT,-OUT-.061)):
        rail(m,(x0,y0,0),(x1,y1,0),.876)
    for i in range(8):
        f=face(i,OUTER)
        rail(m,f(-.09,-2.543,0),f(-.09,2.543,0),stone=style==2)
        beam(m,f,'Charred',-.168,0,-.161,.416,5.093,.279)
        beam(m,f,'Vermilion',-.098,0,-.379,.317,5.083,.181)
        beam(m,f,'Brass',-.021,0,-.484,.186,5.153,.038)
        # Eight posts continue into the roof brackets. The outward-facing
        # span is kept free of pendant lanterns for the small votive bell.
        x=-.935
        y=-(OUTER+x)*TAN
        m.post(plinth,*f(x,y,0.),.264,.296,12,.226)
        m.post(column,*f(x,y,.207),3.149,.2,8 if style==2 else 18,.169)
        for h in (.256,.328,2.985,3.129):m.post('Brass',*f(x,y,h),.046,.205,16)
        for side in (-1.,1.):
            m.beam('Vermilion',f(x,y+side*.051,2.95),f(x,y+side*.783,3.413),.131,.114)
        beam(m,f,tie,x,0,3.467,.372,4.487,.32)
        beam(m,f,'Jade',x,0,3.66,.492,4.598,.063)
        beam(m,f,'Charred',-.149,0,3.761,.261,5.072,.134)
        for d in (y,-.869,.869):joinery(m,face(i,5.294),d,3.299)
        if i:lamp(m,*f(-.259,0.,2.8),.938,'Lamp' if i%2 and style!=2 else 'HempPaper',style==1,.65)
    disc(m,'Timber',3.744,4.216,5.713)
    for rr,h,dye in ((4.979,3.634,'Vermilion'),(4.305,3.63,'Timber'),(3.521,3.594,'Jade'),
                     (2.596,3.61,'Brass'),(1.617,3.578,'Timber'),(1.483,3.569,'Brass')):
        m.ring(dye,(0,0,h),rr,.074,24)
    for j in range(32):
        d=ray(j*tau/32.)
        strip(m,'OldLacquer',d*1.617+Z*3.674,d*5.463+Z*3.687,.082,.139)
    m.box('Timber',(5.871,0.,3.644),(1.489,.145,.219))
    m.box('Brass',(5.981,0.,3.523),(.237,.188,.062))

def bell(m):
    m.part='Bronze bell'
    for s in (-1.,1.):
        x=1.028*s
        m.box('Gritstone',(x,.57,.154),(.485,1.195,.308))
        m.post('OldLacquer',x,.57,.23,2.666,.15,12)
        for h in (.41,2.547):m.post('Brass',x,.57,h,.121,.189,12)
        for t in (-1.,1.):
            m.beam('Timber',(x,.57,.978),(x,.57+t*.489,.291),.113,.125)
    m.box('Charred',(0,.57,2.826),(2.617,.446,.228))
    m.box('Vermilion',(0,.57,2.987),(2.819,.285,.087))
    m.ring('Brass',(0.,.57,2.572),.223,.062,21,Y)
    m.lathe('Brass',(0.,.57,0.),[(.674,.78),(.763,.773),(.892,.689),(1.026,.659),
            (1.893,.592),(2.145,.527),(2.295,.409),(2.352,.191),(2.451,.129)],32)
    for h,r in ((.752,.769),(.978,.684),(1.252,.642),(1.828,.604),(2.024,.562),(2.093,.55)):
        m.ring('Burnished',(0,.57,h),r,.029,32)
    for j in range(24):
        d=ray(j*tau/24.)
        for z,r in ((1.12,.659),(1.946,.586)):
            m.melon('Burnished',V((0.,.57,z))+d*r,.05,.05,.049,6,5)
        if j%3==0:
            m.ring('OldLacquer',d*.626+V((0.,.57,1.536)),.189,.023,15,d)
            m.rod('Burnished',d*.616+V((0.,.57,1.536)),d*.67+V((0.,.57,1.536)),.125,8,.079)
    m.rod('Charred',(0.,.57,.863),(0.,.57,.48),.073,10)
    m.melon('Burnished',(0.,.57,.443),.129,.129,.136,12,7)

def crown():
    from bian_rings import moon_instrument,crescent
    m=Kit('SutraCrown')
    gallery(m)
    moon_instrument(m)
    sweep(m,6,5.521)
    crescent(m,Z*14.936,1.097,pi*.186)
    return m

def gate():
    m=Kit('SutraGate')
    for sign in (-1.,1.):
        y=2.684*sign
        for side in (-1.,1.):
            x=.545*side
            m.box('Gritstone',(x,y,.144),(.628,.627,.298))
            m.post('Stone',x,y,.271,.228,.301,12,.19)
            m.post('OldLacquer',x,y,.324,3.837,.223,14,.192)
            m.post('Brass',x,y,.52,.082,.236,12)
            m.post('Brass',x,y,3.506,.094,.199,12)
            m.beam('Timber',(x,y,3.187),(x,y-sign*.951,3.86),.194,.142)
            lamp(m,1.046*side,2.046*sign,3.174,1.13,'Lamp',True,.451)
        m.box('Vermilion',(0,y,1.901),(.806,.366,3.506))
        m.box('Timber',(0,y,3.962),(3.281,.429,.288))
        m.box('Vermilion',(0,y+sign*.936,2.486),(.727,1.789,1.119))
        m.box('Charred',(.54*sign,0,3.84),(.486,6.89,.312))
        m.box('Jade',(.749*sign,0,4.224),(.549,7.543,.469))
        m.box('Brass',(.995*sign,0,4.118),(.134,6.627,.057))
        f=tr(0,0,0,0 if sign>0 else 180)
        for y in (-2.683,-1.574,1.574,2.683):joinery(m,f,y,4.021)
        m.box('OldLacquer',(1.092*sign,0.,4.051),(.234,2.46,.714))
        for yy in (-.592,0.,.592):
            m.ring('Brass',(1.214*sign,yy,4.05),.196,.041,17,X)
            m.rod('WovenGold',(1.216*sign,yy,4.05),(1.244*sign,yy,4.05),.112,8,.068)
    m.box('Vermilion',(0,0,4.226),(1.391,6.813,.659))
    roof(m,4.55,8.1,4.8,1.74,hip=.64,temple=True)
    return m

def author():
    yield base()
    yield stair()
    yield altar()
    for j in range(6):yield shell(j)
    yield crown()
    yield gate()
    m=Kit('SutraLamp')
    lantern(m,0,0,0,1.)
    yield m
