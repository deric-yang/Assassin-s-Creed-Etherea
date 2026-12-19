"""Willow Court. Two storeys along Tea Road, looking through to a lotus pool.
The same openings and material transitions used in the walking trial are kept here.
"""
from bian_mesh import *
from bian_carpentry import board
from bian_roofs import roof,brackets
from bian_goods import lamp,oil
from bian_drapery import curtain,hang_chain
from tea_house import *
from math import ceil
def pivot(m,origin=(-24.,10.35,0)):
    x,y,z=origin
    m.v=[(a-x,b+y,c-z) for a,b,c in m.v]
    return m

def flooring(m,xa,xb,ya,yb,z,exposed=False):
    rng=m.rng
    n=round((yb-ya)/.276)
    w=(yb-ya)/n
    for j in range(n):
        y=ya+(j+.5)*w
        x=xa
        while x<xb-.001:
            end=x+rng.uniform(1.64,3.519)
            if end>xb-.82:end=xb
            wood='Deck' if exposed else 'Timber'
            if rng.random()<.124:wood='Oak'
            if rng.random()<.057:wood='Charred'
            board(m,wood,(x,y,z),(end-.008,y,z),w,.085)
            x=end
def post(m,x,y):
    plinth=[(0.,.204),(.047,.228),(.092,.205),(.127,.184),(.147,.184),(.167,.207),(.193,.207),
            (.218,.185),(.243,.177),(.264,.158),(.273,.148),(.304,.148),(.319,.14)]
    m.lathe('Stone',(x,y,.241),plinth,12)
    for c,k in [(LOW,'Timber'),(HIGH,'Timber')]:
        h=HIGH-LOW
        if c==LOW:
            h-=.213
            c+=.213
        m.post(k,x,y,c,h,.121,16,.114)
        m.post('Charred',x,y,c,.16,.128,16)
        for e in (.118,h-.562,h-.43):
            m.post('Vermilion' if e>.25 else 'Iron',x,y,c+e,.047,.132)
            m.ring('Brass',(x,y,c+e+.037),.132,.0055,16)
        m.box('Timber',(x,y,c+h-.206),(.393,.359,.351))
        m.box('Oak',(x,y,c+h-.357),(.342,.313,.055))
def deck():
    m=Kit('TeaFloors')
    m.part='Dressed stone thresholds'
    m.box('Brick',((W+E)/2,(B+F)/2,.124),(E-W, B-F+.282,.244))
    for y in (F-.145,B+.161):
        for left,right in each(arc(W,E,12)):
            m.box('Stone',((left+right)/2,y,.171),(right-left-.012,.142,.238))
    for side in [W,E]:
        for p,q in each(arc(F-.174,B+.231,11)):
            m.box('Grey' if m.rng.random()<.23 else 'Stone',(side,(p+q)/2,.155),(.213,q-p-.011,.286))
    for j in range(3):
        x=FRONT[0]+(j+.5)*(FRONT[1]-FRONT[0])/3
        board(m,'Stone',(x,F-.517,.157),(x,F-.17,.157),.628,.167,pins=False)
        y=RIVER[0]+(j+.5)*(RIVER[1]-RIVER[0])/3
        board(m,'Stone',(E+.066,y,.154),(E+.398,y,.154),.71,.169,pins=False)
    m.part='Lower floor'
    flooring(m,W-.013,E+.049,F-.196,B+.213,LOW)
    m.part='Gallery frame'
    for x in (W+.08,-26.436,-24.557,-21.869,E-.083):
        m.beam('Timber',(x,F-.714,HIGH-.214),(x,B+.137,HIGH-.214),.159,.253)
    for y in (F-.588,F,8.169,9.421,10.62,11.837,12.763,B):
        m.beam('Charred',(W if y<8.3 or y>12.7 else -26.436,y,HIGH-.166),
             (E+.674,y,HIGH-.166),.158,.19)
    for y in (F-.713,B+.113):
        m.beam('Vermilion',(W,y,HIGH-.089),(E+.684,y,HIGH-.089),.144,.146)
        m.beam('Oak',(W,y,HIGH-.129),(E+.684,y,HIGH-.129),.163,.036)
    m.part='Upper boards'
    flooring(m,-26.337,E+.674,F-.711,B+.073,HIGH,True)
    flooring(m,W,-26.337,F-.711,8.334,HIGH,True)
    flooring(m,W,-26.337,STAIR_END,B+.073,HIGH,True)
    m.part='Stair'
    for i,(x,y,z) in enumerate(flights()):
        for xl in (x+.779,x-.779):
            m.post('Timber',xl,y,z-.041,.868,.043,8)
            m.rod('Vermilion',(xl,y,z+.631),(xl,y,z+.705),.047,8)
            if i in (0,17):
                m.lathe('Oak',(xl,y,z+.828),[(-.124,.057),(.008,.072),(.033,.081),(.109,.064),(.136,.076),(.219,.014)])
        x0,x1=x-WIDTH/2,x+WIDTH/2
        m.box('Timber',(x,y,z-.178),(WIDTH-.042,STEP+.006,.23))
        board(m,'Deck' if i%5 else 'Oak',(x0,y-.017,z),(x1,y-.017,z),STEP+.036,.09)
        m.rod('Oak',(x0,y-STEP*.5-.047,z-.033),(x1,y-STEP*.5-.047,z-.033),.018,7)
    for s in (-1,1):
        x=STAIR_X+s*.78
        for z,w,h,k in [(0,-.21,.187,'Timber'),(.317,.078,.087,'Charred'),(.843,.121,.106,'Timber'),(.907,.056,.036,'Oak')]:
            if z==0:w=.146
            m.beam(k,(x,STAIR_Y,LOW+z-.02),(x,STAIR_END,HIGH+z+.015),w,h)
    m.part='Piers'
    for x,y in columns():post(m,x,y)
    return pivot(m)

