"""Trade furniture on the waterline. Each deck has its own material and silhouette."""
from bian_loading import *
from bian_goods import cask,crate
from bian_carpentry import board
from bian_sunning import cloth
from bian_rigging import pole
from bian_eaves import strew

def table(m,c,dx,dy,h,flip=False):
    x,y,z=c
    m.part='Trestles and footing'
    for s in (-1,1):
        for side in (-1,1):
            a=V((x+s*(dx*.5-.058),y+side*(dy*.5-.06),z-.002))
            m.beam('Oak',a,a+(h-.064)*Z,.065,.071)
            m.post('Elm',a.x,a.y,z,.107,.068,8,.051)
        m.box('Timber',(x+s*(dx*.5-.058),y,z+h*.371),(.062,dy,.055))
        m.box('Timber',(x,y+s*(dy*.5-.06),z+h-.093),(dx-.011,.072,.077))
    n=max(2,int(dx/.139))
    for i in range(n):
        v=x+dx*((i+.5)/n-.5)
        board(m,'Timber' if i%3 else 'Deck',(v,y-dy*.508,z+h),(v,y+dy*.508,z+h),dx/n,.061)

def hank(m,at,wide,h,thick,key='Cloud',bound=True,side=-1):
    # An ellipse of silk strands folded twice over a rod, then bound at the waist.
    m.part='Loose skeins'
    origin=V(at)
    phase=m.rng.uniform(0,pi*2)
    for j in range(6):
        strand=[]
        t0=phase+j*.682
        for t in arc(0,tau,25)[:-1]:
            f=(1-cos(t))*.5
            breadth=(.31+.627*f+.261*cos(f*7.544))
            u=wide*breadth*sin(t)+thick*.257*cos(t0+5.41*f)
            r=.036*cos(j*1.212+f*3.64)+.071*f+.041*f*sin(2.1*f+phase)
            strand.append(origin+V((r*side,u,-(h+.016*j)*f)))
        m.pipe(key if j%4 else 'Cream',strand,thick*.474,6,X,True)
    if bound:
        t=.29
        m.ring('Madder',origin+V((.024*side,0,-h*t)),wide*.455+thick,.012,14)

def reeler():
    m=Kit('MulberryRack')
    x,y,z=(-.459,.842,1.04)
    m.part='Two bronze bearings'
    # The hand bar runs on two journals. The centre is invariant in every sample.
    for s in (-1,1):
        py=y+s*.342
        for f in (-1,1):
            a=(x+.102+f*.216,py,0.)
            b=(x,py,z)
            m.beam('Timber',a,b,.052,.056)
        m.box('Oak',(x+.097,py,.042),(.612,.139,.084))
        m.box('Oak',(x,py,z-.06),(.137,.062,.106))
        m.ring('Brass',(x,py,z),.041,.014,16,Y)
        m.ring('Charred',(x,py+s*.023,z),.045,.016,14,Y)
    for h in (.184,.561):m.rod('Bamboo',(x+.18,y-.41,h),(x+.18,y+.41,h),.026,9)
    # A shallow basin with an inner lip, and four threads leaving the guide ring.
    c=V((x+.283,y,.673))
    m.lathe('Celadon',c,[(0.,.093),(.051,.154),(.138,.201),(.155,.193),(.155,.187),(.089,.146)],20,1.411)
    m.melon('FreshWater',c+Z*.124,.179,.253,.011,16)
    for j in range(11):
        a=tau*j/11.
        p=c+V((.115*sin(a),.193*cos(a),.136))
        m.melon('Cloud',p,.023,.029,.019,8)
    for v in (-1,1):
        p=c+Y*.257*v-Z*.096
        m.post('Bamboo',p.x,p.y,.109,.568,.036,7)
    m.box('Timber',c-Z*.036,(.287,.638,.062))
    for j in range(4):
        q=V((x+.129,y+(j-1.5)*.036,z-.029))
        m.pipe('Cloud',[q-X*.056,q,c+V((-.096,.047*j-.073,.174))],.0021,4)
        m.ring('Brass',q,.015,.004,8,X)
    # Low baskets at the buyer's feet.
    table(m,(-.54,2.784,.003),1.076,.627,.36)
    for n in (-1,1):creel(m,(-.535+.27*n,2.78,.36),.855,True)
    creel(m,(-.685,-1.324,.005),1.061,True)
    creel(m,(-.123,-1.27,.008),.808,True)
    coil(m,(-.309,-.566,.008),.191,3,.014,key='Cream')
    strew(m,(-.816,-.997,.016),Y,X,1.46,.28,16)
    return m

