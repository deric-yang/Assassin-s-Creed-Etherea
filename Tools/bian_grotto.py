"""Cave of Two Hawsers. All dimensions come from the three traversed
chambers in grotto.py. The cut here is a real recess, not a painted door.
"""
from bian_mesh import *
from bian_studio import curtains,painting,lamp,vase,saucer,tassel,cup
from bian_precincts import plaque,base,lantern,hanging,book,paper,candle
from grotto import GATES,ZONES,RIBS,LEDGERS,IMAGE,FLOOR,CROWN,LEDGE,cheeks
from bian_woodland import ray,leaf,crown
from math import ceil

def knuckle(m,c,a,b,h,rock='CliffBand',count=13):
    # Joint planes taper at both ends. Preserve most of each broad face
    # and round only its exposed edges, leaving a few strata proud.
    u=m.rng.uniform
    angles=[tau*i/count+u(-.136,.13) for i in range(count)]
    def round(t):return min(1.,abs(t)**.616)*(1 if t>0 else -1)
    edge=[V((a*round(cos(t)),b*round(sin(t)),0))*u(.881,1.076) for t in angles]
    slant=V((a*u(-.381,.24),b*u(-.13,.14),0))
    rings=[]
    for z,r in [(-.54,.63),(-.419,.886),(-.126,1.),(.091,.959),(.329,.84),(.435,.657),(.481,.281)]:
        rings.append([V(c)+e*r*u(.937,1.044)+z*slant+Z*h*(z+.051*sin(t)+u(-.016,.017)) for e,t in zip(edge,angles)])
    m.profile(rock,rings,True,True)

def seam(m,a,b,inward,z0,high,rough=.114,flag='IncenseStone'):
    # The back of the cut remains within a hand span of the collision line.
    o=V(a);p=V(b)
    length=(p-o).length
    phase=m.rng.uniform(-4.,3.)
    rows=[]
    for h in arc(0,high,max(3,ceil(high/.232))):
        row=[]
        for t in arc(0,1,max(4,ceil(length/.278))):
            u=length*t
            s=.71*sin(u*2.84+phase+h*.942)+.47*sin(u*4.48-h*.311)+.273*sin(u*8.47+h*1.373)
            j=.47*sin(4.92*h+.317*u)+.191*sin(12.71*h-u)
            row.append(mid(o,p,t)+Z*(z0+h)+inward*rough*(.42+.491*s+.683*j+m.rng.uniform(-.16,.16)))
        rows.append(row)
    m.patch(flag,rows,True,(p-o).cross(Z).dot(inward)<0.)

