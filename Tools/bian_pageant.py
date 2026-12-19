"""Lantern Mountain. A processional scaffold over a three-way passage.
Use eastings as supplied, with offsets from the street axis in the second coordinate.
"""
from bian_mesh import *
from bian_goods import lamp,cask,crate,weave,pitcher,oil
from bian_roofs import roof,brackets
from bian_drapery import hang_chain,curtain
from bian_carpentry import board
import mountain as t

def local(m):
    x,y,z=t.PARTS[m.name]
    m.v=[(i-x,j,k-z) for i,j,k in m.v]
    return m

def edge(m,p,r=.096,high=.162):
    a=V(p)
    m.lathe('Charred',a,[(0.,r*.76),(.034,r),(.052,r),(.071,r*.714),(.082,r*.924)],9)
    m.lathe('Brass',a,[(.076,r*.923),(.114,r*1.019),(high,r*.586),(high+.053,.004)],9)
    m.ring('Vermilion',a+Z*.115,r,.009,9)

def pier(m,x,y,z=0.,r=.236,top=4.334,plinth=True,key='Vermilion'):
    if plinth:
        outline=[(.008,1.22),(.063,1.276),(.134,1.276),(.17,1.049),(.216,1.012),
                 (.324,1.198),(.363,1.214),(.414,1.111),(.445,1.067)]
        m.lathe('Grey',(x,y,z),[(h,scale*r) for h,scale in outline],16)
        for h,R in [(.136,1.231),(.356,1.22)]:
            m.ring('Stone',(x,y,z+h),r*R,.016,16)
    foot=z+(.423 if plinth else .0)
    m.post(key,x,y,foot,top-foot,r,16,r*.868)
    for height,rad in [(foot+.04,r),(top-.319,r*.89)]:
        m.post('Charred',x,y,height,.163,rad*1.033,16)
        for h in [.018,.137]:
            m.post('Brass',x,y,height+h,.018,rad*1.056,16)


def fret(m,p,dir,span,key='Vermilion',rail=False):
    base=V(p)
    steps=max(2,round(span/.459))
    d=dir*span/steps
    for j in range(steps):
        a=base+j*d
        sign=1. if j%2==0 else -1.
        leaves=[
            (.022,.021),(.022,.286),(.501,.286),(.501,.124),(.714,.124),
            (.714,.363),(.968,.363)]
        def pt(x,h):return a+d*x+Z*(h if sign>0 else .391-h)
        shape=[pt(x,h) for x,h in leaves]
        for l,r in each(shape):m.beam(key,l,r,.033,.034)
        stud=pt(.281,.141)
        m.melon('Brass',stud,.035,.035,.052,6,3)
        if not rail:
            m.beam('Charred',a+d*.165+Z*.071,a+d*.793+Z*.32,.031,.031)

def baluster(m,start,end,red=False,loops=True):
    a=V(start);b=V(end)
    side=(b-a).normalized()
    n=max(1,round((b-a).length/1.618))
    key='Vermilion' if red else 'Timber'
    for i in range(n+1):
        p=mid(a,b,i/n)
        m.box(key,p+Z*.522,(.135,.135,1.052))
        m.box('Charred',p+Z*.139,(.165,.168,.141))
        edge(m,p+Z*1.038,.075,.14)
    for z,h in [(.214,.094),(.713,.074),(.983,.106)]:
        m.beam('Charred' if z==.983 else key,a+Z*z,b+Z*z,.117,h)
    m.beam('Brass',a+Z*.923,b+Z*.923,.105,.014)
    if loops:
        for i in range(n):
            fret(m,mid(a,b,i/n)+Z*.265+.066*side,side,(b-a).length/n-.133,key,True)
    else:
        for i in range(n*4):
            p=mid(a,b,(i+.5)/(n*4))
            m.beam(key,p+Z*.187,p+Z*.708,.048)