def white_shed():
    m=Kit('SilkHouse')
    # Corner trade sign. The wheel face points toward the opposite landing.
    W=V((-1.179,0,1.779))
    m.part='Spoked reel'
    for side in (-1,1):
        v=W+side*X*.186
        m.ring('Oak',v,.939,.049,44,X)
        m.ring('Bamboo',v,.901,.018,43,X)
        m.rod('OldLacquer',v-X*.058,v+X*.064,.164,13)
        m.ring('Brass',v+X*.056,.129,.013,19,X)
        for j in range(12):
            a=j*pi/6
            p=v+.946*(Y*cos(a)+Z*sin(a))
            m.beam('Bamboo',v,p,.045,.049,X)
            m.beam('Oak',p,p-2*X*side*.208,.051,.048,X)
            m.rod('Madder',p-X*.023,p+X*.048,.036,8)
    for i in range(20):
        v=W+.015*(i-10)*X
        m.ring('Cloud' if i%6 else 'Cream',v,.986+.005*sin(i),.011,38,X)
    m.rod('Timber',W-.406*X,W+.386*X,.065,10)
    m.beam('Brass',W+.371*X,W+.371*X+.279*Y-.081*Z,.059,.04)
    m.rod('Oak',W+.371*X+.279*Y-.081*Z,W+.52*X+.279*Y-.081*Z,.026,8)
    for side in (-1,1):
        p=W+side*X*.321
        for d in (-1,1):
            m.beam('Timber',(p.x,1.011*d,.017),p,.093,.105)
        m.box('Oak',(p.x,0,.077),(.171,2.19,.143))
    m.part='Double silk poles'
    for d in (-1,1):
        p=V((-1.537,d*1.16,0.))
        pole(m,p,p+Z*3.932,.084)
        m.rod('Oak',p+Z*3.309,p+X*1.484+Z*3.309,.057,9)
        m.rod('Timber',p+Z*2.61,p+X*.973+Z*3.327,.046,9)
        lash(m,p+Z*3.312,Z,.107,6,.014)
        lamp(m,-.247,d*1.155,2.971,.609,'Paper',False,.174)
    for level in (3.327,3.895):
        pole(m,(-1.53,-1.443,level),(-1.53,1.453,level),.058)
    pole(m,(-.325,-1.506,3.349),(-.325,1.504,3.349),.039)
    for j in range(9):
        hank(m,(-.315,(j-4)*.239,3.41),.112,.484+.304*(.5+.5*cos(j*.852)),.024,
            'Cloud' if j%4!=1 else 'Cream')
    for j in range(7):
        a=Y*((j-3)*.36)
        t=V((-1.528,0.,3.919))+a
        v=V((-.317,0.,3.384))+a
        m.cord('Straw',t,v,.152,.012)
        if j<6:cloth(m,t+.185*Y,Y,X,.588,.328,0,False,False)
    table(m,(-.912,.08,.01),.719,1.652,.308)
    for j in (-1,0,1):creel(m,(-.791,.505*j,.321),.775)
    return m

