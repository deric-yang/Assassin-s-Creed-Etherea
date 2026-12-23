"""The lecture tables and the garden as seen through the listening room.
All distances in metres. The eight work surfaces and the five stools
share coordinates with the hand and foot solves in chambers.py.
"""
from bian_fixtures import *
from chambers import LECTURE_X, LECTURE_Y
from bian_college import shoot, kettle, cake
from bian_studio import oil_tip

def blade(m,tint,root,shaft,angle,width):
    # Ivy has a painted vein but no opacity mask. Give its edges a real
    # taper and a raised midrib. The compound sprays use masked cards.
    if tint!='Ivy':
        leaf(m,tint,root,shaft,angle,width)
        return
    n=Z.cross(shaft).normalized()
    across=(cos(angle)*n+sin(angle)*shaft.normalized().cross(n))*width
    groups=[]
    for t,w in ((0.,.096),(.184,.791),(.459,1.),(.798,.491),(1.,.024)):
        p=root+shaft*t+Z*(sin(t*pi)*.036)
        groups.append(m.ids([p-across*w,p+Z*.011*w,p+across*w]))
    for j,(a,b) in enumerate(each(groups)):
        for i in [0,1]:
            m.face('Ivy',[a[i],b[i],b[i+1],a[i+1]],
                   [(i*.5,j*.25),(i*.5,(j+1)*.25),(.5+i*.5,(j+1)*.25),(.5+i*.5,j*.25)],True)

def ledge(m,q,width):
    # A small three peak mountain. Two brushes can lie in its saddles.
    outline=[]
    for i in range(21):
        u=i*.05
        x=(u-.5)*width
        h=.021+(.288-.171*abs(2*u-1))*width*(.5-.5*cos(u*6*pi))
        p=q+X*x
        outline.append([p-Y*.027,p+Y*.027,p+Y*.013+Z*h,p-Y*.013+Z*h])
    m.profile('Celadon',outline,True,True)
    m.box('OldLacquer',q-Z*.004,(width*1.057,.061,.018))

def brush(m,heel,tip,key='Bamboo',r=.007):
    a,b=V(heel),V(tip)
    v=(b-a).normalized()
    m.rod('Brass',a,a+v*.018,r*1.22,6)
    m.rod(key,a+v*.016,b-v*.057,r,8)
    m.rod('Charred',b-v*.064,b-v*.043,r*1.31,8)
    m.rod('Hemp',b-v*.045,b-v*.029,r*1.2,8,r*1.41)
    m.rod('Ink',b-v*.029,b,r*1.43,7,.0006)

def duck(m,p,k=1.):
    # A water dropper with a vent in the back and hollow spout.
    def local(x,y,h):return p+(X*x+Y*y+Z*h)*k
    m.lathe('Celadon',p,[(0,.071*k),(.014*k,.078*k),(.039*k,.067*k)],14,.643)
    m.melon('Jade',local(0,0,.058),.096*k,.061*k,.051*k,16,6)
    m.ring('Brass',local(-.011,0,.107),.016*k,.005*k)
    m.melon('Ink',local(-.011,0,.109),.013*k,.013*k,.002,12,3)
    m.melon('Jade',local(.078,0,.111),.039*k,.031*k,.045*k,14,5)
    for s in (-1,1):
        m.melon('Celadon',local(-.017,s*.042,.065),.073*k,.021*k,.034*k,10,4)
        m.melon('Ink',local(.094,s*.028,.12),.006*k,.004*k,.006*k)
    m.rod('Brass',local(.101,0,.112),local(.146,0,.11),.014*k,8,.009*k)
    m.rod('Ink',local(.145,0,.11),local(.148,0,.11),.006*k)
    m.rod('Jade',local(-.042,0,.055),local(-.118,0,.095),.036*k,8,.005*k)

