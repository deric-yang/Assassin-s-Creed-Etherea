"""North water meadows and the lower fisheries.

All distances in metres. The two watch platforms are related by a half
turn. U points away from the river and V away from the city on either site.
Their stairs face the crop path, leaving the whole riverside open to traffic.
"""
from math import hypot, atan2, degrees, sin, cos, pi
from random import Random

BRINK_X, BRINK_Y = 185.24, 250.26

PORTALS=[(x*16.38,y) for x in (-1,1) for y in (-89.,82.)]
PITCH=((0.,5.13),(1.46,4.241),(3.19,3.428),(4.58,3.061))
# A pair of through doors or an open threshing shed. Keep the walkable
# structures clear of the courtyard wall nearest the upstream pagoda.
HUTS=[
    (-28.4,-157.3,False),(-36.5,-173.,True),(-44.58,-201.4,False),
    (-57.7,-202.15,True),(-86.5,-174.,False),(-99.,-173.,True),
    (-31.,99.3,True),(-24.44,117.87,False),(-25.,135.,True),
    (-38.54,157.,False),(-24.7,195.,True),(-46.4,195.3,False),
    (-71.4,222.95,True),(-82.,177.,False),
    (25.25,-102.5,True),(27.,-121.,False),(24.65,-141.11,False),
    (31.3,-162.5,True),(24.71,-195.12,True),(43.,-195.,False),
    (110.,-208.,True),(122.,-208.,False),
    (30.,99.,False),(25.4,113.26,True),(24.,133.,False),
    (28.4,157.3,True),(38.17,172.,False),(44.4,188.,True),
    (46.,203.,False),(68.,224.,True),(83.,224.7,False),
    (137.,187.03,False),(149.,187.4,True),
]
SLIPS=[(a,b*170.8) for b in (-1,1) for a in (-1,1)]
# k rotates the plan, including the windlass bearings and landing places.
def turn(k,p):
    return (p[0]*k,p[1]*k,*p[2:])

def open_gate(t,x,y):
    # Preserve the original dressed brickwork, even where another route
    # already cut a pagoda door into the other end of the same wall.
    for b in list(t.boxes):
        if b['name']!='Limit_Lane' or abs(b['p'][1]-y)>.01:continue
        a=b['p'][0]-b['size'][0]*.5
        c=a+b['size'][0]
        if not a<x<c:continue
        t.boxes.remove(b)
        for start,end in [(a,x-2.20),(x+2.20,c)]:
            assert end-start>2.9
            t.box('Limit_Lane',((start+end)*.5,y,2.),(end-start,.6,4.),'Brick')
        t.box('Lane_Lintel',(x,y,3.63),(4.4,.62,.74),'Brick')
        return
    raise ValueError(('missing dyke gate',x,y))

def bow(t):
    return 7.44+(5.13-7.44)*t-1.38*t*(1-t)

def barriers():
    for h,runs in [
        (3.72,[(23.46,193.06,23.46,196.12),(33.55,193.06,33.55,196.12),
              (26.33,193.06,30.67,193.06),(26.,196.11,33.54,196.11)]),
        (7.44,[(29.23,178.09,33.55,178.09),(33.55,178.09,33.55,182.91),(27.43,182.92,30.65,182.92)]),
        (4.26,[(21.47,210.1,21.47,214.9),(27.12,210.1,27.12,214.9),
              (21.47,214.9,23.17,214.9),(25.44,210.1,27.11,210.1)]),
        (.18,[(13.15,187.06,14.72,187.06),(13.15,192.94,14.72,192.94)])]:
        for x,y,u,v in runs:yield (x,y,h),(u,v,h)

