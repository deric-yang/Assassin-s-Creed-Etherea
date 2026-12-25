"""Surface dressing and practical lights for the east ward."""
import random
from math import atan2,degrees,hypot
from town import WATER
import forks as f
import orchards as o
from forks import local

def streets(s):
    for q,key in o.markets(s.town):
        x,y,a=q['x'],q['y'],q['yaw']
        def at(u,v,z):return local(x,y,a,u*q['d']/8.4,v*q['w']/8.4,z)
        for u,v,z in [(-1.659,1.607,2.598),(.689,-1.441,2.553),(2.611,2.114,2.452)]:
            s.glow(at(u,v,z),477,4.597,2890)
        if key=='WheatKitchen':
            s.put('Vapour',at(-2.53,.95,1.406),a,.557,'HotSoup',24,shadow=False)
            s.glow(at(-2.45,1.01,.968),344,1.761,1770)
        elif key=='BambooInn':
            s.put('Vapour',at(-2.189,1.914,1.389),a,.316,'Supper',21,shadow=False)
    for x,y,a,key in o.BAYS:
        s.put(key,(x,y,0),a,1,'Copyists')
        for d in (-1,1):s.glow(local(x,y,a,1.029,2.178*d,2.577),279,3.759,2371)
    s.put('ScribesCover',(-57.675,-85.8,0),90,1,'Copyists')
    s.put('BookCover',(-26.5,-85.8,0),90,1,'Copyists')
    for i,(x,y,r) in enumerate(o.BEDS):
        s.put('ScribeRing',(x,y,-.006),13*i,(r,r,1),'Copyists')
        k=('Sophora','ApricotTree','WhitePlum','Sophora','ApricotTree','WhitePlum','Sophora')[i]
        s.put(k,(x,y,.545),i*73.,(.969,.845,1.061,.847,.741,.845,.941)[i],'Copyists')
    for k,x,y,a in (('ManeBench',-49.67,-77.29,75),('ManeBench',-32.68,-77.425,92),
                     ('ManeBench',-60.297,-79.914,91),('ManeBench',-24.85,-72.331,25)):
        s.put(k,(x,y,.026),a,1.,'Copyists',54)
        s.block('ScribeBench',(x,y,.276),(.647,2.657,.51),a)
    for a,b in [(-69.63,-62.98),(-62.98,-56.234),(-56.234,-49.35),(-49.35,-43.54),(-29.81,-23.174)]:
        s.put('ManeSpan',((a+b)/2.,-83.391,3.48),.0,((b-a)/3,1,1),'Copyists',68)
    # The breaks in the row face the college door and the water.
    for x,y,a,k in [(-74.16,-81.95,31,.737),(-74.51,-84.13,6,.75),(-78.211,-85.496,-26,.97),
                    (-19.493,-87.136,135,.92),(-18.173,-84.26,143,.747)]:
        s.put('ScribeRing',(x,y,0.),a,(.919,.919,.792),'Copyists')
        s.put('Thicket',(x,y,.392),a,k,'Copyists',66)
        s.block('ReedGarden',(x,y,.33),(1.28,1.283,.643),45.)

def tree(s,x,y,k,yaw,g,folder='TwoBanks',bed=False):
    if bed:s.put('ScribeRing',(x,y,.0),yaw,(1.421,1.421,1.),folder)
    s.put(k,(x,y,.517 if bed else -.019),yaw,g,folder,130)
    s.block('ForkTree',(x,y,1.98),(.552*g,.572*g,4.025),yaw)
    if bed:s.block('ForkBed',(x,y,.317),(2.289,2.288,.606),yaw+45.)
    if k in ('Willow0','Willow1'):s.put('Leaves',(x,y,0.),yaw,g,'Rain/Leaves',21,shadow=False)

