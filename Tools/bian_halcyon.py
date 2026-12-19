"""Two Kingfishers. Paired flower boats, not the movable oar skiffs.
The axes, gunwales and cleats use the same metre units as halcyon_motion.
All ornamental feathers are physical tapered reliefs, including their trim."""
from bian_mesh import *
from bian_goods import lamp
from halcyon_site import *
from halcyon_score import TABLE,RUBBER,STICK,STAND,DRUM,BLOW
BIRD=['Oriole','Turquoise']
LIGHT=['MoonScale','SeaFoam']
ENAMEL=['ReedFlame','DeepCeladon']
LIT=['FlameSilk','LagoonSilk']
MIDDLE=['Cinnabar','Jade']
HINGE_BIRD=V((-.131,0.,HINGE+.571))
FIN_POLE=1.118
def circles(m,point,side,axis,metal='Brass'):
    m.ring(metal,point,.088,.015,16,axis)
    m.ring('GoldCord',point,.061,.006,16,axis)
    m.rod('Charred',V(point)-axis*.024,V(point)+axis*.024,.044,12)
def clusters(m,p,hue,scale):
    x,y,z=p
    m.melon(hue,p,.044*scale,.044*scale,.076*scale)
    for a in (.841,-.841):
        m.rod('Brass',(x,y,z+a*.065*scale),(x,y,z+a*.091*scale),.027*scale,7)
    m.post('GoldCord',x,y,z-.126*scale,.052*scale,.018*scale)
    m.lathe(hue,(x,y,z-.136*scale),[(k*scale,u*scale) for k,u in [(-.203,.04),(-.094,.017),(.0,.024),(.032,.009)]],8)
def ribbon(m,p,q,v,w,key,camber=.048,spine=True,trim='GoldCord',divs=12):
    # Feather centreline p to q. v is the leading edge direction. Convex
    # underside and overlapping facets along the outer vane avoid paper-thin wings.
    p=V(p);q=V(q);v=V(v)
    d=(q-p).normalized()
    normal=d.cross(v).normalized()
    v=normal.cross(d)
    def pos(t,u,k=0.):
        ridge=(.025+.975*sin(pi*min(1.,t))**.576)
        width=w*ridge*(1.084-t*.201)
        mid=p.lerp(q,t)+v*(w*.396*sin(t*pi))+normal*camber*(t-t*t)*4.
        return mid+v*(u*width)+normal*((.134*(1.-u*u)+k)*width)
    rows=[]
    for t in arc(0.,1.,divs):
        # v cross normal is d. Positive section orientation at tip.
        rows.append([pos(t,-1.),pos(t,0.,-.337),pos(t,1.),pos(t,.338),pos(t,0.,.041),pos(t,-.338)])
    m.profile(key,rows,True,True)
    if spine:
        a=arc(.044,.915,8)
        m.pipe(trim,[pos(t,0.,.083) for t in a],[max(.0013,w*(.084-.067*t)) for t in a],5)
def sidewave(m,point,size,key,radius=.015,axis=1):
    # Gilt wave tips. Spiral in a vertical plane on both flanks.
    o=V(point)
    points=[]
    for t in arc(0.,1.,24):
        q=(.118+t*1.23)*tau
        r=(.038+.956*t**.894)*size
        points.append(o+X*(axis*cos(q)*r)+Z*(sin(q)*r*.768))
    m.pipe(key,points,[radius*(.21+.88*t) for t in arc(0.,1.,24)],6)
def w(x):
    v=knot((x-1.21)/(PROW-1.21))
    u=knot((-x-3.231)/(-STERN-3.231))
    return BEAM-.332*u*u-.538*v*v
def raise_edge(x):
    return .177*knot((x-.934)/(PROW-.934))**2+.241*knot((-x-2.98)/(-STERN-2.98))**2
