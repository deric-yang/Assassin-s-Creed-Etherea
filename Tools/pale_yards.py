"""Burial trades behind the market. One survey for circulation, plaster
walls, props, dialogue, balcony cuts and stairs. Walkable elevations in m.
The floor IDs are independent of streaming. Distances use the old quay.
"""
from dataclasses import dataclass
from math import ceil
from shadow_lane import BED,NOOK

WEST,EDGE,EAST=-262.4,-237.4,-192.3
HEAD,END=63.15,139.15
PORTS=((-248.65,-241.20),(-210.0,-203.10))
RISES=(69.03,113.46)
LIFT=NOOK-BED
LOFT=(99.57,103.43)
POOL=(-235.2,-221.48,119.52,135.41)
# Y, X at the centre of the bronze relief, height. The position of
# each opening is measured from CopperChui's imported bounds.
SPOUTS=((131.47,-235.509,1.724),(123.633,-235.62,1.577))
MOUTH=3.128
# The red rope marks the upper landing. Both street entrances stay open.
def lengths(a,b,gaps=()):
    for x,y in sorted(gaps):
        assert a<x<y<b,(a,x,y,b)
        yield a,x
        a=y
    yield a,b

def doors(*centres):
    return tuple((c-r,c+r) for c,r in centres)

@dataclass(frozen=True)
class Room:
    name:str
    plan:tuple   # left, right, near, far
    z:float
    gates:dict
    style:str
    loft:bool=False
    def edges(self):
        x,X,y,Y=self.plan
        # Coordinate, starting axis, end axis. Opening coordinates in world
        # units let both stories meet exactly at the covered crossing.
        for edge,at,a,b in [('W',x,y,Y),('E',X,y,Y),('S',y,x,X),('N',Y,x,X)]:
            yield edge,at,a,b,self.gates.get(edge,())
    def seams(self):
        for key,at,a,b,holes in self.edges():
            for l,r in lengths(a,b,holes):
                yield key,at,l,r
    def base(self,w):
        if self.loft:
            x,X,y,Y=self.plan
            # Leave clearance over the last step.
            w.floor(x,X,y,Y,self.z,.231)
        for key,at,l,r in self.seams():
            draw_wall(w,key,at,l,r,self.z,4.15)
        for key,at,_,_,gaps in self.edges():
            for a,b in gaps:draw_wall(w,key,at,a,b,self.z+3.23,.92)

def draw_wall(w,key,at,l,r,z,t):
    if key in ('W','E'):w.floor(at-.143,at+.143,l,r,z+t,t)
    else:w.floor(l,r,at-.143,at+.143,z+t,t)

# A courtyard separates sale from manufacture at each address. The lofts
# share an elevated gangway, but have separate doorways and storage spaces.
ROOMS=(
    Room('WhiteHall',(-214.,-195.3,75.12,86.68),BED,
         dict(W=doors((81.,1.91)),S=doors((-205.,2.12)),N=doors((-211.73,1.4),(-204.9,1.65),(-197.52,1.32))),'Paper'),
    Room('WhiteStudio',(-214.,-195.3,97.,107.62),BED,
         dict(W=doors((101.5,1.51)),E=doors((102.61,1.28)),S=doors((-204.9,1.79),(-197.52,1.32)),N=doors((-204.9,1.5))),'Paper'),
    Room('WhiteArchive',(-214.,-195.3,97.,107.62),NOOK,
         dict(W=(LOFT,),S=doors((-211.73,1.39))),'Paper',True),
    Room('ClayHall',(-234.25,-221.,75.12,86.68),BED,
         dict(S=doors((-227.6,1.77)),E=doors((81.,1.87)),N=doors((-227.6,1.54),(-223.46,1.12))),'Clay'),
    Room('ClayStudio',(-234.25,-221.,97.,107.62),BED,
         dict(S=doors((-227.6,1.66),(-223.46,1.32)),E=doors((101.5,1.41)),W=doors((100.,1.28)),N=doors((-227.6,1.42))),'Clay'),
    Room('ClayTreasury',(-234.25,-221.,97.,107.62),NOOK,
         dict(E=(LOFT,),W=(LOFT,)),'Clay',True),
    Room('CypressHall',(-259.48,-240.47,75.12,86.68),NOOK,
         dict(S=doors((-249.82,1.89)),E=doors((81.,1.93)),N=doors((-257.,1.25),(-249.82,1.6),(-242.96,1.29))),'Timber'),
    Room('CypressStudio',(-259.48,-240.47,97.,107.62),NOOK,
         dict(S=doors((-257.,1.25),(-249.82,1.6),(-242.96,1.29)),E=doors((101.5,1.63)),W=doors((102.46,1.12)),N=doors((-249.82,1.58))),'Timber'),
    Room('CypressBarn',(-259.48,-240.47,119.1,134.04),NOOK,
         dict(S=doors((-249.82,2.2)),E=doors((126.12,1.65)),W=doors((122.17,1.23)),N=doors((-255.82,1.25))),'Timber'),
    Room('QuietHouse',(-216.93,-195.3,119.1,134.04),BED,
         dict(S=doors((-206.18,2.1)),W=doors((126.12,1.49)),E=doors((125.82,1.32)),N=doors((-211.77,1.08))),'Quiet'),
)

