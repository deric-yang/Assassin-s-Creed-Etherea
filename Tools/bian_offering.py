"""Folded mulberry paper and bamboo toys, modelled at a street vendor's scale."""
from bian_mesh import *
from bian_carpentry import board
from bian_goods import lamp,pitcher,crate,weave,bundle
from bian_drapery import curtain,hang_chain
from bian_paving import pivot,ORIGIN
from paper_walk import COURT

def figure(m,at,s=1,angle=0,colour='Rag'):
    """A hollow joined paper horse, real pleats and a loosely combed hemp tail."""
    m.part='Paper horse'
    base=tr(*at,angle)
    def p(x,y,z):return base(s*x,s*y,s*z)
    def line(mat,coords,w):m.pipe(mat,[p(*q) for q in coords],w*s,5)
    u=m.rng.uniform
    # Each hoop is an octagon covered with translucent-looking mulberry paper.
    def folded(key,axis,loop,n=8):
        rings=[]
        for x,y,z,a,b in loop:
            Q=p(x,y,z)
            A=(p(a,0,0)-p(0,0,0))
            B=p(0,b,0)-p(0,0,0) if axis=='z' else p(0,0,-b)-p(0,0,0)
            rings.append([Q+A*cos(t)+B*sin(t) for t in [(i+.5)*tau/n for i in range(n)]])
        m.profile(key,rings)
    folded(colour,'y',[(0,-.245,.368,.065,.094),(0,-.161,.377,.109,.131),(0,.062,.362,.105,.122),
         (0,.191,.391,.119,.146),(0,.248,.416,.061,.089)])
    folded(colour,'z',[(0,-.158,.364,.10,.114),(0,-.206,.523,.078,.103),
        (0,-.226,.677,.054,.068)])
    folded(colour,'y',[(0,-.423,.548,.038,.044),(0,-.391,.557,.046,.067),
        (0,-.298,.641,.073,.091),(0,-.211,.682,.069,.081),(0,-.168,.708,.047,.058)])
    # Pinned base, two braced front legs, one back leg stepping out.
    for sg in [-1,1]:
        for j in (-1,1):
            y0=.164*j
            end=.216*j+sg*(.056 if j<0 else -.049)
            h=end*.36+y0*.64+.042*j
            folded(colour,'z',[(sg*.079,end,.043,.022,.031),(sg*.081,h,.189,.028,.036),
                 (sg*.069,y0,.372,.043,.051)],6)
            folded('Ink','z',[(sg*.079,end-.006,.013,.029,.041),(sg*.079,end,.06,.024,.031)],6)
            m.rod('Sealed',p(sg*.08,h,.179),p(sg*.08,h,.211),.031*s,7,.034*s)
        # Ears, almond eyes, amber bridle and bells.
        for key,f in [(colour,1),('Sealed',.77)]:
            q=[p(sg*.039,-.249,.719),p(sg*.063*f,-.168+(1.-f)*.06,.711),p(sg*.084,-.178+(1.-f)*.02,.831-(1.-f)*.07)]
            m.face(key,m.ids(q))
        m.melon('Ink',p(sg*.065,-.293,.664),s*.014,s*.011,s*.01,9,4)
        m.melon('Ink',p(sg*.04,-.402,.58),s*.007,s*.006,s*.005,7,3)
        line('Sealed',[(sg*.056,-.238,.752),(sg*.071,-.246,.645),(sg*.08,-.237,.593),
             (sg*.051,-.376,.556),(sg*.052,-.379,.592)],.008)
        line('Sealed',[(sg*.053,-.374,.536),(sg*.139,-.14,.34),(sg*.152,.042,.369),(sg*.115,.067,.48)],.005)
        m.melon('Brass',p(sg*.085,-.243,.615),s*.012,s*.012,s*.017,7,4)
        for j in range(11):
            y=-.095+j*.018
            line('Sealed' if j%2 else 'Rag',[(sg*.126,y,.336),(sg*.13,y+u(-.008,.007),u(.269,.296))],.004)
    line('Sealed',[(.052,-.38,.586),(0,-.361,.645),(-.052,-.38,.586)],.012)
    for y0,y1,r,key in [(-.11,.129,.122,'Sealed'),(-.087,.107,.129,'Indigo')]:
        m.patch(key,[[p(i*r,y,.359+.165*(1.-abs(i)**2.57)) for i in arc(-1.,1.,8)] for y in [y0,y1]])
        for a in (-1,1):
            m.box('Brass',p(a*r,.011,.37),(.007*s,.068*s,.064*s),angle)
    for j in range(19):
        t=j/18
        root=(0,-.17+.062*t,.764-.244*t)
        end=(u(-.041,.043),root[1]+u(.048,.104),root[2]+u(-.039,.026))
        m.rod('Rag' if j%3 else 'Sealed',p(*root),p(*end),.013*s,5,.004*s)
    for i in range(23):
        xx=u(-.04,.04)
        line('Charred' if i%4 else 'Rag',[(xx,.218,.453),(xx,.296,.44),
             (xx+.01,.335,.295),(xx+u(-.04,.038),u(.263,.374),u(.052,.201))],.005)
    m.box('Timber',p(0,.02,.0),(.26*s,.762*s,.025*s),angle)
    m.box('Sealed',p(0,.02,-.017),(.292*s,.782*s,.019*s),angle)