def ribs(m,idx):
    m.part='Wide bottom with copper nails'
    # Keep the recess in front of the ladder clear beneath the top foothold.
    steps=[STERN+(PROW-STERN)*k/36 for k in range(37)]
    m.profile('Charred',[
        [(x,sg*(w(x)*t),z+raise_edge(x)*a) for sg,t,z,a in
         [(-1,.75,-.425,.15),(1,.75,-.425,.15),(1,.866,-.213,.24),(1,.972,.356,.32),
          (1,.998,.815,.0),(-1,.998,.815,0),(-1,.972,.356,.32),(-1,.866,-.213,.24)]]
        for x in steps])
    for k in range(43):
        x=STERN+(k+.5)*(PROW-STERN)/43
        wid=(PROW-STERN)/43-.0031
        m.profile('Deck',[[V((q,s*(w(q)-.011),z)) for s,z in [(-1,DECK-.077),(1,DECK-.077),(1,DECK),(-1,DECK)]] for q in [x-wid*.5,x+wid*.5]])
        for s in (-1,1):
            m.post('Iron',x,s*(w(x)-.185),DECK-.008,.011,.012,6)
    m.part='Sheer strakes'
    for s in (-1,1):
        def at(x,z,y=.0,k=1.):
            return V((x,s*(w(x)+y),z+k*raise_edge(x)))
        for mat,z,a,b,c in [('Timber',.169,-.041,.045,.067),('Brass',.401,-.017,.029,.031),('OldLacquer',.793,-.013,.045,.142),
                            ('GoldCord',.854,-.011,.038,.019),('Oak',.921,-.024,.067,.068),('GoldCord',.659,.027,.03,.016)]:
            m.profile(mat,[[at(q,z+e*c/2,a+d*b/2.,z) for d,e in ((-s,-1),(s,-1),(s,1),(-s,1))] for q in steps])
        m.profile(ENAMEL[idx],[[at(q,z,o,.67) for z,o in ((.432,-.045),(.432,.013*s),(.735,.014*s),(.735,-.046))] if s==1 else
                              [at(q,z,o,.67) for z,o in ((.432,.013),(.432,-.045),(.735,-.046),(.735,.014))] for q in steps])
        m.part='Counter-rotating gilt spirals'
        for k in range(13):
            x=-4.884+k*.571
            u=x+.268
            def band(t,e):
                j=x+t*.516
                return at(j,.567+.077*sin(tau*t+e),.028,.62)
            for offset in (0.,pi):
                pts=[band(t,offset) for t in arc(.0,1.,16)]
                m.pipe('Brass' if offset else 'GoldCord',pts,.009 if offset else .012,5)
            p=at(u,.567,.037,.62)
            m.rod('Burnished',p-Y*s*.023,p+Y*s*.017,.047,8)
            m.melon(MIDDLE[idx],p+Y*s*.017,.031,.019,.031)
        m.part='Fender rings and boat-hooks'
        for x in [-4.882,-3.154,-1.773,1.703,2.184]:
            o=at(x,.616,.054,.79)
            m.rod('Iron',o-Y*s*.083,o+Y*s*.021,.043,8)
            m.ring('Burnished',o-Z*.075,.082,.018,14,Y)
            for k in range(2):
                a=o-Z*(.227+k*.033)
                m.ring('Straw',a,.137,.025,18,Y)
        for x in (-4.783,-2.713,1.568):
            p=at(x,DECK+.035,-.18,0.)
            m.post('Timber',p.x,p.y,p.z-.087,.326,.061,10)
            for j in range(5):
                m.ring('Hemp',p+Z*(.038+j*.026),.077,.015,15)
            m.rod('Oak',p-X*.158+Z*.174,p+X*.158+Z*.174,.03)
        m.part='Stern rail, golden eyes'
        for x in [STERN+.086,-4.427,-3.463,-2.498,-1.86]:
            p=at(x,DECK,-.099,0.)
            m.post('Timber',p.x,p.y,p.z,.583,.044,8)
            m.post('Brass',p.x,p.y,p.z+.538,.045,.061,8)
            m.melon('Burnished',p+Z*.61,.048,.048,.06)
        r=[at(x,DECK+.49,-.099,0.) for x in arc(STERN+.086,-1.86,20)]
        m.pipe('OldLacquer',r,.056,9)
        for v in (.136,.338):
            m.pipe('Brass' if v<.2 else 'Oak',[u-Z*v for u in r],.018 if v<.2 else .034)
    m.part='Climb out'
    for s in (-1,1):
        y=.31*s
        m.post('Timber',LADDER,y,-.786,1.731,.036,10)
        m.post('Brass',LADDER+.126,y,-.038,1.348,.018,12)
        for z in (-.038,.345,.675,.906):
            m.rod('Brass',(LADDER,y,z),(LADDER+.126,y,z),.019,8)
        m.melon('Burnished',(LADDER+.126,y,1.331),.026,.026,.039,10)
        m.pipe('Brass',[(LADDER+.126,y,1.306),(LADDER+.068,y,1.326),(PROW-.02,y,1.336),(PROW-.11,y,1.241),(PROW-.11,y,DECK)],.022,9)
        for z in (-.239,.517,.779):
            m.rod('Iron',(PROW-.067,y,z),(LADDER,y,z),.028)
    for k in range(6):
        z=.74-.28*k
        m.beam('Oak',(LADDER-.014,-.332,z-.019),(LADDER-.014,.332,z-.019),.073,.038)
        for s in (-1,1):m.ring('Hemp',(LADDER-.015,s*.269,z-.02),.041,.009,10,Y)