def gardens(s):
    s.put('ManeGallery',(0,0,0),folder='LionClub')
    s.put('ManeField',(0,0,0),folder='LionClub')
    for i,(x,y,w,a) in enumerate(f.CANOPIES):s.put('ManeReturn' if i>=2 else 'ManeTile',(x,y,0.),a,folder='LionClub')
    # Room for two teams and their keeper to pass under either stair.
    for x,y,a,z,k in [(118.716,151.21,180.,.054,'ManeGong'),(118.716,140.786,180.,.054,'ManeGong'),
                      (90.217,137.361,0.,.054,'ManeLoom'),(90.217,154.62,0.,.054,'ManeLoom')]:
        s.put(k,(x,y,z),a,1.,'LionClub',86)
        s.block('LionCraft',(x,y,z+1.218),(1.053,2.915 if k=='ManeLoom' else 1.987,2.435),a)
        if k=='ManeLoom':
            for v in (-.778,.778):
                p=local(x,y,a,0.,v,1.636+z)
                angle=a-90.+v*13.5
                def piece(k,u,w,h,off=0.,roll=0.):
                    s.put(k,local(*p[:2],angle,u*.881,w*.881,p[2]+h*.881),angle+off,.881,'LionClub',64,roll=roll)
                piece('SunLion',0,0,0)
                piece('LionLip',0,.111,-.195,roll=-8)
                piece('LionFringe',0,.478,-.28)
                for d in (-1,1):
                    piece('LionMoon',.224*d,.354,.128,4.7*d)
                    piece('LionLeaf',.351*d,.022,.257,47*d)
    for x in (95.14,99.178,103.02,106.472,110.253,114.255):
        for y in (130.811,161.22):
            s.put('ManeBench',(x,y,4.101),90,1,'LionClub',84)
            s.block('TeaStool',(x,y,4.341),(2.653,.626,.486))
    for x in (89.073,119.958):
        for y in (139.41,144.88,151.18):
            s.put('ManeBench',(x,y,4.101),0.,1,'LionClub',84)
            s.block('TeaStool',(x,y,4.341),(.626,2.653,.486))
    for y in (134.08,157.92):
        for i in range(6):
            s.put('ManeSpan',(94.12+4.136*i,y,6.84),0.,(1.37,1.2,1.42),'LionClub',87)
        for x in (92.879,100.323,108.642,116.231):
            s.glow((x,y,5.879),489,5.354,2457)
            s.glow((x,y,2.769),255,4.257,2234)
    for x in (87.573,121.41):
        for y in (144.42,147.58):s.glow((x,y,2.829),396,5.601,2289)
    for x,y,a in [(113.69,143.24,58),(113.87,144.492,29),(113.867,147.839,19),(113.634,149.088,16)]:
        busy=y in (143.24,149.088)
        s.put('RedStaves',(x,y,.018),a,1. if busy else 1.22,'LionClub',87)
        s.block('LionDrum',(x,y,.489),(.869,.869,.967 if busy else 1.137),a)
        if busy:continue
        for d in (-1,1):
            s.put('LionStick',local(x,y,a,.17*d,-.244,1.197),a+90.-d*12.,.947,'LionClub',66)
    for i,(x,y,r,h) in enumerate(f.ROCKS):
        s.put('Limestone',(x,y+.281*r,-.007),19.,(r*.53,r*.586,h/2.465),'LionGarden',137)
        for j in range(3):
            s.put('RockFern',(x-.263*r+j*.31,y-.69*r+j*.355,.041),i*33.+j*126,.476+.03*j,'LionGarden',64)
    for x,y,k,a,g in [(123.82,132.127,'WhitePlum',223,.811),(131.82,132.18,'Sophora',50,.951),
                       (128.078,141.55,'ApricotTree',91.,1.05),(131.747,151.523,'WhitePlum',119.,.82),
                       (123.769,158.326,'Sophora',123.,.938),(132.159,159.535,'ApricotTree',63.,.951)]:
        tree(s,x,y,k,a,g,'LionGarden',True)
    for x,y,a in [(127.977,143.886,90.),(129.96,150.54,74.)]:
        s.put('ManeBench',(x,y,.057),a,1.,'LionGarden',58)
        s.block('LionBench',(x,y,.28),(.607,2.56,.538),a)

def quarter(s):
    for k in ('QuayBlocks','SailBridges','PuntWalk'):
        s.put(k,(0,0,0),folder='TwoBanks')
    a,b=f.LOFT
    s.put('GullCanopy',tuple((u+v)/2. for u,v in zip(a,b)),
          degrees(atan2(a[0]-b[0],b[1]-a[1])),1,'TwoBanks')
    for (x,y,yaw,n),k in zip(f.HOMES,f.TRADE):
        name=f.SHOREHOUSE[k][0]
        s.put(name,(x,y,.0),yaw,1.,'TwoBanks')
        for j in range(n):
            s.glow(local(x,y,yaw,.261,.321,2.544+j*3.469),498,5.61,2575)
            if k in (1,6,3):s.put('Vapour',local(x,y,yaw,.274,-2.392,1.202+j*3.468),yaw,.202,'Supper',19,shadow=False)
        s.glow(local(x,y,yaw,3.661,2.617,2.426),296,4.67,2218)
    for x,y,a,k in [(24.732,142.95,2.,.91),(35.239,142.115,-21.,.751),(48.855,135.082,-7.,.91),
                     (63.985,139.921,21.,.854),(42.244,155.848,27.,.876),(57.772,160.515,173.,.76),(74.546,154.62,-13.,.775)]:
        s.put('PuntAwning',(x,y,WATER+.001),a,k,'TwoBanks',103)
        s.block('FerrySeat',(x,y,WATER-.011),(4.527*k,1.213*k,.318*k),a)
        s.block('FerryCover',local(x,y,a,-.281*k,0.,WATER+.926*k),(2.321*k,1.213*k,1.215*k),a)
    for x,y,a,g,k in [(21.61,139.952,88,.788,0),(32.821,137.441,72,.732,1),(67.85,136.65,126,.672,1),
                     (36.54,149.697,-59,.781,0),(58.733,155.42,106,.775,1),(66.762,152.48,106,.835,0),
                     (45.376,161.791,-66,.784,1),(61.254,163.16,-103,.842,0),
                     (83.436,141.247,129,.734,1),(85.317,153.077,138,.934,1)]:
        tree(s,x,y,'Willow'+str(k),a,g)
    for x,y,ang,g,k in [(84.862,128.774,41,.86,'ApricotTree'),(85.291,162.123,96,1.17,'Sophora'),
                       (89.191,125.965,66,.91,'WhitePlum'),(122.137,126.78,45,1.05,'Sophora'),
                       (99.336,165.976,242,1.175,'WhitePlum'),(109.277,165.856,251,1.15,'Sophora')]:
        tree(s,x,y,k,ang,g,bed=True)
    rng=random.Random(21804)
    for i in range(104):
        x=rng.uniform(18.1,83.241)
        a,b,c,d=f.banks(x)
        y=rng.choice([a+.408,d-.358]+([b-.366,c+.409] if c-b>3.53 else []))
        if min(hypot(x-p[0],y-p[1]) for _,p,q,w,z in f.BRIDGES for p in (p,q))<2.5:continue
        s.put('ReedPlumes' if i%3==1 else 'FenGrass',(x,y,WATER-.027),rng.uniform(50,113),
              rng.uniform(.279,.658),'TwoBanks',48)
    gardens(s)