def fan(m,q,r,cd=1.,axis=X):
    # A pierced sunflower border. Fine silk grounds surround a waxed brass boss.
    q=V(q)
    a=Z.cross(axis).normalized()
    for d,R,key in [(.021,.906,'Charred'),(.023,1.,'Brass'),(.017,.741,'Vermilion'),(.033,.307,'Brass')]:
        m.ring(key,q,r*R,d*r,26,axis)
    for j in range(12):
        t0=j*tau/12
        local=a*cos(t0)+Z*sin(t0)
        per=Z*cos(t0)-a*sin(t0)
        petal=[q+local*r*(.54+.341*cos(t))+per*r*(.082+.028*cos(t))*sin(t)+axis*(.019*cos(t*2)) for t in arc(0,tau,10)[:-1]]
        m.pipe('Brass' if j%2 else 'Vermilion',petal,.029*r,4,axis,True)
    m.rod('Brass',q-axis*.048,q+axis*.048,r*.214,12)
    m.ring('Burnished',q+axis*.046,.179*r,.022*r,15,axis)
    m.rod('Jade',q+axis*.047,q+axis*.097,.112*r,12,r2=.081*r)

def lintel(m,p,q,h=.29,public=False):
    a=V(p);b=V(q)
    d=(b-a).normalized()
    arm='Jade' if public else 'Vermilion'
    for off,w,key in [(-.091,.05,'Brass'),(0,h,arm),(.136,.058,'Charred'),(.208,.056,'Jade')]:
        m.beam(key,a+Z*off,b+Z*off,.266 if key==arm else .279,w)
    for sign in [-1,1]:
        cross=Z.cross(d)
        f=a+sign*cross*.143
        for n in range(5):
            m.beam('Brass',f+d*(.1+n*.056)-Z*.085,f+d*(.156+n*.056)+Z*.092,.013,.014)

def gates():
    m=Kit('FeastGates')
    m.part='Three portals'
    w,e=t.FRONT,t.BACK
    points=[-6.7,-2.971,2.971,6.7]
    for y in points:
        for x,side,r in [(w+.283,-1,.243),(e-.24,1,.201),(t.END-.21,1,.162)]:
            outer=x>124
            pier(m,x,y,r=r,top=4.68 if outer else 4.376,plinth=not outer,key='Vermilion' if side<0 else 'Timber')
            if not outer:
                brackets(m,x,y,3.749,side,.968,True)
            else:
                brackets(m,x,y,4.016,side,.841,False)
        m.beam('Charred',(w-.178,y,4.39),(t.END+.122,y,4.39),.321,.351)
        for x,sign in [(w+.283,1),(t.END-.21,-1)]:
            m.beam('Timber',(x,y,3.338),(x+sign*1.16,y,4.392),.144,.159)
            m.beam('Vermilion',(x,y,3.789),(x+sign*.48,y,4.301),.226,.226)
    for j,(low,high) in enumerate(each(points)):
        m.part='Carved beams'
        centre=.5*(high+low)
        for x in (w+.283,e-.24,t.END-.21):
            lintel(m,(x,low-.21,4.223),(x,high+.216,4.223),public=x<119)
            if x<125:
                m.beam('Charred',(x,low,3.679),(x,high,3.679),.169,.118)
                fret(m,(x-.043,low+.22,3.726),Y,high-low-.44)
                for sign in (-1,1):
                    y=low if sign>0 else high
                    m.beam('Vermilion',(x,y,3.005),(x,y+sign*.788,3.692),.167,.178)
                    m.beam('Jade',(x,y,3.324),(x,y+sign*.54,3.749),.153,.212)
                if x<119:
                    for y in [low+.652,high-.652]:
                        lamp(m,117.826,y,3.583,.813,'Lamp',True,.57)
                        m.beam('Timber',(117.681,y,4.334),(118.961,y,4.334),.078,.097)
        for x in (119.782,121.323,123.725,125.238):
            m.beam('Timber',(x,low,4.503),(x,high,4.503),.177,.256)
        for x in (119.261,124.394):
            lamp(m,x,centre,3.729,.843 if j==1 else .698,'Amber',False,.63)
            m.beam('Timber',(x,low,4.423),(x,high,4.423),.158,.141)
        m.beam('Jade',(118.281,low-.038,4.319),(118.281,high+.038,4.319),.158,.139)
        m.beam('Brass',(118.189,low-.038,4.31),(118.189,high+.038,4.31),.037,.023)
    m.part='Painted ceiling'
    # Open a real slot for the moving cups. A pair of rope guards borders it.
    spans=[(-6.755,-3.686),(-2.266,2.266),(3.686,6.755)]
    for a,b in [(118.495,120.08),(120.86,126.951)]:
        m.box('Charred',((a+b)*.5,0,4.59),(b-a,13.51,.179))
    for a,b in spans:
        m.box('Charred',(120.47,(a+b)*.5,4.59),(.78,b-a,.179))
    for y in arc(-6.73,6.73,16):
        for a,b in ([(118.184,120.05),(120.89,127.217)] if 2.17<abs(y)<3.776 else [(118.184,127.217)]):
            m.beam('Timber',(a,y,4.603),(b,y,4.603),.121,.169)
        m.box('Jade',(118.203,y,4.601),(.213,.134,.207))
        m.rod('Brass',(118.081,y,4.601),(118.108,y,4.601),.044,8)
    for y in arc(-6.51,6.51,7):
        for x in (119.79,121.409,123.357,125.37):
            if x<122 and 1.89<abs(y)<4.447:continue
            m.box('Vermilion',(x,y,4.478),(1.472,1.471,.042))
            m.box('Indigo',(x,y,4.452),(1.382,1.382,.034))
            m.ring('Brass',(x,y,4.436),.62,.026,12)
            for i in range(8):
                u=X*cos(i*pi*.25)+Y*sin(i*pi*.25)
                p=V((x,y,4.431))
                m.beam('Jade',p+u*.133,p+u*.579,.051,.036)
    for s in (-1,1):
        m.box('Charred',(124.351,s*6.681,2.178),(3.921,.164,4.31))
    return local(m)