def torch(m,i,p,k,mat='Amber'):
    x,y,z=p
    m.post('OldLacquer',x,y,DECK-.03,z-DECK+.585*k,.031*k,10)
    m.post('Brass',x,y,DECK+.154,.033,.067*k)
    m.beam('Oak',(x-.076*k,y,z+.55*k),(x+.376*k,y,z+.55*k),.045*k)
    m.rod('Brass',(x,y,z+.335*k),(x+.234*k,y,z+.549*k),.015*k)
    lamp(m,x+.327*k,y,z,k,mat,True,.17)
    clusters(m,(x+.327*k,y,z-.49*k),MIDDLE[i],k*.809)

def rigging(m,i):
    m.part='A-frame, shoulder stays and ironties'
    for s in (-1,1):
        y=s*1.042
        m.box('Charred',(0.,y,DECK+.097),(1.944,.264,.194))
        m.box('Oak',(0.,y,DECK+.22),(1.661,.215,.067))
        m.post('Timber',0.,y,DECK,HINGE+.345-DECK,.126,14,.092)
        for q in (-1,1):
            a=V((q*1.684,y*.986,DECK+.013))
            m.box('Oak',(a.x,a.y,DECK+.034),(.273,.218,.107))
            m.box('Brass',(a.x,a.y,DECK+.083),(.224,.221,.029))
            b=V((q*.012,y,HINGE-.783))
            m.rod('OldLacquer',a,b,.066,10,.058)
            for j in (.029,.327,.922):
                c=a.lerp(b,j)
                u=(b-a).normalized()
                m.rod('Brass',c-u*.043,c+u*.043,.073,10)
                for v in (-.059,.059):m.ring('GoldCord',c+u*v,.069,.009,10,u)
            m.rod('Timber',(0.,y,DECK+.379),(q*.984,y,DECK+1.92),.053)
            # Wood true horizontal braces are well above the rider at the sides.
            m.rod('Oak',(q*1.362,y,DECK+1.022),(q*.009,y,DECK+1.022),.051)
            for z in (1.319,2.069,4.312):
                d=knot((z-.892)/(HINGE-.783-.892))
                p=V((q*(1.684-1.672*d),y,z))
                m.pipe('Brass',[p-X*(.097*q)-Z*.04,p+Y*s*.071,p+X*(.09*q)+Z*.041],.018)
        for z in (1.224,1.778,2.853,4.008,5.483,5.96,6.37):
            r=.139-(z-DECK)*.0043
            m.post(ENAMEL[i],0,y,z-.072,.144,r,12)
            m.post('Burnished',0,y,z-.038,.076,r+.008,12)
            for k in [-1,1]:
                m.ring('GoldCord',(0.,y,z+.062*k),r+.002,.013,14)
        for q in (-1,1):
            pts=[(q*.176*sin(pi*t)+q*.028*t,y+s*.133,1.894+3.49*t) for t in arc(0.,1.,23)]
            m.pipe('GoldCord',pts,.009,5)
        for j in range(4):
            p=V((0.,y+s*.126,2.351+.897*j))
            m.melon(MIDDLE[i],p,.087,.044,.16,10)
            m.ring('Burnished',p,.088,.009,12,axis=Y)
            m.melon('WovenGold',p+Y*s*.043,.023,.019,.044,8)
        m.part='Axle bells'
        m.beam('OldLacquer',(-.566,y,6.039),(.566,y,6.039),.159,.123)
        for q in (-1,1):
            m.rod('Brass',(0.,y,5.727),(.341*q,y,6.042),.034)
            lamp(m,.468*q,y,5.695,.423,LIGHT[i],False,.412)
            clusters(m,(.468*q,y,5.481),MIDDLE[i],.476)
        m.post('Brass',0.,y,HINGE+.276,.201,.061)
        m.melon('Burnished',(0,y,HINGE+.469),.073,.073,.138,10,6)
        circles(m,V((0,y+s*.142,HINGE)),s,Y)
        m.part='Bell tassels'
        for q in (-1,1):
            curve=[V((q*t,y,6.413+.178*t*t)) for t in arc(0.,.942,15)]
            m.pipe('OldLacquer',curve,[.077-.029*t for t in arc(0.,1.,15)],10)
            m.pipe('Brass',[p+Z*.053 for p in curve],.013)
            m.pipe('Oak',[(.187*q,y,6.419),(.535*q,y,6.082),(.767*q,y,6.521)],.033)
            lamp(m,q*.875,y,6.119,.495,'Amber',True,.502)
            clusters(m,(q*.875,y,5.88),LIT[i],.513)
    m.part='King post and drum brake'
    m.rod('Charred',(0,-1.288,HINGE),(0.,1.288,HINGE),.086,22)
    for sign in (-1,1):
        y=sign*.435
        m.rod('Burnished',(0,y-.088,HINGE),(0,y+.088,HINGE),.108,18)
        for k in (-1,1):m.ring('Brass',(0,y+k*.083,HINGE),.117,.019,20,Y)
    m.beam(ENAMEL[i],(0.,-1.348,HINGE+.204),(0.,1.348,HINGE+.204),.24,.199)
    for j in (-1,1):
        m.beam('GoldCord',(.122*j,-1.362,HINGE+.178),(.122*j,1.362,HINGE+.178),.022,.036)
        m.rod('Burnished',(0.,1.246*j,HINGE),(0.,1.333*j,HINGE),.128,16)
        m.cord('Cord',(-.934,1.041*j,6.564),(-4.885,.778*j,2.382),.453,.012)
        m.cord('Cord',(.934,1.041*j,6.564),(2.123,.731*j,1.903),.282,.012)
        for pt in [(2.123,.731*j,1.903),(-4.885,.778*j,2.382)]:
            m.ring('Burnished',pt,.033,.008,12,Y)
            m.melon('Brass',pt,.022,.022,.032)
        m.pipe('Brass',[(.211*j,.0,HINGE+.271),(.244*j,.0,HINGE+.362),(.0,.0,HINGE+.496)],.032)
        m.rod('Oak',(0.,0.,HINGE+.28),(0.,.763*j,HINGE+.52),.049)
    m.rod('OldLacquer',(0.,-.889,HINGE+.507),(0.,.889,HINGE+.507),.07,12)
    m.melon('OldLacquer',(-.083,.0,HINGE+.409),.41,.348,.141,16,6)
