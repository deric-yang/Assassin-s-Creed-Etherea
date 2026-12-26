"""Tidal shop-house section. Repeated joinery is kept local to a single
bay. Long edges and the pedestrian bridge are built from the bend survey."""
from bian_mesh import *
import camber_plan as c
from bian_crowns import contact,capital,CYMAS
from bian_fengle import plank,chip
from bian_littoral import railing,quay,crown_cut
from bian_dusk import set_pivot,drape
from bian_upper import lattice
from bian_goods import lamp,pitcher,weave,crate,oil,bundle,cask,fruit
from bian_revet import block
from bian_precincts import plaque
from bank_mitre import Mason
CYMAS.update(c.CAPS)
from camber_plan import ROOM,A,RIM,BOARD,LINK,WHARF,TIER,STAIRX,STAIRWIDTH,LAND,TOE

def beach(name,points,pivot):
    m=Kit(name)
    mason=Mason()
    # Bevels are cut at both ends of these short pieces. No flat tile
    # projects into the neighbouring flight and changes its profile.
    for a,b in each(points):
        quay(m,a,b,mason)
        mason.mark(crown_cut(a,b))
    return set_pivot(m,pivot)

def planks(m,x0,x1,y0,y1,z,n=16):
    for j,(a,b) in enumerate(each(arc(y0,y1,n))):
        plank(m,m.rng.choice(['Deck','Oak','Timber','Elm','Deck']),
              (x0,(a+b)*.5,z),(x1,(a+b)*.5,z),b-a-.0067,.108,.009)
        if j%3==1:
            for x in [x0+.094,x1-.094]:
                m.rod('Iron',(x,(a+b)*.5,z-.04),(x,(a+b)*.5,z+.002),.013,7)
    for x in [x0+.168,x0+.6*(x1-x0),x1-.168]:
        m.beam('OldLacquer',(x,y0,z-.164),(x,y1,z-.164),.158,.136)

def piles():
    m=Kit('WakePiles')
    m.part='Deep water'
    planks(m,RIM,BOARD,-A,A,0.,21)
    for x in (-3.112,-1.266,.042):
        for y in [-2.728,.0,2.728]:
            p=V((x,y,-.146))
            # Flood-soaked elm darkens at the high water mark. The pin
            # goes right through and ends in a head on the outside face.
            for a,b,k,r in [(-3.946,-1.413,'Moss',.205),(-1.411,-.087,'Charred',.201)]:
                m.rod(k,p+Z*a,p+Z*b,r,11)
            for z in (-.286,-.342,-1.416):m.ring('Iron',p+Z*z,.213,.016,11)
            m.rod('Iron',p-X*.272-Z*.492,p+X*.264-Z*.492,.038,7)
            if x<-1:
                m.beam('Oak',p-Z*1.712,p+X*1.231,.168,.142)
            if y:
                m.beam('Elm',p-Z*1.519,p-Y*(1.968 if y>0 else -1.968),.128,.167)
            if x<-3 and y:
                for j in range(7):m.ring('Cord',p-Z*(.732+j*.052),.198,.024,13)
        m.beam('Timber',(x,-A-.031,-.274),(x,A+.031,-.274),.224,.242)
    for y in arc(-A,A,4):m.beam('Timber',(RIM,y,-.214),(BOARD,y,-.214),.16,.186)
    return m

def post(m,x,y,w=.128,h=TIER,k='Vermilion'):
    p=V((x,y,0.))
    m.rod(k,p,p+Z*h,w,12,w*.934)
    for v,u,r,key in [(0.,.109,1.426,'Gritstone'),(.078,.282,1.123,'OldLacquer'),
                      (.271,.303,1.186,'Burnished'),(h-.467,h-.371,1.157,'OldLacquer'),
                      (h-.376,h-.357,1.189,'Burnished')]:
        m.rod(key,p+Z*v,p+Z*u,w*r,12)
    for d,z in [(1.242,h-.24),(1.65,h-.164),(2.146,h-.087)]:
        m.box(k,p+Z*z,(d*2*w,d*2*w,.091))

