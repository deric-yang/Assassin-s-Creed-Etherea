"""One authoritative dressing plan shared by the Unreal map and Blender city file.
Lengths in metres. +X looks through the gate, positive yaw turns towards the downstream bank.
"""
from town import *
from math import pi,ceil
import random,collections,passage,wares,primers
SHOWPIECE={'Rainbow','Reed','Rise','Merlon','Lookout','Gate','Portal','Harvest'}
EFFECTS={'PinwheelLamp','SoundingLamp','SchoolLamp','ApricotLamp','CraneHeart','CraneSunWing','CraneShadeWing','CraneBow','CraneMask','CraneTip','CranePinLeg','CraneFarLeg','CraneThread','CraneReel','CraneTassel','CraneCup','CranePearl','CraneNest','CraneGleam','CraneShuttle',
         'PalmRubber','SunLion','LionMoon','LionCloud','LionLeaf','LionLip','LionFringe','LionCurl','LionBoot','RedStaves','LionStick','WheelPearl','PearlReed',
         'ApricotFan','SwallowFan','KingfisherFan','BirdCrown','BirdSwim','TideRill','FeastFlow','PeachRain','IndigoRain','HoneyRain','MintRain','LadleSpill','LampRipple','Vapour','Spatter','Froth','Cinders','Rain','Leaves','Ritual','Drift',
         'FallsGallery','FallsShade','FallsGable','FallsRidge','FallsDyers','FallsWheel','FallsSpring','PaleSpring','DuskShaft','DuskSpring','MistDischarge','MistBreath'} | primers.EFFECTS
def axes(yaw):
    return (cos(radians(yaw)),sin(radians(yaw)))
def local(origin,yaw,u,v,h=0):
    c,s=axes(yaw);x,y,z=origin
    return x+c*u-s*v,y+s*u+c*v,z+h
