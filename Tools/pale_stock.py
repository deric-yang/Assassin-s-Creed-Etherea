"""Stocks face their customers. Tables, sockets and door hardware all
use the same dimensions as bian_threnody. Nothing is simulated at runtime.
"""
from math import cos,sin,radians
from quarter_plan import polar
from pale_yards import BED,NOOK,ROOMS,centre,SPOUTS,MOUTH,FERRYMEN,flower_row,POOL

class Display:
    def __init__(self,w,z,x=0.,y=0.,yaw=0.):
        self.w,self.z,self.x,self.y,self.yaw=w,z,x,y,yaw

    def point(self,x,y,h=0.):
        return (*polar(self.x,self.y,self.yaw,x,y),self.z+h)

    def fit(self,x,y,a=0.,h=0.):
        return Display(self.w,self.z+h,*self.point(x,y)[:2],self.yaw+a)

    def part(self,k,x,y,a=0.,z=0.,s=(1.,1.,1.),r=39,shade=False):
        self.w.bay('Pale'+k,self.point(x,y,z),self.yaw+a,s,r=r,shadow=shade)

    def item(self,k,x,y,h,a=0.,z=0.,s=(1.,1.,1.),r=38,shade=False):
        self.w.bay(k,self.point(x,y,z),self.yaw+a,s,h=h,r=r,shadow=shade)

    def box(self,x,y,dx,dy,h,a=0.,z=0.,view=False):
        # Tall shop stock can sit directly behind the shoulder camera.
        # Let the boom retract against its existing contact volume.
        self.w.solid(self.point(x,y,z+h*.5),(dx,dy,h),self.yaw+a,view=view or z+h>=1.24)

    def light(self,x,y,h=1.4,lm=181.,r=4.802,c=(1.,.456,.196)):
        self.w.lamp(self.point(x,y,h),c,lm,r)

    def sand(self,x,y,z=0.,s=.897):
        self.w.bay('DuskShrine',self.point(x,y,z),self.yaw,scale=(s,s,s),r=33,shadow=False)
        self.light(x,y,z+.678*s,126.,3.947)

    def counter(self,x,y,a=0.,tier=1.,depth=1.,length=1.):
        self.part('Stand',x,y,a,s=(depth,length,tier))
        self.box(x,y,.943*depth,2.57*length,.812*tier,a)
        return self.fit(x,y,a,.813*tier)

    def screen(self,x,y,a=0.,k='Screen'):
        self.part(k,x,y,a)
        if k.startswith('Screen'):self.box(x,y,.345,2.761,2.329,a,view=True)
        elif k=='Reeds':self.box(x,y,.226,3.031,2.611,a,view=True)
        elif k=='Pall':
            for v in (-1.69,1.69):
                self.fit(x,y,a).box(.034,v,.314,.484,3.491)
        elif k=='Pennant':self.box(x,y,.299,1.42,3.399,a)

    def shelf(self,x,y,a=0.,style='Clay',phase=0):
        self.part('Press',x,y,a)
        self.box(x,y,.711,2.677,2.739,a,view=True)
        rack=self.fit(x,y,a)
        cycle={'Clay':[('SpiritStove',.314),('CloudUrn',.574),('SpiritGranary',.437),
                       ('ClayPlayers',.349),('EarthKeeper',.409),('HorseGuardian',.458)],
               'Paper':[('MoonPavilion',.408),('CranePair',.503),('SaltHorse',.414),
                        ('WhiteBachelor',.537),('ColdBoat',.391),('WhiteMatron',.541)],
               'Timber':[('CedarTools',.42),('VarnishSet',.293),('JackPlane',.201),('RawPall',.174)],
               'Quiet':[('CloudUrn',.57),('MoonIngots',.236),('FoilMoney',.291),('EarthKeeper',.441)]}
        plan=cycle[style]
        for j,h in enumerate((.301,1.071,1.841)):
            if j==phase%3 and style!='Clay':
                rack.part('Ledger',.017,0.,z=h,r=24)
                continue
            for sign in (-1,1):
                k,v=plan[(phase+j*2+(1 if sign>0 else 0))%len(plan)]
                if k=='CloudUrn':
                    rack.item(k,0,sign*.391,v,sign*12,h,r=24)
                    rack.item(k,0,sign*.862,.389,sign*62,h,r=24)
                elif k in ('WhiteBachelor','WhiteMatron'):
                    for i in range(3):rack.item(k,0,sign*(.341+i*.302),v-i*.023,sign*(11-i*17),h,r=24)
                else:rack.item(k,0,sign*.616,v,sign*8,h,r=24)

    def figure(self,k,x,y,a=0.,h=1.71,width=.65):
        self.item(k,x,y,h,a,r=47,shade=True)
        self.box(x,y,width*.786,width,h*.956,a)

    def lily(self,x,y,a=0.,h=1.86):
        self.item('LilyBier',x,y,h,a)
        self.box(x,y,.358,h*.43,h*.938,a)

    def umbrella(self,x,y,h=3.075):
        self.item('WaxParasol',x,y,h)
        self.box(x,y,.117,.119,h)

    def span(self,x,y,a=0.):
        self.part('Twine',x,y,a,z=5.26,r=53)

    def coffin(self,x,y,a=0.,dark=True):
        self.part('Horse',x,y,a)
        if dark:self.item('BurnishedPall',x,y,1.594,a,.581,(1.122,1.227,.977),shade=True)
        else:self.item('RawPall',x,y,.983,a,.581,shade=True)
        self.box(x,y,2.377,1.033,1.912 if dark else 1.363,a,view=True)

    def wood(self,x,y,a=0.,s=.981):
        self.item('FallenCedar',x,y,s,a)
        self.box(x,y,1.036*s,2.329*s,s*.903,a)

    def pile(self,x,y,a=0.):
        self.part('Bamboo',x,y,a)
        self.box(x,y,.426,.411,1.927)