def fret(m,a,b,base,h,n=3,thick=.025):
    # A running chain of narrow diamonds, with joined centres.
    a,b=V(a),V(b)
    d=(b-a)/n
    for i in range(n):
        c=a+d*(i+.5)+Z*base
        p=[c-d*.497+Z*h*.5,c+Z*h,c+d*.497+Z*h*.5,c]
        for u,v in each(p,True):
            m.beam('Timber',u,v,thick*1.63,thick)
        if h>.195:
            p0=c+Z*h*.5
            m.rod('Brass',p0-(b-a).normalized().cross(Z)*.037,p0+(b-a).normalized().cross(Z)*.037,.024,8)
            m.beam('Oak',c+Z*.051,c+Z*(h-.051),thick*.973)
def screen(m,a,b,base,cap,kind):
    a,b=V((*a,0)),V((*b,0))
    axis=(b-a).normalized();d=(b-a).length;u=axis.cross(Z)
    angle=degrees(atan2(axis.y,axis.x));h=cap-base
    def loc(s,z,v=0):return a+s*axis+z*Z+v*u
    def cub(k,start,end,z0,z1,w,v=0):
        m.box(k,loc((start+end)/2,(z1+z0)/2,v),(end-start,w,z1-z0),angle)
    def rail(k,z,w,t,v=0,margin=.0):cub(k,margin,d-margin,z-t*.5,z+t*.5,w,v)
    if kind=='post':
        cub('Timber',0,d,base,cap,.177)
        return
    if kind in ('wall','plaster'):
        cub('Lime',0,d,base,cap,.194)
        rail('Brick',base+.21,.236,.42)
        rail('Charred',base+.444,.269,.076)
        for j in range(2):
            n=round(d/.409)
            for s0,s1 in each(arc(0,d,n-j)):
                cub(m.rng.choice(['Stone','Brick','Brick','Grey']),s0,s1-.009,base+j*.19,base+(j+1)*.19-.01,.248)
        rail('Charred',cap-.087,.254,.186)
        if kind=='wall':
            for s in (-1,1):
                n=round(d/.18)
                for x0,x1 in each(arc(0,d,n)):
                    m.beam('Tile',loc((x0+x1)/2,cap+.123),loc((x0+x1)/2,cap-.019,s*.305),x1-x0-.004,.06)
                    m.rod('Glaze',loc(x0,cap+.153),loc(x0,cap+.018,s*.329),.047,6)
            m.rod('Tile',loc(0,cap+.171),loc(d,cap+.171),.078,8)
        else:
            for h in [HIGH+.667,HIGH+2.681]:
                rail('Timber',h,.249,.149)
            for t in arc(.15,d-.15,3):cub('Timber',t-.077,t+.077,HIGH,cap,.263)
        return
    if kind=='rail':
        rail('Timber',base+.113,.139,.129)
        rail('Charred',cap-.143,.119,.082)
        rail('Oak',cap-.041,.167,.079)
        rail('Vermilion',cap-.092,.174,.027)
        n=ceil(d/1.412)
        for t in arc(0,d,n):
            cub('Timber',t-.064,t+.064,base,cap+.121,.138)
            cub('Charred',t-.086,t+.086,cap+.049,cap+.093,.168)
            m.lathe('Oak',loc(t,cap+.113),[(.0,.076),(.054,.072),(.095,.047),(.116,.026)],8)
        for l,r in each(arc(0,d,n)):
            for t in arc(l+.145,r-.145,max(2,round((r-l)/.119)-2)):
                cub('Timber',t-.015,t+.015,base+.134,cap-.128,.055)
            railY=cap-.297
            cub('Oak',l,r,railY,railY+.043,.068)
        return
    rail('Timber',cap-.2,.227,.377)
    rail('Oak',cap-.32,.241,.047)
    rail('Timber',cap-.658,.18,.095)
    fret(m,a,b,cap-.623,.251,max(1,round(d/.428)))
    if kind=='transom':return
    rail('Charred',base+.083,.186,.172)
    n=max(1,round(d/.874))
    split=base+1.009 if kind=='stall' else base+.741
    rail('Timber',split,.176,.142)
    if kind=='stall':
        rail('Deck',split+.035,.39,.096)
    for j,(l,r) in enumerate(each(arc(0,d,n))):
        for p in [l,r]:cub('Timber',p-.025,p+.025,base,cap-.654,.142)
        for p,q in each(arc(l+.024,r-.024,4)):
            cub('Oak' if m.rng.random()<.182 else 'Deck',p,q-.004,base+.144,split,.073)
        for k in (base+.218,split-.115):
            cub('Timber',l+.015,r-.015,k,k+.044,.093)
        if kind=='stall' and j in [1,2,3]:continue
        high=cap-.672
        if kind=='screen':
            for v in (-.01,.01):
                cub('Lime',l+.052,r-.052,split+.086,high,.008,v)
        for k in [split+.297,high-.212]:cub('Timber',l,r,k-.023,k+.023,.084)
        u0=split+.331;u1=high-.25
        for k in (u0,u1):cub('Oak',l,r,k-.009,k+.009,.076)
        for t in arc(l+.072,r-.072,8):
            cub('Timber',t-.013,t+.013,split+.071,high,.056)
        for t in arc(l+.151,r-.151,2):
            cub('Oak',t-.017,t+.017,split+.068,u0,.086)
            cub('Oak',t-.017,t+.017,u1,high,.086)
        if j%2:
            fret(m,loc(l+.04,0),loc(r-.04,0),(u0+u1)*.5-.132,.264,2,.022)