def paths():
    dest={}
    for k,main,cross,head,dock,ramble in [
        (-1,'NorthMill','Threadline','Windpost','Upstream','SpringRoad'),
        (1,'Fisher','Netline','Heronpost','Estuary','Byres')]:
        def add(name,*points):
            dest[name]=[turn(k,(*p,0.) if len(p)==2 else p) for p in points]
        add(main,(16.42,65.),(16.42,92.),(16.16,115.3),(16.46,144.1),
            (16.41,171.),(16.26,180.3),(15.5,190.,.18))
        add(head,(15.5,190.,.18),(17.65,188.),(19.50,180.1),(25.,180.1),
            (25.,183.),(25.,193.,3.72),(25.,194.57,3.72),(32.,194.57,3.72),
            (32.,193.,3.72),(32.,183.,7.44),(32.,180.5,7.44),(28.73,180.5,7.44))
        add(cross,(28.73,180.5,7.44),(28.4,178.,7.44),
            (28.4,170.,bow(.5)),(28.4,162.,5.13),(28.4,157.3,5.13))
        add(dock,(16.31,170.8),(12.57,170.8,-.248),(11.72,170.8,-.248),(9.42,170.8,-1.694),
            (9.42,169.64,-1.694))
        add(ramble,(25.,194.57,3.72),(25.,196.2,3.72),(24.3,210.,4.26),
            (24.3,213.37,4.26),(24.3,215.,4.26),(24.3,226.),(18.35,228.),
            (16.42,222.),(16.42,206.15),(15.5,190.,.18))
        # Opposite banks stay usable without swimming or following the full
        # story. Walk through the open-ended farm as well as along the dyke.
        def other(name,*points):
            dest[name]=[turn(k,(-p[0],p[1],0.)) for p in points]
        other('EastSow' if k<0 else 'WestSow',(16.36,66.41),(16.36,92.),(16.5,129.),
            (16.38,172.),(16.38,195.),(32.22,195.),(49.33,195.),(53.,195.))
    from rural_paths import footpaths
    dest.update(footpaths())
    return dest

def decks():
    # x range, y range, upper surface. No invisible platform on top of a stair.
    yield 23.38,33.62,193.,196.2,3.72
    yield 27.36,33.62,178.,183.,7.44
    yield 21.4,27.2,210.,215.,4.26
    yield 13.06,17.1,187.,193.,.18

def flights():
    # Rise to a watch floor, descend to a low threshing floor, return to shore.
    yield (25.,183.,0.),(25.,193.,3.72),2.54,27
    yield (32.,193.,3.72),(32.,183.,7.44),2.54,27
    yield (25.,196.2,3.72),(24.3,210.,4.26),1.84,36
    yield (24.3,215.,4.26),(24.3,226.,0.),2.14,30

def rope(i):
    t=i/16.
    return (28.4,178.-16.*t,bow(t))

def slip(i):
    return -.248-1.446*i/8.

def piers():
    for x,y,z in [(23.64,193.24,3.72),(33.36,193.24,3.72),(28.87,193.24,3.72),
        (23.64,195.96,3.72),(33.36,195.96,3.72),(28.87,195.96,3.72),
        (27.65,178.21,7.44),(33.3,178.21,7.44),(27.65,182.72,7.44),(33.3,182.72,7.44),
        (21.68,210.26,4.26),(26.95,210.26,4.26),(21.68,214.71,4.26),(26.95,214.71,4.26),
        (23.98,201.2,3.89),(25.48,201.2,3.89),(23.77,205.4,4.05),(25.26,205.4,4.05)]:
        yield x,y,z


