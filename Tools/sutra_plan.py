"""Three seven-storey pagodas. Metres, ground at zero.
Each has an unbroken route from the city-side lane to its upper gallery.
The smooth walking surfaces and the visible treads use the same stair data.
"""
from tower_forms import PREFIX, SIDES, radius
from math import cos,sin,radians,hypot,tan,pi,atan2,degrees
# Local +X looks from the entrance out towards the ward.
# Origin, bearing, distance to ward wall, cross-street offset.
COURTS=(
    (-37.11,-121.73,90.,32.73,0.),
    (104.653,103.783,-90.,21.783,-.97),
    (-153.36,-8.966,0.,80.36,-4.76),
)
TOWER_NAMES=('Moon','Reed','Cloud')
PLINTH=2.68
RUN_IN=8.85
RUN_OUT=15.46
SPAN=2.68
HALF=1.08
IN=SPAN-HALF
OUT=SPAN+HALF
LIFT=5.20
STORIES=7
LOFT=PLINTH+LIFT*(STORIES-1)
OUTER=6.23
GARDEN=12.47
BACK=-14.61
# Only visible in the traversal pass. All ramps remain collidable in both.
DRAFT=False

def angle(a):return cos(radians(a)),sin(radians(a))
def convert(site,u,v,z=0):
    x,y,yaw,*_=site;c,s=angle(yaw)
    return (x+u*c-v*s,y+u*s+v*c,z)
def from_city(site,p):
    x,y,yaw,*_=site;c,s=angle(yaw)
    return (p[0]-x)*c+(p[1]-y)*s,-(p[0]-x)*s+(p[1]-y)*c

def quarter(i,u,v):
    a,b=angle(-90*i)
    return u*a-v*b,u*b+v*a
def flights():
    for i in range((STORIES-1)*4):
        yield i,quarter(i,-SPAN,-IN),quarter(i,-SPAN,IN),PLINTH+i*LIFT/4.,PLINTH+(i+1)*LIFT/4.
def reveal(t,site):
    # Cut one 5.84m gate. Keep the remaining wall geometry and tiled coping.
    x,y,yaw,length,offset=site
    ix=0 if yaw else 1
    gate=convert(site,length,offset)
    for b in list(t.boxes):
        if b['name']!=('Limit_Lane' if yaw else 'Limit_Yard') or abs(b['p'][1-ix]-gate[1-ix])>.02:continue
        center=b['p'][ix];r=b['size'][ix]*.5
        if abs(center-gate[ix])>=r:continue
        t.boxes.remove(b)
        for start,end in [(center-r,gate[ix]-2.92),(gate[ix]+2.92,center+r)]:
            q=[*b['p']];q[ix]=(start+end)/2
            d=[*b['size']];d[ix]=end-start
            t.box(b['name'],tuple(q),tuple(d),b['mat'])
        return
    raise ValueError(('No courtyard wall',site))
def sides(n,sign,length):
    from precincts import PASSAGES
    if n in PASSAGES and PASSAGES[n][0]==sign:
        u=PASSAGES[n][1]
        return ((BACK,u-3.08),(u+3.08,length))
    return ((BACK,length),)
def blockout(t):
    for n,site in enumerate(COURTS):
        reveal(t,site)
        x,y,yaw,length,offset=site
        p=lambda u,v,z=0:convert(site,u,v,z)
        def box(label,u,v,z,w,d,h,mat='Timber',a=0,show=DRAFT):
            t.box('Sutra_'+label,p(u,v,z),(w,d,h),mat,yaw+a,dress=show)
        # Return walls have their own roofs and a moulded plaster base.
        wall=length-BACK
        for sign in (-1,1):
            for a,b in sides(n,sign,length):
                box('Court',(a+b)*.5,sign*GARDEN,1.506,b-a,.42,3.012,'Lime',show=True)
        box('Court',BACK,0,1.506,.42,2.*GARDEN-.42,3.012,'Lime',show=True)
        box('Gate',length,offset,4.295,1.75,6.374,1.22,'Vermilion')
        for sign in (-1,1):
            box('Jamb',length,offset+sign*2.683,1.89,1.254,.46,3.78,'Timber')
        tower(t,site)