def stamp(m,p,w=.086):
    m.box('Porcelain',p+Z*.042,(w,w,.084))
    for t in (-.026,.029):
        m.box('SealingWax',p+X*t+Z*.043+Y*w*.507,(.006,.003,.058))
    m.ring('Jade',p+Z*.102,.032,.011,16,Y)
    m.box('Jade',p+Z*.093,(w+.003,w+.003,.018))

def flowerurn(m,q,k):
    vase(m,q,k,'Porcelain')
    shoot(m,q+Z*(k*.891),k*2.97,True)

def bands(m,base,width,depth,dye,edge,angle=.0):
    q=tr(*base,angle)
    m.box(dye,q(0,0,.003),(width,depth,.009),angle)
    for s in (-1.,1.):
        m.box(edge,q(s*(width*.5-.023),0,.009),(.031,depth-.015,.005),angle)
        m.box(edge,q(0,s*(depth*.5-.023),.009),(width-.062,.031,.005),angle)
        for d in (-1.,1.):
            m.box('Burnished',q(s*(width*.5-.057),d*(depth*.5-.057),.012),(.041,.041,.005),angle+45.)

def frame(m,t,large,number):
    x,y,z,w,d,h=t
    c=V((x,y,z));q=c+Z*h
    col='OldLacquer' if large or number in (0,2,5,7) else 'Elm'
    rail='Hare' if large else 'Bark'
    m.part='Lacquer desk'
    m.box(rail,q-Z*.067,(w-.016,d-.019,.12))
    m.box(col,q-Z*.036,(w,d,.057))
    m.box('Oak',q-Z*.011,(w-.051,d-.051,.022))
    # The long edge has shaped brackets and two mortises. Nothing is
    # stored on the student's side of the stretcher.
    for s in (-1.,1.):
        side=q+Y*s*(d*.5-.077)
        m.box(rail,side-Z*.134,(w-.231,.059,.079))
        m.box('Brass',side+Y*s*.031-Z*.151,(w-.23,.006,.007))
        m.box('Brass',side+Y*s*.078-Z*.053,(w-.013,.014,.011))
        if large:
            m.box('OldLacquer',side-Z*.244,(1.426,.058,.19))
            for j in range(3):
                p=side+X*(j-1)*.454-Z*.243+Y*s*.029
                m.box('Hare',p,(.447,.044,.176))
                m.box('OldLacquer',p+Y*s*.024,(.394,.016,.148))
                m.rod('Burnished',p+Y*s*.03,p+Y*s*.051,.042,12)
                m.ring('Brass',p+Y*s*.053-Z*.033,.037,.005,18,Y)
        leg=c+X*s*(w*.5-.102)
        m.beam(col,leg-Y*(d*.5-.088)+Z*.225,leg+Y*(d*.5-.088)+Z*.225,.047,.088)
        m.box(rail,leg+Z*(h-.16),(.06,d-.154,.134))
        for sign in (-1.,1.):
            foot=leg+Y*sign*(d*.5-.081);knee=foot+Z*(h-.128)
            m.beam(col,foot,knee,.078,.09)
            m.box(rail,foot+Z*.036,(.094,.094,.072))
            for pos in (.066,h-.204):
                m.box('Brass',foot+Z*pos,(.096,.096,.021))
            brace=[knee-X*s*.034-Z*.178,knee-X*s*.097-Z*.16,
                knee-X*s*.119-Z*.086,knee-X*s*.212-Z*.058,knee-X*s*.236-Z*.023]
            for a,b in each(brace):
                m.beam(col,a,b,.057,.042)
                if large:m.rod('Burnished',a+Y*sign*.032,b+Y*sign*.032,.006,5)
            m.box('Burnished',q+X*s*(w*.5-.06)+Y*sign*(d*.5-.025)-Z*.044,(.121,.059,.058))
    return q