def lights(w):
    for room in ROOMS:
        x,X,y,Y=room.plan
        u,v,_=centre(room)
        m=Display(w,room.z)
        for sign in [-1,1]:
            for t in [-1,1]:
                m.part('Eclipse',u+sign*(X-x)*.237,v+t*(Y-y)*.228,r=35)
        if 'Hall' in room.name or room.style=='Quiet':
            m.part('Eclipse',u,v,r=41)
            m.light(u,v,2.378,171.,4.561)

def snow(m):
    # The wedding cortege is arranged down a clear public nave. On the
    # reverse walk every face looks back at the stair, including the groom.
    m.span(-205.82,72.145,90)
    # White fish lanterns at the archive and on the two flanks of the
    # wedding procession. Keep all clear of the returned visitor's path.
    for p,q in ((-201.928,76.844),(-208.067,76.844),(-201.962,85.684),(-207.977,85.684),
                (-205.672,101.448),(-212.573,102.116)):
        m.item('VigilLamp',p,q,1.058,97.,2.393)
    m.screen(-205.,76.37,90,'Pall')
    m.screen(-205.,85.737,-90,'Pall')
    for side in [-1,1]:
        a=90 if side<0 else -90
        x=-204.9+side*3.122
        m.screen(x,73.136,-90,'Pennant')
        m.lily(x+side*1.813,74.036,-90,2.115)
        m.item('WickPagoda',x+side*3.365,73.897,2.616,-90)
        m.box(x+side*3.365,73.897,.784,.847,2.56)
        m.umbrella(-205.+side*6.391,71.855,3.345)
        m.figure('WhiteMatron' if side>0 else 'WhiteBachelor',x,71.842,-95,1.81)
        m.sand(x-side*.584,71.764)
        m.part('Castoff',x*.996,72.784,a if side<0 else 137)
        m.light(x,72.,1.74,174.,4.256,(.541,.899,1.))
    # Cruel and orderly. The escort is slightly taller than a player.
    for t in [-1,1]:
        for j in range(3):
            k='WhiteMatron' if (j==1)^(t==1) else 'WhiteBachelor'
            m.figure(k,-204.98+t*2.57,77.386+j*1.008,
                     -90.-t*(9+j*23),1.936-.074*j+.041*t)
        m.part('Hang',-204.98+t*2.59,78.64)
        m.light(-204.982+t*1.927,77.9,1.12,92.,4.78,(.478,.712,.958))
    m.screen(-209.49,78.726,8,'ScreenFerry')
    m.screen(-200.19,78.828,-173)
    m.figure('SaltHorse',-212.187,77.306,16,2.177,1.47)
    m.figure('ReedBones',-197.363,77.776,2,2.123,1.41)
    m.lily(-210.417,76.738,57,1.898)
    m.lily(-199.243,76.235,97,1.883)
    m.part('Castoff',-201.57,77.327,36)
    # North recesses with a chair, two bearers, a boat, and facsimiles.
    m.item('FrostChair',-208.41,84.177,2.376,-90,shade=True)
    m.box(-208.41,84.177,1.98,2.362,2.26)
    m.figure('FrostUsher',-209.784,82.686,-51,1.771)
    m.figure('WickSister',-207.122,82.666,-105,1.743)
    m.figure('WhiteBachelor',-213.113,85.518,-70,1.754)
    m.screen(-208.445,85.681,-90,'Pall')
    m.light(-208.373,82.68,1.8,336.,5.37,(.461,.844,.88))
    m.shelf(-196.125,84.22,180,'Paper',4)
    m.shelf(-196.184,80.948,180,'Paper',1)
    bench=m.counter(-201.481,82.909,-90,depth=1.187)
    bench.item('ColdBoat',.048,.253,1.269)
    bench.item('FoilMoney',.063,-.974,.141,-6)
    bench.item('MoonIngots',-.23,-.737,.12,21)
    m.sand(-203.035,82.816)
    m.figure('SnowMirror',-199.619,85.833,-122,1.817)
    m.part('Hang',-201.293,83.447,-90)
    m.part('Castoff',-202.735,81.171,-161)
    # Work court. A half-finished horse in cane has yet to be pasted.
    m.screen(-197.939,89.286,37,'Reeds')
    m.screen(-201.176,95.289,88,'Reeds')
    m.figure('ReedBones',-201.155,90.274,76,1.769,1.163)
    m.pile(-199.363,91.162)
    m.pile(-200.162,90.085)
    m.screen(-209.025,93.794,-8,'Reeds')
    m.umbrella(-208.916,90.023)
    m.pile(-208.45,88.624)
    m.part('Castoff',-200.091,93.227,69)
    m.part('Castoff',-209.225,91.743)
    for i in range(3):
        m.pile(-196.229,94.671+i*.646)
    m.light(-201.446,92.485,1.886,368.,6.273,(.371,.627,.841))
    # Bench, spare moulds and the unlit recess below the archive.
    m.item('PaleWagon',-211.149,99.22,1.964,10,shade=True)
    m.box(-211.15,99.22,2.623,1.317,1.687,10)
    m.shelf(-210.531,106.827,-90,'Paper',2)
    m.screen(-207.868,105.453,-25,'Reeds')
    m.shelf(-201.41,106.89,-90,'Paper',5)
    m.shelf(-197.832,106.807,-90,'Paper',1)
    m.part('Hang',-212.06,105.06,-23)
    for sign in (-1,1):
        b=m.counter(-201.428,101.861+2.248*sign,90)
        if sign==1:
            b.item('CedarTools',0,-.499,.726)
            b.item('JackPlane',-.084,.517,.227)
            b.item('VarnishSet',-.144,.947,.207)
        else:
            b.item('FoilMoney',-.068,-.718,.228)
            b.item('ReedBones',.126,.273,1.01)
        m.part('Castoff',-202.784,101.826+2.4*sign,90)
    m.figure('WhiteBachelor',-198.326,105.091,-135,1.941)
    m.pile(-196.079,98.181)
    m.umbrella(-196.36,99.747,2.804)
    m.pile(-198.1,98.142)
    m.lily(-208.651,98.874,46)
    m.sand(-209.462,105.517)

