"""The well behind the stupa. The serpentine approach has no level cut."""
from underway import WELL
from quarter_plan import polar
from math import sin,cos
import random
W=-171.70
L=-17.51
N=-202.55
A=-10.42
B=-21.66
BED=-24.92
NOOK=-20.61
paths=[
    ((W,4.25,0.),(W,-14.79,A),54,5.44),
    ((-174.42,L,A),(-199.50,L,B),60,5.44),
    ((N,-14.35,B),(N,-6.35,BED),18,6.10)]
def approach(w):
    w.enter(2)
    w.bay('DuskWall',(W,8.38,.026),-90,r=51)
    w.solid((W,8.31,1.611), (5.763,.357,3.246),view=True)
    w.solid((W,7.861,.393),(3.161,.582,.821))
    w.lamp((W,7.366,1.526),(1.,.213,.054),142.,4.416)
    w.bay('DuskSteps',(W,0,0),r=99)
    w.bay('DuskChute',(W,0,0),r=99)
    w.bay('DuskBorrow',(W,2.02,-1.081),90,r=74)
    for s in [-1,1]:
        x=W+1.828*s
        w.solid((x,2.02,.824),(.476,.478,4.16),view=True)
        w.bay('DawnLight',(x,2.934,1.075),90,h=1.166,r=46)
        w.lamp((x,2.629,1.687),(1.,.245,.058),39,3.114)
        w.bay('RushFox' if s==1 else 'PitchOwl',(x,1.504,.978),-90,h=.411,r=32)
    # Leave the top half of the first flight open to the air.
    w.floor(-174.45,-168.97,-20.34,-9.91,.189,.43)
    w.slope((-174.27,L,-4.017),(-201.31,L,-11.865),6.006,.602)
    w.floor(-205.62,-199.5,-20.18,-6.31,-11.76,.596)
    for i in range(7):
        x=-175.739-i*3.754
        z=A-(x+174.42)*((B-A)/25.08)
        h=5.04+.463*i
        c=(1.,.176,.043) if i%3 else (.092,.857,1.)
        y=L+1.405*(-1 if i%2 else 1)
        w.bay('DawnLight',(x,y,z+h-2.325),0,h=1.843,r=58)
        w.lamp((x,y,z+h-1.46),c,300+63*i,6.041+.52*i)
        w.bay('SnowCat' if i%2 else 'LotusLark',(x+.128,L+(2.396 if i%2 else -2.396),z+1.376),0,h=.461,r=45)
    w.solid((W,-10.112,.67),(5.38,.18,1.02))
    w.lamp((W,-12.06,-5.379),(.111,.831,1.),1454.,9.31)
    w.lamp((W-1.47,L+.92,A+2.66),(1.,.222,.079),263.,6.36)
    w.lamp((N,L+1.41,B+4.22),(.117,.851,1.),1364.,9.61)
    w.lamp((N+2.,-8.47,BED+2.42),(1.,.247,.072),377.,6.81)
    for start,end,n,d in paths:w.slope(start,end,d)
    w.floor(-174.42,-168.98,-20.23,-14.79,A)
    w.floor(-205.60,-199.50,-20.23,-14.35,B)
    # Continuous side lining, tall enough to protect the ledge where the
    # domestic courtyard wall runs beside the first three flights.
    w.floor(-175.02,-174.38,-14.79,4.25,1.46,13.2)
    w.floor(-169.03,-168.50,-20.50,4.25,1.46,13.2)
    w.floor(-174.42,-168.98,-20.60,-20.17,1.46,13.2)
    for u in [-20.41,-14.61]:w.floor(-199.50,-174.22,u-.19,u+.19,-2.6,21.0)
    w.floor(-206.02,-174.35,-20.65,-20.19,-3.4,21.)
    w.floor(-206.02,-205.55,-20.22,-6.35,-10.2,15.6)
    w.floor(-199.55,-199.16,-14.79,-6.35,-10.2,15.6)
    w.floor(-174.38,-169.02,1.87,2.035,5.45,8.,False,'MaskToll')