def tower(t,site,base=0.):
    x,y,yaw,length,offset=site
    p=lambda u,v,z=0:convert(site,u,v,z+base)
    def box(label,u,v,z,w,d,h,mat='Timber',a=0,show=DRAFT):
        t.box('Sutra_'+label,p(u,v,z),(w,d,h),mat,yaw+a,dress=show)
    def ramp(label,a,b,z0,z1,w,d=.22,mat='Deck'):
        t.ramp('Sutra_'+label,p(*a)[:2],p(*b)[:2],z0+base,z1+base,w,d,mat,dress=DRAFT)
    def side(label,i,r,h,z,w,d,mat='Timber'):
        a=i*45;c,s=angle(a)
        box(label,c*r,s*r,z,d,w,h,mat,a)
    # Octagonal plinth. Short facet boxes meet a central square.
    box('Dais',0,0,PLINTH*.5,8.,8.,PLINTH,'Stone')
    for i in range(8):
        side('Dais',i,5.95,PLINTH,PLINTH*.5,2.*RUN_IN*tan(pi/8.),(RUN_IN-5.95)*2.,'Stone')
    ramp('Steps',(RUN_OUT,0),(RUN_IN,0),.002,PLINTH,4.26,.6,'Stone')
    for sign in (-1,1):
        ramp('Handrail',(RUN_OUT,sign*2.09),(RUN_IN,sign*2.09),.773,PLINTH+.773,.235,.866,'Stone')
    if not DRAFT:
        for k in range(1,8):
            side('OuterRail',k,8.61,.972,PLINTH+.486,7.124,.165,'Stone')
        for sign in (-1,1):
            box('OuterRail',8.61,sign*2.839,PLINTH+.486,.165,1.402,.972,'Stone')
            for x,y,z in ((15.842,2.965*sign,0.),(7.414,2.431*sign,PLINTH)):
                box('Lantern',x,y,z+1.061,.55,.55,2.12,'Stone')
    # Match the screen and the masonry. The last return is the same width
    # under each shape, including the six-sided pilgrim tower.
    style=COURTS.index(site) if site in COURTS else 3
    count=SIDES[style]
    # The jewel box at ground level is independent of the stairs.
    box('Reliquary',0,0,PLINTH+1.89,2.51,2.51,3.78,'Vermilion')
    for j in range(6):
        # Narrow upper storeys still clear the diagonal of every landing.
        rad=radius(style,j)
        z=PLINTH+j*LIFT
        for k in range(count):
            a=k*360./count;w=2.*rad*tan(pi/count)
            if j==0 and k==0:
                for sign in (-1.,1.):
                    box('Door',rad,sign*(w+3.68)*.25,z+LIFT*.5,.46,(w-3.68)*.5,LIFT,'Vermilion')
                box('Lintel',rad,0,z+(LIFT+3.48)*.5,.46,3.68,LIFT-3.48,'Lime')
            else:
                c,d=angle(a)
                box('Wall',c*rad,d*rad,z+LIFT*.5,.396,w+.156,LIFT,'Brick',a)
    for j,a,b,z0,z1 in flights():
        # Positive lateral offset is into the central void.
        ramp('Stair',a,b,z0,z1,2*HALF)
        for sign in (-1,1):
            u=-SPAN+sign*(HALF-.071)
            ramp('Balustrade',quarter(j,u,-IN),quarter(j,u,IN),z0+.948,z1+.948,.142,1.011)
        u,v=quarter(j,-SPAN,-SPAN)
        box('Landing',u,v,z0-.123,2*HALF+.002,2*HALF+.002,.246,'Deck')
        for k in (j,j-1):
            u,v=quarter(k,-OUT+.071,-SPAN if k==j else SPAN)
            box('Rail',u,v,z0+.467,.142,2*HALF,.934,'Timber',-90*k)
    # The slot turns with the final two flights. One flight alone leaves
    # only 1.30m between the last landing and the crown, before board depth.
    box('Landing',-HALF,HALF,LOFT-.123,2*SPAN,2*SPAN,.246,'Deck')
    box('Landing',SPAN,SPAN,LOFT-.123,2*HALF,2*HALF,.246,'Deck')
    box('Landing',-SPAN,-SPAN,LOFT-.123,2*HALF,2*HALF,.246,'Deck')
    for k in range(8):
        r0=OUT if k%2==0 else 4.39
        side('Gallery',k,(r0+OUTER)*.5,.246,LOFT-.123,2.*OUTER*tan(pi/8),OUTER-r0,'Deck')
        if not DRAFT:
            a=k*45.
            c,s=angle(a)
            r=5.295
            y=-r*tan(pi/8.)
            box('RoofPost',r*c-y*s,r*s+y*c,LOFT+1.718,.338,.338,3.436,'Timber',a)
        side('GalleryRail',k,OUTER-.09,.962,LOFT+.481,2.*OUTER*tan(pi/8),.173,'Vermilion')
    # Slot guards lie on the upper side of the cut, clear of stair headroom.
    box('Well',0,-IN+.061,LOFT+.436,2.*IN,.122,.872)
    box('Well',IN-.061,0,LOFT+.436,.122,2.*IN,.872)
    box('Well',SPAN,IN+.061,LOFT+.436,2.*HALF,.122,.872)
    box('Well',OUT+.061,-HALF,LOFT+.436,.122,2.*SPAN,.872)
    box('Well',HALF,-OUT-.061,LOFT+.436,2.*SPAN,.122,.872)
    if not DRAFT:
        for k in range(8):
            side('Beam',k,5.445,.57,LOFT+4.032,5.284,1.82,'Tile')
    box('BellStand',0,.57,LOFT+1.47,2.35,1.2,2.94,'Vermilion')
    box('Roof',0,0,LOFT+4.04,9.5,9.5,.58,'Tile')

