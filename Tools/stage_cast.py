"""Author working positions and pedestrian paths. Coordinates in metres on the shared layout.
Dwell times include a short look before the return walk. No randomly chosen destinations.
"""
from pathlib import Path
import json, math, collections, random, sys
from town import Layout, ROOT, crown, resident_z
from voices import roster
import paper_walk
from people_tasks import BODIES
rng=random.Random(1022)
actors={}
def at(i,x,y,yaw,act='Talk',prop='',react=False):
    assert i not in actors,i
    actors[i]=dict(places=[[x,y,round(rng.uniform(3.8,9.2),2),act,yaw]],carry=prop,bridge=react,rhythm='post')
def go(i,points,pause='Nod',carry='',react=False,slow=False):
    assert i not in actors,i
    places=[]
    for j,(x,y) in enumerate(points):
        a,b=points[(j+1)%len(points)]
        yaw=round(math.degrees(math.atan2(b-y,a-x)),1)
        arrival=round(rng.uniform(5.8,12) if slow else rng.uniform(1.4,4.3),2)
        places.append([x,y,arrival if j%2==0 or len(points)==2 else 0,pause if j==0 else ('Rest' if j%2 else 'Nod'),yaw])
    actors[i]=dict(places=places,carry=carry,bridge=react,rhythm='errand' if slow else 'walk')
def pair(i,j,x,y,yaw=90):
    dx,dy=math.cos(math.radians(yaw))*.7,math.sin(math.radians(yaw))*.7
    at(i,x-dx,y-dy,yaw,'Talk')
    at(j,x+dx,y+dy,yaw+180,'Nod')
    actors[i]['partner']=j;actors[j]['partner']=i