def palace(m,x,y,z,k=1):
    """A stacked paper pavilion with a reed frame, eaves stitched in relief."""
    m.part='Paper pavilions'
    def v(a,b,c):return V((x+a*k,y+b*k,z+c*k))
    def b(key,a,c,h,w,d,t):
        m.box(key,v(a,c,h),V((w,d,t))*k)
    stem=0
    for tier in range(3):
        r=1.-.155*tier
        w=.755*r;d=.474*r;h=.608*r
        b('Rag',0,0,stem+.034,w*1.7,d*3.,.068)
        b('Sealed',0,0,stem+.097,w*1.86,d*3.176,.051)
        stem+=.124
        b('Rag',-.062*r,0,stem+h*.5,d*1.319,w*1.311,h)
        for s in (-1,1):
            for q in (-1,1):
                m.post('Sealed',*v(s*.838*d,q*.812*w,stem),h*k,.031*k,6)
                b('Cream',s*.838*d,q*.812*w,stem+h-.061,.088,.112,.064)
                b('Indigo',s*.838*d,q*.812*w,stem+h-.036,.152,.132,.036)
            # Paper window bars, hipped roof facets and ridgeline.
            for uy in (-.514,-.34,-.163,.15,.34,.514):
                b('Paper' if abs(uy)<.2 else 'Ochre',.566*d,uy*w,stem+h*.526,.117*r,.124*w,.622*h)
                for du in (-.068,.068):b('Sealed',.703*d,(uy+du)*w,stem+h*.513,.025*r,.024*r,.796*h)
            for level in (.167,.673,.848):
                b('Sealed',.715*d,0,stem+h*level,.033,w*1.317,.021)
            b('Bamboo',s*d*.93,0,stem+.114,.028,w*1.72,.034)
            b('Bamboo',0,s*w*.847,stem+.11,d*1.918,.027,.027)
            for j in range(9):
                b('Sealed',s*d*.93,w*.192*(j-4),stem+.047,.024,.021,.145)
        stem+=h
        def roofpoint(u,s,t):
            return v(s*d*1.206*(1.-u),w*(1.17-.576*u)*t,stem+r*(.284*u+.086*(1-u)*t**4))
        for s in (-1,1):
            for j in range(12):
                key='Indigo' if j%3 else 'Indigo'
                aa=[j/6.-1,(j+1)/6.-1]
                m.patch(key,[[roofpoint(u,s,t) for t in aa] for u in [0,.361,1.]],False,s<0)
                m.rod('Brass',roofpoint(0,s,aa[0]),roofpoint(0,s,aa[1]),.012*k,5)
                m.rod('Sealed',roofpoint(0,s,aa[0]),roofpoint(1,s,aa[0]),.009*k,4)
            q=v(0,w*.594*s,stem+.284*r)
            m.face('Indigo',m.ids([roofpoint(0,1,s),roofpoint(0,-1,s),q]))
            m.melon('Brass',q+Z*.045*k,.046*k,.051*k,.066*k,8,5)
        b('Sealed',0,0,stem+.289*r,.067*r,1.226*w,.037*r)
        stem+=.271*r
    m.lathe('Brass',v(0,0,stem),[(k*a,k*r) for a,r in [(0,.06),(.08,.08),(.177,.043),(.289,.002)]],10)

def trestle(m,x,y,z,w,h,d):
    m.part='Worktop'
    for s in [-1,1]:
        for t in [-1,1]:
            m.box('Timber',(x+(d*.5-.086)*t,y+(w*.5-.117)*s,z+.47*h),(.087,.087,.94*h))
        m.box('Oak',(x,y+(w*.5-.117)*s,z+.178),(d-.095,.066,.064))
        m.box('Charred',(x+s*(d*.5-.063),y,z+h-.138),(.078,w-.082,.136))
    for a in (-1,0,1):
        X0=x+d*.333*a
        board(m,'Oak',(X0,y-w/2,z+h),(X0,y+w/2,z+h),d*.332-.003,.062)
    m.box('Timber',(x,y,z+.202),(.031,w-.155,.084))