def lesson(m,t):
    x,y,z,w,d,h=t
    number=LECTURE_X.index(x)+4*LECTURE_Y.index(y)
    top=frame(m,t,False,number)
    q=top+V((.01,-.01,.013))
    dye=('Woad','Hare','OldLacquer','Hare','Woad','Bark','Woad','Hare')[number]
    bands(m,top,1.514,.662,dye,'Jade' if number%3 else 'Hemp')
    # The open margin for looking down, brush and book is always central.
    # A standing pupil's paper sits further forward than a seated pupil's.
    q+=X*(.087,.016,-.107,-.077,.022,.018,-.038,-.079)[number]
    if number in (2,5):
        leaves(m,q-X*.098,7,5.,'负舟之力' if number==2 else '寒来暑往',True,k=1.19)
        leaves(m,q+X*.144,3,-6.,'',False,k=1.05)
        m.box('Celadon',q+X*.048-Y*.194+Z*.044,(.304,.037,.022),3.)
    elif number==3:
        book(m,*(q-Y*.088),72.,.993,True)
        brush(m,q+X*.42+Y*.201+Z*.017,q+X*.148+Y*.232+Z*.012)
    else:
        book(m,*q,(93.,84.,87.,99.,82.,94.,96.,83.)[number],1.071,True)
    q=top+Z*.014
    a=q-X*.539-Y*.061;b=q+X*.53-Y*.06
    if number==0:
        # Rest the flared cup on its foot and lip. Both touch the wet cloth.
        ground=top+Z*.0075
        axis=(Y*.897+Z*.443).normalized()
        up=X.cross(axis)
        origin=ground+V((.528,.023,.0451))
        def section(d,r):
            return [origin+axis*d+(up*sin(t)+X*cos(t))*r for t in arc(0,tau,32)[:-1]]
        # X cross up points away from the rim.
        m.profile('Ink',[section(d,r)[::-1] for d,r in [(0.,.05),(.01,.053),(.017,.046),(.03,.066),(.064,.086),(.077,.088),(.079,.078),(.055,.071),(.029,.042)]],True,True)
        m.ring('Bark',origin+axis*.072,.088,.0024,32,axis)
        m.ring('Ochre',origin+axis*.024,.057,.0025,32,axis)
        def pool(c,rx,ry,p,n):
            center=m.ids([c+Z*.0024])[0]
            rim=[]
            for i in range(n):
                t=i*tau/n
                r=1.+.135*sin(t*3+p)+.122*cos(t*5-p)+.032*sin(t*9)+.017*cos(t*16+2*p)
                rim.append(c+X*(rx*r*cos(t))+Y*(ry*r*sin(t))+Z*.001)
            edge=m.ids(rim)
            for i in range(n):
                m.face('Ink',[center,edge[i-1],edge[i]],smooth=True)
        pool(ground+X*.534+Y*.156,.143,.103,.678,96)
        for i,(u,v,s) in enumerate([(.37,.151,.031),(.411,.203,.014),(.511,.266,.011),
                   (.465,.252,.024),(.63,.076,.027),(.669,.09,.008),(.595,.002,.009),(.581,-.037,.006)]):
            pool(ground+X*u+Y*v,s,s*.86,2.15*i,21)
        brush(m,b-X*.089-Y*.13+Z*.014,b-X*.166+Y*.207+Z*.014)
    elif number==1:
        stack(m,a,2,93.,.991)
        paper(m,*(b+X*.041))
        cup(m,b+X*.108+Y*.259,.074,'Hare')
        m.box('Hemp',a+Z*.088,(.031,.208,.01))
    elif number==2:
        rolls(m,a,3,1.,.575)
        ledge(m,b-Y*.071+Z*.011,.277)
        brush(m,b-X*.041+Y*.296+Z*.009,b-X*.047-Y*.198+Z*.045,'Charred')
        duck(m,a+Y*.22,.805)
    elif number==3:
        stack(m,a,3,81.,.914)
        saucer(m,b+X*.043,.166,'Porcelain')
        m.melon('Tea',b+X*.043+Z*.019,.118,.118,.003,18,3)
        m.pipe('Ink',[b+V((.02+.086*cos(t),.064*sin(2*t),.024)) for t in arc(-pi,pi,34)],.0037,4)
        stamp(m,b-X*.125+Y*.254,.067)
    elif number==4:
        vase(m,a,.247,'Glaze')
        shoot(m,a+Z*.213,.617)
        paper(m,*(b+X*.081))
        for i in range(3):
            blade(m,'Ivy',a+Y*.233+X*.117,ray(i*.72+3.12)*.159+Z*.016,.212,.059)
    elif number==5:
        stack(m,a,6,81.,.899)
        paper(m,*(b+X*.083))
        for i in range(3):stamp(m,b+Y*.239+X*(i-1)*.094,.064)
    elif number==6:
        # A ruled tuning slip, with coils of silk and spare bridges.
        for i in range(6):
            p=a+Y*(i-2.5)*.054
            m.box('Bamboo',p+Z*.012,(.314,.039,.024),-3.)
            m.rod('Ink',p-X*.107+Z*.023,p-X*.07+Z*.023,.005,5)
        m.ring('Hemp',a+Y*.224+Z*.024,.083,.022)
        stack(m,b,2,97.,.914)
        for i in range(4):m.box('OldLacquer',b+V((-.108+.051*i,.244,.015)),(.027,.028,.031))
    else:
        rolls(m,a,7,.0,.654)
        paper(m,*(b+X*.043))
        m.box('Jade',q+X*.194+Y*.267+Z*.012,(.186,.041,.024),17.)