def archive(m):
    m.screen(-209.849,101.492,180,'Pall')
    for j in range(4):
        m.part('Hang',-208.743+2.615*j,99.103,12*j)
        m.part('Hang',-208.742+2.615*j,105.253,-12*j)
    # The aisle stays clear. Narrow symmetrical footprints allow the
    # paired figures to turn without changing the collision ledger.
    line=['FrostUsher','WhiteMatron','PaperChanter','WhiteBachelor','WickSister','SnowMirror']
    for t in [-1,1]:
        for i in range(6):
            k=line[i if t==1 else 5-i]
            x,y=-207.911+i*1.431,101.8+t*(1.609+.136*sin(i*147.23))
            h=1.71+.124*sin(i*2.057+t*.76)
            m.w.bay(k,m.point(x,y),180+t*(28.+3.*cos(i)),h=h,r=47,shadow=True,listener=True)
            m.box(x,y,.64,.64,.956*h)
        if t==1:continue
        m.shelf(-212.578,105.331,0,'Quiet',4)
        for j in range(3):
            m.shelf(-206.296+3.596*j,106.818,-90,'Paper',4-j)
            m.shelf(-206.043+3.446*j,97.96,90,'Quiet',j)
    h=m.counter(-196.889,101.725,180,.716,1.816,1.273)
    h.item('MoonPavilion',0,0,1.545)
    h.box(0,0,1.62,1.73,1.563)
    for i in [-1,1]:
        m.sand(-197.067,101.74+1.597*i,.586,.566)
        m.lily(-196.572,101.704+2.783*i,180+30*i,2.21)
    m.screen(-198.718,101.746,180,'Pall')
    m.part('Castoff',-201.011,101.733,83)
    m.part('Castoff',-204.86,101.817,98)
    m.light(-198.675,101.719,1.811,187.,5.487,(.437,.749,1.))