def display():
    m=Kit('PaperGoods')
    z=COURT
    x=-56.297;y=-33.23
    trestle(m,x,y,z,2.761,.821,.603)
    figure(m,(x+.023,y-.746,z+.859),.863,-10)
    m.part='Mulberry sheets'
    u=m.rng.uniform
    for j in range(22):
        m.box('Rag' if j not in (0,4,14) else 'Sealed',(x+.017,y+.806,z+.829+j*.004),(.371,.494,.004),u(-5,6))
    for j in range(7):
        a=V((x+.022,y+.592+.058*j,z+.958))
        m.rod('Rag',a-X*.165,a+X*.147,.032,10)
        m.rod('Sealed',a-X*.016,a+X*.023,.034,10)
        m.rod('Ochre',a+X*.148,a+X*.15,.021,10)
    for j in range(3):
        m.box('Indigo' if j==2 else 'Sealed',(x+.123,y+.157,z+.833+j*.026),(.238,.19,.023),j*6)
    pitcher(m,x-.111,y+.322,z+.821,.267,'Porcelain')
    for j in range(6):
        a=V((x-.111,y+.322,z+.906))
        q=a+V((u(-.083,.073),u(-.05,.051),u(.162,.246)))
        m.rod('Bamboo',a,q,.0061,7)
        m.rod('Ink',q,q+(q-a)*.166,.009,6,.002)
    m.post('Hare',x-.146,y-.18,z+.831,.042,.078,15)
    m.post('Ink',x-.146,y-.18,z+.871,.002,.068,15)
    weave(m,x,y-.606,z,.83,False)
    crate(m,x,y+.501,z,.46,.69,.519)
    crate(m,-56.772,-35.694,z,1.12,1.401,.701)
    palace(m,-56.772,-35.694,z+.707,.79)
    crate(m,-56.924,-31.139,z,.828,1.021,.612)
    palace(m,-56.924,-31.139,z+.611,.58)
    for j in range(2):
        s=1 if j else -1
        m.post('Timber',x+.259,y+s*1.454,z,2.842,.056,10)
        m.cord('Bamboo',(x+.259,y+s*1.454,z+2.267),(x-.914,y+s*1.455,z+2.941),.027,.015)
        lamp(m,x+.274,y+s*1.467,z+2.237,.581,'Amber',False,.695)
    m.rod('Bamboo',(x+.266,y-1.66,z+2.844),(x+.266,y+1.66,z+2.842),.043)
    curtain(m,'Woad',(x+.276,y,z+2.814),2.871,.243,.088,.014,0.,False,35,.147)
    return pivot(m,ORIGIN)

def kite(m,at,angle,size,shade='Sealed'):
    """Split swallow tail bent around a ridge cane. The emblem follows the wing."""
    m.part='Swallows'
    o=tr(*at,angle)
    def v(x,y,z):return o(x*size,y*size,z*size)
    def wing(y,z,depth=0):
        return v(.047*(1.-abs(y)*1.46)+.037*z+.073*y*y+depth,y,z)
    for s in [-1,1]:
        anchor=wing(0,.056)
        pts=[(0,.347),(.219,.439),(.396,.496),(.683,.512),(.512,.347),(.339,.136),(.225,.018),
              (.089,-.148),(.218,-.475),(.352,-.716),(.132,-.578),(0,-.431)]
        prev=None
        for j,(y,z) in enumerate(pts):
            q=wing(s*y,z)
            if prev is not None:
                key=shade if j in (3,5,10) else 'Ink' if j in (2,4,9) else 'Rag'
                m.face(key,m.ids([prev,anchor,q]))
                m.rod('Bamboo',prev-X*.004,q-X*.004,.0045*size,4)
            prev=q
        for y,z in [(0,.338),(.628,.485),(.332,-.674)]:
            m.rod('Bamboo',anchor,wing(y*s,z),.007*size,6)
        # Feather rings and double eye spots.
        for a,h,r in [(.287,.286,.093),(.086,.153,.051)]:
            centre=wing(a*s,h,.011)
            for j,(dye,th) in enumerate([('Cream',1),('Ink',.68),(shade,.43),('Brass',.243)]):
                m.rod(dye,centre+X*(j*.003),centre+X*((j+1)*.003),r*size*th,14)
    m.rod('Bamboo',wing(0,-.466),wing(0,.346),.009*size,6)
    m.melon('Ink',wing(0,.299,.023),.051*size,.086*size,.123*size,12,7)
    m.rod('Ochre',wing(0,.386,.049),wing(0,.479,.077),.041*size,5,.004)
    for s in [-1,1]:
        m.melon('Brass',wing(.054*s,.331,.054),.011*size,.011*size,.011*size)
        for j in range(4):
            a=wing(.321*s,-.646-.139*j)
            e=wing(.293*s,-.675-.139*j)
            t=a.lerp(e,.5)
            m.rod('Rag',a,e-.134*Z,.0028,4)
            for k in (-1,1):
                m.face('Sealed',m.ids([t,t+k*.054*Y-Z*.034,t+k*.043*Y+Z*.021]))