# Agricultural plots use contours from the outer ridge and keep a full
# service lane either side of the houses. Opposing banks have different
# headlands. Small islands of unsown earth go to brambles, not tiny fields.
def parcels():
    avoid=[(x-5.95,x+5.95,y-6.57,y+6.57) for x,y,_ in HUTS]
    rng=Random(113511)
    for sx in (-1,1):
        for sy in (-1,1):
            for strip,(v1,v2) in enumerate([(172.8,185.3),(187.3,200.15),(202.15,216.97),
                                            (218.4,231.),(232.8,245.29)]):
                lo,hi=sorted((sy*v1,sy*v2))
                left=35.7 if sx==sy else 20.74
                right=([105.,95.,78.,68.,54.] if sx<0 else
                      [159.,155.,130.,126.,105.])[strip]-rng.uniform(.5,3.6)
                skips=[(min(sx*x1,sx*x2),max(sx*x1,sx*x2)) for x1,x2,y1,y2 in avoid
                    if lo<y2 and hi>y1]
                if strip==1 and sx!=sy:skips.append((10.,55.))
                if strip==1 and sx==sy:skips.append((20.,42.))
                intervals=[(left,right)]
                for a,b in skips:
                    blocks=[]
                    for u,v in intervals:
                        if v<=a or u>=b:blocks.append((u,v))
                        else:blocks.extend([(u,a),(b,v)])
                    intervals=blocks
                for u,v in intervals:
                    if v-u<7.04:continue
                    count=max(1,round((v-u)/rng.uniform(14.05,19.93)))
                    breaks=[u]+[u+(v-u)*(i/count)+rng.uniform(-1.16,1.21) for i in range(1,count)]+[v]
                    for a,b in zip(breaks,breaks[1:]):
                        x=sx*(a+b)/2;y=(lo+hi)/2
                        gap=rng.uniform(.87,1.54)
                        w=b-a-gap;h=v2-v1-rng.uniform(.03,1.66)
                        kind=rng.choices(['SownGrain','MarshFlax','ColeFlower'],[6 if sy<0 else 3,2 if sy<0 else 5,3])[0]
                        yield kind,x,y,w,h,rng.uniform(-3.34,3.71)+rng.choice([0,180])
    # Enclosed kitchen-gardens within sight of a gate. Keep the pilgrim
    # walk beside the Moon pagoda and the approach to the dock unobstructed.
    for q in [
        ('ColeFlower',-20.37,-99.4,4.13,9.72,3.11),('MarshFlax',-20.51,-128.3,4.73,12.51,-.74),
        ('ColeFlower',-25.3,-142.,10.871,8.19,1.14),('SownGrain',-22.11,-175.,6.56,11.51,3.289),
        ('MarshFlax',-24.,-236.48,9.21,11.68,-4.01),
        ('SownGrain',25.11,146.12,10.62,9.63,2.29),('ColeFlower',23.4,168.,6.4,7.57,-3.921),
        ('ColeFlower',-24.17,161.,10.36,13.19,3.84),('MarshFlax',-27.,146.94,13.516,9.431,1.98),
        ('SownGrain',25.7,-131.09,9.31,7.26,-2.513),('MarshFlax',24.26,-152.,9.128,8.37,2.151),
        ('ColeFlower',-60.,-230.,9.,10.,2.02)]:
        yield q

def wands():
    # Distinct patterns of pollarded willow trunks; give the winch, stairs,
    # moored boats, birdwatchers, and approach from the road clearance.
    for sign in (-1,1):
        for facing in (-1,1):
            for i,y in enumerate([95.7,111.93,137.76,160.07,178.1,201.11,220.64,240.32]):
                x=sign*(13.81+.283*sin(y*2.295))
                yield x,facing*(y+1.47*sign*cos(y)),i%2

# Surface from the mud of the tow path down to water level. Six samples
# correspond to the visible stations along both sloping and low banks.
def inlets():
    for sx in (-1,1):
        for sy in (-1,1):
            for c in [123.,150.,209.,232.]:
                yield sx*13.,sy*(c+1.58*sx*cos(c*1.137))