def register(m):
    # Four of the seven return after the private departure. Families pick
    # up the figure belonging to a safe return and leave a lit cup in
    # its place. The oar in the middle belongs to Shen himself.
    b=m.counter(-223.316,91.684,180.,1.155)
    b.part('Homeward',0.,0.)
    for sign in (-1.,1.):
        b.item('VigilLamp',-.184,sign*1.493,.624,sign*24,.445)
    b.light(.443,-.145,.941,126.,2.677,(1.,.703,.449))
    for i,(name,height,yaw,lost) in enumerate(FERRYMEN):
        at=b.point(.031,.344*(i-3),.076)
        m.w.bay(name,at,b.yaw+yaw,h=height,r=28,shadow=False,ash=5 if lost else 1)
        m.w.bay('PaleBeacon',at,b.yaw-17*i,r=28,shadow=False,ash=2 if lost else 6)

def potter(m,t):
    # Green and amber display above the blue-glazed threshold.
    for i in [-1,1]:
        a=-90-i*21
        x=-227.621+3.127*i
        m.figure('HorseGuardian' if i>0 else 'EarthKeeper',x,73.759,a,1.552,1.172)
        m.sand(x-i*.921,73.731)
        m.item('CloudUrn',x+i*1.315,74.363,.756,34*i)
        m.box(x+i*1.315,74.363,.427,.411,.741)
        m.light(x,72.38,1.461,248.,5.41)
    m.screen(-232.74,73.286,-45)
    for j in range(3):
        m.shelf(-233.488,77.436+j*3.272,0,'Clay',j+2)
    for j in [0,1]:
        m.shelf(-231.329+7.187*j,75.832,90,'Clay',j*2)
    for i in [-1,1]:
        k=m.counter(-227.613+i*3.032,78.354,0 if i<0 else 180)
        k.item('SpiritGranary',-.037,-.67,.756,12*i)
        k.item('SpiritStove',.062,.571,.542,-12*i)
        m.part('Pottery',-227.613+i*3.013,84.778)
        m.box(-227.613+i*3.013,84.778,1.02,1.038,1.112)
    # The funeral band and green stove are a matched set. Their names and
    # the mark on the underside are available to a later conversation.
    b=m.counter(-231.128,83.198,-90)
    b.item('ClayPlayers',0,.124,.868,-7)
    b.box(0.,0.,.735,1.863,.89)
    b.item('CloudUrn',.087,-.786,.573,32)
    b.item('MoonIngots',-.183,.996,.184)
    m.screen(-231.26,85.611,-90,'ScreenHorses')
    m.shelf(-221.847,84.918,180,'Clay',0)
    m.shelf(-221.823,77.471,180,'Clay',4)
    # Kiln door and workshop forecourt
    for x,y,yaw in [(-232.133,90.134,14),(-231.998,94.991,-17)]:
        m.figure('GreyKiln',x,y,yaw,2.824,2.686)
        p=m.fit(x,y,yaw)
        p.light(1.229,0,.693,459.,4.726,(1.,.118,.026))
        p.sand(1.341,.481)
        p.wood(-.26,1.875,90,.76)
    m.screen(-221.876,91.698,177)
    register(m)
    m.part('Pottery',-224.766,93.192)
    m.box(-224.766,93.192,1.,1.,1.)
    m.light(-224.948,92.843,2.57,164.,5.62)
    for x,y in [(-230.223,99.439),(-224.36,101.03),(-225.267,104.697),(-229.99,104.811)]:
        m.part('Pottery',x,y,a=x*4.)
        m.box(x,y,1.044,1.028,1.063)
    m.shelf(-231.493,106.841,-90,'Clay',1)
    m.shelf(-224.123,106.809,-90,'Clay',4)
    m.shelf(-231.428,97.784,90,'Clay',3)
    m.shelf(-221.831,104.865,180,'Clay',5)
    m.shelf(-233.491,103.822,0,'Clay',2)
    k=m.counter(-231.897,103.856)
    k.item('CedarTools',-.023,-.548,.773)
    k.item('VarnishSet',.029,.285,.293)
    k.item('VarnishSet',-.184,.993,.411,-26)
    m.screen(-224.32,98.901,63,'ScreenHorses')
    m.sand(-232.793,101.908)
    # The mezzanine above the kiln keeps a broad axial passage for
    # porters, two dead-end balconies for consultation and tallying.
    for i in range(3):
        x=-231.503+3.966*i
        t.shelf(x,97.774,90,'Clay',i*2)
        t.shelf(x,106.796,-90,'Quiet',i)
    t.screen(-227.6,104.152,-90)
    t.screen(-227.56,99.204,90,'ScreenFerry')
    for i in [-1,1]:
        x=-227.594+4.115*i
        t.figure('EarthKeeper' if i<0 else 'HorseGuardian',x,99.422,112+i*29,1.77,1.141)
        b=t.counter(x,104.633,-90)
        b.item('ClayPlayers',0,.262,.827,12*i)
        b.item('FoilMoney',-.062,-.864,.171)
        b.item('MoonIngots',.176,.957,.154)
        t.light(x,103.311,1.45,136.,4.418)
    t.sand(-230.063,103.954)
    t.sand(-225.185,103.946)