def reserved(site,key,p):
    u,v=from_city(site,p);length,offset=site[3:]
    if key in ('Cypress','SpringGrove','Grove0','Grove1'):
        r=17.6 if key.startswith('Grove') else 9.7
        return BACK-r<u<length-1 and abs(v)<GARDEN+r
    if key in ('Thicket','Willow0','Willow1'):return length-4<u<length+4 and abs(v-offset)<5.2
    if key in ('StoreCourt','Brewery','Weavers','GuildCourt','ScreenCourt','FarGable','Courtyard'):
        if u<length:return BACK-6.2<u and abs(v)<GARDEN+6.41
        return u<length+12 and abs(v-offset)<4.25
    return False
def place(s):
    s.things[:]=[o for o in s.things if o['mesh']!='SutraHall' and not any(reserved(site,o['mesh'],o['p']) for site in COURTS)]
    s.solids[:]=[o for o in s.solids if not any(reserved(site,o['name'],o['p']) for site in COURTS)]
    for n,site in enumerate(COURTS):
        for i in range(7):
            s.glow(convert(site,0,0,PLINTH+i*LIFT+3.4),1040,7.,2660)
        if not DRAFT:decorate(s,n,site)

def decorate(s,n,site):
    _,_,yaw,length,offset=site
    group='Pilgrimage/'+TOWER_NAMES[n]
    def p(u,v,z=0):return convert(site,u,v,z)
    def put(key,u,v,z=0,a=0,scale=1,limit=0):
        s.put(key,p(u,v,z),yaw+a,scale,group,limit)
    def cope(u,v,width,a):
        count=round(width/2.82)
        c,d=angle(a)
        for j in range(count):
            t=width*((j+.5)/count-.5)
            put('Coping',u-t*d,v+t*c,3.012,a,(.898,width/count/2.82,1.),105)
    put('SutraBase',0,0)
    put(PREFIX[n]+'Relic',0,0,PLINTH,limit=55)
    put(PREFIX[n]+'Crown',0,0,LOFT)
    put('SutraGate',length,offset)
    cope(BACK,0,2*GARDEN+.287,0)
    for sign in (-1,1):
        for u,v in sides(n,sign,length):
            cope((u+v)*.5,sign*GARDEN,v-u+.15,90)
        s.glow(p(7.821,sign*1.719,PLINTH+2.443),1143,5.45,2345)
        s.glow(p(15.842,sign*2.965,1.507),754,4.276,3040)
        s.glow(p(length+.368,offset+2.037*sign,3.11),812,6.39,2154)
        s.glow(p(3.66,sign*2.079,LOFT+2.076),915,5.01,2861)
        s.glow(p(-3.56,sign*2.691,LOFT+2.143),655,5.12,2429)
    for j in range(STORIES-1):
        z=PLINTH+j*LIFT
        put('SutraTurn',0,0,z,limit=64)
        put(PREFIX[n]+'Ring'+str(j),0,0,z)
        for i in range(4):
            a,b=quarter(i,-1.395,-1.395)
            s.glow(p(a,b,z+i*LIFT/4.+2.248),1032,4.465,2267+285*(j%2))
    s.glow(p(1.376,.134,PLINTH+1.968),769,5.211,2298)
    for i in range(4):
        a,b=quarter(i,-10.224,-6.51)
        put('Willow'+str((n+i)%2),a,b,.022,i*103+23,.728+.129*(i%2),93)
        s.block('Sutra_Willow',p(a,b,1.758),(.52,.52,3.516))
        put('Thicket',a-1.273,b+.755,-.015,i*66,.792,69)
    # Light pools mark the path between the displaced west gate and the steps.
    count=max(1,round((length-16.)/10.82))
    for i in range(count):
        t=(i+.5)/count
        x=16.+(length-16.)*t
        y=t*offset
        for sign in (-1.,1.):
            edge=sign*(10.316-.91*sin(1.764*i+sign))
            v=y+.586*sign+3.72*sign
            put('SutraLamp',x,v)
            s.block('Sutra_Lamp',p(x,v,1.022),(.51,.51,2.044))
            s.glow(p(x,v,1.477),769,4.466,2637)
            # Gardens reach the gate on both sides but never cross the route.
            v=edge if abs(v-edge)>2.4 else edge-.071*sign
            key=(n+i+(1 if sign>0 else 0))%2
            put('Willow'+str(key),x-.56,v,.013,144*i+83*sign,.673+.179*key,99)
            s.block('Sutra_Willow',p(x-.56,v,1.731),(.55,.55,3.462))
            for repeat in (-1.,1.):
                put('Thicket',x+repeat*1.781,v+sign*repeat*.84,-.024,91*i+84*sign*repeat,.916,73)