class Scheme:
    def __init__(self,town):
        self.town=town
        self.things=[]
        self.lights=[]
        self.solids=[]
        self.rng=random.Random(11261002)
        self.spans()
        self.buildings()
        self.paper_street()
        self.towpath()
        self.ward()
        self.outskirts()
        self.green()
        self.splash()
        dye_yard.place(self)
        self.horizon()
        from foothill import arrange
        arrange(self)
        import peony
        peony.place(self)
        import flag_walk
        flag_walk.place(self)
        import landing_plan
        landing_plan.place(self)
        import watch
        watch.place(self)
        import mountain
        mountain.place(self)
        import gleam
        gleam.arrange(self)
        import sutra_plan
        sutra_plan.place(self)
        import planting
        planting.around(self)
        import trusses
        trusses.place(self)
        import precincts
        precincts.place(self)
        import cornlands
        cornlands.place(self)
        import posts
        posts.place(self)
        import forks
        forks.place(self)
        import ward_roofs
        ward_roofs.arrange(self)
        import noodle_lane
        noodle_lane.install(self)
        import bailey
        bailey.install(self)
        import terrace_copse
        terrace_copse.adjust(self.things)
        import bow_quay
        bow_quay.sweep(self)
        from moon_well import regraft
        regraft(self.things)
    def put(self,key,p,yaw=0,s=1,folder='Wharf',limit=0,pitch=0,roll=0,shadow=True):
        size=(s,s,s) if isinstance(s,(float,int)) else s
        self.things.append(dict(mesh=key,p=tuple(p),yaw=yaw,pitch=pitch,roll=roll,scale=size,folder=folder,cull=limit,shadow=shadow))
    def glow(self,p,lm=280,r=4.65,t=2410,colour=None):
        light=dict(p=p,lumens=lm,radius=r,temperature=t)
        if colour:light['colour']=colour
        self.lights.append(light)
    def block(self,name,p,size,yaw=0):
        self.solids.append(dict(name=name,p=p,size=size,yaw=yaw))
    def spans(self):
        for mesh,mid in [('Rainbow',0),('Reed',-62)]:
            self.put(mesh,(0,mid,0),folder='Crossings')
            L,H,w=(17,4.55,8.6) if mid==0 else (15,3.5,4.8)
            for i in [-1,1]:
                for j in [-1,1]:
                    x=i*(11*L/12-.216)
                    self.glow((x,mid+j*(w/2-.923),crown(x,mid)+2.53),324,4.82)
        for mesh,p,yaw in [('Gate',(57.5,0,10.6),0),('Portal',(57.5,0,0),0),('Rise',(51.35,35,0),-90),
                           ('Rise',(63.65,-44,0),90),('Lookout',(51.15,0,10.6),0)]:
            self.put(mesh,p,yaw,folder='Rampart')
        self.put('Tilers',(-35.10,-4.80,0.),0,folder='Tea Road')
        self.put('Harvest',(39,0,0),folder='Story')
        # The tower framing, pendant screens and brass rings are part of the mesh.
        for side in [-1,1]:
            self.glow((57.5+side*4.92,-1.85,13.93),609,6.3)
            self.glow((57.5+side*4.92,1.85,13.93),609,6.3)
            for sign in [-1,1]:
                self.glow((57.5+side*5.03,sign*4.9,4.306),740,7.1,2250)
                self.glow((57.5+side*5.16,sign*4.03,8.45),533,5.6,2010)
        self.glow((57.5,0,4.412),450,7.5,2730)
        for r in self.town.boxes:
            p=r['p'];size=r['size']
            x,y,z=p;dx,dy,dz=size
            name=r['name']
            if name.startswith('Loft_') and name[-1].isnumeric():
                i=int(name[-1])
                if i<2:
                    h=dz/(i+1)
                    for k in range(i+1):
                        self.put('Stack',(x,y,k*h),0,(dx/1.79,dy/3.04,h/1.066),'Lofts')
                else:self.put('DryingLoft',(x,y,0),0,(dx/5.94,1,1),'Lofts')
            if name in ['Wall_Battlement','Wall_Parapet','Limit_Lane','Limit_Yard']:
                cap=name.startswith('Limit')
                asset='Coping' if cap else 'Merlon'
                yaw=90 if dx>dy else 0
                span=max(dx,dy);n=round(span/(2.82 if cap else 2.4))
                for j in range(n):
                    q=span*((j+.5)/n-.5)
                    pos=local((x,y,z+(dz*.5 if cap else -dz*.5)),yaw,0,q)
                    self.put(asset,pos,yaw,(1,span/n/(2.82 if cap else 2.4),1),'Walls',88 if cap else 0)
            if name=='Lamp_Pole':
                a=-90 if y>0 else 90
                self.put('Beacon',(x,y,0),a,folder='Lamps')
                self.glow(local((x,y,0),a,.783,0,3.67),527,6.21)
    def willow_court(self):
        f='Tea Road/Willow Court'
        for mesh in ('TeaFloors','TeaLattice','WillowShades','TeaShop'):
            self.put(mesh,(-24.,10.35,0),folder=f,limit=62 if mesh=='TeaShop' else 0)
        for key in ('LotusBed','LotusBank','StillPool'):
            self.put(key,(-24.,10.35,0),folder=f+'/Garden',limit=49,shadow=key!='StillPool')
        for x,y,a,k in [(-27.716,19.846,125,.916),(-23.216,19.98,0,.835),(-25.038,19.783,1,.671),
                        (-27.971,16.429,79,.59),(-22.109,19.772,174,.579)]:
            self.put('Thicket',(x,y,-.056),a,k,f+'/Garden',61)
        for x,y,k in [(-27.597,17.309,.74),(-26.557,19.435,.69),(-24.443,19.741,.72),(-23.612,19.322,.621),
                      (-22.546,19.618,.81),(-27.796,15.346,.54),(-22.298,18.802,.64)]:
            self.put('Plantain',(x,y,-.018),32,k,f+'/Garden',33)
        self.put('Leaves',(-24.993,17.562,.423),28,.943,'Rain/Leaves',21,shadow=False)
        self.put('LeafDrift',(-24.474,15.184,.002),94,.701,f,25,shadow=False)
        self.put('WillowCrown',(-23.77,10.13,0),-90,folder=f)
        for x,y,a in [(-23.77,4.935,-90),(-23.77,15.326,90)]:
            self.put('FallsRidge',(x,y,.013),a,(1.,1.28,1.),'Rain/Tea Road',23,shadow=False)
        for p,lit,reach,temp in [((-26.609,5.986,2.452),250,3.72,1991),((-24.19,5.822,2.387),118,3.11,2031),
                        ((-23.907,8.402,2.644),107,3.81,2220),((-26.769,13.474,2.591),153,4.11,2120),
                        ((-21.669,13.873,2.648),179,4.81,2360),((-20.374,10.369,2.681),115,3.8,2160),
                        ((-20.828,7.691,1.072),127,2.439,1860),((-22.408,13.184,5.479),176,4.29,2180),
                        ((-26.292,12.961,5.993),121,4.139,2140),((-23.913,10.923,5.612),114,3.73,2180),
                        ((-23.748,5.163,4.492),206,4.6,1920)]:
            self.glow(p,lit,reach,temp)
        for x in (-21.02,-20.31):
            self.put('Vapour',(x,7.29,1.627),0,.427,'Steam',17,shadow=False)
        self.put('LeafDrift',(-25.871,6.057,.008),97,.73,f,17,shadow=False)
        self.put('Plantain',(-28.3,6.3,0.),29,.815,f,19,shadow=False)
        self.put('Plantain',(-19.542,9.771,0.),24,.627,f,19,shadow=False)
    def standards(self,x,y,z,w,f=1.,height=1.):
        # The rope has a slight windward billow in Blender. Place the tether
        # and the centre of its lashing exactly at each end of the curve.
        for sign in (-1,1):
            X=x+sign*.183*sin(7.)*f;Y=y+sign*w*.5
            opening=z+.916*height
            self.put('Tether',(X,Y,0.),0,(1.,1.,opening/5.),'Cross street lamps',80)
            self.block('Tether',(X,Y,opening/2),(.176,.176,opening))
    def paper_street(self):
        folder='Paper Street/'
        for key in ('PaperSteps','LowerSteps','PaperBridge','PaperGoods','PaperStalls'):
            self.put(key,(-43.,-33.,0),folder=folder+'Stone and board')
        for key in ('PaperVines','PaperLean','PaperYard'):
            self.put(key,(-43.,-33.,0),folder=folder+'Weathering',limit=51 if key!='PaperYard' else 29)
        for x,y,z,w,d,h in [(-41.083,-35.932,3.45,.641,.699,.91),(-40.137,-36.006,3.45,1.133,.518,.533),
                            (-39.012,-36.081,3.45,.41,.41,.455),(-40.444,-30.539,3.45,1.721,.519,.426),
                            (-26.701,-35.94,.014,1.035,.401,.412)]:
            self.block('Stair pottery',(x,y,z+h/2),(w,d,h))
        self.put('CrossGallery',(paper_walk.GALLERY,paper_walk.LANE,0.),folder=folder+'Passage')
        red=(1.,.165,.042)
        for k,c,a,d,w,sty in paper_walk.building_specs():
            self.put('Paper'+k,c,a,folder=folder+'Shops')
            sill,deck,z,rise,hood,n,lamps=sty
            for u,j in lamps:
                self.glow(local(c,a,.5*d+hood+.16,w*u,z-.636-.357*j),
                          384 if j>2 else 271,4.071,2240,None if k in ('Kite','Rear') else red)
        for y in (-35.94,-30.71):
            self.glow((-38.226,y,8.826),234,3.754,2190,red)
        self.glow((-40.024,-30.623,6.241),391,4.26,2041,red)
        for q in (-1,1):self.glow((-55.882,-33.23+q*1.427,7.651),278,3.41,2470)
        for x,y,w,d,h in [(-56.297,-33.23,.593,2.864,.82), (-56.772,-35.694,1.122,1.393,2.77),
                            (-56.924,-31.139,.825,1.029,2.21),(-53.911,-30.586,.735,.738,.892),
                            (-52.733,-38.26,.965,.87,1.151),(-48.972,-38.16,.831,.732,.97),
                            (-49.95,-30.542,1.085,.947,1.151),(-47.356,-30.682,.689,.632,.834)]:
            self.block('Shop stock',(x,y,5.43+h*.5),(w,d,h))
        for x in (-34.134,-32.574):self.block('Indigo',(x,-31.021,1.761),(.681,.681,.462))
        self.glow((-40.037,-35.887,6.183),296,4.13,2141,red)
        for kind,x,y,z,a,length in [('Gallery',-38.655,-33.23,3.487,0,5.318),
                                    ('Gallery',-41.512,-33.22,3.481,180,5.314),
                                    ('Gable',-33.116,-30.734,1.535,-90,2.879),
                                    ('Gable',-33.191,-35.756,1.535,90,2.779),
                                    ('Ridge',-33.16,-31.472,1.539,-90,2.947),
                                    ('Ridge',-32.99,-35.019,1.539,90,2.937),
                                    ('Gallery',-55.862,-35.324,5.445,0,1.627),
                                    ('Gallery',-55.862,-31.124,5.445,0,1.627),
                                    ('Gallery',-49.16,-37.49,5.444,90,7.318),
                                    ('Gallery',-49.286,-31.389,5.436,-90,7.59),
                                    ('Gable',-26.91,-30.88,.014,-90,2.836)]:
            self.put('Falls'+kind,(x,y,z),a,(1,length/8.16,1),'Rain/Paper Street',23,shadow=False)
        for x,y,z,l,w in [(-49.6,-33.438,5.448,8.84,4.45),(-33.167,-33.242,1.545,3.08,4.31),
                           (-55.526,-41.491,3.64,3.56,2.21),(-55.433,-48.04,1.829,3.63,2.73)]:
            self.put('Spatter',(x,y,z),0,(l/12.,w/12.,1.),'Rain/Stones',18,shadow=False)
        self.put('Ritual',(-35.46,-33.17,2.117),0,1.,'Rain/Offerings',26,shadow=False)
    def buildings(self):
        for j,row in enumerate(self.town.shops):
            if row.get('replaced'):
                self.rng.uniform(.393,.987)
                self.rng.uniform(.393,.987)
                continue
            if tea_house.special(row):
                self.willow_court()
                # Preserve the same random stream for the remaining lanes.
                self.rng.uniform(.393,.987)
                self.rng.uniform(.393,.987)
                continue
            x,y,w,d,a=[row[k] for k in ['x','y','w','d','yaw']]
            lv=row['levels'];k=row['kind']%8
            base=(x,y,0.)
            sx=d/8.4;sy=w/8.4
            from shared_walls import suffix
            side=suffix(row,self.town.shops)
            from trusses import open_bay
            module=('SundryLoft' if j%2 else 'CottonLoft') if open_bay(row) else 'Shop'+str(lv)+'_'+str(k)+side
            from roof_returns import named
            self.put(named(row) or module,base,a,(sx,sy,1),'Shops/'+row['name'])
            def q(u,v,h=0):return local(base,a,u*sx,v*sy,h)
            self.put('Kerb',q(4.42,0),a,(sx,sy,1),'Shop thresholds',36)
            if lv==2:
                self.put('FallsGallery',q(4.987,0),a,(1,sy,1),'Rain/Eaves',19,shadow=False)
                self.put('FallsRidge',q(5.391,0),a,(1,sy,1),'Rain/Eaves',21,shadow=False)
            elif k in (2,4,5):self.put('FallsShade',q(5.119,0),a,(1,sy,1),'Rain/Eaves',18,shadow=False)
            else:self.put('FallsGable',q(5.393,0),a,(1,sy,1),'Rain/Eaves',19,shadow=False)
            # One actual warm source in the doorway. The other paper lanterns flicker in the shader.
            a0=1 if j%2 else -1
            if row['name'] in ('TeaRoad','BridgeStreet','InnerMarket','DyersBank','Guild','OilLane','NorthYard'):
                self.glow(q(4.906,3.325*a0,2.083),222 if k%2 else 315,4.6,2100 if k%2 else 2510)
            if row['name'] in ('TeaRoad','BridgeStreet','InnerMarket','DyersBank'):
                self.glow(q(2.765,2.617*(1 if k in (0,1,3,6) else -1),2.03),132,3.1,2670)
                if lv==2:self.glow(q(4.33,-3.306*a0,5.328),199,3.61,2290)
            if row['name'] in ('TeaRoad','DyersBank','BridgeStreet','OilLane','NorthYard','InnerMarket'):
                # The physical threshold ends just before the gutter, so the player steps onto it.
                self.block('Doorstep',q(3.794,0,.108),(.902*sx,w-.112,.215),a)
                self.block('Porch',q(3.542,0,.162),(.704*sx,w-.086,.324),a)
            for sign in [-1,1]:
                self.put('Plantain',q(4.253,sign*4.036,-.012),a+sign*41,self.rng.uniform(.393,.987),'Ground cover',31,shadow=False)
            if j%3==0:self.put('LeafDrift',q(5.246,-2.214),a,.79,'Ground cover',21,shadow=False)
        assert len(self.town.stands)==len(wares.PITCHES)
        for i,row in enumerate(self.town.stands):
            q=wares.check(i,row)
            x,y,w,a=[row[j] for j in ['x','y','w','yaw']]
            base=(x,y,crown(x,y))
            def site(u,v,h):
                return local(base,a,u,v*w/3.1,h)
            self.put(q.mesh,base,a,(1,w/3.1,1),'Pitches',84 if q.owner==37 else 78)
            for key,anchor in [('Vapour',q.steam),('Cinders',q.flame)]:
                if anchor:
                    self.put(key,site(*anchor[:3]),a,anchor[3],
                             'Steam' if q.steam else 'Motes',34 if q.steam else 26,shadow=False)
            light=wares.light(i)
            self.glow(site(*light[:3]),*light[3:])
        for x,y,z,span in [(-39.45,0,4.005,14.31),(-23.9,0,4.172,13.47),(27,0,5.392,17.39),
                          (42,0,5.016,17.509),(70.94,0,4.678,14.33),(91.7,0,5.13,16.38),
                          (103.4,0,4.721,14.636),(85.1,-36,4.3,10.88),(98,36,4.31,11.971)]:
            self.put('FestivalLine',(x,y,z),0,(1,span/11.2,1),'Cross street lamps',80)
            self.standards(x,y,z,span)
            self.glow((x,0.+y,z-.531),312,5.5)
    def goods(self,label,x,y,z=0,a=0,s=1):
        self.put(label,(x,y,z),a,s,'Market goods',47)
        dims={'Jars':(.844,1.04,.55),'Store':(1.622,1.346,1.422),'Bales':(1.035,1.092,1.09),
              'Cargo':(1.701,1.501,.985),'TeaTable':(1.513,1.526,.751)}
        if label in dims:
            l,w,h=[v*s for v in dims[label]]
            self.block('Goods',(x,y,z+h*.5),(l,w,h),a)
    def towpath(self):
        import canal
        for i,name in enumerate(canal.WHARF_CRAFT,8):
            if name in ('WickerBoat','FishingDory'):
                self.put('Hitch',canal.mooring(i),90 if i%2==0 else -90,1,'Wharf/Posts',84)
        for side in [-1,1]:
            for y,span,cut in WHARVES:
                high=-.36
                n=round(span/3.14)
                a=0 if side>0 else 180
                for low,upper in wharf_sides(y,span,cut):
                    count=max(1,round((upper-low)/3.2))
                    step=(upper-low)/count
                    for j in range(count):
                        key='WharfFloor'+str((j+int(abs(y))+side)%3)
                        self.put(key,(side*9.2,low+(j+.5)*step,high),a,(1,step/3.2,1),'Wharf/Timbers')
                for i in range(n):
                    self.put('WharfStone',(side*11.965,y+((i+.5)/n-.5)*span,0.),a,(1,span/n/3.2,1),'Wharf/Stone')
                if cut is not None:
                    self.put('WaterStair',(side*SLIP_X,cut,SLIP_Z),a,folder='Wharf/Steps')
                    for sy in (-1,1):
                        self.block('Rail',(side*10.824,cut+sy*.964,-.66),(2.237,.143,1.857))
                for i in range(n+1):
                    yy=y+(i/n-.5)*(span-.19)
                    self.put('Pier',(side*9.29,yy,high),0,1,'Wharf',79)
                    self.block('Pier',(side*9.29,yy,high+.299),(.298,.298,.63))
                    is_beacon=abs((yy-cut)*side-1.54)<.224 if cut is not None else i==1
                    seats=y==49 and i==3
                    speaker=y==49 and i==(4 if side>0 else 2)
                    if seats:
                        self.put('SouthChime',(side*9.29,yy,high),a,1,'Wharf/Lamps',86)
                        self.glow((side*8.485,yy,high+2.782),672,5.91,2890)
                    elif is_beacon or speaker or i==(n if side<0 else 0):
                        self.put('WharfBeacon',(side*9.29,yy,high),a,1,'Wharf/Lamps',80)
                        self.glow((side*9.25,yy+.82*side,1.592),274 if speaker else 326,4.809 if speaker else 4.03,2590 if speaker else 2310)
                    if i==n:continue
                    m=y+((i+.5)/n-.5)*span
                    if cut is not None and abs(m-cut)<1.1:continue
                    if side==1 and y==20 and i==3:continue  # plank to the lighter
                    if passage.berth(side,y,i):
                        # Open landing. ARiverPassage supplies the ramp and
                        # the tapered deck when the ferry is tied up.
                        continue
                    self.put('WharfLip',(side*9.197,m,high),0,(1,span/n/3.116,1),'Wharf',65)
                    my=y+((i+.5)/n-.5)*(span-.19)
                    net=(i==0 and ((side<0 and y!=20) or y==49)) or (i==n-1 and y==-38. and side>0)
                    self.put('HerringNet' if net else 'QuayLine',(side*9.29,my,high),a,(1,(span-.19)/n/3.2,1),'Wharf/Nets' if net else 'Wharf/Lines',65)
                    self.block('Line',(side*9.29,my,high+.177),(.162,(span-.19)/n,.407 if not net else 1.372))
                for k in [-1,1]:
                    part=self.rng.choice(['Bales','Store','Jars','Cargo'])
                    angle=self.rng.uniform(-11,14)
                    end=y+k*(span/2-1.27)
                    if cut is not None and not (side>0 and y==20 and k<0):continue
                    if (y==20 and k==-1) or (side>0 and y==49 and k==1) or (side<0 and y==-38 and k==1):
                        self.put('FishStand',(side*10.68,end,high),a+90+(angle*.36),1,'Wharf/Market',52)
                        self.block('Goods',(side*10.891,end,.051),(1.419,1.622,.809),angle*.36)
                    else:self.goods(part,side*10.709,end,high,angle,.92)
                if cut is None:self.put('Jars',(11.37*side,y+1.381,high),23,.76,'Wharf',45)

            for yy in [-82.9,-70.2,-55.1,-52.43,-48.4,-25.616,-24.07,-13.6,-8.1,7.91,11.19,28.35,34.09,38.1,57.55,73.2]:
                self.put('Rushes',(side*self.rng.uniform(12.36,12.69),yy,-1.89),0,self.rng.uniform(.821,1.29),'Wet bank',55)
            for y in (-57.6,-47.7,-24.6,-18.53,-9.22,10.84,21.61,30.2,43.85,53.43,65.94):
                self.put('LeafDrift',(side*13.94,y,.019),self.rng.uniform(-11,11),self.rng.uniform(.735,1.18),'Ground cover',26,shadow=False)
                self.put('Plantain',(side*13.316,y+.33,.02),40,.762,'Wet bank',33)
    def ward(self):
        # Cargo leans against the back walls. Leave the timed market turns and the bridge entrances free.
        props=[
          ('Jars',-36.16,-5.779,9,.847),('Bales',-31.82,5.94,-13,.789),('Store',-39.65,6.13,0,.946),
          ('Jars',-24.5,5.94,11,.688),('TeaTable',-44.64,-4.84,-21,.961),('Store',-52.2,-6.06,3,1),
          ('Store',21.84,9.316,2,.819),('Cargo',24.36,-7.827,2,.69),('Bales',29.263,-7.644,6,.735),
          ('Store',39.496,-7.781,1,.844),('Jars',43.532,-7.852,3,.91),('Jars',32.145,7.985,-5,.698),
          ('Store',44.786,7.24,15,.83),('Jars',51.31,-7.826,-13,1.124),('Bales',51.963,8.531,-12,.91),
          ('Store',50.996,10.033,0,.888),('Store',51.43,39.61,1,.794),('Bales',50.49,40.34,28,1.126),
          ('Store',64.53,7.513,-9,.957),('TeaTable',74.17,5.763,9,.824),('Jars',76.853,-5.484,-18,.852),
          ('Bales',83.651,6.207,0,.832),('Store',98.83,-5.91,11,.91),('Jars',105.774,-5.686,2,.886),
          ('Cargo',114.481,5.76,0,.833),('Jars',118.94,-5.871,1,.746),('TeaTable',122.852,-5.128,-9,.91),
          ('Bales',71.14,-32.71,8,.76),('Store',111.05,-39.6,13,.927),('Cargo',110.62,-32.19,3,1),
          ('Store',70.23,39.79,-4,.814),('Jars',88.16,31.865,20,.86),('TeaTable',98.08,31.48,6,.79)]
        for key,x,y,a,s in props:self.goods(key,x,y,0,a,s)
        for s in [-1,1]:
            for j,y in enumerate([-51.2,-44.77,-37.44,-21.651,-13.919,24.603,32.214,42.972,49.754,58.38,68.46]):
                if abs(y+37)<2.8 or (s>0 and abs(y+13)<2.9):continue
                key=['Store','Bales','Jars','Cargo'][j%4]
                self.goods(key,s*(21.79 if s>0 else 22.132),y,0,self.rng.uniform(-10,10),.799)
        for x,y,w in [(51,-36,6.04),(62,-36,6.04)]:
            self.put('FestivalLine',(x,y,3.221),0,(.9,w/11.2,.67),'Cross street lamps',52)
            self.standards(x,y,3.221,w,.9,.67)
            self.glow((x,y,2.81),335,4.51)
    def neighbour(self,i,j,h):
        # Select a silhouette without consuming the seeded furniture stream.
        # Stacked balconies fit best on a human-scale ground floor.
        v=(int(round((i+720)*13))*733 ^ int(round((j+432)*17))*1033)%31
        if v<3:return 'FarGable'
        if v<12 and .82<=h<=1.416:return 'ScreenCourt' if v&1 else 'GuildCourt'
        return ['Brewery','Weavers','StoreCourt','Weavers','StoreCourt','Brewery','Weavers'][v%7]
    def outskirts(self):
        r=self.rng
        def district(i,j,w=8.4,d=8.237,a=-90,courtyard=False):
            h=r.uniform(.691,1.755)
            if (-38<i< -36 and (-31<j< -24 or 34<j<36)) or (-64<i< -62 and (-42<j< -23 or 39<j<42)):return
            self.put(self.neighbour(i,j,h),(i,j,-.046),a,(d/8.,w/8.,h),'Courts' if courtyard else 'Beyond the walls',0)
            if courtyard:self.block('Courtyard',(i,j,1.886*h),(d,w-.111,3.802*h),a)
        for j in range(23):
            y=-96+j*9.3
            district(-81.+r.uniform(-.39,.513),y,9.19,10,0)
            district(153.+r.uniform(-1.54,1.6),y,9.2,10,180)
        for side in [-1,1]:
            for row in range(2):
                for i in range(23):
                    x=-70+i*9.86
                    if abs(x)<18 or abs(x-57.5)<8:continue
                    y=(88.8 if side==1 else -95.9)+side*(row*10.21+r.uniform(.26,1.031))
                    district(x,y,r.uniform(8.77,9.73),r.uniform(7.46,9.62),-side*90)
                for y in [-151.43,-139,-127.5,-117.26,-106.318,99.389,109.69,121.46,131.514,143.382]:
                    district(side*(20.12+row*11.12),y,r.uniform(9.2,10.17),9.36,180 if side>0 else 0)
        # Original courts around the smaller oil lane and the outskirts have collision.
        for y in (-75.6,-57.91,57.59,73.728):
            for n in range(7):
                if (n+round(y))%5==0:continue
                x=71.5+n*10.068
                district(x,y+r.uniform(-.719,.698),9.66,9.76,-90 if y>0 else 90,True)
        for j,y in enumerate([-73.4,-62.56,-51.371,-39.242,-26.1,-14.719,16.8,28.418,40.9,51.697,62.559,73.629]):
            district(136.1,y,10.647,10.86,180,True)
            if j%3!=1:district(-63.1,y,10.72,9.9,0,True)
        for i,y in enumerate([-81,-67.5,-52.04,-41.7,-27.39,22.3,35.124,51.484,68.34]):
            if abs(y+41.7)>6:district(-37,y,9.466,8.3,180 if i%2 else 0,True)
    def horizon(self):
        r=random.Random(630023)
        u=r.uniform
        def fringe(x,y,scale,yaw,tint):
            phase=cos(.049*y+.042*x)+.736*sin(.092*y-.015*x)
            key=('SpringGrove' if tint else 'Cypress') if phase>.371 else ('Grove1' if tint else 'Grove0')
            if x<-153. and abs(y)>21.:return
            a=scale*(1+.021*phase)
            self.put(key,(x,y,-1.128),yaw,(a*.946,a*.957,a*(.74+.169*phase)),'Horizon/Orchards',shadow=False)
        # Keep the play area flat. Distant wooded terraces rise in a soft ring outside the ward.
        self.put('Headwaters',(31,0,-.3),0,1,'Horizon/Headwaters',shadow=False)
        for k in ('EasternEscarpment','WesternEscarpment','ScreeEast','ScreeWest'):
            self.put(k,(0,0,0),folder='Horizon/Stone',shadow=False)
        for x,y,yaw,s in [(-93.41,29.1,5.,1.331),(80.25,-110.41,86.,1.032),(170.,-10.354,178,.977),
                          (24.11,122.23,-75.,.861),(-109.,-64.,12.,.83)]:
            self.put('WatchHall',(x,y,-.092),yaw,s,'Horizon/Halls')
        for x,y,yaw,s in [(-37.11,-121.73,15.,.823),(104.653,103.783,-68.,.927),(-153.36,-8.966,132.,1.011)]:
            self.put('SutraHall',(x,y,-.122),yaw,s,'Horizon/Towers')
        for k in range(4):
            for side in [-1,1]:
                for i in range(18):
                    x=-116.+i*16.521+u(-2.741,2.17)
                    if abs(x)<20:continue
                    y=(112.+k*17.336+u(-3.214,3.531))*side
                    if min(hypot(x-q,y-t) for q,t in ((80.,-110.),(-37.,-121.),(104.,103.),(24.,122.)))<15.1:continue
                    if k==0 or (k<3 and r.random()>.511):
                        h=u(1.173,2.214)+k*.212
                        self.put(self.neighbour(x,y,h*.603),(x,y,-.34),-side*90+u(-8.6,8.),(u(1.463,1.813),u(1.711,2.078),h),'Horizon/Market')
                    else:
                        fringe(x,y,u(1.113,2.147),u(0,180),r.random()<.187)
                for i in range(13):
                    x=31+(131.+k*19.21+u(-4.71,4.61))*side
                    y=-96.1+i*16.+u(-2.418,2.603)
                    if min(hypot(x-q,y-t) for q,t in ((-93.,29.),(-109.,-64.),(-153.,-8.),(170.,-10.)))<16.7:continue
                    if side<0 and x< -153.:continue
                    if k<2 and i%4!=1:
                        h=u(1.228,2.733)
                        self.put(self.neighbour(x,y,h*.603),(x,y,-.34),u(-8.71,8.44),(u(1.415,1.872),u(1.643,2.07),h),'Horizon/Market')
                    else:
                        fringe(x,y,u(1.09,1.98),u(0,180),r.random()<.144)
        for j,(x,y) in enumerate([(-75.,17.),(-79.,-32.),(-57.,83.),(-59.,-95.),(34.,97.),(141.,51.),(146.,-62.),(39.,-85.),(59.,111.),(-27.,80.)]):
            self.put('Grove'+str(int(j%4==0)),(x,y,-.493),u(0.,180.),u(.994,1.425),'Horizon/Gardens')
    def green(self):
        r=self.rng;u=r.uniform
        for sign in [-1,1]:
            for j,yy in enumerate([-83.953,-71.3,-54.21,-48.223,-28.08,-17.751,-6.719,7.88,12.826,29.16,38.,58.118,67.91,76.181]):
                if j%4==0 and sign>0:continue
                x=sign*u(13.593,13.781)
                y=yy+(u(-.76,.739) if j not in (6,7) else .16)
                # Trunk bends out over water and away from the tow path.
                a=180 if sign>0 else 0
                h=u(.791,1.25)
                if sign<0 and j==6:
                    # Keep the branch tips off the last couple of metres of the tiler jump.
                    y+=.308
                    h*=.923
                scale=(h*.746,h*.689,h) if sign<0 and j==6 else h
                self.put('Willow'+str((j+sign)%2),(x,y,.043),a+u(-22,22),scale,'Willows')
                self.block('Willow',(x,y,1.632),(.542,.542,3.274))
                self.put('Plantain',(x+.341*sign,y+.387,.009),a,h*1.196,'Wet bank',40)
        # Groves hide narrow unused spaces between terraced houses.
        for j,(x,y) in enumerate([(-57,8.516),(-47,-17.482),(-34.61,-19.325),(-33,19),(-28,-69),(-50.12,-50.91),
                         (-43.32,49.28),(-41,71.01),(36.23,37.11),(34,-46.97),(31.963,-33.323),(51.298,-18.566),
                         (48.32,-53.98),(49.19,60.236),(34.8,19.351),(63.449,16.967),(65.13,32.687),
                         (95.623,21.577),(115.61,23.627),(122.47,-21.89),(108.18,-52.82),(85.45,-21.54),
                         (116.49,52.445),(123.91,-67.74),(67.112,-55.498),(-22.687,55.)]):
            turn=u(-180,180)
            size=u(.756,1.225)
            # Keep the sightline from the stairs to the kite gantry clear.
            if (x,y)==(31.963,-33.323):size*=.673
            if (x,y)==(51.298,-18.566):
                turn+=168
                size*=.815
            if (x,y)==(-34.61,-19.325):
                turn+=126
                size*=.87
            self.put('Willow'+str(j%2),(x,y,0),turn,size,'Courtyard trees')
            self.block('Tree',(x,y,1.736),(.6,.6,3.48))
            for i in range(3):
                self.put('Thicket',(x+u(-1.7,1.86),y+u(-1.87,1.617),-.027),u(-180,180),u(.642,1.144),'Bamboo',79)
        for i in range(92):
            x=u(-71,144);y=r.choice([-87.268,80.656])+u(-.51,.67)
            if abs(x)<14 or 49<x<68:continue
            self.put('Thicket',(x,y,0),u(-180,180),u(.848,1.693),'Bamboo',108)
        for x,y,k in [(-52.7,4.823,1),(-36.01,5.592,0),(21.243,16.71,0),(-22.11,22.061,1),
                      (50.734,-13.94,0),(40.211,19.728,0),(64.319,-8.538,1),(127.17,6.57,0),
                      (113.08,-33.82,1),(67.39,24.68,1)]:
            self.put('Thicket',(x,y,-.015),u(0,180),.838,'Bamboo',65)
    def splash(self):
        for y in range(-245,250,10):
            self.put("Reach",(0,y,WATER),0,1,"Canal/Water",shadow=False)
        for o in tuple(self.things):
            if o['mesh'] in ('Willow0','Willow1'):self.put('Leaves',o['p'],o['yaw'],1,'Rain/Leaves',19,shadow=False)
        for j,y in enumerate(range(-97,104,14)):
            self.put('Drift',((1 if j%3 else -1)*3.,y,-1.88),j*131.45,1,'Rain/Scud',84,shadow=False)
        for x,y in [(106.,34.1),(26.62,-60.92)]:
            self.put('Ritual',(x,y,0.),0,1,'Rain/Offerings',26,shadow=False)
        # The broad rain sheet follows the player in Play. Ground spatter is confined to street paving.
        for y,xs in [(0,range(-59,-18,12)),(0,range(22,52,12)),(0,range(69,129,12)),
                     (36,range(70,116,12)),(-36,range(68,116,12))]:
            for x in xs:self.put('Spatter',(x,y,0.),0,1,'Weather',28,shadow=False)
        for side in [-1,1]:
            for y in range(-72,79,12):
                if abs(y)<6:continue
                self.put('Spatter',(17.91*side,y,0),0,(.721,1.,1.),'Weather',29,shadow=False)
        for y in range(-76,81,12):
            self.put('Spatter',(47.31,y,0),0,.986,'Weather',27,shadow=False)
def describe(plan):
    table=json.loads((ROOT/'SourceAssets/Architecture/kit.json').read_text())
    count=collections.Counter(o['mesh'] for o in plan.things)
    return dict(count=len(plan.things),solids=len(plan.solids),lights=len(plan.lights),meshes=len(count),
                by_mesh=count,triangles=sum(table[key]['triangles']*n for key,n in count.items()))
def store(plan):
    import gate_hang
    gate_hang.export()
    import bailey
    bailey.export()
    (ROOT/'Design/city.json').write_text(json.dumps(dict(objects=plan.things,solids=plan.solids,lights=plan.lights),indent=1),encoding='utf8')
    (ROOT/'QA/city.json').write_text(json.dumps(describe(plan),indent=1))
if __name__=='__main__':
    town=Layout();town.write()
    layout=Scheme(town);store(layout)
    print(describe(layout))