# The bridge rail and five pitches leave a central two-way path for merchants.
at(1,-2.55,3.42,86,'Call','',True)
at(2,-6.1,3.87,-90,'Pick','',True)
go(3,[(-18.1,-1.38),(18.65,-1.38)],'Nod','Bundle',True)
at(4,-10.05,-3.87,90,'Wave','',True)
go(5,[(14.9,1.50),(-15.3,1.50)],'Point','',True)
at(6,1.05,-3.87,90,'Pick','',True)
at(7,8.15,3.50,84,'Point','',True)
go(8,[(17.1,.33),(-24.5,.33)],'Pause','Hat',True,True)
at(9,5.5,3.87,-90,'Talk','',True)
at(10,11.12,-3.87,90,'Point','',True)
go(11,[(-16.8,-.42),(19.25,-.42)],'Sip','',True)
at(12,-3.2,-3.48,-80,'Wave','Lantern',True)
# South landing and rural approach.
at(13,-16.6,7.9,145,'Wave','Hat')
go(14,[(-36,-3.42),(-20.25,-3.42)],'Nod','Basket',False,True)
go(15,[(-49,1.25),(-21.55,1.25)],'Pause','Bundle')
at(16,-26.85,-5.74,90,'Point')
go(17,[(-42,-1.7),(-19.75,-1.7)],'Talk','Hat',False,True)
go(18,[(-19.2,22),(-19.2,7)],'Pick','Basket')
at(19,-24.8,-4.17,138,'Talk','Lantern')
at(20,-18.65,-8.9,45,'Pause')
go(21,[(-15.35,-25),(-15.35,-6.85)],'Point','Bundle')
go(22,[(-39.3,2.45),(-18.52,2.45)],'Nod','Hat')
go(23,[(-34.8,3.57),(-27.5,3.57)],'Talk','Umbrella',False,True)
at(24,-23,5.62,-90,'Point')
# Dyeworks and upstream wharf.
pair(25,26,16.16,-39,90)
at(27,19.33,-27,180,'Pick','Hat')
at(28,19.34,-15,180,'Point')
go(29,[(15.42,-60),(15.42,-11)],'Pause','Bundle')
at(30,14,-33,166,'Sip')
go(31,[(-19.11,-13),(-19.11,-40)],'Point','Basket',False,True)
at(32,-18.88,-25.9,0,'Talk','Hat')
at(33,-19.48,-50,0,'Wave')
at(34,-14.28,-39,5,'Call','Hat')
go(35,[(-15,-60),(-15,-33)],'Nod','Bundle')
go(36,[(-14.2,-23),(-14.2,-8)],'Nod','Lantern',False,True)
# Downstream stalls and ferry steps.
at(37,19.30,13,180,'Pick')
pair(38,39,20.68,20.1,0)
at(40,19.3,27,180,'Talk')
go(41,[(17.14,9),(17.14,42)],'Wave','Bundle')
go(42,[(15.35,33),(15.35,6.1)],'Nod','Basket',False,True)
at(43,-18.85,18,0,'Point')
at(44,-14.28,20.1,28,'Pause')
go(45,[(-16.5,8),(-16.5,32)],'Nod','Umbrella')
go(46,[(-21.28,35),(-21.28,16)],'Pause','Bundle')
at(47,-14.38,25,61,'Talk','Hat')
at(48,14.18,18.1,148,'Wave','Lantern')
# Shopfronts along Bridge Street.
at(49,27.7,-5.02,96,'Wave')
go(50,[(21.85,2.62),(45.37,2.62)],'Nod','Hat')
from tea_house import HOST
at(51,*HOST[:2],-171.918,'Pick')
at(52,35.1,5.94,-90,'Point')
at(53,43.1,5.92,-90,'Pick')
go(54,[(24.3,-4.18),(41.7,-4.18)],'Call','Lantern',False,True)
pair(55,56,35,-3.38,0)  # Leave room for the honey seller's open umbrella.
at(57,27.04,6.04,-90,'Point','Basket')
go(58,[(45.5,-2.04),(31.3,-2.04)],'Nod','Umbrella')
go(59,[(32,6.87),(40.4,6.87)],'Talk','Basket',False,True)
at(60,41.1,-4.96,67,'Talk')
# Gate passage and stair foot.
at(61,51.1,5.3,168,'Point','Hat')
go(62,[(66.4,-.54),(44.5,-.54)],'Nod')
at(63,51.12,-5.6,152,'Talk')
at(64,48,-10.92,121,'Nod','Hat')
at(65,38.3,2.15,180,'Wave')
go(66,[(52.4,-30),(52.4,-9)],'Point','Lantern',False,True)
at(67,61.94,4.32,146,'Pause')
go(68,[(47.52,7.36),(47.52,31.62)],'Nod','Hat')
at(69,51.87,35.93,178,'Pause')
go(70,[(46.08,17),(46.08,5.64)],'Nod','Basket',False,True)
go(71,[(48.3,-3.7),(66.48,-3.7)],'Nod','Umbrella')
at(72,62.48,-4.43,16,'Wave','Lantern')
# Inner street and guild court.
go(73,[(66,-1.54),(92,-1.54)],'Nod','Bundle')
at(74,68.51,-6.17,90,'Point')
at(75,79.1,6.15,-90,'Pick')
go(76,[(110,.16),(68,.16)],'Wave','Hat',False,True)
at(77,88.2,-6.09,90,'Nod')
at(78,102,5.68,-90,'Point')
go(79,[(80.12,2.42),(119,2.42)],'Nod','Basket')
at(80,93.75,4.63,-130,'Call')
at(81,109.19,-5.84,73,'Wave')
at(82,120.2,6.07,-90,'Nod')
go(83,[(108,-3.31),(83,-3.31)],'Talk','Lantern',False,True)
go(84,[(121.45,-1.5),(96,-1.5)],'Pause','Bundle')
# Sesame oil lane.
at(85,79,-31.05,-90,'Pick')
at(86,90,-40.88,90,'Pick')
at(87,71.54,-39.2,5,'Point','Hat')
at(88,102.8,-40.88,90,'Wave')
go(89,[(62.42,-37.29),(48,-37.29)],'Talk','Lantern')
go(90,[(70.75,-34.05),(93.82,-34.05)],'Nod','Basket',False,True)
go(91,[(76.6,-38.32),(105.47,-38.32)],'Nod','Umbrella')
at(92,73.84,-32.14,-56,'Pause')
go(93,[(105.28,-36.34),(67.4,-36.34)],'Wave','Bundle')
go(94,[(45.8,-34.95),(72.44,-34.95)],'Pause','Hat',False,True)
pair(95,96,99.1,-32.54,0)
# Apothecary court, reached from the side alleys.
at(97,81,31.13,90,'Point')
at(98,92,40.889,-90,'Nod','Hat')
at(99,105,31.09,90,'Wave')
go(100,[(70.44,33.91),(94.67,33.91)],'Nod','Umbrella')
go(101,[(100,37.85),(76.65,37.85)],'Pick','Basket',False,True)
go(102,[(68.76,35.16),(85.43,35.16)],'Nod','Bundle')
at(103,75,40,-90,'Call','Hat')
go(104,[(97.45,35.92),(71.1,35.92)],'Pause','Lantern',False,True)
pair(105,106,86.2,39.14,0)
at(107,96,40.45,-147,'Talk')
go(108,[(109.6,36.77),(88.9,36.77)],'Nod','Hat')
PREFERRED={1:'RiverElder',2:'ReedGirl',3:'Hauler',4:'Embroiderer',5:'Woodworker',6:'Hostess',7:'Fisher',8:'Runner',
           9:'Baker',10:'SilkDyer',11:'Traveller',12:'Matron',13:'InkMaster',17:'Merchant',23:'Herbalist',30:'Musician',
           38:'InkMaster',45:'Potter',61:'GateClerk',62:'Traveller',67:'GateClerk',69:'Woodworker',80:'Merchant',98:'InkMaster'}