def carve():
    m=FittedKit('CaveShell')
    z=FLOOR
    x1,x2,y1,y2,z=LEDGE
    m.part='Backing'
    m.box('CliffBand',(-184.45,-90.04,z+2.91),(.913,24.62,10.13))
    seam(m,(-183.965,-101.95,0),(-183.965,-78.12,0),X,z-.27,8.06,.092)
    for side,y in [(-1,-101.7),(1,-78.31)]:
        m.box('CliffBand',(-180.31,y+side*.288,z+3.758),(8.89,.575,8.664))
        seam(m,(-184.26,y,0),(-175.89,y,0),Y*-side,z-.241,7.81,.123)
    for a,b in cheeks():
        y=(a+b)/2
        m.box('CliffBand',(-176.19,y,z+3.68),(.658,b-a,7.73))
        seam(m,(-176.514,a,0),(-176.514,b,0),-X,z-.21,7.878,.061)
        seam(m,(-175.866,a,0),(-175.866,b,0),X,z-.21,7.878,.115,'CliffBand')
        for j in range(max(2,int((b-a)*1.72))):
            t=m.rng.uniform(.14,.86)
            w=min(.65,(b-a)*t,(b-a)*(1.-t))
            h=m.rng.uniform(4.51,8.886)
            knuckle(m,(-175.86,a+t*(b-a),z+h*.38),m.rng.uniform(.182,.376),w,h)
    m.part='Arched thresholds'
    for i,(a,b,head) in enumerate(GATES):
        y=(a+b)*.5;high=head+z
        m.box('CliffBand',(-176.21,y,(high+CROWN+.21)*.5),(.705,b-a+.18,CROWN-high+.22))
        # Segmental, shallowly corbelled arches leave a clear path at head height.
        for j in range(18):
            width=(b-a)/18.
            t=.5*(j+.5)/9.
            k=sin(t*pi)
            ht=high-(1.-k)**2*.72
            knuckle(m,(-175.991,a+width*(j+.5),ht+.517),.446,width*.936,1.264)
            m.box('IncenseStone',(-176.208,a+width*(j+.5),ht+.383),(.773,width+.011,.759))
        for sign,v in [(-1,a),(1,b)]:
            base(m,-175.58,v+sign*.099,z,head-.146,.185 if i==1 else .134,True)
            for r in (.231,.411,head-.771):
                m.box('Brass',(-175.568,v+sign*.07,z+r),(.369,.374,.038))
            if i==1:
                plaque(m,'听潮' if sign==1 else '问渡',(-175.376,v+.115*sign,z+2.671),0.,.298,'Burnished','Sealed',True)
        m.box('Elm',(-175.641,y,high-.149),(.54,b-a+1.183,.324))
        m.box('Vermilion',(-175.374,y,high-.108),(.093,b-a+1.04,.103))
        m.box('Burnished',(-175.36,y,high-.224),(.13,b-a+1.188,.03))
        plaque(m,('照影','水月窟','长明')[i],(-175.209,y,high-.152),0.,.53 if i==1 else .331)
        for s in (-1,1):
            loc=V((-175.262,y+s*((b-a)*.5-.32),high-.278))
            m.beam('Elm',loc-X*.51,loc+X*.285,.137)
            lantern(m,loc,.74 if i==1 else .468,.886 if i==1 else .536)
        if i==1:
            curtains(m,(-176.512,y,high-.376),-Y,b-a+.11,head-.579,'DrySilk',.135)
    m.part='Stepped roof'
    for a,b,head in ZONES:
        # Top of the collision block doubles as a walkable ledge.
        m.box('CliffBand',(-180.151,(a+b)*.5,(z+head+CROWN+.49)/2),(8.743,b-a+.107,CROWN+.49-z-head))
        for j in range(29):
            t=m.rng.uniform(-.5,.5)
            x=m.rng.uniform(-183.84,-176.54)
            y=(a+b)*.5+(b-a)*t
            if head>6 and abs(x+180.39)<2.931 and abs(y+90.12)<2.942:continue
            knuckle(m,(x,y,z+head+.231),.988,1.13,m.rng.uniform(.769,1.824),'IncenseStone',11)
    # Tidy the horn between galleries and leave the shoulder rooms open.
    for i,(x,y,w,d) in enumerate(RIBS):
        m.box('IncenseStone',(x,y,z+3.742),(w,d,7.497))
        for off in (-1,1):
            if w>d:seam(m,(x-w/2,y+off*d/2,0),(x+w/2,y+off*d/2,0),Y*off,z-.139,7.55,.042)
            else:seam(m,(x+off*w/2,y-d/2,0),(x+off*w/2,y+d/2,0),X*off,z-.139,7.55,.042)
        m.box('Tile',(x,y,z+.138),(w+.141,d+.109,.274))
        for h in (.239,2.912,3.108):
            m.box('Brass' if h!=2.912 else 'Cinnabar',(x,y,z+h),(w+.121,d+.127,.057))
        if i<2:
            base(m,x+(.5*w if i==0 else -.5*w),y,z,4.068,.156,True)
    # The gallery above each pair of piers must be closed, not an
    # accidental view into the back of a lower roof.
    m.box('IncenseStone',(-180.23,-94.329,z+5.64),(7.85,.402,3.48))
    m.box('IncenseStone',(-180.23,-84.609,z+5.952),(7.85,.558,3.321))
    curtains(m,(-180.429,-94.221,z+3.927),X,4.719,3.438,'Woad',.17)
    # Mirror two glazed ceramic registers down the principal walkway.
    for y in (-93.99,-89.89):
        for i in range(15):
            x=-183.47+.498*i
            m.box('Glaze',(x,y,z+.004),(.466,.202,.034))
            m.box('Brass',(x,y,z+.024),(.116,.116,.012),45.)
    return m