def bird(m,i):
    m.part='Carved kingfisher, breast and cheek patch'
    p=HINGE_BIRD
    q=p+V((.437,0.,.329))
    m.melon(ENAMEL[i],p,.472,.271,.238,24,12)
    m.melon('HoneySilk',p+V((.183,0.,-.063)),.353,.227,.202,24,12)
    m.melon('WovenGold',p+V((.296,0.,.068)),.322,.213,.261,28,14)
    m.melon(ENAMEL[i],q,.302,.235,.251,20,10)
    m.melon(MIDDLE[i],q+V((-.035,0.,.094)),.304,.226,.191,28,14)
    m.part='Layered crown, cheek and finely incised bill'
    for j in range(13):
        a=(-1.+j/6.)*1.18
        side=sin(a);top=cos(a)
        tip=q+V((.219,side*.122,top*.133+.051))
        trail=q+V((-.342-.093*top,side*.172,top*.151+.072))
        buf=[tip.lerp(trail,k)+V((.0,side*.103,top*.095))*sin(pi*k) for k in arc(0.,1.,12)]
        m.pipe(LIT[i] if j%2==0 else 'GoldCord',buf,[.003+.008*sin(pi*k)**.6 for k in arc(0.,1.,12)],6)
    for j in (-1,1):
        brow=[q+V((.25-.476*t,j*(.146+.075*sin(pi*t)),.072+.014*sin(pi*t))) for t in arc(0.,1.,10)]
        m.pipe('Burnished',brow,.014,7)
    # Long wedge bill, two ferrules and a fine split in the silhouette.
    tip=q+V((.878,.0,-.189))
    m.rod('Iron',q+X*.194,tip,.1,8,.007)
    m.rod('Burnished',q+X*.25-Z*.063,tip-Z*.014,.066,8,.002)
    m.part='Crown pinfeathers'
    for s in (-1,1):
        eye=q+V((.102,s*.221,.027))
        m.melon('MoonScale',q+V((-.124,s*.203,-.065)),.174,.046,.077,18,9)
        m.melon('GoldCord',eye,.061,.022,.053,14,7)
        m.melon('Ink',eye+Y*(.016*s),.049,.019,.043,14,7)
        m.melon('Wick',eye+V((.013,s*.034,.016)),.011,.008,.011)
        for j in range(3):
            a=q+V((-.01,.154*s,.095+.04*j))
            b=q+V((-.416-.085*j,.156*s,.123+.082*j))
            ribbon(m,a,b,s*Z,.051,[MIDDLE[i],'GoldCord',ENAMEL[i]][j],.011,False,divs=7)
        for j in range(4):
            v=j/4.
            da=p+V((.16-v*.259,s*(.205-.041*v),.082))
            db=p+V((-.44-v*.334,s*(.187+.006*v),.02-.032*j))
            ribbon(m,da,db,Y*s+Z,.103,[ENAMEL[i],MIDDLE[i],'GoldCord',ENAMEL[i]][j],.028,True)
        for j in range(3):
            a=p-X*.283+Y*s*.083
            b=p+V((-1.087-.094*j,s*(.122+j*.199),-.084+.061*j))
            ribbon(m,a,b,Y*s,.094,[LIT[i],MIDDLE[i],ENAMEL[i]][j],.071*s,True)
    m.part='A thin gilded nimbus'
    o=q+V((-.219,0.,.061))
    m.ring('Burnished',o,.463,.017,42,X)
    m.ring('WovenGold',o,.441,.006,42,X)
    for j in range(9):
        a=pi*j/8
        n=o+Y*(.462*cos(a))+Z*(.462*sin(a))
        m.melon(LIGHT[i],n,.016,.016,.023)