def house(kind):
    m=Kit('Wake'+kind)
    m.part='Timber frame'
    tall=kind in ('Eaves','Pierced','Cornice')
    party=kind!='Workshop'
    dark=kind in ('Workshop','Cornice')
    ink='MountedWoad' if dark else 'MountedMadder'
    silk='HoneySilk' if dark else 'JewelPaper'
    frame='OldLacquer' if dark else 'Vermilion'
    # On the upper floor leave the complete frontage free as a gallery.
    if tall:planks(m,RIM,BOARD,-A,A,0.,22)
    for s in [-1.,1.]:
        t=(A-.123)*s
        for x in [-3.093,*ROOM]:
            post(m,x,t,.121 if x!=ROOM[0] else .146,TIER,frame)
            if x<0.:
                m.beam('Oak',(x,t,2.547),(x,t-.634*s,3.388),.109,.148)
                m.ring('Brass',(x,t-.226*s,3.127),.117,.026,10,X)
        m.beam('Elm',(RIM,t,3.48),(BOARD,t,3.48),.229,.263)
        m.beam('OldLacquer',(RIM,t,3.238),(ROOM[0],t,3.238),.148,.14)
        lattice(m,(ROOM[0]+.097,t,0.),(ROOM[1]-.089,t,0.),3.356)
        # One vertical shutter and a low sill on either side of the open bay.
        for x,j in zip(ROOM,(-1.,1.)):
            post(m,x,s*1.163,.091,TIER,frame)
            if tall or x>0. and kind=='Festival':
                # The outer stair ends at the landward shutter. Stand it
                # back, leave room to enter and keep the bronze sill.
                if x<0 or kind!='Pierced':lattice(m,(x,s*1.223,0.),(x,t-s*.091,0.),3.313)
            else:
                m.box('Timber',(x,s*1.986,.338),(.146,1.608,.694))
                m.box('Deck',(x+s*.0,s*1.986,.712),(.423,1.677,.103))
                m.box('OldLacquer',(x,s*1.986,2.693),(.143,1.601,.349))
                for i in range(4):
                    y=(1.221+i*.393)*s
                    m.beam('Elm',(x,y,1.922),(x+j*.479,y,2.408),.042)
                    plank(m,'Timber',(x,y,2.667),(x+j*.608,y,2.39),.383,.057)
                for i in range(3):
                    pitcher(m,x,s*(1.527+i*.431),.765,.594+i*.103,m.rng.choice(['Tea','Celadon','Porcelain']),2-i)
        if kind!='Pierced':
            railing(m,(RIM+.112,t,.014),(ROOM[0],t,.014),Y,.86,frame,False,False)
    m.part='Roof over the gallery'
    for j,x in enumerate((-3.096,ROOM[0],ROOM[1])):
        for z,w,d,k in [(3.455,.189,.33,'Elm'),(3.247,.153,.091,frame),(3.183,.178,.034,'Burnished')]:
            m.box(k,(x,0.,z),(w,A*2+.157,d))
        if j==1:continue
        direction=-1 if x<0 else 1
        off=x+direction*.088
        for s in (-1,1):
            drape(m,(off,.016*s,3.164),(off,s*2.732,3.164),.412,.267,ink,s*j)
            lamp(m,x+direction*.276,s*2.247,2.343,.891,silk,True,.808)
            if j==0:
                for i in range(2 if party else 1):
                    lamp(m,x-.277,s*2.247,1.68-i*.591,.641,'FlameSilk' if i else 'JewelPaper',True,.436)
            m.box('Burnished',(x+direction*.083,s*2.251,3.239),(.498,.092,.073))
        if kind in ('Eaves','Pierced') and j==0:
            for i in [-1,1]:
                for y in [1.571,.916,.261]:
                    lamp(m,x-.127,i*y,2.284,.497,'HoneySilk' if y>.3 else 'FlameSilk',True,1.753)
        if dark and j==0:
            m.cord('Cord',(off,-2.757,2.38),(off,2.757,2.38),.179,.018,16)
    # The walk is continuous along the river face.
    railing(m,(RIM+.127,-2.765,0.),(RIM+.127,2.765,0.),X,.87,frame,False,False)
    if not tall:
        for s in (-1,1):
            # Cupboards flank the central passage, selling different goods
            # from behind the open shutters.
            m.box('Oak',(.153,2.394*s,.339),(2.119,.58,.68))
            m.box('Deck',(.153,2.394*s,.702),(2.278,.709,.113))
    lamp(m,.237,.0,2.676,.926,'Amber',False,.711)
    return m