def shrine(m):
    _,x,y,z,a,h,w=IMAGE
    m.part='Laid stone seat'
    for k in (-1.,1.):
        for j in (0,1):
            knuckle(m,(x+k*(1.447+.23*j),y+.733-j*.813,z+.17),.434,.597,.528 if j else .981,'IncenseStone')
    m.lathe('IncenseStone',(x,y,z),[(0,1.966),(.131,1.94),(.231,1.687),(.442,1.71),(.534,2.039),(.606,2.063)],38,.931)
    for h,r in [(.134,1.923),(.488,1.873),(.566,2.059)]:
        m.pipe('Burnished',[V((x+cos(t)*r,y+sin(t)*r*.93,z+h)) for t in arc(0,tau,52)[:-1]],.022,6,Z,True)
    for j in range(25):
        k=tau*j/25
        m.melon('Jade',(x+1.685*cos(k),y+1.443*sin(k),z+.327),.146,.141,.178,9,4)
    m.part='Burnished moon'
    c=V((x,y+1.539,z+3.694))
    m.rod('Woad',c,c+Y*.18,2.147,60)
    for k,d,r in [('Brass',1.632,.059),('Jade',1.731,.051),('Burnished',1.813,.03),
                  ('Tile',1.933,.112),('GoldCord',2.046,.012),('Burnished',2.1,.059)]:
        m.ring(k,c-Y*.032,d,r,64,Y)
    for j in range(58):
        t=tau*j/58
        p=V((sin(t),0.,cos(t)))
        q=V((cos(t),0.,-sin(t)))
        tip=c+p*(2.259+.069*(1-j%2))
        m.pipe('Brass',[c-Y*.041+p*2.123-q*.073,tip-Y*.057,c-Y*.041+p*2.123+q*.073], [.021,.034,.021],6)
        m.melon('GoldCord',c-Y*.145+p*1.927,.031,.051,.031)
        m.rod('Brass',c-Y*.045+p*1.531,c-Y*.082+p*(1.298+.092*(j%2)),.036,6,.007)
    # Raised lamps form the small triangle of warm light under the face.
    for sign in (-1,1):
        for j in range(3):
            q=V((x+sign*(1.047+.294*j),y-1.686+.231*j,z+.02))
            m.lathe('OldLacquer',q,[(0,.137),(.104,.107),(.151,.08),(.327+.131*j,.061),(.336+.131*j,.162)],12)
            lamp(m,q+Z*(.336+.131*j),1.,j==2)
    # A narrow hanging screen hides the blank rear of the block, but a
    # visitor can still pass on either side and see the knotted backs.
    for k in range(-2,3):
        hanging(m,(x+k*.748,-84.976,z+3.78),X,.698,3.31-abs(k)*.471,
                ['Woad','DrySilk','Jade'][abs(k)],True)