def terraces(w):
    w.enter(1)
    # Spice court on the east bank and the covered pavement along the west.
    w.floor(-216.35,-196.3,-6.35,63.15,BED)
    w.floor(-239.4,-222.65,-10.15,63.15,BED)
    for s,t in [(-10.15,-9.90),(62.88,63.15)]:
        w.floor(-257.1,-216.32 if s<0 else -196.3,s,t,-14.4,12.2)
    for s,t in [(-257.1,-256.81),(-196.59,-196.3)]:
        w.floor(s,t,-9.9,62.88,-14.4,12.2)
    for s,t in [(-216.35,-205.6),(-199.5,-196.3)]:
        w.floor(s,t,-6.66,-6.30,-14.4,12.2)
    for centre in (4.,24.45,49.):
        w.slope((-213.1,centre,BED),(-218.65,centre,BED+1.68),4.01)
        w.floor(-220.35,-218.65,centre-2.005,centre+2.005,BED+1.68)
        w.slope((-220.35,centre,BED+1.68),(-225.9,centre,BED),4.01)
    for x in (-216.23,-222.77):
        for a,b in [(-9.95,2.),(6.,22.45),(26.45,47.),(51.,63.)]:w.floor(x-.12,x+.12,a,b,BED+.95,1.4,False)
    # Drop the extra .42m so that an ascending capsule never catches on
    # the vertical edge of the upper slab. West stairs end at the same height.
    for centre in (4.,49.):
        w.slope((-230.32,centre,BED),(-239.4,centre,NOOK),4.93)
    for a,b in [(-9.95,1.55),(6.45,46.55),(51.45,62.89)]:w.floor(-240.,-239.4,a,b,NOOK+1.04,6.)
    w.floor(-257.1,-239.4,-9.93,62.9,NOOK,4.73)
    for cx in (4.,24.45,49.):
        for s in [-1,1]:
            y=cx+s*1.99
            w.slope((-214.42,y,BED+1.31),(-218.65,y,BED+2.64),.14,1.19,view=False)
            w.floor(-220.35,-218.65,y-.07,y+.07,BED+2.64,1.12,False)
            w.slope((-220.35,y,BED+2.64),(-224.58,y,BED+1.31),.14,1.19,view=False)