def wing(i,sg):
    # The high feather fans have their own balanced hinges. Both are driven
    # by the empty axle as well as the weight of the rider.
    m=Kit(BIRD[i]+('Port' if sg>0 else 'Starboard'))
    m.part='Kingfisher, telescoping primary feathers'
    d=Y*sg
    m.rod('Oak',(0.,0.,0.),d*.748-X*.041+Z*.454,.066,10,.043)
    m.rod('GoldCord',(0.,0.,0.),d*.742-X*.052+Z*.511,.023)
    m.melon(ENAMEL[i],(0.,0.,0.),.162,.104,.161,14,7)
    for j in range(11):
        u=j/10.
        a=V((-.132+.189*u,sg*(.027+.463*u),.04+.344*u))
        b=V((-1.249+u*1.542,sg*(.355+.709*sin(u*1.933)),.015+.446*u+.357*sin(pi*u)))
        key=(ENAMEL[i],MIDDLE[i],LIT[i],ENAMEL[i],MIDDLE[i])[j%5]
        ribbon(m,a,b,-X*(1.-u)+d*(.782-1.49*u)+Z*.596,.109,key,.084*sg,True,divs=11)
        c=a.lerp(b,.821)
        # Fine tip gleam, not a fully lit fan.
        m.melon('GoldCord',c+Z*.044,.034,.021,.033)
    for j in range(7):
        u=j/6.
        a=V((.159-.027*u,sg*.113,.0))
        b=V((-.541+.573*u,sg*(.276+.387*u),.144+.441*u))
        ribbon(m,a,b,Z*(1-u)+X*u,.086,'Burnished' if j%2 else MIDDLE[i],.078*sg,True,trim=LIGHT[i],divs=8)
    return m

