"""The gate, the chanting nave, the dormitory, the belfry and scriptorium.
The high-foot tables and the two music desks use real footprints from
chambers.py. All coordinates are in the axes of the hall survey.
"""
from bian_fixtures import *
from bian_studio import textleaf
from bian_college import kettle,brushpot,rack,shoot

def offerings(m,p,r=.27,n=8,kind='Pear'):
    p=V(p)
    saucer(m,p,r,'Burnished')
    for i in range(n):
        q=p+Z*r*.261+ray(tau*i/n)*r*.62
        m.melon(kind,q,r*.211,r*.219,r*.228,9,5)
        m.rod('Laurel',q+Z*.189*r,q+Z*.252*r+X*.043*r,r*.024,6)
    for i in range(4):
        m.melon(kind,p+Z*r*.531+ray(tau*i/4)*r*.277,r*.211,r*.219,r*.228,9,5)

def incense(m,p,k=.339):
    o=V(p)
    # Ash in a rounded tripod, the base of each stick below the ash line.
    for j in range(3):
        d=ray(tau*j/3)
        m.rod('Brass',o+d*.54*k,o+d*.49*k+Z*k*.581,.111*k,9,.132*k)
    m.lathe('Glaze',o,[(k*h,k*r) for h,r in [( .272,.515),(.491,.784),(.766,.846),
              (1.,.714),(1.072,.722),(1.11,.793),(1.196,.793),(1.196,.697),(1.12,.697)]],26)
    for h,r in [(.54,.816),(1.076,.767),(1.157,.797)]:m.ring('Brass',o+Z*h*k,r*k,.03*k,25)
    m.melon('Haze',o+Z*k*1.121,k*.683,k*.698,k*.072,17,5)
    for s in (1.,-1.):
        m.pipe('Brass',[o+(X*s*r+Z*h)*k for r,h in ((.821,.718),(1.06,.828),(1.153,1.266),(.781,1.198))],.047*k,7,Y)
    for j in range(11):
        q=o+Z*k*1.119+ray(2.398*j)*k*.114*sqrt(j)
        e=q+Z*k*m.rng.uniform(.791,1.588)+ray(j*.561)*k*.145
        m.rod('DrySilk',q,e,k*.019,5)
        m.rod('WickRed',e,e+Z*.016,k*.019,6)

def tablets(m,o,w,n=9,f=1.):
    # Prayer slips sit in slotted strips, progressively higher in back.
    q=V(o)
    for row in range(2):
        y=-f*.195*row
        base=q+Y*y
        delta=.076+row*.214
        m.box('Sealed',base+Z*delta*.5,(w,.173,delta))
        m.box('Brass',base+Z*(delta-.021),(w+.019,.18,.022))
        for j in range(n):
            p=base+Z*delta+X*((j+.5)*w/n-w*.5)
            h=m.rng.uniform(.311,.478)
            m.box('OldLacquer',p+Z*h*.5,(.135,.056,h))
            m.box('Hemp',p+Z*h*.5+Y*.032*f,(.101,.019,h-.056))
            m.melon('Brass',p+Z*h,.068,.033,.074)
            for k in range(7):
                m.box('Tea',p+Z*(h*.77-k*h*.093)+Y*.045*f,(.02 if k%2 else .037,.006,.021))
            m.box('SealingWax',p+Z*.052+Y*.047*f,(.047,.007,.033))

def circle(m,p,r):
    m.part='Metal aureole'
    for z,col,rad in [(0.,'Burnished',.066),(.147,'Vermilion',.034),(.211,'Brass',.024)]:
        m.ring(col,p,r+z,rad,64,Y)
    for j in range(8):
        d=X*cos(j*pi/4)+Z*sin(j*pi/4)
        n=Y.cross(d)
        m.rod('Glaze',p+d*.17,p+d*(r+.018),.067,10,.037)
        m.rod('Burnished',p+d*.25,p+d*(r-.16),.038,10,.049)
        o=p+d*.653*r
        m.ring('Brass',o,.22,.027,13,Y)
        pts=[o-d*.191,o-d*.078+n*.126,o+d*.07+n*.108,o+d*.238,o+d*.073-n*.114,o-d*.071-n*.123]
        m.pipe('Burnished',pts,.023,6,Y,True)
        m.melon('Jade',o,.059,.052,.059)
    m.melon('Brass',p,.269,.107,.269,17)
    m.melon('Jade',p+Y*.093,.143,.088,.143,13)

