"""Fit the waterside bays, roofs, boats and visitors to the new channel.
One walkable slab per storey, one sloping proxy per flight, no physics
bodies on the decorative slats, silk, trays or hanging nets."""
import camber_plan as c
from camber_plan import RIM,ROOM,BOARD,WHARF,TIER,A,STAIRX as STAX,STAIRWIDTH,LAND,TOE
from bow_quay import along,x_at
from math import atan2,degrees,dist
from random import Random

def beam(w,a,b,deep,h,name='WakeRail',view=False):
    p=tuple((u+v)*.5 for u,v in zip(a,b))
    w.solid(p,(dist(a,b),deep,h),degrees(atan2(b[1]-a[1],b[0]-a[0])),view=view,name=name)
def glass(w):
    (a,b),(u,v)=c.walk()
    mid=tuple((x+y)*.5 for x,y in zip(a,v))
    w.bay('WakeLink',mid,r=111)
    # Eight thin slices match the splay of both bearings at the joint.
    for i in range(8):
        step=(i+.5)/8.
        p,q=[(x[0]+step*(y[0]-x[0]),x[1]+step*(y[1]-x[1]),x[2]-.089)for x,y in [(a,b),(u,v)]]
        beam(w,p,q,.702,.178,'WakeLink',True)
    for p,q in [(a,b),(u,v)]:
        w.lamp(((p[0]+q[0])*.5,(p[1]+q[1])*.5,p[2]+1.985),(1.,.482,.176),96.,4.182)
        beam(w,(*p[:2],p[2]+.46),(*q[:2],q[2]+.46),.159,.973)

def lodging(w,h):
    site=h.pt
    yaw=h.yaw
    def box(x,t,z,d,l,height,key='Frame',cam=False):
        w.solid(site(x,t,z+height*.5),(d,l,height),yaw,view=cam,name='Wake'+key)
    def art(key,x,t,z,k=0.,a=0.,r=118,scale=1.,shadow=True):
        w.bay(key,site(x,t,z),yaw+a,(scale,)*3,k,r,shadow)
    w.lanterns(site(-5.291,.621,1.37+1.167*h.floors),1779.,9.104,(1.,.332,.139))
    art('WakePiles',0.,0.,WHARF,r=135)
    for t in (-2.728,.0,2.728):
        for x in (-3.112,-1.266):
            box(x,t,-3.018,.346,.346,3.081,'Pile')
    for i in range(h.floors):
        z=WHARF+TIER*i
        pierced=i==1 and h.stair
        link=h.link() and i==1
        if i==0:style='Workshop' if h.kind in ['Shell','Reel','Glass'] else 'Festival'
        elif pierced:style='Pierced'
        elif i==2 or h.kind=='Reel':style='Cornice'
        else:style='Eaves'
        art('Wake'+style,0.,0.,z,r=161)
        box((RIM+BOARD)*.5,0.,z-.199,BOARD-RIM,2*A,.199,'Floor',True)
        box(RIM+.134,0.,z,.134,5.622,.875,'Rail')
        if i:
            art('WakeSide',ROOM[1],0.,z,r=89,scale=1.196)
            box(ROOM[1],0.,z,.111,2.266,1.02,'Rail')
        else:
            art('WakeSign'+h.kind,0.,0.,z,r=78)
            art('WakeStock'+h.kind,0.,0.,z+.759,r=47,shadow=False)
            if h.kind=='Reel':art('WakeCatch',-.076,-2.123,z+.761,a=90.,scale=.647,r=43)
            if h.kind=='Tide':art('InkFlask',.956,-2.235,z+.76,.272,-136.,r=32)
        for s in (-1.,1.):
            t=(A-.123)*s
            box(.228,t,z,2.991,.142,3.524,'Wall',True)
            for x in (-3.093,ROOM[0],ROOM[1]):
                box(x,t,z,.25,.25,TIER,'Post')
            for x in ROOM:
                box(x,s*1.163,z,.187,.187,TIER,'Post')
                if pierced and s==h.stair and x>0:continue
                if pierced and s!=h.stair and x>0:art('WakeShutter',x,s*1.958,z,r=92)
                solid=i>0 or x>0. and style=='Festival'
                box(x,s*1.974,z,.184 if solid else .416,1.604,3.436 if solid else .744,'Sill',solid)
            if not i:
                box(.143,s*2.39,z,2.217,.701,.76,'Goods')
                if h.kind=='Shell':
                    art('ShrimpTray' if s>0 else 'RiverBream',.123,s*2.365,z+.761,.099 if s>0 else .173,90.,r=39)
            else:
                art('RedStand' if s>0 else 'LotusBasin',-.42,s*2.051,z,1.12,47.*i,r=41)
                box(-.42,s*2.051,z,.431,.431,.763,'Flower')
            if link and s==h.stair:continue
            if pierced:art('WakeSide',c.LINK,t,z,a=90.,r=119)
            box(c.LINK,t,z,1.973,.124,.86,'Rail')
        w.lamp(site(.2,.25,z+2.414),(1.,.527,.231),258.,4.967)
        w.lamp(site(-3.422,1.341,z+1.922),(1.,.257,.082),132.,4.218)
        if i==0:w.lamp(site(2.117,-1.84,z+2.182),(1.,.33,.138),139.,4.12)
    if h.stair:
        s=h.stair
        z=WHARF+TIER
        art('WakeLadder' if s>0 else 'WakeDown',0.,0.,.0,r=132)
        w.slope(site(STAX,TOE*s),site(STAX,LAND*s,z),STAIRWIDTH,.247,'WakeStep',True)
        for k in [-1,1]:
            x=STAX+STAIRWIDTH*.478*k
            w.slope(site(x,TOE*s,.958),site(x,LAND*s,z+.958),.147,.816,'WakeBanister',False)
        box((BOARD+STAX+.87)*.5,(A+LAND)*s*.5,z-.173,STAX+.87-BOARD+.079,A-LAND+.049,.173,'Porch',True)
        box(STAX+.782,(A+LAND)*s*.5,z,.136,A-LAND,.911,'Rail')
        box((BOARD+STAX+.782)*.5,(A-.062)*s,z,STAX+.782-BOARD,.136,.911,'Rail')
    roof=h.top()
    pos=site(-.734,0.,WHARF+h.floors*TIER)
    w.bay(roof,pos,yaw,r=205)
    w.row('lid',roof+'Walk',pos,yaw,(1.,)*3)
    if h.kind=='Reel':art('HerringNet',-2.181,-2.393,WHARF,a=90.,r=45,scale=.462)