def shore(m,i):
    m.part='Cypress skirting, lantern trees'
    for s in (-1,1):
        for x,y,z,k in [(-5.126,.778,2.044,.666),(1.973,.731,1.648,.463)]:
            torch(m,i,(x,y*s,z),k,'Amber' if x<0 else LIGHT[i])
            m.pipe('Brass',[(x-.049,y*s,z+.324*k),(x-.107,y*s,z+.448*k),(x-.265,y*s,z+.582*k)],.015)
        m.post('Brass',-4.846,.778*s,2.356,.196,.016)
        m.rod('Brass',(-4.847,.778*s,2.382),(-5.149,.778*s,2.384),.018)
        for x in (-4.695,1.189):
            u=x<0.
            y=.964 if u else 1.096
            pos=V((x,y*s,DECK+.106))
            lamp(m,x,y*s,DECK+.403,.665,LIT[i],False,.054)
            m.post('Charred',x,y*s,DECK,.191,.175,10)
            m.post('Brass',x,y*s,DECK+.181,.029,.158,10)
        m.part='Scalloped prow with paired feather inlay'
        a=V((1.257,s*1.05,DECK+.134))
        b=V((PROW+.146,s*.599,DECK+.615))
        for j in range(4):
            w=-.107*j
            ribbon(m,a+Z*(w*.18),b+Z*w-X*.029*j,s*Z,.089,
                  (ENAMEL[i],MIDDLE[i],'GoldCord',ENAMEL[i])[j],.057,True,trim=LIGHT[i])
        p=V((PROW+.114,s*.642,DECK+.443))
        m.melon(ENAMEL[i],p,.135,.095,.135,14,8)
        m.rod('Burnished',p,p+V((.303,-s*.012,-.075)),.049,9,.009)
        m.melon(LIT[i],p+V((.0,s*.092,.046)),.045,.026,.038)
        m.melon('Ink',p+V((.013,s*.111,.046)),.023,.01,.019)
        m.melon('Wick',p+V((.016,s*.119,.056)),.009,.008,.01)
        m.part='Aft scroll and cleat'
        sidewave(m,(-4.191,1.279*s,1.099),.226,'Brass',.021)
        sidewave(m,(-3.337,1.287*s,1.097),.231,'Brass',.021,-1)
        m.rod('Oak',(-4.441,.87*s,.913),(-2.389,.864*s,.948),.045)
    m.part='Planked hatch and runner mat'
    for k in range(9):
        m.box('Hemp' if k%2 else 'Straw',(-2.473+.09*k,0.,DECK+.012),(.09,1.276,.024))
    for j in range(2):
        for s in (-1,1):
            m.box(ENAMEL[i],(-2.107,s*(.538+.055*j),DECK+.027),(.816,.027,.01))