# The backstage alleys and the cave wall have their own contact volumes.
# Leave a continuous sheltered path behind the shoal at the far end.
def ground():
    west,east,south,north=POOL
    yield WEST,EDGE,HEAD,END,NOOK
    yield EDGE,EAST,HEAD,south,BED
    yield EDGE,EAST,north,END,BED
    yield EDGE,west,south,north,BED
    yield east,EAST,south,north,BED

def vault():
    yield (WEST,HEAD),(PORTS[0][0],HEAD)
    yield (PORTS[0][1],HEAD),(PORTS[1][0],HEAD)
    yield (PORTS[1][1],HEAD),(EAST,HEAD)
    yield (EAST,HEAD),(EAST,END)
    yield (EAST,END),(WEST,END)
    yield (WEST,END),(WEST,HEAD)

def crest():
    yield from lengths(HEAD,END,doors(*[(cy,2.44) for cy in RISES])+(LOFT,))

def handrails():
    # Broad cypress stairs begin at the water level. The main rail ends
    # before the landing so a character can turn directly onto the walk.
    for y in RISES:
        for side in (-2.28,2.28):
            yield (EDGE+9.08,y+side,BED),(EDGE,y+side,NOOK)
    for x in (-212.99,-210.47):
        yield (x,87.28,BED),(x,96.86,NOOK)

def platforms():
    for a,b in [(-221.,-214.),(EDGE,-234.25)]:
        yield a,b,*LOFT
    yield -213.1,-210.36,96.86,97.

def bridge_rails():
    for a,b,c,d in platforms():
        if d-c>.2:
            for y in (c+.07,d-.07):yield (a,y,NOOK),(b,y,NOOK)

def contacts(w):
    for a,b,c,d,z in ground():w.floor(a,b,c,d,z,.45)
    w.floor(WEST,-239.4,62.86,HEAD,NOOK,.5)
    for a,b in vault():
        x,y=a;X,Y=b
        # Avoid a hairline gap at the upper gate. None of the contacts
        # extends across either doorway into the original market.
        w.floor(min(x,X)-.12,max(x,X)+.12,min(y,Y)-.12,max(y,Y)+.12,-11.66,15.55)
    for a,b in crest():
        w.floor(EDGE-.37,EDGE,a,b,NOOK+1.03,LIFT+1.39)
    for a,b in doors(*[(cy,2.44) for cy in RISES])+(LOFT,):
        w.floor(EDGE-.46,EDGE,a,b,NOOK-.17,LIFT+.31)
    for y in RISES:
        w.slope((EDGE+9.08,y,BED),(EDGE,y,NOOK),4.9)
    w.slope((-211.73,87.28,BED),(-211.73,96.86,NOOK),2.74)
    for a,b in handrails():
        w.slope((a[0],a[1],a[2]+1.008),(b[0],b[1],b[2]+1.008),.135,1.154,view=False)
        # The underside is closed with a row of boards on each side.
        w.slope(a,b,.168,LIFT+.29,view=False)
    for a,b,c,d in platforms():
        w.floor(a,b,c,d,NOOK,.224)
    for (a,y,z),(b,_,_) in bridge_rails():
        w.floor(a,b,y-.068,y+.068,z+.98,1.02,False)
    for room in ROOMS:room.base(w)
    a,b,c,d=POOL
    for x in (a,b):w.floor(x-.124,x+.124,c,d,BED+.86,1.12,False)
    for y in (c,d):w.floor(a,b,y-.127,y+.127,BED+.86,1.12,False)