def joinery():
    m=Kit('TeaLattice')
    for i,part in enumerate(panels()):
        m.part=part[-1].title()+'_'+str(i)
        screen(m,*part)
    return pivot(m)

def topping():
    m=Kit('WillowCrown')
    # This module is rotated -90 degrees to face the street.
    roof(m,7.392,10.988,10.342,2.607,.345,rich=True)
    xs=[W+.08,-26.436,-24.557,-21.869,E-.083]
    def t(x,y,z):return V((10.13-y,x+23.77,z))
    m.part='Bearing trees'
    for y,s in [(F,1),(B,-1)]:
        for x in xs:
            p=t(x,y,6.611)
            brackets(m,p.x,p.y,p.z,s,.936,False)
        m.beam('Charred',t(W-.302,y,6.682),t(E+.604,y,6.682),.255,.269)
        m.beam('Vermilion',t(W-.336,y,6.602),t(E+.636,y,6.602),.267,.051)
        m.beam('Oak',t(W-.31,y-s*.61,7.116),t(E+.607,y-s*.61,7.116),.277,.232)
    for x in xs:
        m.beam('Timber',t(x,F-.792,6.938),t(x,B+.562,6.938),.264,.245)
        m.beam('Oak',t(x,F-.724,6.813),t(x,B+.511,6.813),.216,.079)
        for y,s in [(F,1),(B,-1)]:
            m.beam('Timber',t(x,y,6.168),t(x,y+s*.823,6.874),.176,.171)
    m.part='Lacquered coffer'
    m.box('Charred',(0.,0.,7.261),(8.81,9.506,.116))
    for x in arc(-4.28,4.28,18):
        m.beam('Timber',(x,-4.748,7.142),(x,4.795,7.142),.105,.127)
    return m