def margins():
    # Segments connect via slightly buried overlap behind a wharf.
    for x in [-13.,13.]:
        for y0,y1 in [(-250.,-175.14),(-166.44,-92.),(84.,166.44),(175.14,250.)]:
            gaps=sorted(v for u,v in inlets() if u==x and y0<v<y1)
            if (x>0)==(y0>0):gaps.append(190. if x>0 else -190.)
            last=y0
            for n in sorted(gaps)+[y1+6.]:
                stop=n-6.
                count=max(1,round((stop-last)/12.))
                d=(stop-last)/count
                for j in range(count):
                    if d>.05:yield x,last+d*(j+.5),d
                last=n+6.

def blockout(t):
    from yardwork import frame
    frame(t)
    for x,y in PORTALS:open_gate(t,x,y)
    # Block walking into the void beyond the last hedge. The corresponding
    # component ignores the camera and carries a no-grip tag in level.py.
    for d in (-1,1):
        t.box('Farm_Toe',(d*99.,d*297.,-2.83),(172.,94.,5.5),'Street',block=False)
        t.box('Farm_Toe',(d*99.,-d*297.,-2.83),(172.,94.,5.5),'Street',block=False)
        # This apron has no collision. Keep the two ends supporting the
        # horizon beyond the fence, leaving natural soil around the shaft.
        for lo,hi in ([(-344.,-9.),(26.,344.)] if d<0 else [(-344.,344.)]):
            t.box('Farm_Heel',(d*201.,(lo+hi)*.5,-2.83),(32.,hi-lo,5.5),'Street',block=False)
        t.box('Farm_Brink',(d*BRINK_X,0.,46.),(1.,501.,104.),'Stone',dress=False)
        t.box('Farm_Brink',(0.,d*BRINK_Y,46.),(371.,1.,104.),'Stone',dress=False)
    for x,y,open_sides in HUTS:
        t.slab('Farm_Sill',x-3.74,x+3.74,y-4.53,y+4.53,.137,.246,'Stone',dress=False)
        for k in (-1,1):
            for (a,lo),(b,hi) in zip(PITCH,PITCH[1:]):
                t.ramp('Farm_Thatch',(x+k*a,y),(x+k*b,y),lo,hi,10.44,.23,'Straw',dress=False)
            t.box('Farm_Truss',(x+k*3.47,y,2.90),(.26,9.19,.313),'Timber',dress=False)
            for d in (-1,1):
                if not open_sides:
                    t.box('Farm_Wall',(x+k*3.47,y+d*2.797,1.504),(.18,3.263,2.96),'Lime',dress=False)
                else:
                    for w in (1.38,4.35):
                        t.box('Farm_Support',(x+k*3.47,y+d*w,1.504),(.223,.224,2.96),'Timber',dress=False)
            if not open_sides:
                t.box('Farm_Gable',(x,y+k*4.33,1.532),(6.98,.182,3.02),'Lime',dress=False)
    for side,y in SLIPS:
        def tread(x0,x1,y0,y1,h):
            t.slab('Farm_Landing',*sorted([x0*side,x1*side]),y+y0,y+y1,h,.213,'Deck',dress=False)
        tread(11.72,13.13,-4.2,4.2,slip(0))
        for i in range(8):tread(11.72-(i+1)*.298,11.72-i*.298,-1.46,1.46,slip(i+1))
        tread(8.15,9.336,-1.46,1.46,slip(8))
    for k in (-1,1):
        rot=lambda p:turn(k,p)
        for a,b,c,d,z in decks():
            t.box('Farm_Loft',rot(((a+b)/2,(c+d)/2,z-.125)),(b-a,d-c,.25),'Deck',dress=False)
        for a,b in barriers():
            t.ramp('Farm_Railing',rot(a),rot(b),a[2]+.88,b[2]+.88,.094,.86,'Timber',dress=False)
        for x,y,z in piers():
            t.box('Farm_Pile',rot((x,y,z/2-.06)),(.246,.246,z-.08),'Timber',dress=False)
        for a,b,w,n in flights():
            t.ramp('Farm_Flight',rot(a),rot(b),a[2],b[2],w,.253,'Deck',dress=False)
        for i in range(16):
            a,b=rope(i),rope(i+1)
            t.ramp('Farm_Braid',rot(a),rot(b),a[2],b[2],.385,.114,'Timber',dress=False)
        t.box('Farm_Winch',rot((14.23,190.,.678)),(.764,1.32,1.),'Timber',dress=False)
        if k<0:
            t.box('Farm_Wheel',rot((11.22,190.,.13)),(.88,4.39,4.51),'Timber',dress=False)
            t.box('Farm_Millrace',(-16.075,-186.29,.066),(3.42,.99,.266),'Deck',dress=False)
            t.box('Farm_Trough',(-11.82,-190.,-.49),(.36,2.49,4.24),'Timber',dress=False)
            t.box('Farm_Trough',(-19.121,-183.79,.07),(.289,4.645,.14),'Timber',dress=False)
            t.box('Farm_Spills',(-21.71,-181.19,.05),(4.48,.278,.101),'Timber',dress=False)
            t.box('Farm_Cover',(-18.43,-186.29,.057),(1.28,.295,.114),'Timber',dress=False)
        # Protect both rises on the outside. The inner corner is open for
        # running jumps and for dropping into the yard below the catwalk.
        for a,b,w,n in flights():
            for side in (-1,1):
                x=side*(w*.5-.06)
                t.ramp('Farm_Railing',rot((a[0]+x,a[1])),rot((b[0]+x,b[1])),a[2]+.88,b[2]+.88,.092,.86,'Timber',dress=False)