TITLES={
    'WhiteHall':'素雪纸扎铺','WhiteStudio':'糊作间','WhiteArchive':'留样阁',
    'ClayHall':'九泉冥器','ClayStudio':'青泥窑','ClayTreasury':'封泥库',
    'CypressHall':'万年棺材铺','CypressStudio':'漆作','CypressBarn':'柏木行',
    'QuietHouse':'寄魂堂'
}
# Leave the kiln and the paper workshop clear to the common upper floor.
CARRIES={'WhiteStudio','ClayStudio'}
def centre(room):
    x,X,y,Y=room.plan
    return ((x+X)/2,(y+Y)/2,room.z)

def ridge(room):
    # Matching heights leave not less than 1.4 m to dripstone.
    return {'Paper':1.871,'Timber':1.748,'Clay':1.554,'Quiet':2.37}[room.style]

def procession(w):
    from quarter_plan import polar
    # The two egresses leave a straight walk along X=-238.97 and 3.59 m
    # between plinths at the head of each flight. Local plate measurements
    # are saved in fitting notes, axes follow the source mesh after import.
    for j,y in enumerate(RISES):
        w.bay('PaleRoadLights',(EDGE,y,NOOK),r=68,shadow=False)
        warm=(1.,.544,.223) if j==0 else (.519,.862,1.)
        w.row('lamp','Grotto',(EDGE+4.94,y,BED+6.13),0,(.441,.682,.77),927.,9.47)
        for sign in (-1,1):
            x,v=EDGE-.509,y+2.24*sign
            w.bay('PaleSocle',(x,v,NOOK),r=61)
            if j==0:
                key,h,a,u,rise,scale='WillowHart',1.798,-sign*27.,.0445,.892,1.
                b=0.
            else:
                key,h,a,u,rise,scale='TurquoiseChub',1.692,90.-sign*19.,0.,.96,1.44
                b=-.0071
            w.solid((x,v,NOOK+.5*(h+.45)),(.776,.81,h+.45),view=True)
            w.bay(key,(x,v,NOOK+.45),a,h=h,r=61)
            ox,oy=polar(x,v,a,u*h,b*h)
            z=NOOK+.45+rise*h
            w.bay('PaleOil',(ox,oy,z),0,(scale,)*3,r=42,shadow=False)
            w.lamp((ox+.4,oy-.115*sign,z+.283),(1.,.483,.172),74.,4.466)
            w.lamp((x+.903,v-.437*sign,NOOK+1.319),warm,90. if not j else 65.,4.624)
            for k in (1,2,3):
                x=EDGE+9.08*k/3
                z=NOOK+1.456-LIFT*k/3
                w.lamp((x,y+sign*1.427,z+.192),(.714,.864,1.) if k==2 else (1.,.493,.194),106.,4.732)
        w.lamp((EDGE+8.925,y,BED+3.865),(1.,.696,.441),297.,5.74)