def lectern(m,t):
    q=frame(m,t,True,None)
    bands(m,q,t[3]-.212,.928,'Woad','Hare')
    p=q+Z*.014
    # A place to eat and leave rice-cakes between proof readings.
    if t[2]<.11:
        leaves(m,p-X*.49,7,-6.,'潭中鱼',False,1.441)
        book(m,*(p+X*.184),94.,1.328,True)
        paper(m,*(p+X*.746+Y*.184))
        stack(m,p-X*.997+Y*.093,6,86.,1.16)
        rolls(m,p-X*.812-Y*.337,4,.0,.667)
        lamp(m,p+X*1.226-Y*.214,1.74,True)
        lamp(m,p-X*1.312-Y*.286,1.522,True)
        saucer(m,p+X*1.062+Y*.217,.157)
        cake(m,p+X*1.074+Y*.204+Z*.016,.108,True)
        return
    # North-facing visitor reads the gilt dedicatory strip; the teacher
    # reads the open book from behind the table, i.e. turned through 180°.
    stack(m,p-X*.746-Y*.107,7,96.,1.241)
    book(m,*(p-Y*.112),-89.,1.56,True)
    leaves(m,p+X*.584-Y*.059,6,172.,'三人行',True,1.16)
    duck(m,p-X*1.075+Y*.224,.912)
    ledge(m,p+X*.658-Y*.325+Z*.009,.324)
    paper(m,*(p+X*1.141-Y*.118))
    stamp(m,p+X*1.387+Y*.262)
    scrollpad=p+Y*.303
    m.box('OldLacquer',scrollpad+Z*.023,(1.357,.201,.054))
    for s in (-1,1):
        m.box('Brass',scrollpad+Z*.052+Y*.089*s,(1.328,.009,.007))
        m.box('Brass',scrollpad+Z*.052+X*.645*s,(.009,.177,.007))
    for j,c in enumerate('学而不思则罔'):
        glyph(m,c,scrollpad+Z*.055-X*(j-2.5)*.178,X,-Y,.137,'Hemp')
    for s in (-1.,1.):
        v=p+X*s*1.591-Y*.063
        lamp(m,v,1.67,True)
    flowerurn(m,p-X*1.25-Y*.111,.368)
    for i in range(3):
        u=p+X*(-1.31+.169*i)+Y*.237
        if i==2:continue
        m.rod('OldLacquer',u-X*.066+Z*.016,u+X*.053+Z*.017,.016,6)