def prune(o):
    x,y,_=o['p']
    if o['mesh']=='Thicket' and any(hypot(x-u,y-v)<4.55 for u,v in PORTALS):return True
    if not o['folder'].startswith(('Horizon/','Beyond the walls')):return False
    if o['mesh']=='Headwaters':return False
    if o['folder']=='Horizon/Orchards' and abs(y)>158.1:return True
    return (abs(y)>81.38 and (abs(x)<40.6 or any(abs(x-a)<11.9 and abs(y-b)<11.4 for a,b,_ in HUTS)))

def place(s):
    s.things[:]=[o for o in s.things if not prune(o)]
    for x,y in PORTALS:
        s.put('PaddyGate' if y<0 else 'CasterGate',(x,y,0.),folder='Hedgerows/Dyke')
        s.glow((x+2.68,y+(1.2 if y<0 else -1.2),2.61),330,5.1)
    for side,y in SLIPS:
        s.put('FenSteps',(0,y,0),180. if side<0 else 0,folder='Hedgerows/Wharfs')
    for x,y,shed in HUTS:
        s.put('ReedBarn' if shed else 'FenCottage',(x,y,0.),folder='Hedgerows/Sheaves')
        if abs(x)<60:s.glow((x-3.97*(1 if x>0 else -1),y+2.78,2.15),241,4.4)
    for k in (-1,1):
        s.put('BarleyWatch' if k<0 else 'HeronWatch',(0.,0.,0.),180. if k<0 else 0,folder='Hedgerows/Watch')
        for x,y,z in [(30.31,177.54,9.2),(26.53,192.56,5.37)]:
            s.glow(turn(k,(x,y,z)),427.,5.32,2440)
    plant(s)