for b,body in enumerate(['RiverElder','Hostess','Hauler','Fisher','ReedGirl','Woodworker','SilkDyer','Fisher']):
    PREFERRED[109+b]=body
    at(109+b,0,0,90,'Push' if b%2 else 'Rest','Hat' if b%3==0 else '')
    actors[109+b].update(rhythm='crew',boat=b)
# Keep the original streets stable while adding another working quarter.
cast_rng=rng.getstate()
at(117,-56.933,-33.23,0,'Pick')
pair(118,119,-50.683,-37.771,0)
at(120,-55.173,-30.843,-97,'Wave')
go(121,[(-23.31,-32.10),(-52.63,-32.10)],'Nod','Bundle',False,True)
at(122,-33.467,-31.039,-85,'Pick')
go(123,[(-54.926,-35.91),(-54.926,-55.34)],'Nod','Hat')
at(124,-39.383,-33.956,9,'Point')
for i,which in enumerate(('court','court','court','court','main','main','rear','bridge'),117):
    actors[i]['grade']=paper_walk.path_data(which)
rng.setstate(cast_rng)
PREFERRED.update({117:'Woodworker',118:'Matron',119:'Merchant',120:'ReedGirl',121:'Hauler',122:'SilkDyer',123:'Fisher',124:'Embroiderer'})
# Append a fixed timing station. Preserve the random stream of the 124 existing residents.
actors[125]=dict(places=[[0,0,7.946,'Rest',90]],carry='Hat',bridge=False,rhythm='crew',boat=14)
PREFERRED[125]='RiverElder'
# South factory, both floors occupied at once. The inspection bridge has its
# own grade. Store positive and negative approaches at the actual landing height.
cast_rng=rng.getstate()
at(126,-45.321,7.437,157,'Wave')
at(127,-50.467,7.676,180,'Pick')
at(128,-50.619,14.504,180,'Pick')
at(129,-44.754,14.274,0,'Pick')
go(130,[(-46.317,16.214),(-46.317,26.675)],'Nod','Bundle',False,True)
at(131,-56.72,22.936,-3,'Point')
go(132,[(-50.686,28.026),(-50.686,18.552)],'Pause','',False,True)
at(133,-44.961,28.414,0,'Pick')
go(134,[(-51.348,13.577),(-45.823,13.577)],'Talk')
pair(135,136,-51.549,44.671,12)
go(137,[(-43.984,37.479),(-35.965,37.479)],'Pause','Hat',False,True)
for i,z in enumerate((.432,.432,.432,.432,.432,1.304,4.152,.432,4.152,0.,0.,0.),126):
    actors[i]['grade']=dict(axis=0,knots=[[0.,z]])
PREFERRED.update({126:'Hostess',127:'Matron',128:'SilkDyer',129:'Woodworker',130:'Hauler',
                  131:'RiverElder',132:'ReedGirl',133:'Embroiderer',134:'InkMaster',
                  135:'Fisher',136:'Musician',137:'Runner'})