def stone(w):
    import random
    rng=random.Random('Two Courts at the Wax Gate')
    for x,X,y,Y,z in ground():
        nx=max(1,round((X-x)/5.97))
        ny=max(1,round((Y-y)/5.97))
        dx=(X-x)/nx
        dy=(Y-y)/ny
        for i in range(nx):
            for j in range(ny):
                p=(x+dx*(i+.5),y+dy*(j+.5),z)
                w.bay('DuskFlag'+str(rng.randrange(2)),p,rng.choice([0,180]),(dx/6.,dy/6.,1.),r=97,shadow=False)
    for a,b in crest():
        n=max(1,round((b-a)/6.))
        d=(b-a)/n
        for i in range(n):
            w.bay('DuskStonework',(EDGE,(i+.5)*d+a,BED),0,(1.,d/6.,1.),r=96)
    for y in RISES:
        w.bay('DuskHighStair',(EDGE+4.54,y,BED),r=81)
    procession(w)
    for j,(a,b) in enumerate(PORTS):
        h=BED if j else NOOK
        w.bay('PaleGate'+str(j),((a+b)/2,63.,h),-90,r=77)
        for x in [a+.658,b-.658]:
            for t in [-1,1]:
                w.lamp((x,63.+1.194*t,h+3.16),(.447,.762,.946) if j else (1.,.479,.185),354.,6.143)
    w.bay('PaleGallery',(-223.,96.,BED),r=89)
    w.bay('PaleVault',(-228.,101.,BED),r=124,shadow=False)
    w.bay('PaleSpring',(-228.3,127.46,BED),r=78,shadow=False)
    for j in range(42):
        x=rng.uniform(WEST+.19,EAST-.21)
        y=rng.uniform(66.,END-.31)
        near=any(a-2<x<b+2 and c-1.97<y<d+1.97 for a,b,c,d in (q.plan for q in ROOMS))
        if near and (x<EDGE or 92.<y<111.):continue
        s=rng.uniform(.724,1.597)
        w.bay('DuskLode'+str(j%3),(x,y,-11.94),rng.uniform(-180,180),(s,s,rng.uniform(.52,1.206)),r=69,shadow=False)
    for x,y in [(-224.2,69.16),(-217.61,78.903),(-243.32,67.27),(-207.28,90.33),
                (-231.74,91.59),(-255.08,91.44),(-246.821,114.267),(-220.,113.16),
                (-230.32,126.61),(-217.445,134.57),(-203.04,68.37)]:
        floor=NOOK if x<EDGE else BED
        w.lamp((x,y,floor+7.148),(.311,.587,.718),706.,11.83)
    for x,y in [(-217.5,101.5),(-235.84,101.5)]:
        w.lamp((x,y,NOOK+2.009),(.398,.758,.995),387.,6.054)
        w.row('lamp','Grotto',(x,y,BED+2.918),0,(1.,.574,.276),411.,6.389)
        if x>-221.:
            for side in (-1,1):
                w.lamp((x,y+side*2.722,NOOK-.468),(1.,.628,.389),217.,5.096)
    for side in (-1,1):
        x=-249.82+4.198*side
        w.bay('PaleYoke',(x,91.84,NOOK),r=53,shadow=False)
        w.lamp((x-.417*side,92.231,NOOK+2.366),(1.,.594,.323),203.,5.634)
    for x,y in [(-217.994,70.63),(-246.,72.11),(-217.53,113.642),(-230.4,116.95)]:
        high=x<EDGE
        yaw=90 if high or y>100 else 0
        if x==-217.994:continue
        pos=(x,y,NOOK+4.831 if high else BED+5.68)
        w.bay('DuskCord',pos,yaw,r=56,shadow=False)
        w.bay('PaleHooks',pos,yaw,r=59,shadow=False)