def dye_poles():
    # The rear scaffold follows the timber edge. Unglazed earthenware rests in shadow.
    from bian_colour import vat,bolt
    m=Kit('WindLengths')
    m.part='Airing frame'
    for j,(y,h) in enumerate([(-3.628,3.494),(-2.319,5.371),(.471,5.49),(1.617,4.117)]):
        x=-1.606
        pole(m,(x,y,0.),(x-.063,y+.035,h),.072)
        m.post('Oak',x,y,0,.343,.104,8)
        for r in (.232,2.483,h-.232):
            lash(m,(x-.06*r/h,y+.034*r/h,r),Z,.086,4,.008)
        m.rod('Timber',(x,y,1.876),(x+.518,y,2.49),.061,7)
        pole(m,(x-.18,y,2.498),(x+.776,y,2.498))
    for a,b,h in [(-3.904,-2.002,3.278),(-2.568,.89,5.145),(.213,1.911,3.898)]:
        pole(m,(-1.668,a,h),(-1.668,b,h),.066)
        m.rod('Charred',(-1.507,a+.134,.291),(-1.507,b-.123,2.418),.045,7)
    pole(m,(-1.086,-3.828,2.516),(-1.086,1.879,2.516),.056)
    for j,(v,w,d,k,h) in enumerate([
        (-3.309,1.004,2.259,10,3.278),
        (-1.974,.799,4.219,1,5.145),
        (-1.18,.614,3.971,2,5.145),
        (-.384,.826,3.763,8,5.145),
        (.294,.434,2.931,7,5.145),
        (1.199,1.08,2.646,5,3.898)
    ]):
        cloth(m,(-1.652,v,h),Y,X,d,w,k,True,j in (0,2,5))
    # Two shorter groups on the face of the drying rack.
    for v,w,d,k in [(-3.349,.713,1.174,5),(-2.687,.431,1.441,0),(-1.208,.719,.931,3),(1.52,.417,.817,13)]:
        cloth(m,(-1.083,v,2.524),Y,X,d,w,k,False,True)
    for j in (-1,1):
        x,y=-.49,-2.4+j*.713
        m.rod('Timber',(-1.064,y,2.483),(x+.173,y,2.483),.042,8)
        lamp(m,x,y,2.092,.627,'Lamp',True,.241)
    # The rinse water lies under the wringer and catches the cloth at the low point.
    m.part='Last rinse'
    vat(m,(-.223,.676,.01),.337,.699,'Elm',ladle=False)
    vat(m,(-.672,-2.238,.01),.493,.951,'Oak',ladle=True)
    vat(m,(-.342,-3.283,.01),.372,.773,'Timber',ladle=False)
    weave_box(m,-.561,-.711)
    cask(m,.208,-1.619,.006,.765,'Oak')
    for j in range(3):bolt(m,(-.473+.194*j,-.691,.592),Y,.663,.099,('Madder','Woad','Hemp')[j])
    strew(m,(-1.33,-1.048,.011),Y,X,2.237,.127,47)
    return m
def weave_box(m,x,y):
    crate(m,x,y,.012,.79,.879,.579,'Timber')
def trade_silk():
    from bian_colour import bolt,folded,bobbin
    m=Kit('SampleTable')
    table(m,(-1.188,0,.009),.69,1.307,.756)
    for j in range(3):
        for n in range(3-j):
            bolt(m,(-1.411+j*.094+n*.189,-.162,.768+.161*j),Y,.733,.096,
                 ('Madder','Woad','Hemp','Reserve')[(j+n)%4])
        folded(m,(-1.136,.411,.769+j*.086),.447,.353,.077,.061*j,('Reserve','Madder','Hemp')[j])
    for y in (-.671,.681):
        pole(m,(-1.467,y,.016),(-1.433,y,2.381),.044)
        lash(m,(-1.443,y,2.256),Z,.056,4,.007)
    pole(m,(-1.437,-.783,2.262),(-1.437,.815,2.263),.038)
    for j in range(5):
        cloth(m,(-1.439,-.524+.257*j,2.28),Y,X,.694+.171*cos(6.6*j+1),.221,j+1)
    for x,key in [(-1.326,'Woad'),(-1.138,'Madder'),(-.987,'Hemp')]:bobbin(m,(x,.463,1.031),1.11,key)
    return m

def bowl(m,pos,w=.194,flame=True):
    x,y,z=pos
    m.lathe('Brass',pos,[(0,w*.486),(.046,w*.463),(.079,w*.793),(.108,w),(.117,w),(.091,w*.771),(.067,w*.537)],13)
    m.post('ReedOil',x,y,z+.088,.013,w*.865,14)
    m.ring('OldLacquer',(x,y,z+.112),w,.008,15)
    if flame:
        m.rod('Cord',(x,y,z+.092),(x,y,z+.146),.01,5)
        m.lathe('Wick',(x,y,z+.125),[(0,.012),(.037,.029),(.123,.004)],7)