def cypress(m):
    # Carved and plain stock are separated by fine screens. The steps
    # from the main market reach a side door as well as the shop front.
    m.screen(-255.576,73.859,-67)
    m.screen(-244.481,73.761,-116)
    for i in [-1,1]:
        x=-249.82+3.304*i
        m.lily(x,73.799,-90-16*i,2.041)
        m.sand(x+.77*i,73.816)
        m.sand(x+.077*i,72.939,s=.616)
        m.light(x-.973*i,72.835,1.997,223.,4.98)
        m.coffin(-249.82+4.096*i,78.719,3*i)
        m.coffin(-249.82+7.96*i,77.832,90)
        m.coffin(-249.82+4.053*i,83.678,-7*i,False)
        m.screen(-249.82+3.821*i,76.104,90,'ScreenCypress' if i==1 else 'Screen')
        m.shelf(-249.82+3.89*i,85.838,-90,'Timber',i)
        m.umbrella(x+4.461*i,84.606,3.263)
        m.part('Castoff',x+4.392*i,84.704,22)
    m.shelf(-258.708,81.07,0,'Timber',3)
    m.lily(-258.43,83.549,-18,1.993)
    for i in [-1,1]:
        m.sand(-249.82+i*1.973,76.533)
        m.sand(-249.82+i*6.312,78.199)
    # Side yard. The outdoor horse is being fitted with treenails.
    for i in (-1,1):
        x=-249.82+3.796*i
        m.wood(x,87.979,90,.866)
        m.wood(x,95.556,90,.918)
        m.coffin(x,92.364,-83 if i<0 else 77,False)
        bench=m.counter(-249.82+6.814*i,92.701,0 if i<0 else 180)
        bench.item('CedarTools',-.031,.611,.707)
        bench.item('JackPlane',.091,-.529,.246,21)
        bench.item('VarnishSet',-.16,-.976,.221,8)
        m.light(x+1.733*i,91.453,2.756,378.,6.211)
    # The lacquer shop has working aisles in both directions.
    m.wood(-257.956,105.701,3,.869)
    m.shelf(-258.584,99.724,0,'Timber',1)
    for i in (-1,1):
        x=-249.82+3.46*i
        m.shelf(x,106.73,-90,'Timber',2)
        m.shelf(x,97.793,90,'Timber',3)
        m.coffin(x,99.633,6*i,i>0)
        m.coffin(x+1.772*i,104.663,-5*i,i<0)
        bench=m.counter(x-i*.804,104.598,-90,length=.861)
        bench.item('VarnishSet',.021,-.598,.413,-16)
        bench.item('VarnishSet',-.073,.695,.317,21)
        bench.item('JackPlane',.099,.057,.238)
        m.sand(-249.82+6.116*i,99.629,s=.731)
    m.screen(-241.528,104.612,157)
    m.screen(-243.387,99.583,122)
    # The stockyard can become a chase route. Nothing spans its centre.
    for i in range(3):
        m.wood(-257.932,110.166+3.001*i,4.-i*3.,1.043)
        m.wood(-256.779,110.533+3.042*i,-2.,.987)
    m.wood(-244.08,109.984,87,.861)
    m.wood(-244.288,117.211,-86,1.239)
    m.screen(-252.673,117.046,-101,'Pennant')
    m.screen(-247.093,117.22,-81,'Pennant')
    # The two galleries do not repeat the showroom. One side is bulk
    # storage and planks. The other is a raised divining screen.
    for j in range(3):
        y=120.254+j*1.477
        for x in [-253.776,-245.786]:
            m.wood(x,y,90,1.226)
    m.lily(-257.671,120.527,59,2.047)
    for i in (-1,1):
        x=-249.82+3.516*i
        m.shelf(x,133.166,-90,'Timber',1)
        m.coffin(x,130.321,90,False)
        m.sand(-249.82+6.973*i,124.234)
        m.sand(-249.82+6.971*i,127.949)
    m.screen(-249.82,129.258,-90,'ScreenCypress')
    m.shelf(-258.603,131.557,0,'Timber',0)
    m.shelf(-241.376,130.629,180,'Timber',3)
    m.screen(-241.699,122.881,180,'Reeds')
    m.lily(-258.449,128.24,-19)
    m.umbrella(-242.269,132.917)