def houses(w):
    for room in ROOMS:
        x,X,y,Y=room.plan
        u,v,z=centre(room)
        w.bay('Pale'+room.name,(u,v,z),r=89)
        if room.name not in CARRIES:
            w.bay('Pale'+room.name+'Roof',(u,v,z),90,r=94)
        color={'Paper':(.714,.842,1.),'Timber':(1.,.443,.212),
               'Clay':(1.,.576,.232),'Quiet':(.847,.773,.521)}[room.style]
        for i in [-1,1]:
            for j in [-1,1]:
                a=u+(X-x)*i*.237
                b=v+(Y-y)*j*.228
                w.lamp((a,b,z+2.814),color,{'Timber':648.,'Paper':326.,'Clay':534.,'Quiet':387.}[room.style],6.814)
        if 'S' in room.gates:
            a,b=min(room.gates['S'],key=lambda q:abs(sum(q)*.5-u))
            # A white ground for the paper guild. Light the threshold
            # rather than aiming straight into the centre character.
            if room.style=='Paper':
                w.lamp(((a+b)*.5,y-1.653,z+2.845),color,252.,6.323)
            else:
                w.lamp(((a+b)*.5,y-1.254,z+3.197),color,564.,6.323)
        if 'N' in room.gates:
            w.lamp((u,Y+.88,z+2.861),color,333.,5.135)

# Clay figures on the register are viewed from the west, the seven lamps
# from the east. Keep each person's place in the row in both views.
FERRYMEN=(('BankFather',.324,-7.,False),('BankNetter',.413,7.,True),
          ('BankBailer',.331,-12.,False),('BankOar',.444,5.,True),
          ('BankSinger',.283,11.,True),('BankPuller',.379,-9.,False),
          ('BankSteersman',.397,-8.,False))

def flower_row():
    from math import sin
    for i,(name,_,_,missing) in enumerate(FERRYMEN):
        x=-228.692+.293*abs(3-i)**1.38
        y=127.47+(i-3)*1.964
        s=1.067 if i==3 else .908+.067*sin(i*3.115)
        yield i,name,(x,y,BED-.634),s,missing

def lamp_letters():
    places=list(flower_row())
    assert len(places)==7 and sum(q[4] for q in places)==3
    rows=['// Generated from Tools/pale_yards.py by quarter_plan.py. Read from left to right.']
    for i,name,p,s,missing in reversed(places):
        xyz=','.join(f'{u*100:.3f}' for u in p)
        rows.append(f'    {{{{{xyz}}},{s:.4f},{str(missing).lower()}}}, // {name}')
    return ('\n'.join(rows)+'\n').encode('ascii')

def map_rooms():
    """The overlay uses the constructed elevations, including the two lofts."""
    story={'WhiteHall':72,'ClayHall':73,'CypressHall':74,'QuietHouse':75}
    rows=['// Generated from Tools/pale_yards.py by quarter_plan.py.']
    for r in ROOMS:
        name=TITLES[r.name]
        box=','.join(map(str,r.plan))
        rows.append(f'    {{{box},{story.get(r.name,0)},TEXT("{name}"),{str(r.z==NOOK).lower()}}},')
    return ('\n'.join(rows)+'\n').encode('utf8')


# One animal leads back to each trade. Door pairs have the same height.
# The tree of contacts is fixed. Only the three reusable fitted meshes,
# stone feet and wicks enter the underground visibility cells.
GUIDES = {
    'SnowOwl': (
        (-194.722, 84.69, 8),
        (-194.722, 100.49, 19),
        (-194.722, 104.77, -19),
        (-194.722, 123.618, 26),
        (-194.722, 128.022, -26),
        (-197.858, 134.608, 63),
        (-209.741, 134.608, 112),
        (-217.525, 123.92, 158),
        (-214.61, 83.66, 198),
        (-195.464, 118.519, -55),
        (-214.708, 108.05, 126),
        (-213.21, 87.28, 32),
    ),
    'InkCat': (
        (-260.047, 100.555, 150),
        (-260.047, 104.368, 210),
        (-260.047, 120.106, 150),
        (-260.047, 124.224, 210),
        (-253.858, 134.65, 115),
        (-245.54, 134.65, 63),
        (-239.876, 132.427, -3),
        (-239.876, 123.963, 21),
        (-239.876, 94.854, 16),
        (-260.047, 85.41, 143),
        (-258.72, 118.497, -123),
    ),
    'JadeRat': (
        (-234.847, 98.015, 149),
        (-234.847, 105.444, 212),
        (-233.91, 92.94, 5),
        (-220.322, 86.056, 19),
        (-220.322, 104.002, -11),
        (-234.931, 80.96, 214),
        (-221.534, 95.683, -126),
    ),
}