def ward(w):
    r=random.Random('Wax on the mirror')
    u=r.uniform
    # Grid modules are fitted to the bank edges. Only the exposed sides
    # carry a dressed fascia, no duplicate walls inside the floor.
    for x0,x1,y0,y1,z in [(-216.35,-196.3,-6.35,63.15,BED),(-239.4,-222.65,-10.15,63.15,BED),(-257.1,-239.4,-10.15,63.15,NOOK)]:
        nx=round((x1-x0)/6.)
        ny=round((y1-y0)/6.)
        dx=(x1-x0)/nx
        dy=(y1-y0)/ny
        for i in range(nx):
            for j in range(ny):
                w.bay('DuskFlag'+str(r.randrange(2)),(x0+dx*(i+.5),y0+dy*(j+.5),z),r.choice([0,180]),(dx/6.,dy/6.,1.),r=97,shadow=False)
    w.bay('DuskCanal',(-219.50,26.46,BED-.668),r=113,shadow=False)
    w.bay('DuskDrift',(-224.49,23.15,BED),r=113,shadow=False)
    w.bay('DuskRift',(-225.,26.,-12.5),r=113,shadow=False)
    # From here the rising tier appears against the central cleft.
    for i in range(66):
        x=u(-252.4,-198.5)
        y=u(-6.8,60.87)
        if -223.4<x<-216.2:continue
        if x>-206 and y<-4:continue
        a=u(.54,1.71)
        b=u(.55,.89 if x<-238. or x>-209. or abs(y-4.)<6.5 else 1.34)
        w.bay('DuskLode'+str(i%3),(x,y,-12.75),u(-180,180),(a,a,b),r=81,shadow=False)
    # Broken limestone under the perimeter ledge. Keep the opening above
    # the water clear and the navigable width between counters intact.
    for i in range(21):
        x=[-201.68,-206.1,-233.3,-244.1,-246.6][i%5]+u(-2.293,2.293)
        y=u(-5.47,60.29)
        h=u(1.349,3.729 if -239.4<x<-202.74 else 2.037)
        w.bay('CaveTooth',(x,y,-12.097-h),u(-180,180),(1.,1.431,1.11),h=h,r=75,shadow=False)
    for i,(x,y,h) in enumerate([(-210.231,-5.843,6.99),(-215.3,-6.14,4.19),
                 (-228.26,-9.71,7.11),(-226.77,-9.21,4.943),(-236.646,-9.91,8.42),
                 (-221.346,62.86,5.643),(-233.63,62.87,7.171),
                 (-240.31,62.83,4.81),(-213.87,62.76,3.71),(-201.37,62.688,6.41)]):
        z=NOOK if x<-239.4 else BED
        w.bay('WetCrag',(x,y,z-.76),u(-18,18)+(-90 if y>0 else 90),(.654,1.,1.),h=h,r=77)
        w.solid((x,y,z+.5*h-.717),(h*.88,h*.456,h-.168),view=True)
        if i%2:w.lamp((x,y+(1.981 if y<0 else -1.981),z+h*.487),(.203,.885,.988),491,6.44)
    for j,k in enumerate([-2.71,7.54,16.44,25.9,36.97,46.83,55.74]):
        x=-220.16+1.82*sin(k*.243)
        w.lamp((x,k,BED+8.7),(.135,.955,1.),3600.+1360.*sin(j*3.72+.97),14.8)
    for a,b in [(-10.03,1.55),(6.45,46.55),(51.45,62.89)]:
        n=round((b-a)/6.)
        d=(b-a)/n
        for i in range(n):
            y=a+(i+.5)*d
            w.bay('DuskStonework',(-239.42,y,BED),0,(1.,d/6.,1.),r=91)
            if i%2==0:
                w.bay('DuskCord',(-239.1,y,NOOK+.098),0,(.39,d/10.,.41),r=69,shadow=False)
                w.lamp((-238.25,y,NOOK-.826),(1.,.28,.035),166.,5.83)
    for j,cy in enumerate([4.,24.45,49.]):
        w.bay('DuskHouseBridge',(-219.5,cy,BED),0,r=94)
        if j!=1:
            w.bay('DuskHighStair',(-234.86,cy,BED),0,r=84)
            for s in [-1,1]:
                y=cy+s*2.283
                w.slope((-230.573,y,BED+1.15),(-239.485,y,NOOK+1.),.199,1.374,view=False)
                w.slope((-230.51,y,BED+.01),(-239.41,y,NOOK-.09),.223,5.123,view=False)
                w.bay('DuskShrine',(-240.22,cy+s*2.213,NOOK),r=43)
            w.lamp((-237.041,cy+.59,NOOK+1.169),(1.,.357,.088),235.,6.48)
        for s in [-1,1]:
            y=cy+s*1.71
            x=-219.5+s*4.89
            w.bay('DuskShrine',(x,y,BED+.497),r=46)
            w.lamp((x,y,BED+1.45),(1.,.334,.07),63.,3.97)
    # Small, widely-spaced lights float along the canal.
    for i in range(67):
        x=-219.5+u(-2.99,2.99)
        y=u(-7.35,62.)
        if min(abs(y-b) for b in [4.,24.45,49.])<2.:continue
        h=u(.19,.477)
        w.bay('FeastCup',(x,y,BED-.684),u(0,360),h=h,r=58,shadow=False)
        w.bay('DuskShrine',(x,y,BED-.648),0,(h*.25,h*.25,h*.76),r=32,shadow=False)
        if i%8==1:w.lamp((x,y,BED-.243),(1.,.247,.082),27.,2.1)
    for x,ang in [(-216.23,180.),(-222.77,0.)]:
        for a,b in [(-6.36 if x>-219 else -9.94,2.),(6.,22.45),(26.45,47.),(51.,63.)]:
            n=max(1,round((b-a)/5.))
            for i in range(n):
                y=a+(i+.5)*(b-a)/n
                w.bay('DuskParapet',(x,y,BED),ang,(1.,(b-a)/n/5.,1.),r=78)
                if i%2==1:
                    w.bay('DuskShrine',(x,y-.276,BED+.106),r=35)
    # Two lamp chains on either side of the grinning guardian.
    w.bay('DuskFaceGate',(-210.06,4.,BED),r=91)
    w.bay('JanusLintel',(-209.17,4.,BED+4.061),0,scale=(.647,1.,1.),h=4.269,r=91)
    for s in [-1,1]:
        w.solid((-210.06,4.+s*3.467,BED+3.64),(.863,.866,7.37),view=True)
        w.solid((-210.06,4.+s*3.467,BED+.286),(1.136,1.147,.631))
        w.lamp((-208.75,4.+s*2.29,BED+3.177),(1.,.117,.061),417.,6.204)
        w.lamp((-211.9,4.+s*2.83,BED+4.117),(1.,.138,.056),268.,5.635)
        for j in range(3):
            w.bay('DuskShrine',(-209.76+j*.53,4.+s*(4.33+.17*j),BED),32*j,r=49)
    w.lamp((-206.05,3.38,BED+6.587),(.947,.317,.136),599.,7.9)
    w.lamp((-202.63,1.618,BED+4.01),(.128,.642,.849),683.,9.81)

def author(w):
    approach(w)
    terraces(w)
    ward(w)
    import moon_trade
    moon_trade.city(w)
    w.enter(0)