def grove(m):
    # Small vigil hall at the end of the lane. The empty memorial slot
    # faces the chair. Screens protect the two rear exchanges from view.
    for side in (-1,1):
        x=-206.18+side*3.133
        m.lily(x,117.652,-90-17*side,2.396)
        m.sand(x+.796*side,117.772)
        m.screen(x+2.731*side,117.967,side*-25.-90,'Pennant')
        m.light(x-.78*side,117.491,2.19,231.,5.013,(.677,.771,1.))
        m.screen(x,121.133,90+side*-27,'ScreenLotus' if side==-1 else 'ScreenFerry')
        m.shelf(x+4.339*side,119.984,90,'Quiet',1)
        m.part('Hang',x,122.67,90)
        m.sand(x+.664*side,122.716)
        m.figure('WhiteMatron' if side==1 else 'WhiteBachelor',x-.079*side,122.854,
                 90.+side*39.,1.936)
        m.screen(x+1.923*side,123.235,0 if side<0 else 180,'Pall')
        m.part('Castoff',x,129.276,32*side)
        m.screen(x,130.54,-80*side)
        m.lily(x-.713*side,129.827,-90.-52.*side)
        m.item('WickPagoda',x+.506*side,132.332,2.722,-17*side)
        m.box(x+.506*side,132.332,.85,.857,2.726)
        m.screen(-206.18+side*8.73,126.10,4*side,'Pall')
    # The central altar is meant to be approached, including from behind.
    m.screen(-206.18,120.183,-90,'Pall')
    m.screen(-206.18,128.964,-90,'Pall')
    bench=m.counter(-206.18,130.476,-90,1.265,1.55,1.38)
    bench.part('Tablet',-.038,0.)
    bench.item('FoilMoney',.237,-1.451,.162,-7)
    bench.item('MoonIngots',.069,1.463,.189,7)
    m.sand(-206.184,129.991,1.028,.572)
    m.light(-206.186,129.293,1.91,223.,4.152)
    m.shelf(-206.183,133.191,-90,'Quiet',1)
    m.shelf(-215.934,122.247,0,'Quiet',0)
    m.shelf(-196.117,122.429,180,'Paper',2)
    m.shelf(-196.153,130.443,180,'Clay',3)
    m.coffin(-214.346,131.547,90,True)
    m.screen(-214.178,129.305,-90)
    m.light(-213.45,132.373,1.618,261.,4.47,(.867,.302,.15))
    m.item('FrostChair',-198.586,130.911,2.24,-94)
    m.box(-198.581,130.893,1.922,2.035,2.19)
    m.screen(-198.564,128.783,-88,'ScreenLotus')
    # A low wick on the viewing side of the painted leaves.
    m.sand(-197.106,127.229,s=.714)
    m.light(-198.091,127.285,1.33,185.,3.702,(.72,.818,.91))
    m.figure('WickSister',-197.014,131.082,165,1.848)
    m.light(-198.413,132.291,1.91,291.,5.427,(.293,.705,.884))
    # The tail water is below the street. Prayers and lamps catch in the
    # lee of the two falls rather than drifting across the walk.
    for y,face,h in SPOUTS:
        m.item('CopperChui',face,y,h,z=MOUTH,r=47,shade=True)
        m.w.row('lamp','Basin',m.point(face+1.087,y-.244,MOUTH+.708),0,(.428,.827,.882),311.,5.74)
    m.item('FerrySlate',-237.168,127.529,2.793,z=.521,s=(.781,1.036,1.),r=49,shade=True)
    m.w.row('lamp','Basin',m.point(-235.661,126.571,2.544),0,(1.,.695,.393),471.,5.977)
    # Reuse the crag in broken runs below the ropes, leaving the
    # passage and every sightline from the upper doors unobstructed.
    rim=[(-234.53,121.006,0.,.965),(-234.738,127.561,0.,.837),
         (-234.821,129.375,-8.,.749),(-234.589,134.331,19.,.983),
         (-233.571,134.945,-87.,1.139),(-230.906,134.961,-92.,.687),
         (-226.338,134.753,-88.,.864),(-222.331,134.881,-110.,.969),
         (-221.872,132.994,192.,.943),(-221.946,121.615,167.,.731),
         (-233.486,119.997,99.,.961),(-231.862,119.935,84.,.669),
         (-226.171,119.945,93.,.809),(-224.196,120.118,72.,.764)]
    for j,(x,y,a,h) in enumerate(rim):
        m.item('FlutedShelf',x,y,h,a,-.902,s=(.786,1.847+.15*cos(3.25*j),1.),r=49)
    # The same seven people as the clay window, seen from the hall.
    # Ears of paper open around a wick for each person accounted for.
    for dy in (-1.135,1.135):
        m.w.row('lamp','Basin',m.point(POOL[1]+.043,(POOL[2]+POOL[3])*.5+dy,1.49),
                0,(1.,.671,.371),35.,2.379)
    for i,_,p,s,missing in flower_row():
        x,y,_=p
        lit=2 if missing else 6
        m.w.bay('PaleWake',p,27.*i,(s,s,s),r=52,shadow=False,ash=lit)
        m.w.bay('PaleBud',p,27.*i,(s,s,s),r=52,shadow=False,ash=7-lit)
        m.w.row('lamp','Returned' if lit==6 else 'Missing',(x,y,BED+.238),0,
                (1.,.378,.103),157.+32.*s,3.091)
    for i in range(13):
        x=-224.956+.88*(1 if i%3==0 else -1)*sin(2.3963*i)
        y=121.053+12.781*(.5+.5*cos(5.1277*i))
        k=.462+.175*sin(i*3.194)
        m.w.bay('DuskShrine',(x,y,BED-.668),i*37.,(k,k,k),r=32,shadow=False)
    for j in range(3):
        x=-231.09+.401*cos(j*4.6)
        m.item('ColdBoat',x,123.381+j*4.043,.703+.063*j,17.*j-18.,-.664)
        m.light(x,123.069+j*4.033,.203,115.,3.767,(.248,.726,.862))
    for x,y in [(-234.948,119.54),(-221.458,119.52),(-221.471,135.348),(-235.237,135.349)]:
        m.item('CranePair',x,y,1.258,90 if y>125 else -90,.124)
        m.light(x+.256,y-.589,1.101,187.,4.03,(.434,.718,.871))
    for y in [123.686,131.44]:
        m.light(-233.257,y,1.717,554.,5.637,(.356,.75,.765))
    for x in (-231.953,-225.873):
        m.item('WickPagoda',x,138.176,3.912)
        m.box(x,138.183,1.235,1.217,3.613)
        m.light(x+.111,137.143,1.78,327.,5.764,(.474,.729,1.))
    m.screen(-226.091,117.935,-90,'Pennant')
    m.screen(-230.813,117.868,-90,'Pennant')
    m.figure('PaperChanter',-228.761,118.87,86,1.878)
    m.sand(-228.167,118.427)
    m.span(-227.92,116.584,90)
    m.part('Castoff',-223.591,117.863,97)

def author(w):
    lights(w)
    m,t=Display(w,BED),Display(w,NOOK)
    audit=m.counter(-201.662,65.508,180,depth=1.148)
    audit.item('NightLedger',-.1,.01,.891,r=45)
    audit.item('MoonIngots',.033,-.808,.261,-13.)
    audit.part('Ledger',-.09,.826,12.)
    audit.light(.172,.631,1.623,199.,4.212)
    snow(m)
    archive(t)
    potter(m,t)
    cypress(t)
    grove(m)