def rail_flight(m,y,sign):
    x=t.BEGIN;z=t.HIGH
    a=V((x,y,0.));b=V((t.LAND,y,z))
    d=b-a
    m.beam('Timber',a-Z*.193,b-Z*.193,.163,.302)
    m.beam('Brass',a-Z*.066,b-Z*.066,.177,.021)
    for height,width,h,key in [(1.014,.158,.117,'Charred'),(.932,.124,.034,'Brass'),
                                (.68,.074,.072,'Vermilion'),(.165,.106,.086,'Timber')]:
        m.beam(key,a+Z*height,b+Z*height,width,h)
    for i in range(6):
        centre=a+d*(i/5)
        m.box('Vermilion',centre+Z*.396,(.142,.153,1.339))
        m.box('Charred',centre+Z*.262,(.179,.181,.201))
        m.rod('Brass',centre+Z*.233+Y*.105*sign,centre+Z*.233,.052,8)
        edge(m,centre+Z*1.052,.09,.16)
    for i in range(25):
        if i%5:
            centre=a+d*i/25
            m.post('Charred',centre.x,centre.y,centre.z+.192,.51,.031,7)
    for i in range(5):
        for s in [-1,1]:
            left=a+d*((i+.13)/5)
            right=a+d*((i+.87)/5)
            m.beam('Timber',left+Y*.037*s+Z*(.39+s*.209),right+Y*.037*s+Z*(.39-s*.209),.046)
    if (y>0)==(sign>0):
        for p in (a,b):
            p+=Y*.033*sign
            m.post('Charred',p.x,p.y,p.z,.0+1.896,.093,9)
            edge(m,p+Z*1.883)
            lamp(m,p.x,p.y,p.z+1.56,.774,'Amber',drop=0.)