def altar(m):
    z=FLOOR
    m.part='Chancel ceiling'
    center=V((-180.341,-90.161,z+7.134))
    painting(m,'HeavenlyMusicians',center,X,Y,5.041,5.041)
    m.box('Jade',center+Z*.171,(5.44,5.44,.263))
    for hand in (X,Y,-X,-Y):
        across=Z.cross(hand)
        for i,(r,h,d,k) in enumerate([(2.547,-.021,.086,'Burnished'),(2.692,-.146,.231,'Sealed'),
                (2.769,-.283,.142,'Jade'),(2.89,-.34,.117,'Brass'),(3.084,-.461,.295,'Woad'),
                (3.243,-.544,.13,'Cinnabar')]):
            p=center+hand*r+Z*h
            m.beam(k,p-across*(r+d*.51),p+across*(r+d*.51),d,d*1.242)
        for i in range(-6,7):
            p=center+hand*3.057-Z*.638+across*i*.456
            m.box('Brass',p,(.146,.146,.147),45.)
            if i%2==0:
                q=p+hand*.411-Z*.069
                m.beam('Sealed',p-hand*.117,q+hand*.541,.186,.22)
                m.beam('Elm',q+hand*.097+Z*.066,q+hand*.46-Z*.435,.123)
                m.box('Jade',q-Z*.107,(.236,.236,.149))
                tassel(m,q-Z*.198,.361,'Madder',.031)
    m.part='Votive lamps and prayer slips'
    for i,(x,y,w,d,h) in enumerate(LEDGERS):
        axis=Y if d>w else X
        cross=Z.cross(axis)
        width=max(w,d)
        depth=min(w,d)
        o=V((x,y,z))
        top=o+Z*h
        m.box('Elm',top-Z*.053,(w+.03,d+.03,.106))
        m.box('Brass',top-Z*.048,(w+.054,d+.054,.022))
        m.box('Vermilion',top-Z*.174,(w-.071,d-.071,.183))
        for side in (-1,1):
            q=o+axis*(width/2-.102)*side
            for sign in (-1,1):
                p=q+sign*cross*(depth/2-.076)
                m.rod('Sealed',p,p+Z*(h-.096),.049,10)
                m.rod('Brass',p,p+Z*.139,.057,8)
                m.beam('OldLacquer',p+Z*(h-.39),p+Z*(h-.196)-axis*side*.268,.042,.095)
            m.beam('OldLacquer',q+Z*.311-cross*depth*.5,q+Z*.311+cross*depth*.5,.098)
        m.beam('Elm',o+Z*.319-axis*(width*.493),o+Z*.319+axis*(width*.493),.083,.148)
        if i in (0,4):
            for j in range(-4,5):
                q=top+axis*j*.283
                lamp(m,q,.86-.04*(j%2),abs(j) in (3,4))
        elif i==1:
            for j in range(-3,4):
                q=top+Y*j*.389
                if j<0:
                    for t in range(1-j):book(m,*(q+Z*t*.043),m.rng.uniform(-9,7),.983)
                elif j==0:book(m,*q,180,.831,True)
                elif j==1:paper(m,*q)
                elif j==2:vase(m,q,.49,'Celadon',True)
                else:lamp(m,q,.963,True)
        elif i==2:
            # These knots are the size of the surviving splice. Painted
            # evidence, a damaged coil and the real portable relic differ.
            for j in range(5):
                p=top+X*(-.27+j*.041)+Z*(.057*j+.046)
                m.ring('Straw' if j%2 else 'Bamboo',p,.283,.032,19)
                m.ring('Cord',p+X*.614,.212,.027,19)
            for side in (-1,1):
                p=top+X*1.634*side
                candle(m,p,1.04);vase(m,p-X*.362*side,.426,'Hare')
                for j in range(5):book(m,*(p-X*.74*side+Z*j*.041),83+j*2.41,.96)
        else:
            for j in range(-4,5):
                q=top+axis*j*.496
                if abs(j)==4:vase(m,q,.649,'Jade',True)
                elif abs(j) in (1,3):lamp(m,q,.922,True)
                elif abs(j)==2:
                    saucer(m,q,.221,'Glaze')
                    for t in arc(0,tau,5)[:-1]:m.melon('Orange',q+Z*.098+ray(t)*.113,.067,.067,.059)
                    m.melon('Loquat',q+Z*.187,.072,.072,.069)
                else:
                    cup(m,q,.239,'Brass','Grey')
                    for t in range(-3,4):
                        p=q+Z*.155+X*.024*t
                        tip=p+Z*m.rng.uniform(.27,.412)+X*t*.01
                        m.rod('Sealed',p,tip,.007,5)
                        m.melon('Wick',tip,.007,.007,.011)
    m.part='Flood at the landing'
    center=V((-183.688,-97.944,z+2.611))
    m.box('Lime',center-X*.173,(.277,6.724,3.428))
    painting(m,'TwoHawsers',center,-Y,Z,6.464,3.232)
    for j in (-1.,1.):
        for k,n,off in [('Charred',.073,.071),('Sealed',.07,0.),('Brass',.023,-.038)]:
            m.box(k,center+Y*j*(3.25+off),(n+.024,n,3.43))
            m.box(k,center+Z*j*(1.635+off),(n+.024,6.689,n))
    # A colonnade of suspended miniature niche lights faces the picture.
    for j in range(5):
        v=V((-177.002,-95.34-j*.724,z+4.241))
        lantern(m,v,.55+(.35 if j%2 else 0),.469,'Paper')
    # High register of clay stupas above the rear wall of oil.
    for i in (-1,0,1):
        q=V((-180.772+1.16*i,-78.927,z+2.155))
        m.box('Elm',q,(1.051,.411,.062))
        m.box('Sealed',q+Z*.573+Y*.138,(.876,.112,1.104))
        m.ring('Brass',q+Z*.787+Y*.064,.389,.017,26,Y)
        m.lathe('Brass' if i==0 else 'Lime',q,[(.042,.268),(.101,.283),(.122,.228),(.221,.197),
            (.246,.224),(.326,.204),(.412,.131),(.439,.118),(.49,.158),(.523,.135),(.916,.031)],12)
        for j in range(5):m.ring('Brass',q+Z*(.547+j*.067),.124-j*.0171,.022,13)
        m.melon('GoldCord',q+Z*.971,.05,.05,.077)
    shrine(m)

def inner():
    m=FittedKit('CaveLamps')
    altar(m)
    return m

def author():
    yield carve()
    yield inner()