def plant(s):
    rng=Random(97852)
    vary=rng.uniform
    for key,x,y,w,h,a in parcels():
        s.put(key,(x,y,0.),a,(w/14.,h/12.,vary(.86,1.09)),'Fen/Grain')
        s.block('Farm_Loam',(x,y,.017),(w*.927,h*.921,.221),a)
        d=rng.choice([-1,1])
        for _ in range(rng.randint(1,4)):
            s.put('FenGrass',(x+d*w*.47,y+vary(-.4,.4)*h,.036),a+vary(-17.,19.),
                vary(.74,1.16),'Fen/Weeds',51,shadow=False)
    def orient(x):return 180. if x<0. else 0.
    def clump(x,y,base=-1.81,size=1.):
        span=rng.random()
        s.put('ReedPlumes' if span<.69 else 'MarshClub',(x,y,base),
              orient(x)+vary(-41,44),vary(.63,1.18)*size,'Fen/Rushes',104)
    for x,y,d in list(margins())+[(13.,190.,12.),(-13.,-190.,12.)]:
        s.put('ReedLip',(x,y,0),orient(x),(1.,d/12.,1.),'Fen/Piles')
        # Let open water relieve the silhouette at the boats and the wheel.
        if abs(abs(y)-190.)<10. and x*y>0:continue
        for _ in range(round(d/3.51)):
            clump(x*vary(.887,.97),y+vary(-.46,.46)*d)
    for x,y in inlets():
        s.put('FenInlet',(x,y,0.),orient(x),folder='Fen/Landings')
        for d in (-1.,1.):
            for j in range(3):
                clump(x*(.73+.045*j),y+d*vary(3.9,5.98),-1.94,.89)
    for x,y,i in wands():
        rate=vary(.753,1.119)
        s.put('Willow'+str(i) if rng.random()>.31 else 'Osier',(x,y,-.034),
              orient(-x)+vary(-26.,22.),rate,'Fen/Willows')
        s.block('Farm_Willow',(x,y,2.*rate),(.408*rate,.41*rate,4.*rate))
        for _ in range(3):
            s.put('Plantain',(x+vary(-.16,.41),y+vary(-1.45,1.43),.004),
                vary(-180,180),vary(.68,1.3),'Fen/Rushes',39,shadow=False)
    for sx in (-1,1):
        for sy in (-1,1):
            # Grass at both shoulders leaves rutted, walkable ground between.
            for x0 in [13.63,19.12]:
                v=91.17 if sy<0 else 85.26
                while v<249.:
                    u=x0+vary(-.535,.708)+.34*sin(v*.844)
                    x=sx*u;y=sy*v
                    v+=vary(1.19,2.93) if sin(v*.717+sx*4.34+sy*2.05+x0*.882)>.036 else vary(3.61,7.83)
                    if sx==sy and (184.9<abs(y)<195.3 or 177.08<abs(y)<183.32 and u>18.):continue
                    if sx!=sy and 192.78<abs(y)<197.23 and u>18.:continue
                    if 168.31<abs(y)<173.17 and u<16.:continue
                    if u>17. and any(abs(y-b)<2.21 and abs(x-a)<15.22 for a,b,_ in HUTS):continue
                    if any(abs(x-a)<4.45 and abs(y-b)<1.98 for a,b,_ in HUTS):continue
                    # The graded race crosses the verge at x -19.12.
                    # Keep fronds and mud shoulders outside the swept water.
                    if -187.98<y<-179.25 and -20.24<x<-17.31:x-=1.954
                    k=vary(.42,1.21)
                    s.put('FenGrass',(x,y,0.),vary(-48.,49.)+orient(x),
                          (vary(.58,.956)*k,vary(.443,1.04),vary(.54,1.31)*k),'Fen/Weeds',65,shadow=False)
                    if rng.random()<.54:
                        s.put('Berm',(x,y+.64,0.),orient(x)+vary(-58.,58.),vary(.51,1.124),'Fen/Weeds',49)
                    if rng.random()<.47:
                        s.put('Plantain',(x-sx*.33,y+vary(-.67,.71),0.),vary(0.,358.),
                            (.84,.929,.806),'Fen/Weeds',41,shadow=False)
                    if u>18.38 and rng.random()<.24:
                        s.put('Thicket',(x+sx*.76,y,-.06),vary(-21.,21.),vary(.24,.567),'Fen/Weeds',76)
            for step in range(13):
                x=sx*(20.2+13.31*step)
                s.put('Hawthorn',(x,sy*vary(249.52,250.41),0.),90.+vary(-3.,2.),1.12,'Fen/Ends')
            for j in range(23):
                x=sx*(21.8+7.94*j)
                s.put(rng.choice(['Grove0','SpringGrove','Cypress']),(x,sy*vary(253.,260.55),-.33),
                      vary(0.,359.),vary(.81,1.68),'Fen/Rims',shadow=False)
            for j in range(17):
                y=sy*(3.48+15.42*j)
                s.put(rng.choice(['Grove0','SpringGrove','Cypress']),(sx*vary(191.,203.),y,-.71),
                      vary(0.,359.),vary(1.06,1.867),'Fen/Rims',shadow=False)
            for v in range(157,255,13):
                s.put('Hawthorn',(sx*185.,sy*v,0.),vary(-8.,7.),1.14,'Fen/Ends')
        for y in range(255,344,10):
            s.put('Reach',(0.,y*sx,-1.85),folder='Fen/Water',shadow=False)
            for d in (-1,1):
                s.put('ReedLip',(13.*d,y*sx,0.),orient(d),(1.,.838,1.),'Fen/Piles',shadow=False)
        for n in range(4):
            for d in (-1,1):
                clump((11.03-1.34*n)*d,sx*vary(249.,253.),-1.907,1.4)
    harvest(s)
    from hedgerows import decorate
    decorate(s)
    from yardwork import dress
    dress(s)