def gate(m):
    # Complement the four existing statues. The south pair receives oil
    # and petitions, the far pair stores the fresh incense for the next watch.
    for j,key in enumerate(('Sandal','Lacquer','Divine','EastOil')):
        sign=1 if j<2 else -1
        q=table(m,key,'OldLacquer',True)
        w=VOWS[key][3]
        hanging(m,q+Y*sign*(VOWS[key][4]*.5+.036)-Z*.016,X*sign,w*.961,.571 if j<2 else .732,'Woad' if j%2 else 'Sealed')
        if not j:
            p=q-X*.494
            incense(m,p+X*.037,.311)
            rolls(m,q+X*.336,5,.0,.947)
            for j0 in range(4):
                a=q+X*.874+X*.195*(j0%2)+Y*(.23 if j0<2 else -.21)
                m.lathe('Bamboo',a,[(0,.091),(.276,.093),(.284,.079),(.174,.073)],15)
                for i in range(11):
                    d=ray(i*2.467)*sqrt(i)
                    m.rod('Madder' if i%2 else 'Hare',a+Z*.211+d*.021,
                          a+Z*m.rng.uniform(.346,.563)+d*.029,.007,5)
            offerings(m,q-X*1.201,.239,8,'Orange')
        elif j==1:
            tablets(m,q+V((0,.077,0)),1.543,8)
            for i in (-1,1):
                lamp(m,q+X*i*1.133,1.659,True)
                cup(m,q+X*i*.947+Y*.194,.092,'Hare')
        elif j==2:
            leaves(m,q+X*.278,9,180.,'一心',True,1.31)
            brushpot(m,q+X*.716)
            vase(m,q-X*.031,.246,'Hare')
            for a in (-.719,-.42):lamp(m,q+X*a,1.46)
        else:
            for z in range(4):
                p=q+X*(-.864+z*.341)
                vase(m,p,.578 if z%2 else .493,'Glaze' if z%3 else 'Jade',z%2==1)
            incense(m,q+X*.578,.282)
        for i in (-1.,1.):
            pos=V((q.x+i*w*.443,q.y,9.748))
            lantern(m,pos,3.027 if j<2 else 3.361,.923,'Paper')
        # A narrow shrine inscription frames the ledgers.
        line=['愿泉长清','诸恶莫作','所求如意','众善奉行'][j]
        scroll(m,q-Y*sign*.423+Z*1.814,X*sign,.773,2.227,line,'Vermilion')
    for sign in (-1.,1.):
        x=-116.+sign*10.832
        for side in (-1.,1.):
            # The velvet falls behind the guardians. Keep the passage through open.
            hi=V((x,-50.+side*5.983,10.07))
            curtains(m,hi,-X*side,3.266,6.142,'Madder' if sign*side>0 else 'Jade',.138)
        o=V((-116.+sign*8.66,-50.,3.022))
        mat(m,o,1.351,2.254,'OldLacquer','Woad')
    for sign in (-1,1):
        for x in (-120.67,-111.27):
            q=V((x,-50.+5.976*sign,8.267))
            if sign>0:continue
            circle(m,q,.982)

def fish(m,p):
    q=V(p)
    # A hollow wooden temple block on a coiled cushion. Poles of the
    # incision are rounded where the hand lathe turns into carved relief.
    m.lathe('Madder',q,[(0,.33),(.082,.379),(.143,.339),(.168,.276)],19)
    for i in range(2):m.ring('Burnished',q+Z*(.041+.06*i),.373,.012,20)
    m.melon('OldLacquer',q+Z*.371,.43,.401,.314,27,16)
    m.pipe('Ink',[q+X*.42*sin(a)+Y*.395*cos(a)+Z*(.416+.014*cos(3*a)) for a in arc(-1.07,1.07,15)],.023,7)
    for s in (1,-1):
        m.pipe('Brass',[q+V((s*x,y,z)) for x,y,z in ((.12,-.381,.281),(.202,-.497,.352),
           (.168,-.56,.449),(.066,-.493,.496),(.046,-.32,.539))],.045,8)
        m.melon('Ink',q+V((.365*s,.191,.445)),.039,.067,.056,11)
    for i in range(19):
        a=-1.139+i*.128
        m.pipe('Loquat',[q+V((.432*cos(u)*sin(a),.401*cos(u)*cos(a),.37+.314*sin(u))) for u in arc(.383,1.357,7)],.008,5)
    c=q-X*.543
    m.rod('Elm',c-Y*.48+Z*.023,c+Y*.449+Z*.108,.023,9)
    m.melon('Hemp',c+Y*.391+Z*.098,.086,.093,.096,13)
    m.ring('Cinnabar',c+Y*.382+Z*.103,.091,.008,17,Y)