# Measured in source bounds after GLB axis conversion. The rat has a
# central finial, unlike the two empty bowls. Seat its wick on the tip.
# base scale, height, turn, seat x/y/z per metre, wick scale, colour,
# throw in metres and output at a white card. The glazes have different albedo.
GUIDE_FIT = {
    'SnowOwl': (.664, 1.096, 0, .0492, -.002, .955, 1., (1., .69, .39), .796, 106.),
    'InkCat': (.664, 1.122, 22, .00835, .042, .958, 1., (1., .42, .145), .539, 122.),
    'JadeRat': (.811, .961, 90, .0083, -.129, .992, .644, (1., .613, .297), .742, 109.),
}

# Reflect cool light from the vault onto the baffles and sandstone. Use
# the existing finite pool and the same undercroft-only filter as the wicks.
# (x, y, height above floor, lm, radius)
REFLECTED = (
    (-193.96, 77.38, 4.93, 556., 10.89),
    (-193.98, 92.92, 4.28, 647., 11.78),
    (-193.87, 112.61, 4.54, 911., 13.67),
    (-194.13, 134.54, 4.63, 834., 11.42),
    (-212.93, 136.18, 4.67, 707., 10.77),
    (-218.95, 123.61, 4.48, 419., 9.48),
    (-197.84, 113.57, 4.76, 471., 10.54),
    (-211.2, 113.92, 4.57, 587., 10.58),
    (-211.63, 90.88, 3.147, 388., 7.77),
    (-218.58, 92.75, 4.71, 724., 11.78),
    (-235.57, 88.52, 4.68, 541., 11.42),
    (-236.07, 76.33, 4.88, 492., 10.99),
    (-260.78, 77.93, 4.66, 601., 11.21),
    (-258.78, 92.58, 3.84, 534., 10.81),
    (-260.81, 112.13, 4.26, 899., 13.65),
    (-260.64, 132.13, 4.39, 768., 11.49),
    (-249.21, 136.3, 4.79, 621., 11.57),
    (-239.16, 135.79, 4.64, 767., 11.34),
    (-238.817, 118.768, 4.68, 548., 11.67),
    (-239., 89.178, 4.79, 536., 11.74),
    (-239.07, 73.732, 4.62, 613., 11.43),
    (-255.79, 113.662, 4.81, 421., 9.91),
)


def waylights(w):
    from quarter_plan import polar
    assert w.layer == 1
    w.rows.append('# Courtyard guide lights')
    for key, seats in GUIDES.items():
        scale, h, turn, u, v, lip, size, amber, throw, light = GUIDE_FIT[key]
        top = .45*scale
        for x, y, face in seats:
            floor = NOOK if x < EDGE else BED
            w.bay('PaleSocle', (x,y,floor), scale=(scale,)*3, r=46)
            w.bay(key, (x,y,floor+top), face+turn, h=h, r=46)
            w.solid((x,y,floor+(top+h)*.5), (.79*scale,.82*scale,top+h), view=True)
            ox, oy = polar(x,y,face+turn,u*h,v*h)
            wick = floor+top+lip*h
            w.bay('PaleOil', (ox,oy,wick), scale=(size*h,)*3, r=38, shadow=False)
            # Keep a little relief on the face under the lip of the bowl.
            lx, ly = polar(ox,oy,face,throw)
            w.lamp((lx,ly,wick+.147), amber, light*size**.38, 5.647)
    for x, y, dz, lumens, radius in REFLECTED:
        base = NOOK if x < EDGE else BED
        w.lamp((x,y,base+dz), (.35,.631,.784), lumens, radius)
    w.rows.append('# End courtyard guide lights')


def author(w):
    w.enter(1)
    w.rows.append('# Pale Quarter')
    contacts(w)
    stone(w)
    houses(w)
    import pale_stock
    pale_stock.author(w)
    waylights(w)