def fair():
    m=Kit('PaperStalls')
    u=m.rng.uniform
    # A string winder, a long sloping fabric screen and cord spools.
    z=COURT
    for x in (-56.45,-53.817):
        m.post('Bamboo',x,-30.373,z,2.86,.047,9,.036)
        for h in [.126,.888,1.387,2.55]:
            m.post('Oak',x,-30.373,z+h,.085,.054,7)
    m.rod('Bamboo',(-56.776,-30.373,z+2.813),(-53.65,-30.373,z+2.844),.037)
    for j,(x,h,s) in enumerate([(-56.04,1.836,.722),(-55.146,2.351,.526),(-54.28,1.801,.837)]):
        m.cord('Cord',(x,-30.374,z+2.823),(x,-30.417,z+h+.368*s),.01,.004)
        kite(m,(x,-30.415,z+h),-90+(-1)**j*9,s,'Sealed' if j!=1 else 'Indigo')
    crate(m,-53.911,-30.586,z,.761,.683,.71)
    for j in range(6):
        x=-54.09+(j%3)*.17;y=-30.661+(j//3)*.164
        m.lathe('Oak',(x,y,z+.71),[(0,.079),(.046,.079),(.062,.043),(.268,.043),(.28,.078),(.291,.078)],10)
        m.post(['Cream','Sealed','Ink'][j%3],x,y,z+1.001,.008,.013,6)
        m.post(['Cream','Sealed','Cord'][j%3],x,y,z+.787,.172,.056,16)
    # Stacked goods flank the talkers on the upper landing.
    for x,y,k in [(-52.733,-38.26,1),(-48.972,-38.16,.84),(-49.95,-30.542,1.1),(-47.356,-30.682,.71)]:
        crate(m,x,y,z,.971*k,.867*k,.511*k)
        for j in range(3):
            if j==2:weave(m,x+.164*k,y+.184*k,z+.512*k,.67*k,False)
            else:bundle(m,x-.22*k,y+(-.167+.341*j)*k,z+.512*k,.726*k,'Cream' if j==1 else 'Straw')
    # A timber barrel for indigo, a drip tray, wrung rolls laid out on bamboo.
    for x in [-34.291,-31.933]:
        m.post('Timber',x,-30.414,1.53,2.221,.066,10)
    m.rod('Bamboo',(-34.531,-30.414,3.683),(-31.751,-30.414,3.657),.043,10)
    for i in range(3):
        curtain(m,'Woad' if i!=1 else 'Hemp',(-34.023+.719*i,-30.507,3.63),.592,1.076+.18*i,.033,.021,-pi/2,False,14,.097)
    for x in [-34.134,-32.574]:
        h=1.53
        m.lathe('Oak',(x,-31.021,h),[(0,.286),(.459,.353),(.458,.316),(.149,.266)],18)
        for e in [.111,.382]:m.ring('Iron',(x,-31.021,h+e),.289+.147*e,.021,19)
        m.post('Jade',x,-31.021,h+.351,.013,.317,18)
        m.rod('Bamboo',(x-.153,-31.018,h+.21),(x+.24,-30.793,h+1.106),.02,8)
    # Narrow handrail where oilpaper carriers descend.
    from paper_walk import STAIRS
    for k,a,b,w,n in STAIRS[3:6]:
        for s in [-1,1]:
            start=V(a)+X*s*(w*.5-.162)
            finish=V(b)+X*s*(w*.5-.162)
            m.rod('Oak',start+Z*.915,finish+Z*.915,.061,10)
            for t in [0.,.5,1.]:
                q=start.lerp(finish,t)
                m.rod('Timber',q+Z*.24,q+Z*.914,.049,9)
                m.ring('Bamboo',q+Z*.789,.054,.012,8)
    return pivot(m,ORIGIN)

def author():
    return [display(),fair()]