def nave(m):
    # Bowls on low reading desks flank the Buddha. The quieter aisle
    # behind them serves as a store for paper, oil and discarded vows.
    for key,j in [('Chant',1.),('Vespers',-1.)]:
        p=table(m,key,'OldLacquer',True)
        mat(m,p,2.829,1.211,'Vermilion','Woad',90.)
        p+=Z*.045
        if j==1:fish(m,p+Y*.611)
        else:
            q=p+Y*.614
            m.lathe('Madder',q,[(0,.278),(.042,.32),(.084,.32),(.129,.273)],24)
            m.lathe('Brass',q,[(.104,.187),(.22,.344),(.429,.387),(.546,.373),(.561,.361),(.5,.356),(.376,.369),(.141,.12)],26)
            for i in range(5):m.ring('Burnished',q+Z*(.41+i*.024),.386-i*.0018,.005,28)
            m.rod('Oak',q+X*.49-Y*.484+Z*.026,q+X*.489+Y*.377+Z*.033,.029,13,.049)
        book(m,*(p-Y*.327),90.*(1.-j),1.827,True)
        lamp(m,p-Y*.954-X*.278*j,1.43,True)
        rolls(m,p-Y*.967+X*.287*j,4,90.)
        c=V((p.x+j*1.257,p.y,9.212))
        mat(m,c,.753,2.357,'OldLacquer','Bamboo')
        # Low screens against the outer walls. The aisle for a walking
        # steward lies beyond his reading desk and clear of this canopy.
        x=-116.-j*10.998
        curtains(m,(x,-98.385,16.426),X,5.143,5.139,'Woad' if j<0 else 'Jade',.171)
    q=table(m,'Petition')
    tablets(m,q+Y*.048,2.19,11,-1.)
    p=table(m,'Booklet')
    for j in range(4):stack(m,p+X*(j-1.5)*.463,j+2,180.,.932)
    for key in ('Storage','Incense'):
        x,y,z,w,d,h=VOWS[key]
        lattice(m,(x,y,z),w,h,0.,'Woad')
        if key=='Incense':
            for i in range(8):
                vase(m,(x+(i-3.5)*.315,y,z+h+.025),.387,'Hare' if i%3 else 'Jade',i%2==1)
        else:
            lamp(m,(x-.932,y,z+h),1.373)
            incense(m,(x,y,z+h+.022),.311)
            lamp(m,(x+.913,y,z+h),1.373)
    # The main curtain draws the eye to the dais. A second, smaller
    # gathering marks the narrow passage and the prayer ledger behind it.
    curtains(m,(-116.,-92.251,18.717),X,9.086,8.952,'Madder',.147)
    for s in (-1.,1.):
        q=V((-116.+s*5.459,-99.993,13.81))
        for r in (-1.,1.):
            p=q+X*r*.993
            scroll(m,p,X,1.547,5.37,(['一切有为法','如梦幻泡影','如露亦如电','应作如是观'])[int(s>0)*2+int(r<0)],'Woad')
        for j in range(2):
            pos=q+X*s*(3.153+j*1.536)-Y*.014
            lantern(m,pos+Z*4.188,3.42+j*.557,1.314,'Paper')
        for i in range(5):
            # Narrow devotional lights stand along the side walls,
            # clear of the east and west cloister doors.
            y=-92.+(2.94+i*.846)
            x=-116.+s*13.657
            q=V((x,y,10.8))
            m.beam('Elm',q+X*.217*s-Z*.421,q-X*.193*s,.064)
            m.box('Timber',q,(.501,.493,.066))
            lamp(m,q+Z*.043,1.317)
    for j in range(3):
        x=-116.+(j-1)*3.116
        y=-99.024
        p=V((x,y,16.98))
        for s in (-1,1):m.rod('Brass',p+X*s*.737,p+X*s*.737+Z*2.148,.018)
        hanging(m,p,X,1.552,3.523,'Jade' if j==1 else 'Sealed',True)