def access(reverse=False):
    m=Kit('WakeDown' if reverse else 'WakeLadder')
    x=STAIRX
    a=V((x,TOE,0.))
    b=V((x,LAND,WHARF+TIER))
    n=20
    w=STAIRWIDTH
    planks(m,BOARD-.021,x+w*.5,LAND,A,WHARF+TIER,6)
    for i in range(n):
        p=a.lerp(b,(i+.5)/n)
        m.box('OldLacquer',p-Z*.122,(w-.013,(LAND-TOE)/n-.016,.23))
        m.box('Deck',p-Z*.031,(w+.075,(LAND-TOE)/n-.005,.063))
        m.box('Burnished',p-Y*.143-Z*.068,(w-.133,.033,.033))
    for e in [-1.,1.]:
        start=a+X*(e*w*.478)
        end=b+X*(e*w*.478)
        m.beam('Timber',start-Z*.27,end-Z*.27,.173,.289)
        for i in range(6):
            p=start.lerp(end,i/5.)
            m.rod('Vermilion',p-Z*.281,p+Z*1.068,.07,10)
            m.ring('Burnished',p+Z*.89,.081,.014,9)
        for h in (.235,.77,.919):m.beam('OldLacquer',start+Z*h,end+Z*h,.09)
    for x0 in [x-w*.5,x+w*.5-.073]:
        for y in (LAND+.061,A-.071):
            m.post('Timber',x0,y,-.164,3.872,.098,10)
            block(m,'Stone',(x0,y,.244),.332,.344,.277)
    railing(m,(x+.782,LAND,WHARF+TIER),(x+.782,A-.063,WHARF+TIER),X)
    railing(m,(BOARD,A-.065,WHARF+TIER),(x+.782,A-.065,WHARF+TIER),Y)
    if reverse:
        m.v=[(x,-y,z) for x,y,z in m.v]
        m.f=[f[::-1] for f in m.f]
        m.uv=[f[::-1] if f is not None else f for f in m.uv]
    return m

def crossing():
    m=Kit('WakeLink')
    pegs=c.walk()
    a,b=[V(p) for p in pegs[0]]
    u,v=[V(p) for p in pegs[1]]
    for i in range(19):
        k=(i+.5)/19
        plank(m,'Timber' if i%3 else 'Deck',a.lerp(b,k),u.lerp(v,k),.233,.135)
    for j,(p,q) in enumerate([(a,b),(u,v)]):
        m.beam('OldLacquer',p-Z*.182,q-Z*.182,.236,.267)
        railing(m,p,q,(q-p).cross(Z).normalized(),.964,'Vermilion')
        for k in [-1,1]:
            goal=q if k>0 else p
            post=goal.lerp((p if k>0 else q),.214)
            m.beam('Elm',goal-Z*1.102,post-Z*.194,.177,.183)
        mid=(q+p)*.5
        m.rod('Vermilion',mid,mid+Z*3.044,.079,9,.062)
        m.rod('Burnished',mid+Z*2.945,mid+Z*3.13,.077,8,.027)
    u,v=(a+b)*.5,(u+v)*.5
    m.beam('Brass',u+Z*2.845,v+Z*2.845,.077)
    for j in range(3):
        p=u.lerp(v,j*.273+.227)
        lamp(m,p.x,p.y,2.436+WHARF+TIER,.647,'HoneySilk' if j==1 else 'FlameSilk',True,.271)
    return set_pivot(m,tuple((V(pegs[0][0])+V(pegs[1][1]))*.5))

def partition():
    m=Kit('WakeShutter')
    lattice(m,(0.,-.729,0.),(0.,.729,0.),TIER-.257)
    return m