def harvest(s):
    rng=Random(120657)
    vary=rng.uniform
    for i,(x,y,shed) in enumerate(HUTS):
        side=1 if x>0. else -1
        for d in [-1.,1.]:
            # Stock in the corners; through doors remain clear on both axes.
            key,w,h=rng.choice([('Bales',1.23,1.23),('Jars',.98,.63),('Cargo',1.51,.93),('Store',1.48,1.61)])
            u=x+2.21*side*d;v=y+3.14*d
            a=vary(-7.,19.)
            s.put(key,(u,v,.138),a,1,'Fen/Byres',76)
            s.block('Farm_Stock',(u,v,.138+h*.5),(w,w*.923,h),a)
            s.put('Bundle',(u-1.23*side*d,v-.35,.138),a,.926,'Fen/Byres',43)
            s.put('FenGrass',(x+3.9*side,y+d*3.17,.003),a,.98,'Fen/Byres',58)
        if i%3!=1:
            a=vary(-12.,15.)+90.
            u=x+4.88*side;v=y-2.28
            s.put('BambooCart',(u,v,-.261),a,.98,'Fen/Byres',85)
            s.block('Farm_Shops',(u,v,.56),(1.16,.94,1.12),a)
    # Plum and apricot edging the paths to the reapers' huts.
    for j,(x,y) in enumerate([(-37.,-144.),(-45.,-164.),(-41.39,-181.34),
            (32.61,-111.04),(36.,-119.62),(40.,-132.),(32.,-149.24),
            (-27.,108.11),(-31.74,125.52),(-32.2,137.35),(-33.08,148.94),
            (-45.29,165.88),(-52.,181.5),(-31.61,186.24),(34.,107.81),
            (33.24,123.59),(37.03,146.),(37.,160.),(49.87,165.87),
            (38.3,197.31),(51.51,198.2),(57.,208.9),(26.11,238.68)]):
        angle=vary(-170.,180.)
        scale=vary(.78,1.24)
        key='ApricotTree' if j%3!=1 else 'WhitePlum'
        s.put(key,(x,y,0.),angle,scale,'Fen/Orchard')
        s.block('Farm_Plum',(x,y,1.5*scale),(.37,.37,3.*scale))
        s.put('FallenBloom',(x,y,-.015),angle,scale,'Fen/Orchard',42,shadow=False)
        for n in (-1,1):
            s.put('FenGrass',(x+n*.74,y+vary(-1.,1.),0.),angle,scale,'Fen/Orchard',56)