def cushion(m,c,w,d,h,key):
    q=V(c)
    # Curved woven bedding with its own cord and a slight loft at the seam.
    layers=[]
    for scale,height in [(.863,0.),(.974,.131),(1.,.531),(.945,.917),(.76,1.)]:
        vs=[]
        for t in arc(0,tau*31./32.,31):
            def roundoff(x):return abs(x)**.379*(1 if x>=0 else -1)
            vs.append(q+V((.5*w*scale*roundoff(cos(t)),.5*d*scale*roundoff(sin(t)),height*h)))
        layers.append(vs)
    m.profile(key,layers,True,True)
    m.pipe('Hemp',layers[2],.009,5,Z,True)

def pallet(m,key):
    q=table(m,key,'Elm')
    s=1 if key=='Bedding' else -1
    m.box('Oak',q-X*.473*s+Z*.127,(.051,2.96,.261))
    for i in (-1,1):
        m.box('Oak',q+Y*i*1.441+Z*.179,(.959,.066,.357))
    mat(m,q,.919,2.823,'Cord','Straw')
    q+=Z*.045
    # The uncovered place is still in use, the other has been rolled
    # and a spare folded sheet placed on its pillow.
    for i in range(3 if s>0 else 1):
        p=q+Y*(.741+.031*i)+Z*.109*i
        cushion(m,p,.856,.686,.116,'Woad' if i%2 else 'Hemp')
    cushion(m,q+Y*1.207,.542,.334,.141,'Cloud')
    if s<0:
        cushion(m,q-Y*.347,.927,1.852,.132,'Woad')
        for y in (.418,.502,-1.176):
            m.box('Brass',q+Y*y+Z*.129,(.794,.021,.009))
    else:
        book(m,*(q-Y*.447),-6.,1.216,True)
        for i in range(2):
            c=V((q.x+1.057,q.y-.411+i*.233,6.884))
            m.melon('Timber',c,.207,.089,.048,14)
            m.pipe('Straw',[c+Y*.079-X*.071,c+Z*.126-X*.139,c-Y*.083-X*.042],.023,6)
    top=V((q.x,q.y,9.516))
    for i in (-1,1):
        p=top+Y*i*1.439
        for j in (-1,1):m.beam('Elm',p+X*j*.438,p+X*j*.438-Z*2.109,.042)
        m.box('Elm',p,(.967,.071,.083))
    m.box('Timber',top-X*.437*s,(.077,2.966,.089))
    curtains(m,top+X*.422*s,-Y*s,2.959,1.942,'Woad',.176)

def jar(m,o,key='Glaze',k=.484,seal=True):
    q=V(o)
    m.lathe(key,q,[(a*k,b*k) for a,b in ((0,.261),(.042,.322),(.169,.416),
        (.583,.476),(.74,.475),(.866,.418),(.925,.314),(.964,.286),(1.,.324),(1.056,.322),(1.054,.263),(.796,.261))],17)
    if seal:
        m.lathe('Hemp',q,[(.92*k,.402*k),(1.069*k,.333*k),(1.092*k,.103*k)],17)
        for r in range(2):m.ring('Cord',q+Z*k*(.993+.026*r),.374*k,.007,18)
    else:m.lathe('Straw',q,[(.936*k,.281*k),(.97*k,.193*k),(.988*k,.016)],15)