def percussion(m):
    m.part='Splayed drum stand, two heads'
    p=V((DRUM,.0,TABLE+DECK))
    for j in range(4):
        a=pi*(.25+j*.5);f=X*cos(a)+Y*sin(a)
        m.rod('OldLacquer',p-Z*.555+f*.16,p-Z*TABLE+f*.332,.041,10)
        m.rod('Brass',p-Z*(TABLE-.061)+f*.301,p-Z*TABLE+f*.332,.051,10)
    m.ring('OldLacquer',p-Z*.803,.243,.027,22)
    m.lathe('OldLacquer',p,[(-.649,.263),(-.581,.314),(-.508,.356),(-.335,.421),(-.216,.414),(-.115,.389),(-.037,.373)],26)
    m.lathe('DrumSkin',p,[(-.087,.376),(-.015,.379),(-.004,.369),(.0,.354)],32)
    for j in range(3):
        m.ring('Burnished',p-Z*(.079+j*.162),(.38,.411,.397)[j],.014,32)
    for k in range(32):
        d=tau*k/32
        m.melon('Brass',p-Z*.051+.378*(X*cos(d)+Y*sin(d)),.017,.017,.017,6,4)
    for j in range(8):
        d=tau*j/8.
        m.ring('GoldCord',p-Z*.339+.414*(X*cos(d)+Y*sin(d)),.069,.005,12,X*cos(d)+Y*sin(d))
def hull(i):
    m=Kit(BIRD[i]+'Barge')
    ribs(m,i)
    rigging(m,i)
    bird(m,i)
    shore(m,i)
    if i==0:percussion(m)
    return m
def trapeze():
    m=Kit('BirdPerch')
    m.part='Rattan grips'
    m.rod('Oak',(0.,-.497,0.),(0.,.497,0.),.0168,12)
    for s in (-1,1):
        y=s*HALF
        m.rod('Brass',(0.,y-.044,0.),(0.,y+.044,0.),.031,12)
        m.ring('Burnished',(0.,y,.052),.041,.011,12,Y)
        m.melon('Burnished',(0.,s*.499,0.),.029,.032,.027)
        for j in range(4):
            m.ring('GoldCord',(0.,s*(.142+j*.012),0.),.018,.003,12,Y)
            m.ring('GoldCord',(0.,s*(.328+j*.012),0.),.018,.003,12,Y)
        for k in range(3):
            t=tau*k/3
            m.pipe('Hemp' if k==0 else 'Straw',[(.007*cos(t+17*z),y+.007*sin(t+17*z),z) for z in arc(.066,CABLE-.074,126)],.00765,6)
        for z in (.117,.173,.2,CABLE-.208,CABLE-.163,CABLE-.111):
            m.post('Brass',0.,y,z,.019,.019,10)
        m.post('Cord',0.,y,CABLE-.119,.132,.012)
        m.post('Cord',0.,y,.081,.097,.012)
    return m