PEGS=[c.House(1,-140.129,'Skiff',0),c.House(1,-132.814,'Teal',0),
      c.House(-1,-110.989,'Yarn',0),c.House(-1,-96.459,'Hemp',0)]
def docks(w):
    for k,h in enumerate(PEGS):
        p=h.pt
        w.bay('WakeSlip',p(0,0),h.yaw,r=117)
        w.solid(p(-1.1,0.,.055),(4.827,5.062,.18),h.yaw,view=True,name='WakePier')
        for j,s in enumerate((-1.,1.)):
            t=1.796*s
            w.solid(p(-2.685,t,.467),(1.296,.913,.705),h.yaw,name='WakeBarrel')
            if not j and k==0 or k in (1,2) and j:
                # A box, not a bare mesh, supports the fishing bird's feet.
                w.bay('ReedCrow',p(-2.672,t,.815),h.yaw+163.+k*39.,h=.813-.037*k,r=52)
            else:w.bay('FishBaskets',p(-2.721,t,.819),h.yaw+69.*k,h=.553,r=61)
        if k%2:
            w.bay('HerringNet',p(-1.727,1.981,.144),h.yaw+90.,scale=(.731,)*3,r=49)
        w.bay('StoneFirefly',p(.832,2.032,.144),h.yaw,h=1.122,r=68)
        w.lamp(p(.841,2.04,1.112),(1.,.391,.176),170.,4.278)
    # The passing cargo craft use the middle of the river. These launches
    # are made fast outside their turning envelope, off the swimming exits.
    for name,x,y,z,a,h in [('Houseboat',9.858,-150.018,-2.138,88.,3.577),
                           ('SternFerry',-12.432,-123.324,-2.063,-89.,2.818),
                           ('SternFerry',4.124,-113.041,-2.048,74.,1.966)]:
        w.bay(name,(x,y,z),a,h=h,r=148)
        cabin=name=='Houseboat'
        length=h*(2.51 if cabin else 2.086)
        beam=h*(.593 if cabin else .68)
        w.solid((x,y,-1.927),(length,beam,.838),a,name='WakeWaterline')
        if cabin:
            w.solid((x,y,z+1.348),(6.245,1.978,2.212),a,view=True,name='WakeCabin')
            for s in [-1.,1.]:w.lamp((x-1.196*s,y-.92,-.587),(1.,.331,.125),148.,4.85)
    # Occasional low stone guards at bends. Leave the main landing clear.
    for s,y in [(-1,-132.29),(1,-98.304),(1,-136.449),(1,-108.322)]:
        x=x_at(s,y)+s*.189
        a=along(s,y)+90.
        if y in [-98.304,-136.449,-132.29]:
            w.bay('WharfParapet',(x,y,.031),a,r=67)
            w.solid((x,y,.291),(2.438,.157,.557),a,name='WakeRail')
        else:
            w.bay('StoneFirefly',(x,y,.037),a,h=1.228,r=68)
            w.lamp((x,y,.883),(1.,.433,.157),119.,3.527)
    rng=Random(110182)
    for s,y in [(-1,-165.481),(-1,-142.24),(1,-143.726),(-1,-131.641),(1,-130.986),
                (-1,-114.862),(1,-106.694),(1,-97.616),(-1,-100.153),(1,-94.811)]:
        for j in range(4):
            t=y+rng.uniform(-.727,.747)
            w.bay('ReedShelf',(x_at(s,t)-s*rng.uniform(.26,1.01),t,-1.926),
                rng.uniform(3.,184.),h=rng.uniform(.64,1.144),r=48,shadow=False)
def author(w):
    w.enter(0)
    w.rows.append('# Wake')
    for key,_,pivot in c.strips():w.bay(key,pivot,r=83)
    for h in c.HOUSES:lodging(w,h)
    glass(w)
    docks(w)

def vendors(b):
    from wine_lane import Y
    for i,h in enumerate(c.HOUSES):
        for j,v in enumerate([-1.,1.]):
            x,y,z=h.pt(.116,v*1.351,WHARF)
            b.folk(x,y-Y,z,h.yaw-v*67.,['Merchant','Matron','Musician','Hostess','Runner','Hauler','Potter'][(i+3*j)%7],
                   'Market' if j else 'Listen',.955 if i==1 else 1.)
        if h.floors>1:
            x,y,z=h.pt(-2.527,(-1. if i%2 else 1.)*1.35,WHARF+TIER)
            b.folk(x,y-Y,z,h.yaw+183.,'InkMaster' if i==1 else 'Embroiderer' if i%2 else 'SilkDyer','Listen',.965)
    for i,h in enumerate(PEGS):
        x,y,z=h.pt(-1.441,-.871,.145)
        b.folk(x,y-Y,z,h.yaw+189.,['Fisher','Woodworker','Hauler','Baker'][i],'Market')