def pharmacy(m):
    # Label tablets sit above the long-handled drawers. The nearest row
    # contains jars, with one lid open. Balances are next door to the chest.
    x,y,z,w,d,h=VOWS['Shelf'];m.part='Herbal chest'
    p=tr(x,y,z)
    m.box('Elm',p(0,-.074,h*.5),(w,d-.152,h))
    for j in range(5):
        for i in range(10):
            dx=(i-4.5)*.382
            r=.171+.348*j
            opened=.165 if (i,j) in [(3,2),(5,1),(8,1)] else .0
            m.box('Oak',p(dx,.274+opened*.5,r),(.364,.155+opened,.317))
            m.box('Timber',p(dx,.354+opened,r),(.311,.018,.241))
            m.box('Brass',p(dx,.381+opened,r+.019),(.138,.037,.104))
            m.ring('Burnished',p(dx,.421+opened,r-.037),.06,.013,13,Y)
            m.box('Cream',p(dx+.124,.372+opened,r+.015),(.048,.012,.18))
            for l in range(4):m.box('Ink',p(dx+.124,.38+opened,r-.033+l*.032),(.022,.007,.018))
    for i,k in enumerate('陈皮白芷甘草薄荷当归'):
        c=p((i-4.5)*.382,.282,2.331)
        m.box('Woad',c,(.354,.082,.397))
        glyph(m,k,c+Y*.046,X,Z,.212,'Cloud')
        jar(m,c+Y*.01-Z*.566,['Jade','Hare','Celadon'][i%3],.274,i!=3)
    for a in (1.,-1.):
        m.box('OldLacquer',p(a*w*.493,.341,1.304),(.075,.148,2.61))
    for r in (1.733,2.56):m.box('Elm',p(0,.303,r),(w+.11,.407,.056))
    for j in range(7):jar(m,p((j-3)*.533,0,2.601),'Glaze' if j%2 else 'Hare',.481)
    q=table(m,'Herbs')
    for j in range(4):
        c=q+X*((j-1.5)*.668)
        saucer(m,c,.29,'Bamboo')
        for k in range(39):
            a=ray(k*2.438)
            b=c+Z*.059+a*.034*sqrt(k)
            if j%2:leaf(m,'Laurel' if j==1 else 'Kerria',b,ray(k*2.18)*.106+Z*.048,.086,.022)
            else:m.melon('Madder' if not j else 'Loquat',b,.021,.039,.019,8)
    # A hanging steelyard, pan and movable counterweight.
    q=table(m,'Rice')
    for j in (-1,1):
        p=q+Y*(.765+j*.54)
        m.rod('Timber',p,p+Z*1.046,.039)
        m.melon('Brass',p+Z*1.046,.055,.055,.092)
    p=q+Z*.998+Y*.765
    m.rod('Oak',p-Y*.566,p+Y*.566,.042,8)
    m.rod('Cord',p,p-Z*.317,.01,6)
    a=p-Z*.316-Y*.494
    b=p-Z*.297+Y*.533
    m.rod('Brass',a,b,.019,8)
    for j in range(19):
        v=mid(a,b,(j+1)/24)
        m.rod('Ink',v-Y*.003,v+Y*.009,.021,6)
    c=mid(a,b,.13)-Z*.415
    saucer(m,c,.213,'Brass')
    for i in range(3):
        m.rod('Cord',c+ray(i*tau/3)*.208+Z*.036,mid(a,b,.13),.007)
    e=mid(a,b,.831)
    m.rod('Cord',e,e-Z*.224,.011)
    m.lathe('Iron',e-Z*.378,[(0,.071),(.083,.067),(.191,.027)],8)
    for j in range(3):jar(m,q-Y*(.163+.458*j),'Hare',.384,j<2)