def mallet():
    m=Kit('ReboundStick')
    m.part='Knotted drum beater'
    m.rod('Bamboo',(-.081,0.,0.),(STICK,0.,0.),.0145,14,.0095)
    for x in (-.078,.063,.218,.259):
        m.rod('GoldCord',(x,0.,0.),(x+.017,0.,0.),.0154,14)
    m.melon('Cinnabar',(STICK,0.,0.),RUBBER,RUBBER,RUBBER,16,8)
    m.ring('GoldCord',(STICK-.016,0.,0.),.028,.0026,20,X)
    return m
def flute():
    m=Kit('BlossomPipe')
    m.part='Dizi with six finger holes'
    for x in (-.074,.0,.077,.141,.253,.318,.411,.542):
        m.rod('Cord',(x-BLOW,.0,.0),(x-BLOW+.011,.0,.0),.016,16)
        m.ring('Brass',(x-BLOW+.006,.0,.0),.017,.0018,16,X)
    m.rod('Bamboo',(-.084-BLOW,0,0),(.557-BLOW,0,0),.014,18,.012)
    m.rod('Iron',(.542-BLOW,0,0),(.561-BLOW,0,0),.008,18)
    m.melon('GoldCord',(-.087-BLOW,.0,.0),.015,.015,.015)
    for x in (0.,.083,.15,.18,.21,.294,.326,.356,.469):
        m.melon('Charred',(x-BLOW,0.,.013),.006,.006,.003)
    return m
def author():
    return [hull(0),hull(1),wing(0,1),wing(0,-1),wing(1,1),wing(1,-1),trapeze(),mallet(),flute(),wake(False),wake(True)]

def wake(swim):
    m=Kit('BirdSwim' if swim else 'BirdCrown')
    key='WetFeathers'
    rand=m.rng.uniform
    def grid(tag,n,rows,fun):
        verts=[];uvs=[]
        for j in range(rows+1):
            b=j/rows
            verts.append(m.ids([fun(a,b) for a in arc(0.,1.,n)]))
            # A single packed horizontal ID aliases the next particle at 256
            # on the 16-bit UV path. Preserve a margin on all four cell edges.
            uvs.append([(tag%32+.125+.75*a,1.-(tag//32+.125+.75*b)) for a in arc(0.,1.,n)])
        for j in range(rows):
            for k in range(n):
                order=[(j,k),(j,k+1),(j+1,k+1),(j+1,k)]
                m.face(key,[verts[r][c] for r,c in order],[uvs[r][c] for r,c in order],True)
    m.part='Gravity waves and fragmented foam'
    if swim:
        grid(270,21,37,lambda a,b:V((-1.09+4.34*b,2.84*(.5-a),.011)))
    else:
        grid(0,44,44,lambda a,b:V(((b-.453)*6.411,6.108*(.5-a),.011)))
        m.part='Broken vase of rising water'
        for i in range(1,57):
            a=i*2.399963
            right=V((cos(a),sin(a),0.))
            front=V((sin(a),-cos(a),0.))
            width=rand(.076,.198)
            offset=front*rand(.039,.157)+Z*.011
            grid(i,3,7,lambda u,v:offset+right*(width*(1.11-.473*v)*(2*u-1))+Z*(v*.063))
    # Low-cost tapered cards. Their horizontal axes see both banks.
    m.part='Curtain of spray'
    for i in (range(271,374) if swim else range(57,521)):
        a=i*2.399963
        front=V((sin(a),-cos(a),0.));right=V((cos(a),sin(a),0.))
        if swim:
            offset=V((rand(-.461,.293),(-1 if i%2 else 1)*rand(.201,.321),.016))
            r=rand(.006,.014)
        elif i>464:
            offset=front*rand(.126,.411)+Z*.149
            r=rand(.128,.383)
        else:
            offset=front*rand(.044,.22)+Z*.013
            r=rand(.005,.016)
        height=r*rand(.89,1.316)
        grid(i,1,1,lambda u,v:offset+right*(r*(2*u-1))+Z*(height*(2*v-1)))
    return m