def oil_booth():
    m=Kit('OilMerchants')
    table(m,(.067,.218,.011),.549,1.291,.641)
    bowl(m,(.09,.216,.655),.157,False)
    for j in (1,-1):
        bowl(m,(.112,.216+j*.43,.653),.121)
        m.post('Celadon',.113,.216+j*.416,.017,.172,.13)
    # Stacked storage jars, with braided ties in different colours, below a pierced oil tree.
    m.part='Oil counter'
    x,y=1.415,-2.503
    m.box('Elm',(x,y,.076),(.894,2.311,.147))
    for d in (-1,1):
        for side in (-1,1):
            a=V((x+d*.389,y+side*1.078,.14))
            m.beam('Oak',a,a+Z*1.376,.074,.071)
            m.ring('Brass',a+1.178*Z,.054,.011,9)
        m.box('Charred',(x,y+d*1.093,.768),(.807,.048,1.261))
        m.box('Elm',(x+.383,y+d*.539,.771),(.067,1.04,1.28))
    for h in (.755,1.374):
        m.box('Deck',(x,y,h),(.94,2.348,.056))
        m.box('OldLacquer',(x-.452,y,h-.027),(.044,2.368,.066))
        m.box('Brass',(x-.479,y,h-.016),(.006,2.366,.011))
    for j in range(5):
        jar(m,(x-.118,y+.402*(j-2),.142),.699,'Celadon' if j%2 else 'OldLacquer')
        jar(m,(x-.123,y+.409*(j-2),.797),.573,('Ink','Jade','Timber')[j%3],j%2==0)
        bowl(m,(x-.278,y+.42*(j-2),1.413),.164)
    # A brass-framed fan. The inner arc carries squat paper flowers. The outer rim
    # uses longer tassels on alternating shades. Open thorns join the two.
    m.part='Golden fan'
    c=V((x+.179,y,1.381))
    theta=1.297
    def rib(t,r):return c+(Y*sin(t)+Z*cos(t))*r
    for r in (.502,1.263,1.33,2.251,2.303):
        m.pipe('Brass' if r in (.502,1.263,2.303) else 'OldLacquer',[rib(t,r) for t in arc(-theta,theta,49)],.019,7,X)
    for s in (-1,1):
        m.rod('Elm',c+Y*s*1.046,c+Y*s*1.158+Z*1.139,.044,8)
        m.rod('Timber',c-X*.51+Y*s*.956,c+Y*s*1.158+Z*1.139,.038,8)
        m.rod('Brass',c-.132*X,c+Y*s*.957,.019,7)
    for i in range(13):
        t=theta*(i-6)/6.
        p=rib(t,2.303)
        m.rod('Elm',c,p,.031,9)
        m.rod('Brass',rib(t,2.261),rib(t,2.401),.038,8,.011)
        m.rod('Oak',p,p-.469*X,.018,7)
        m.rod('Brass',p-.193*(p-c),p-.402*X,.015,7)
        m.ring('Brass',p-.043*X,.084,.012,12,X)
        k=.483+.146*(i%2)
        q=p-.434*X-Z*(k*.662)
        lamp(m,*q,k,['Paper','Amber','Lamp','Amber'][i%4],i%2==0,.276)
        if not i%2:
            p=rib(t,1.33)
            m.rod('Oak',p,p-.478*X,.017,7)
            lamp(m,*(p-.438*X-.266*Z),.505,'Lamp' if i%4 else 'Amber',True,.141)
        m.melon('Brass',rib(t,.502)-X*.034,.042,.051,.05,8)
    for r,w in ((.247,.027),(.211,.013),(.143,.024)):
        m.ring('Brass',c-X*.096+Z*.144,r,w,19,X)
    m.rod('OldLacquer',c+Z*.142,c-X*.142+Z*.142,.143,14)
    m.rod('Brass',c-.148*X+Z*.142,c-X*.185+Z*.142,.075,13)
    return m

def oil_stands():
    m=Kit('JarQueue')
    for i,d in enumerate((-1.973,2.083)):
        table(m,(.71,d,.01),.931,.477,.732)
        jar(m,(.953,d,.749),.686,'Celadon' if i==1 else 'OldLacquer',True,i==1)
        bowl(m,(.486,d,.746),.139,False)
        coil(m,(.418,d,.012),.156,4,.014)
    return m

def author():
    return [reeler(),white_shed(),dye_poles(),trade_silk(),oil_booth(),oil_stands()]