def dorm(m):
    pallet(m,'Bedding')
    pallet(m,'Bedding2')
    pharmacy(m)
    x,y,z,w,d,h=VOWS['Sleep']
    p=V((x,y,z))
    # Wall of stacked spare cotton bolsters, spare straw rolls and robes
    # rinsed and hung up between the two beds.
    for s in (-1,1):
        m.box('Elm',p+X*(w*.5-.061)*s+Z*h*.5,(.121,d,h))
        m.box('Elm',p+Y*(d*.5-.061)*s+Z*h,(w,.121,.131))
    for j in range(4):
        q=p+Z*(.139+j*.567)
        m.box('Timber',q,(w-.093,d-.064,.067))
        for i in range(3):
            b=q+X*(i-1)*.997+Z*.036
            if (i+j)%3:
                for l in range(3):cushion(m,b+Z*l*.122,.91,.657,.127,['Woad','Hemp','Reserve'][(j+l)%3])
            else:
                for l in (-1.,1.):
                    c=b+X*l*.204+Z*.194
                    m.rod('Straw',c-Y*.341,c+Y*.341,.194,15)
                    for t in (-1.,1.):m.ring('Reserve',c+Y*t*.237,.193,.014,23,Y)
    for x in (-159.,-151.):
        curtains(m,(x,-48.618,11.626),-X,5.,4.481,'DrySilk' if x<-155. else 'Woad',.146)
    # Waiting bowls, lay out chopsticks before rice comes from the kitchen.
    q=table(m,'Table')
    mat(m,q,5.934,.968,'OldLacquer','Hemp')
    for j in range(6):
        d=1 if j%2 else -1
        p=q+X*(j-2.5)*.925+Z*.043
        cup(m,p+Y*d*.113,.156,'Hare','Hemp' if j==0 else None)
        cup(m,p-X*.278-Y*d*.09,.093,'Glaze',None)
        for i in range(2):
            o=p+X*(.218+i*.027)+Z*.011
            m.rod('Bamboo',o-Y*.199,o+Y*.169,.007,6,.004)
        mat(m,(p.x,p.y+d*1.015,6.806),.781,.774,'Hare')
    for x in (-153.415,-158.413,-161.721):
        lantern(m,(x,-46.923,12.252),1.862,.852,'Paper')
    scroll(m,(-151.471,-43.32,9.367),-X,1.435,3.375,'一粥一饭','Woad')

def belfry(m):
    # Keep the striker and the whole path to the bell free. Hang offerings
    # on the lintel beyond it, and record the times at the reader's desk.
    p=table(m,'Wind','Vermilion',True)
    scroll(m,p+Y*.527+Z*1.776,-X,1.192,2.425,'闻声悟道','Madder')
    for i in (-1,1):lamp(m,p+X*i*.846,1.436,True)
    incense(m,p,.324)
    p=table(m,'Daily')
    brushpot(m,p-X*.834)
    leaves(m,p-X*.341,6,13.,'晨钟',True,1.539)
    for i in range(4):
        q=p+X*.269+Y*(i-1.5)*.133
        m.box('Bamboo',q+Z*.021,(.557,.099,.041))
        for j in range(i+1):m.box('OldLacquer',q+Z*.043-X*(j-1.5)*.086,(.016,.048,.005))
    lamp(m,p+X*.819,1.158)
    for i in (-1,1):
        lantern(m,(-163.+5.366*i,-96.43,22.032),3.795,.974)
        q=V((-163.+i*4.731,-86.606,20.742))
        for j in range(3):
            at=q+X*.741*(j-1)
            hanging(m,at,-X,.613,2.947 if j==1 else 2.534,'Jade' if j%2 else 'Sealed')
    for x in (-169.828,-156.172):
        for s in (-1.,1.):
            y=-92.+3.31*s
            for j in range(6):
                q=V((x,y+.572*(j-2.5),21.21))
                l=.736+.297*j
                m.rod('Cord',q,q-Z*l,.008)
                q-=Z*l
                m.lathe('Brass',q,[(0,.141),(.023,.155),(.199,.108),(.264,.088),(.288,.038)],12)
                m.ring('Jade',q+Z*.062,.139,.008,17)
                tassel(m,q,.487,'Madder')
            m.box('Timber',(x,y,21.207),(.089,3.338,.111))

def block(m,o,a=0.,upper=True):
    c=V(o);f=tr(*c,a)
    m.box('Elm',f(0,0,.045),(.391,.643,.084),a)
    m.box('Bamboo',f(0,0,.086),(.356,.612,.01),a)
    v=ray(radians(a-90.))
    u=ray(radians(a))
    if upper:textleaf(m,13+(int(c.x*7)%3),f(0,0,.094),u,v,.318,.588,True)
    for j in (-1.,1.):m.box('OldLacquer',f(j*.173,0,.056),(.017,.651,.111),a)
    m.box('Tea',f(0,.307,.067),(.361,.023,.089),a)