def pier():
    # An open net landing. Keep its ends uncluttered for swimming and
    # mount a square stepped block at each corner for fastening the rope.
    m=Kit('WakeSlip')
    planks(m,-3.503,1.31,-2.531,2.531,.145,18)
    for x in [-3.228,-1.549,.777]:
        for s in [-1,1]:
            p=V((x,s*2.294,-.14))
            m.rod('Charred',p-Z*3.308,p+Z*.533,.143,11)
            m.rod('Moss',p-Z*3.001,p-Z*1.499,.153,11)
            for j in range(4):m.ring('Cord',p+Z*(.344+.038*j),.149,.019,12)
            m.beam('Timber',p-Z*1.076,p-Y*s*.933,.139)
        m.beam('Elm',(x,-2.54,-.31),(x,2.54,-.31),.21,.185)
    for side in [-1.,1.]:
        sign=side*1.796
        m.box('Charred',(-2.685,sign,.467),(1.296,.913,.642))
        for j in range(3):
            x=-3.117+j*.431
            plank(m,'Elm',(x,sign-.489,.822),(x,sign+.489,.822),.428,.082)
        for z in (.226,.708):
            for r in (-.461,.461):m.beam('Iron',(-3.348,sign+r,z),(-2.036,sign+r,z),.043,.043)
    y=1.875
    cask(m,.271,y,.144,.959)
    weave(m,-.511,y,.144,.792)
    cask(m,.633,-y,.144,.674)
    bundle(m,.081,-y,.144,.817)
    for x,r in [(-1.262,.416),(-1.544,.253)]:
        for i in range(3):m.ring('Cord',(x,-1.531,.167+i*.056),r+i*.032,.034,22)
    m.cord('Cord',(-3.221,-2.297,.286),(-3.221,2.297,.286),.124,.019,22)
    return m

def scales():
    m=Kit('WakeCatch')
    from bian_ferries import fish
    for s in (-1.,1.):
        p=(0.,s*1.168,-.024)
        m.rod('Bamboo',p,(0.,s*1.168,2.611),.051,9)
        for j in range(6):m.ring('Cord',(0.,s*1.168,2.283+j*.037),.07,.017,9)
        m.beam('Elm',(-.241,s*1.168,.017),(.241,s*1.168,.017),.134)
        m.beam('Bamboo',(-.191,s*1.172,.063),(0.,s*1.172,.618),.067)
    for z in (2.354,1.56):
        m.beam('Bamboo',(0.,-1.298,z),(0.,1.298,z),.074)
        for t in arc(-1.014,1.061,9):fish(m,(0.,t,z),m.rng.uniform(.782,1.266))
    return m

def endrail():
    m=Kit('WakeSide')
    railing(m,(0.,-.929,0.),(0.,.929,0.),X,.86,'Vermilion',False,False)
    return m

def sign(text,name):
    m=Kit('WakeSign'+name)
    # A painted board viewed from the deck and a little pennant on its rear.
    plaque(m,text,(-3.339,0.,3.057),180.,.471)
    plaque(m,text,(1.881,.0,2.992),0.,.425)
    return m

NAMES={'Shell':'海月轩','Tide':'问津','Pear':'杏花醪','Reel':'渔网铺','Glass':'琉璃坊','Poppy':'染花记'}
def author():
    parts={k:(beach,k,p,q) for k,p,q in c.strips()}
    for k in c.CAPS:
        parts[k]=(capital,k)
        parts[k+'Walk']=(contact,k)
    for k in ['Eaves','Pierced','Cornice','Workshop','Festival']:parts['Wake'+k]=(house,k)
    from bian_quay_stock import make
    for k,title in NAMES.items():
        parts['WakeSign'+k]=(sign,title,k)
        parts['WakeStock'+k]=(make,k)
    parts.update(WakeCatch=(scales,),WakeShutter=(partition,),WakeSlip=(pier,))
    parts.update(WakePiles=(piles,),WakeLadder=(access,),WakeDown=(access,True),WakeLink=(crossing,),WakeSide=(endrail,))
    for name,(fn,*args) in parts.items():
        if '--only' in sys.argv and name not in sys.argv:continue
        k=fn(*args)
        assert name==k.name
        yield k