def rosette(m,c,r,f):
    # Inlaid petals taper at both ends. Make one exposed surface per
    # colour rather than burying overlapping discs halfway in the floor.
    m.box('Bark',c,(1.398*r,1.398*r,.003),45.)
    m.box('Jade',c+Z*.002,(1.291*r,1.291*r,.003),45.)
    m.box(f,c+Z*.004,(1.209*r,1.209*r,.003),45.)
    q=c+Z*.006
    for s in range(8):
        x=ray(s*tau/8);y=Z.cross(x)
        a=r*(.758 if s%2==0 else .517)
        b=r*(.115 if s%2==0 else .123)
        def surface(t,d):
            return q+x*(r*.116+(a-r*.116)*t)+y*b*(.004+sin(t*pi)**.71)*d
        m.patch('Hemp' if s%2==0 else 'Jade',[[surface(t,j) for t in arc(0,1,14)] for j in [-1.,1.]])
        m.patch('OldLacquer' if s%2 else 'Bark',
            [[surface(t,j)+Z*.0014 for t in arc(.034,.81,9)] for j in [-.324,.324]])
    m.melon('Ochre',q+Z*.002,r*.188,r*.188,.003,18,4)
    m.melon('Madder',q+Z*.004,r*.126,r*.126,.003,17,4)

def woven(m,p,w,d,count,deep='Woad',edging='Hare'):
    m.part='Blue weave'
    # Main threshold planks top out at floor +32mm. Compress the
    # layered inlay to the thickness of a runner without raising feet.
    start=len(m.v)
    c=V(p)
    c.z=1.2822
    m.box(edging,c+Z*.006,(w,d,.013))
    m.box(deep,c+Z*.011,(w-.286,d-.289,.01))
    for s in (-1.,1.):
        for dye,pad,width in [('Jade',.036,.044),('Hemp',.068,.013),('Hemp',.137,.026),('Bark',.165,.028),('Ochre',.192,.014)]:
            m.box(dye,c+Y*s*(d*.5-pad)+Z*.016,(w-2*pad,width,.006))
            m.box(dye,c+X*s*(w*.5-pad)+Z*.016,(width,d-2*pad+width,.006))
        for i in range(round((d-.23)/.113)):
            k=c+X*s*(w*.5-.103)+Z*.018+Y*(-d*.5+.164+i*.113)
            m.box('Jade' if i%3 else 'Cream',k,(.034,.034,.004),45.)
        for i in range(int(w/.023)):
            u=c+Y*s*(d*.5+.032)+Z*.007+X*(-w*.5+.017+i*.023)
            m.box('Hemp' if i%5 else 'Bark',u,(.016,.095+.021*sin(i*71.),.009),2.78*cos(i*.472))
    span,axis,side=(d,Y,X) if d>=w else (w,X,Y)
    div=(span-.53)/count
    r=min((min(w,d)-.506)*.5,div*.484)
    for j in range(count):
        k=c+Z*.019+axis*div*(j-(count-1)*.5)
        rosette(m,k,r,'Reserve' if j%2 else 'Hare')
        for s in (-1.,1.):
            for a in (-1.,1.):
                v=k+side*s*(min(w,d)*.5-.34)+axis*a*div*.337
                m.box(edging,v,(.173,.173,.004),45.)
                m.box('Jade',v+Z*.005,(.134,.134,.004),45.)
                m.box('Hemp',v+Z*.008,(.071,.071,.004),45.)
    for i in range(start,len(m.v)):
        x,y,z=m.v[i]
        m.v[i]=x,y,c.z+(z-c.z)*.517