def library(m):
    # Reverse image, untrimmed proofs, bound copy. The three sides of
    # the lectern are stations in order rather than cloned bookcases.
    q=table(m,'Carve','Elm')
    for i in range(3):
        p=q+X*((i-1)*.484)
        block(m,p,3.12*(i-1))
    c=q+X*1.055
    m.box('Oak',c+Z*.037,(.564,.76,.069))
    for j in range(8):
        a=c+X*(j-3.5)*.062+Z*.087
        m.rod('Iron',a-Y*.131,a+Y*.116,.011)
        m.box('Iron',a-Y*.174,(.011+j*.002,.083,.011))
        m.rod('Timber',a+Y*.056,a+Y*.261,.026)
        m.ring('Brass',a+Y*.077,.026,.003,10,Y)
    o=q-X*1.186
    lamp(m,o+Y*.326,1.156,True)
    leaves(m,o-Y*.187,3,-7.,'校字',True,1.162)
    q=table(m,'Print','OldLacquer')
    for j in range(3):
        k=13+j
        p=q+X*(j-1)*.682+Y*.219
        for i in range(1+j*4):m.box('Cloud',p+Z*.006*i,(.443,.698,.006),m.rng.uniform(-5,4))
        textleaf(m,k,p+Z*.006*(j*4+2),X,-Y,.417,.663)
        m.rod('Elm',p-X*.213-Y*.426,p+X*.166-Y*.426,.012,6)
        m.rod('Hare',p+X*.173-Y*.426,p+X*.249-Y*.426,.023,6,.003)
    p=q+X*1.245
    brushpot(m,p+Y*.288)
    saucer(m,p-Y*.093,.205,'Ink')
    m.rod('Oak',p-Y*.274,p-Y*.546,.03,8,.019)
    m.rod('Ink',p+X*.182-Y*.277+Z*.067,p-X*.172-Y*.277+Z*.067,.065,17)
    p=q-X*1.189
    lamp(m,p+Y*.341,1.723,True)
    for j in range(4):book(m,*(p-Y*.214+Z*.048*j),.84*j,1.025)
    for x in (-125.51,-110.67):
        lantern(m,(x,-135.831,22.246),2.997,1.133)
    for key in ('Fan','Stacks'):
        x,y,z,w,d,h=VOWS[key]
        p=V((x,y,z))
        for i in range(4):
            c=p+Z*(.154+i*(h-.168)/3)
            m.box('Elm',c,(w,d,.072))
            if i==3:continue
            for j in range(6):
                q=c+Z*.036+X*w*(j-2.5)/6
                if key=='Fan':
                    for r in range(m.rng.randint(1,3)):block(m,q+Z*.116*r,m.rng.uniform(-3,4),False)
                else:
                    rolls(m,q,5,90.,.927)
                    if j%3:stack(m,q+Z*.094,5,m.rng.uniform(-5,4),1.124)
        for i in range(7):
            o=p+X*w*(i-3)/6
            m.box('Timber',o+Z*h*.5,(.054,d+.069,h+.079))
            for s in (-1.,1.):
                m.box('Burnished',o+Y*(d*.5+.039)*s+Z*(h-.096),(.072,.027,.172))
        for i in range(7):
            o=p+Z*(h+.058)+X*(.514*(i-3))
            if key=='Stacks':jar(m,o,'Glaze',.366)
            elif i in (0,6):lamp(m,o,1.269,True)
            else:stack(m,o,m.rng.randint(2,6),0.,1.227)
    for x in (-124.97,-111.127):
        curtains(m,(x,-128.943,20.881),-X,5.191,4.407,'Jade',.109)
    # The hanging leaves form a colophon facing inwards towards the draft.
    for j in range(6):
        x=-117.998+(j-2.5)*2.631
        if j in (2,3):continue
        q=V((x,-139.817,19.846))
        m.box('Reserve',q,(1.112,.061,2.367))
        textleaf(m,13+j%3,q+Y*.037,X,Z,1.046,2.044)
        for s in (-1.,1.):m.rod('Brass',q+Z*1.173*s-X*.629,q+Z*1.173*s+X*.629,.051,9)

def author():
    for key,f in [('GateLiturgy',gate),('AbbeyChants',nave),('MonksCells',dorm),
                  ('BellObjects',belfry),('SutraBlocks',library)]:
        m=FittedKit(key)
        f(m)
        yield m