def flight():
    m=Kit('FeastFlight')
    a,b=t.BEGIN,t.LAND
    count=30;h=t.HIGH/count;step=(b-a)/count
    for s in (-1,1):
        y=t.STAIR*s
        m.part='Lacquered stair'
        for i in range(count):
            x=a+step*i;z=i*h
            key=m.rng.choice(['Oak','Timber','Deck','Deck'])
            m.box(key,(x+step*.5,y,z+.036),(step+.015,t.WIDE,.095))
            m.box('Charred',(x+step-.031,y,z+h*.535),(.063,t.WIDE-.074,h+.039))
            m.box('Timber',(x+.024,y,z+.09),(.048,t.WIDE+.024,.023))
            for side in [-1,1]:
                m.post('Brass',x+.057,y+(t.WIDE*.5-.189)*side,z+.081,.008,.015,6)
        for side in [-1,1]:
            rail_flight(m,y+side*(t.WIDE*.5-.061),side)
        for j in [0.,-.69,.69]:
            m.beam('Charred',(a,y+j,-.212),(b,y+j,t.HIGH-.212),.174,.274)
        m.part='Plank enclosure'
        for side in [-1,1]:
            yp=y+side*(t.WIDE*.5-.056)
            for x in arc(a+.618,a+5.46,27):
                top=(x-a)*t.HIGH/(b-a)-.24
                m.box('Timber' if m.rng.random()>.16 else 'Oak',(x,yp,top*.5),(.174,.084,top+.091))
            for x in (a+1.63,a+3.46,a+5.44):
                top=(x-a)*t.HIGH/(b-a)-.23
                m.box('Charred',(x,yp+side*.016,top*.5),(.142,.166,top+.113))
            m.box('Stone',(a+3.16,yp,.127),(4.811,.177,.265))
        m.box('Charred',(a+5.415,y,1.506),(.182,t.WIDE-.088,3.019))
        for j in range(13):
            m.box('Vermilion',(a+5.535,y+(j-6)*.161,1.378),(.079,.033,2.618))
        for j in range(4):
            m.box('Timber',(a+5.578,y,j*.767+.245),(.142,t.WIDE,.087))
        for j in (0,1):m.beam('Timber',(b-.534+j*.81,y-1.05,t.HIGH-.549),
                              (b-.534+j*.81,y+1.05,t.HIGH-.549),.165,.252)
        pier(m,t.END-.392,s*(t.STAIR+.741),r=.151,top=4.68,plinth=False,key='Timber')
        x=t.LAND-.397;v=s*(t.STAIR+.837)
        pier(m,x,v,r=.14,top=4.39,plinth=True,key='Timber')
        m.beam('Charred',(x,v,4.214),(t.END-.17,v,4.387),.163,.216)
        m.beam('Timber',(x,v,3.119),(x+1.13,v,4.294),.164,.174)
        m.beam('Timber',(t.END-.392,v,3.393),(t.END-1.351,v,4.36),.162,.157)
        m.box('Charred',(b+1.23,y,4.646),(2.57,2.42,.288))
        m.box('Timber',(b+1.04,y+s*.98,4.369),(3.29,.248,.286))
        baluster(m,(t.LAND,y+s*1.113,t.HIGH),(t.END-.07,y+s*1.113,t.HIGH),False,False)
    return local(m)


def author():
    yield gates()
    yield flight()
    yield upper()
    yield crown_roof()
    import lamp_dragon
    yield lamp_dragon.dragon(-1)
    yield lamp_dragon.dragon(1)
    import feast_wheel
    yield feast_wheel.summit()
    yield feast_wheel.roundel()
    yield feast_wheel.reel()
    yield feast_wheel.pulley()
    yield feast_wheel.cup()
    import feast_lift
    yield feast_lift.sources()
    yield feast_lift.gardens()
    yield feast_lift.screens()
    import feast_water
    yield feast_water.author()