def classroom(m):
    # The trellis hangs from the beam ends. Sightline to the student
    # rows, teacher and gate stays open below a 2.92 m soffit.
    q=V((-72.,-132.948,6.283))
    m.beam('Elm',q-X*3.164-Z*.364,q+X*3.164-Z*.364,.123,.101)
    for s in (-1,1):
        z=V((-72.+s*1.98,-131.27,6.419))
        m.beam('Timber',z,z-Z*.672,.043,.044)
        lantern(m,z,1.886,.872,'Paper')
        for j in range(7):
            p=q+X*s*(1.339+j*.236)
            m.beam('Elm',p-Z*.35,p-Z*1.105,.081,.067)
            m.beam('Brass',p-Z*.887,p-X*s*.196-Z*.665,.028)
            m.beam('Oak',p-Z*.889,p+X*s*.196-Z*.675,.021)
            if j%2:
                a=p-Z*.84+Y*.066
                m.ring('Burnished',a,.168,.024,22,Y)
                m.ring('OldLacquer',a,.129,.053,18,Y)
                tassel(m,a-Z*.142,.376,'Madder',.034)
        m.beam('OldLacquer',q+X*s*.84-Z*1.074,q+X*s*2.971-Z*1.074,.097,.107)
        m.beam('Brass',q+X*s*.81-Z*1.109+Y*.057,q+X*s*2.95-Z*1.109+Y*.057,.013,.017)
    m.box('Bark',q-Z*.791,(5.876,.059,.574))
    plaque(m,'博学笃志',q-Z*.83+Y*.062,90.,.546,'Hemp','Hare')
    for i in (-1,1):
        hub=q+X*i*2.78+Y*.24-Z*.41
        m.rod('Elm',hub-Y*.499,hub,.048,8)
        for side in (-1,1):
            a=hub+X*side*.014
            v=a+X*i*(-.554 if side>0 else .381)-Z*(1.69 if side>0 else 1.39)+Y*.067
            m.cord('Burnished',a,v,.101,.012)
            tassel(m,v,.437,'Madder',.027)
    woven(m,(-72.,-125.794,1.252),2.16,6.711,4)
    woven(m,(-72.,-131.65,1.252),3.631,1.372,3,'Bark','OldLacquer')

def censer(m,q,s):
    def at(x,y,h):return q+(X*x+Y*y+Z*h)*s
    for t in arc(0,tau,3)[:-1]:
        m.rod('Brass',at(.119*sin(t),.119*cos(t),.0),at(.137*sin(t),.137*cos(t),.171),.018*s,7,.031*s)
    m.lathe('Brass',q,[(h*s,r*s) for h,r in [(.091,.093),(.131,.17),(.234,.181),(.258,.142),(.323,.158),(.347,.124)]],22)
    m.ring('Burnished',at(0.,0.,.322),.169*s,.012*s,22)
    for d in (-1.,1.):m.ring('Brass',at(0.,d*.202,.294),.064*s,.013*s,16,X)
    for j in range(22):
        angle=tau*j/22.
        t=at(sin(angle)*.171,cos(angle)*.171,.217)
        m.melon('Jade',t,.021*s,.021*s,.026*s,6,4)
    m.melon('Haze',at(0.,0.,.345),.139*s,.145*s,.022*s,20,5)
    for i in (-1.,0.,1.):
        tip=at(.144*i,.067*cos(i*2.),.863-.053*i)
        m.rod('Ochre',at(.048*i,0.,.352),tip,.0084*s,6)
        m.melon('WickRed',tip,.009*s,.009*s,.017*s,7,4)