import audience
audience.arrange(at,go,actors,PREFERRED)
import landing_plan
landing_plan.arrange(at,go,actors,PREFERRED)
import lantern_plan
lantern_plan.arrange(at,go,actors,PREFERRED)
import grain_plan
grain_plan.arrange(at,go,actors,PREFERRED)
import halcyon_plan
halcyon_plan.arrange(at,go,actors,PREFERRED)
import kin_plan
kin_plan.arrange(at,go,actors,PREFERRED)
rng.setstate(cast_rng)
def make():
    cast=roster()
    assert len(cast)==len(actors) and set(actors.keys())==set(range(1,len(cast)+1))
    count=collections.Counter()
    for i,line in enumerate(cast,1):
        sex='M' if line['Voice'] in ('Gavin','Roger','George') else 'F'
        choices=[name for name,(_,g,_) in BODIES.items() if g==sex]
        chosen=PREFERRED.get(i,min(choices,key=lambda x:count[x]+rng.random()*.55))
        assert BODIES[chosen][1]==sex,(i,line)
        count[chosen]+=1
        a=actors[i]
        a.update(id=line['Id'],name=line['Name'],trade=line['Trade'],line=line['Subtitle'],skin=chosen,
                 height=round(rng.uniform(.936,1.061),3),width=round(rng.uniform(.92,1.12),3),
                 speed=round(rng.uniform(.88,1.49),3),timing=round(rng.uniform(.82,1.16),3),
                 dye=(count[chosen]-1+i*3)%14,phase=round(rng.uniform(.01,.99),4),voice=line['Voice'])
        if a['carry']=='Hat' and chosen in ('GateClerk','InkMaster','Baker','Merchant','Woodworker'):a['carry']=''
        if a['carry']=='Bundle':a['speed']=round(a['speed']*.78,3)
    for i in (125,127,128,129,133,*audience.PLAYERS,*range(193,201)):
        actors[i].update(height=1.,width=1.,timing=1.)
    lantern_plan.refine(actors)
    grain_plan.refine(actors)
    halcyon_plan.refine(actors)
    kin_plan.refine(actors)
    from wares import PITCHES
    for q in PITCHES:
        actors[q.owner]['pitch']=q.mesh
    actors[193].update(speed=.929,phase=.083)
    actors[198].update(speed=.873,phase=.377)
    actors[132]['places'][0][4]=0.
    actors[132]['places'][1][4]=0.
    actors[134]['places'][1][4]=-92.
    actors[130]['places'][1][4]=-1.
    actors[137]['places'][0][4]=108.
    # For a handcart the two stops are axle locations. The pusher walks an
    # arc behind the handle before returning with the wheels counter-rotating.
    for i,mesh,x,y,x1,y1,speed,phase in [(46,'PorterCart',-20.48,33.83,-20.48,17.28,.416,.196),
                                          (90,'BambooCart',76.05,-34.08,92.165,-34.08,.373,.717)]:
        a=actors[i]
        a.update(carry=mesh,barrow=True,speed=speed,phase=phase)
        for j,(xx,yy) in enumerate(((x,y),(x1,y1))):
            a['places'][j][:3]=[xx,yy,6.21+j*2.68]
    # Oiled paper in four workshops. An explicit design key keeps the
    # older editor preview and crowd layer on the same pedestrian schedule.
    for i,design in {
         11:'PeachRain', 17:'IndigoRain', 23:'PeachRain', 30:'MintRain',
         34:'HoneyRain', 39:'IndigoRain', 44:'PeachRain', 45:'MintRain',
         58:'HoneyRain', 62:'IndigoRain', 65:'PeachRain', 71:'IndigoRain',
         91:'HoneyRain', 95:'PeachRain', 100:'MintRain', 108:'IndigoRain',
         137:'PeachRain', 187:'MintRain',
    }.items():
        actors[i].update(carry='Umbrella',canopy=design)
    actors[11]['places'][0][3]='Nod'
    seen=set()
    for a in actors.values():
        for _ in range(14):
            if (a['skin'],a.get('child',False),a['dye'],a['carry']) not in seen:break
            a['dye']=(a['dye']+1)%14
        else:raise ValueError('Out of colours for '+a['id']+' '+a['skin'])
        seen.add((a['skin'],a.get('child',False),a['dye'],a['carry']))
    # Sample continuous routes against solid shop and stall envelopes. The main road is multi-use.
    hits=set();town=Layout()
    obstacle=[r for r in town.boxes if r['block'] and r['p'][2]+r['size'][2]*.5>.35 and r['p'][2]-r['size'][2]*.5<5.9
              and not r['name'].endswith(('_Deck','_Toe'))]
    for i,a in actors.items():
        if a['rhythm']=='crew':continue
        stops=a['places']
        for start,end in zip(stops,stops[1:]+stops[:1]):
            for j in range(101 if len(stops)>1 else 1):
                x=start[0]+(end[0]-start[0])*j/100
                y=start[1]+(end[1]-start[1])*j/100
                z=paper_walk.grade(a['grade'],x,y) if 'grade' in a else resident_z(x,y)
                if abs(x)<13 and z==0:hits.add((i,'River'))
                for block in obstacle:
                    X,Y,Z=block['p'];sx,sy,sz=block['size']
                    theta=math.radians(block['yaw']);ct,st=math.cos(theta),math.sin(theta)
                    dx=abs((x-X)*ct+(y-Y)*st)-sx*.5;dy=abs((x-X)*st-(y-Y)*ct)-sy*.5
                    if min(Z+sz*.5-z,z+1.7-(Z-sz*.5))>.25 and max(dx,dy)<.195:
                        hits.add((i,block['name']))
    print('Locations',len(actors),count,collections.Counter(a['rhythm'] for a in actors.values()),'intersections',sorted(hits))
    if hits:raise ValueError('Resolve overlaps above')
    out=ROOT/'Content/River/Data'
    out.mkdir(exist_ok=True,parents=True)
    from lanes_zh import residents
    (out/'Riverfolk.json').write_text(json.dumps(dict(residents=residents(list(actors.values()))),indent=1),encoding='utf8')
    (ROOT/'QA/schedule.json').write_text(json.dumps(dict(skins=count,occupations=len(cast),variants=len(seen),intersections=len(hits),modes=collections.Counter(a['rhythm'] for a in actors.values()),reaction=sum(a['bridge'] for a in actors.values())),indent=2))
if __name__=='__main__':make()