def upper():
    m=Kit('FeastUpper')
    z=t.HIGH
    # Hard deck divided down the pier lines. A shared front arris protects the crowd below.
    m.part='Open gallery'
    for size,lo,hi,left,right in [(33,t.FRONT,t.END,-6.81,6.81),
            (10,t.LAND,t.END,6.81,9.26),(10,t.LAND,t.END,-9.26,-6.81)]:
        space=(hi-lo)/size
        for i in range(size):
            x=lo+(i+.5)*space
            if size>12:
                div=[left,-2.971,2.971,right] if i%3 else [left,-4.505,.73,4.325,right]
            else:div=[left,right]
            spans=list(each(div)) if x+space*.5<=120.075 or x-space*.5>=120.872 else [(-6.81,-3.685),(-2.266,2.266),(3.685,6.81)]
            for a,b in spans:
                board(m,m.rng.choice(['Deck','Oak','Timber','Deck']),(x,a,z),(x,b,z),space,.174)
        for x in (lo+.046,hi-.046):
            m.box('Charred',(x,(left+right)*.5,z-.158),(.196,right-left,.284))
    for sign in [-1,1]:
        for f,y in enumerate(t.POSTS):
            for x,d,th in ((t.FRONT+.283,-1,.217),(t.BACK-.24,1,.199)):
                if f==0 and d==1:
                    for ds in (-1.,1.):
                        pier(m,x-.172,sign*y+ds*.979,z,r=.094,top=8.784,plinth=False)
                    m.beam('Vermilion',(x-.172,sign*y-1.053,7.371),(x-.172,sign*y+1.053,7.371),.181,.161)
                else:pier(m,x,sign*y,z,r=th,top=8.801,plinth=False)
                brackets(m,x,sign*y,8.297,d,1.124,True)
        baluster(m,(t.FRONT,sign*6.732,z),(t.LAND,sign*6.732,z),False,False)
        m.beam('Jade',(t.FRONT-.445,sign*6.69,8.662),(t.BACK+.36,sign*6.69,8.662),.281,.286)
        y=6.66*sign
        for x in (119.692,120.84,122.102):
            m.beam('Timber',(x,y,5.91),(x,y,8.782),.07)
        for h in [6.087,7.981,8.353]:
            m.beam('Vermilion',(t.FRONT+.174,y,h),(t.BACK-.211,y,h),.096)
        for x in (119.21,120.29,121.393):
            for d in (-1,1):
                m.beam('Brass',(x-.437*d,y,6.318),(x+.433*d,y,7.743),.043)
        m.box('Vermilion',(t.END-.111,sign*7.123,z-.183),(.161,4.24,.194))
        for x in [t.FRONT+.223,t.BACK-.219]:
            lamp(m,x+(-.497 if x<120 else .497),sign*5.34,7.71,.832,'Lamp',True,.759)
            m.beam('Timber',(x-.68,sign*5.34,8.615),(x+.68,sign*5.34,8.615),.111,.134)
    baluster(m,(t.FRONT+.073,-6.673,z),(t.FRONT+.073,6.673,z),True)
    baluster(m,(t.END-.073,-9.161,z),(t.END-.073,9.161,z),False)
    m.part='Cloud lintels'
    for x in [118.711,122.038]:
        lintel(m,(x,-6.922,8.414),(x,6.922,8.414),public=True)
        for a,b in [(-6.474,-3.229),(-2.692,2.692),(3.229,6.474)]:
            fret(m,(x,a,7.861),Y,b-a)
            m.beam('Charred',(x,a-.28,7.832),(x,b+.28,7.832),.176,.136)
            for y,s in [(a,1),(b,-1)]:
                m.beam('Vermilion',(x,y,7.199),(x,y+s*.711,7.834),.171,.16)
        m.beam('Charred',(x,-6.938,8.812),(x,6.938,8.812),.256,.242)
    for y in arc(-6.75,6.75,12):
        m.beam('Timber',(117.853,y,8.915),(123.341,y,8.915),.177,.216)
    m.box('Charred',(120.434,0,9.119),(4.571,13.717,.213))
    for x in [119.352,121.42]:
        for y in (-4.924,-2.462,0.,2.462,4.924):
            m.ring('Vermilion',(x,y,8.982),.749,.04,16)
            m.ring('Brass',(x,y,8.97),.693,.029,16)
    lamp(m,121.412,0,8.153,.963,'Amber',True,.478)
    return local(m)

def crown_roof():
    m=Kit('FeastEaves')
    # The audience sees the full underside from the stair landings.
    roof(m,0,15.818,5.963,1.441,.471,temple=True,rich=True)
    for s in (-1,1):
        for y in arc(-7.17,7.17,38):
            x=s*2.88
            m.beam('Charred',(x,y,-.092),(s*.46,y,1.048),.117,.142)
            m.box('Vermilion',(x,y,-.124),(.243,.139,.166))
            m.rod('Brass',(x+s*.123,y,-.107),(x+s*.142,y,-.107),.044,7)
        for y in arc(-6.22,6.22,6):
            m.beam('Timber',(s*1.63,y,-.338),(s*1.63,y,.379),.192,.192)
            m.beam('Jade',(s*1.647,y,-.377),(s*2.618,y,-.143),.168,.126)
        m.beam('Vermilion',(s*2.326,-7.152,-.316),(s*2.326,7.152,-.316),.173,.212)
        for sign in (-1,1):
            hang_chain(m,s*2.901,sign*7.736,.283,3,.692,'Lamp')
    return m