def awnings():
    m=Kit('WillowShades')
    # Rolled split bamboo blinds shadow the seats, but stop at the side doors.
    def blind(p,q,height,drop,tied=True):
        a,b=V((*p,height)),V((*q,height))
        r=(b-a).normalized()
        m.rod('Timber',a-r*.117,b+r*.117,.043,10)
        count=round(drop/.046)
        for i in range(1,count+1):
            s=mid(a,b,0)-Z*(i*.046)
            e=mid(a,b,1)-Z*(i*.046+.06*i/count)
            m.rod('ReedOil' if i%5 else 'Bamboo',s,e,.0189,5)
        m.rod('Sedge',s,e,.079 if tied else .035,11)
        for h in (.081,.92):
            c=mid(s,e,h)
            m.rod('Cord',mid(a,b,h),c,.017,5)
            if tied:
                for length in (-.01,.01):m.ring('Straw',c+r*length,.083,.009,11,r)
                m.pipe('Cord',[c,c-Z*.082+r*.011,c-Z*.183-r*.026],.013,6)
    m.part='Screens'
    for p,q,d in [((-28.152,F+.024),(-26.601,F+.024),.479),((-26.239,F),(-24.732,F),.372),
                     ((-24.377,F),(-22.025,F),.378),((-21.663,F),(-19.966,F),.279),
                     ((-26.288,B),(-24.807,B),.644),((-24.338,B),(-22.038,B),.539)]:
        blind(p,q,6.58,d)
    blind((E-.079,10.357),(E-.079,12.118),6.582,.433)
    blind((-24.323,B+.118),(-22.001,B+.118),3.043,.455)
    m.part='Short curtains'
    for i in range(4):
        curtain(m,'Woad',(-26.21+i*.466,F-.224,2.912),.455,.522,.017,.025,-pi/2,False,14,.024)
    m.rod('Oak',(-26.546,F-.224,2.931),(-24.352,F-.224,2.931),.034)
    for x in (-26.426,-24.534):m.beam('Timber',(x,F+.052,2.943),(x,F-.44,2.943),.059)
    curtain(m,'Madder',(-23.196,F-.294,6.646),2.932,.317,.117,.046,-pi/2,True,45,.085)
    curtain(m,'Hemp',(E+.223,8.516,6.58),2.94,.287,.214,.039,0,False,31,.064)
    m.part='Door tassels'
    for x in (-26.572,-23.813,-20.16):
        m.beam('Timber',(x,F,5.992),(x,5.384,5.992),.078)
        hang_chain(m,x,5.447,5.983,3,.762,'Lamp')
    for x,y,z,k,t in [(-26.722,6.061,2.771,.748,3.552),(-24.255,6.074,2.812,.731,3.55),
                       (-26.928,13.809,3.012,.68,3.579),(-21.577,13.991,2.859,.796,3.59),
                       (-20.077,10.404,2.803,.715,3.562),(-23.666,8.267,2.911,.783,3.565),
                       (-22.112,13.871,6.214,.683,6.966),(-26.851,12.982,6.197,.717,6.956),
                       (-24.143,10.953,6.041,.772,6.966)]:
        lamp(m,x,y,z,k,'Lamp' if y<7 else 'Paper',y<7,(t-z)/k-.39)
    m.part='Low partition'
    for y in (8.067,):
        # Shadow rail marks the packing area inside the public counter.
        for h,k in [(2.86,'Timber'),(3.372,'Timber')]:
            m.beam(k,(-24.534,y,h),(-22.519,y,h),.132,.11)
        fret(m,(-24.527,y,0),(-22.535,y,0),2.912,.421,4,.043)
    return pivot(m)
def author():
    yield deck()
    yield joinery()
    yield topping()
    yield awnings()