def parlor(m):
    # Discreet incense table: keep the zither, soundboard and tassels clear.
    p=table(m,'Mist','Hare',True)
    censer(m,p,.821)
    woven(m,(-87.116,-131.696,1.251),2.244,5.331,3,'Bark','Woad')
    for k in (-1.,1.):
        lantern(m,(-89.978,-131.312+k*1.417,5.228),1.194,.697)
    # Crane and pine on either side of the case. The lettering faces east.
    for i,t in enumerate(('独坐幽篁里','弹琴复长啸')):
        a=V((-91.522,-134.611+i*.773,3.547))
        scroll(m,a,-Y,.711,2.458,t,'Woad','Hemp')
        m.rod('Timber',a+Z*1.237,a+Z*1.237-X*.412,.021,6)

def rockyard(m,index,row):
    x,y,z,w,d,h=row
    near=index==1
    u,v=(-Y,X) if near else (X,Y)
    # Pin both end views to their own planter. Paved paths have closed
    # stone sides even where the bamboo grove is seen from the rear.
    span=max(w,d);depth=min(w,d)
    o=V((x,y,z+h))
    def at(a,b,c):return o+u*a+v*b+Z*c
    m.part='Stone bed'
    for pad,dye,rise,t in ((.054,'Brick',.066,.126),(.131,'Tile',h*.51,h-.188),(.069,'Stone',h-.108,.088),
                             (.091,'Brick',h-.071,.057),(.167,'Bark',h-.044,.057)):
        m.box(dye,(x,y,z+rise),(w-pad,d-pad,t))
    count=int(span/1.294)
    for i in range(count):
        a=(i-(count-1)*.5)*span/count
        for s in (1.,-1.):
            q=at(a,s*(depth*.5-.067),-.04)
            m.beam('Stone',q-u*(span/count-.011)*.5,q+u*(span/count-.011)*.5,.121,.084)
            p=at(a,s*(depth*.5-.093),-h*.489)
            m.beam('Gritstone',p-u*(span/count-.074)*.5,p+u*(span/count-.074)*.5,.069,h-.271)
            m.rod('Gritstone',p+s*v*.037,p+s*v*.061,h*.163,8)
    for s in (-1.,1.):
        q=at(s*(span*.5-.067),0.,-.04)
        m.beam('Stone',q-v*(depth*.5-.117),q+v*(depth*.5-.117),.121,.084)
    rnd=m.rng
    rnd.seed(823411+index)
    r=rnd.uniform
    # One leaning old pine and an intertwined trumpet vine. Keep the
    # contour lobed and bend branches uphill behind the rocks.
    a,b=(-2.912,-.046) if near else (-3.11,-.129)
    m.part='Old pine'
    trunk=[at(a+x,b+y,z) for x,y,z in [(0,0,-.067),(.082,-.103,.726),(.058,.041,1.371),
        (-.131,-.119,2.331),(.051,-.237,2.906),(.36,-.258,3.493),(.649,-.244,3.873),
        (1.017,-.466,4.608),(1.774,-.619,5.004),(1.816,-.465,5.511),(2.307,-.123,5.89)]]
    m.pipe('Bark',trunk,[.359,.284,.249,.208,.212,.176,.178,.131,.094,.073,.051],11)
    for i in range(8):
        d0=ray(i*2.37)
        p=trunk[0]+Z*.571
        m.pipe('Bark',[p,p+d0*.29-Z*.311,p+d0*r(.44,.56)-Z*.419,
                       p+d0*r(.731,1.012)-Z*.53],[.062,.106,.081,.031],7)
    for j,(k,reach,fall) in enumerate([(3,.921,.161),(4,-1.253,.376),(5,1.132,.49),
            (6,-1.361,.129),(7,1.98,-.04),(8,-1.39,.219),(8,1.117,.27),(9,1.07,.462),(10,-.754,.495)]):
        q=trunk[k]
        side=1. if j%2 else -1.
        branch=[q,q+u*.19*reach-v*.107-Z*.11,q+u*.463*reach+Z*.11+v*.248*side,
            q+u*.78*reach+Z*(fall-.024)+v*.219*side,q+u*reach+Z*(fall+.162)+v*.163*side]
        m.pipe('Bark',branch,[.097,.083,.061,.039,.021],7)
        for i in range(4):
            p=branch[max(1,4-i)]
            end=p+u*r(-.384,.487)+v*r(-.32,.341)+Z*r(.117,.467)
            m.pipe('Bark',[p,mid(p,end,.61)-Z*.131,end],[.038,.024,.008],5)
            crown(m,rnd.randrange(83921),end,r(.451,.827),'FirSpray',6,True,True)
    vine=[]
    for j in range(43):
        k=j/5.44
        i=int(k);p=mid(trunk[i],trunk[i+1],k-i)
        tip=p+ray(j*.721)*(.365-.0046*j)
        vine.append(tip)
        if j%3==1 and j>7:
            stem=tip+v*r(.16,.497)+u*r(-.071,.372)+Z*r(-.224,.133)
            m.rod('Laurel',tip,stem,.019,5,.011)
            for i in range(9):
                blade(m,'Ivy',mid(tip,stem,.16+.098*i),ray(i*2.4)*.278+Z*r(-.213,.143),.23,.106)
            for i in range(5):
                root=stem+ray(i*2.06)*r(.014,.071)
                end=root+ray(i*2.06)*.083+v*.121-Z*r(.067,.214)
                m.rod('Bud',root,mid(root,end,.281),.02,6,.031)
                m.rod('Russet',mid(root,end,.26),end,.022,8,.057)
                m.rod('Peach',mid(root,end,.92),end,.051,8,.063)
                m.melon('Ochre',end,.031,.031,.026,7,4)
    m.pipe('Bark',vine,.024,6)
    # Behind the holes a mass of upright green, graded down to the lane.
    m.part='Bamboo'
    for i in range(37):
        a=r(.111,span*.5-.397) if i%5 else r(-1.782,1.0)
        b=r(-depth*.46,-depth*.28) if a<2.1 else r(-depth*.412,depth*.337)
        root=at(a,b,-.054)
        h=r(3.39,6.67)*(1. if i%6 else .597)
        lean=(u*r(-.921,.974)+v*r(-.236,.311))
        def pole(t):return root+Z*h*t+lean*t*t
        size=r(.017,.047)
        for j in range(12):
            t=j/12.
            a0=pole(t);b0=pole(t+1/12.)
            m.rod('Willow' if i%3 else 'Laurel',a0,b0,size*(1.-t*.587),6,size*(.957-t*.587))
            m.rod('Moss',b0-Z*.009,b0+Z*.012,size*(1.12-t*.59),6)
            if j>3 and (i+j)%3:
                fan=ray(i+j*1.628)
                tip=b0+fan*r(.297,.643)+Z*r(.096,.381)
                m.rod('Willow',b0,tip,.0075,4,.003)
                for k in range(6):
                    blade(m,'Ivy' if i%2 else 'ElmSpray',mid(b0,tip,.21+.157*k),
                         ray(1.81*k+.07*i)*r(.267,.493)+Z*r(-.302,.08),r(-.613,.513),r(.052,.102))
    m.part='Fern bank'
    for j in range(168):
        a=r(-span*.5+.16,span*.5-.16);b=r(-depth*.5+.134,depth*.5-.17)
        p=at(a,b,-.052)
        m.melon('Gritstone' if j%3 else 'Verdure',p,r(.103,.327),r(.091,.216),r(.078,.276),8,4)
        if j%4==3:continue
        for k in range(8):
            leaf(m,'ElmSpray' if j%7 else 'Kerria',p,ray(k*2.3)*r(.167,.377)+Z*r(.19,.506),
                 .362,r(.054,.114))

def author():
    from chambers import GARDENS
    m=FittedKit('AcademyPendents')
    classroom(m)
    parlor(m)
    yield m
    m=FittedKit('AcademyPines')
    for i,bed in enumerate(GARDENS):rockyard(m,i,bed)
    yield m
