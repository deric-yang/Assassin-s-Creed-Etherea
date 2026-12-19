"""Dressing pass after the courtyards have been carved.
Reserve trunk positions and move the matching collision. Keep moorings,
mill controls, launch stairs, boat landings and both bridge decks free.
"""
from collections import defaultdict
from math import sin,cos,radians
from pathlib import Path
import random,json
LAYOUT_ONLY=False

def yards(plan):
    # Relocate the whole nursery together. One rim contains the trunk and
    # its three small stands of bamboo, so adjacent stone rims never cut
    # through one another. Exterior leaves and collision follow the trees.
    settings=json.loads((Path(__file__).resolve().parents[1]/'Design/arbours.json').read_text())
    records={tuple(a['origin']):a for a in settings}
    assert len(records)==24
    for o in plan.solids:
        x,y,z=o['p']
        if o['name']=='Tree' and (x,y) in records:
            a=records[(x,y)]
            o['p']=(*a['at'],z)
            o['size']=(.6,.6,min(4.22,a['scale']*5.8))
            o['p']=(*a['at'],o['size'][2]*.5)
    count=0
    for j,o in enumerate(plan.things):
        x,y,z=o['p']
        if (x,y) not in records:continue
        a=records[(x,y)]
        if o['folder']=='Courtyard trees':
            assert o['mesh']==a['mesh']
            X,Y=a['at']
            o['p']=(X,Y,z)
            s=a['scale']
            o['scale']=(s,s,s)
            count+=1
            for n in range(3):
                q=plan.things[j+1+n]
                assert q['mesh']=='Thicket' and q['folder']=='Bamboo'
                d=radians(o['yaw']+97+120*n)
                b=min(.61,q['scale'][2]*.73)*min(1,s*1.28)
                h=.813*min(1.,s*1.5)
                q['scale']=(b,b,b)
                q['folder']='Plantings/Shared'
                q['p']=(X+h*cos(d),Y+h*sin(d),-.044)
        elif o['mesh'] in ('Leaves','FallenBloom'):o['p']=(*a['at'],z)
    assert count==len(records)

def around(plan):
    r=random.Random(88233)
    u=r.uniform
    count=defaultdict(int)
    for o in list(plan.things):
        x,y,z=o['p']
        f=o['folder'];key=o['mesh']
        i=count[(key if key=='Rushes' else 'trees',f)]
        if key=='Rushes':
            if f=='Wet bank' and i%4!=1:
                o['mesh']='SweetFlag' if i%4==2 else 'MarshClub'
                o['scale']=tuple(v*.93 for v in o['scale'])
            elif f=='South lane/Waterway' and i in (0,3,6,7):o['mesh']='SweetFlag'
            count[(key,f)]+=1
        if key not in ('Willow0','Willow1'):continue
        count[('trees',f)]+=1
        if f=='Willows':
            if i in (0,2,4,8,9,11,12,15,16,19,20,22,23):
                o['mesh']='Osier'
                o['scale']=tuple(v*.948 for v in o['scale'])
        elif f=='Courtyard trees':
            o['mesh']=('GreyPine','Sophora','WhitePlum','ApricotTree','Sophora',
                'WhitePlum','Sophora','GreyPine','ApricotTree')[i%9]
            if o['mesh']=='GreyPine':o['scale']=tuple(v*.862 for v in o['scale'])
        elif f.startswith('Pilgrimage/'):
            rhythm={'Cloud':('GreyPine','ApricotTree','GreyPine','WhitePlum','ApricotTree'),
                    'Moon':('WhitePlum','GreyPine','WhitePlum','Sophora'),
                    'Reed':('Sophora','ApricotTree','Willow0')}
            kinds=rhythm[f.split('/')[-1]]
            o['mesh']=kinds[i%len(kinds)]
        if o['mesh'] in ('WhitePlum','ApricotTree'):
            plan.put('FallenBloom',(x,y,0.),u(-180,180),u(.76,1.13),'Plantings/Petals',23,shadow=False)
    if not LAYOUT_ONLY:yards(plan)
    # The narrow green seam at the river edge sits *above* the coping. It
    # stops at the paving of the two crossings. No grass spans the sluice.
    for side in (-1,1):
        for lo,hi in [(-86.,-65.94),(-57.8,-6.56),(6.61,77.51)]:
            y=lo+u(.68,1.37)
            while y<hi-.837:
                if side>0 or not 37.3<y<44.68:
                    scale=u(.53,1.141)
                    plan.put('Berm',(side*u(13.55,13.93),y,.002),u(-5,5),scale,'Plantings/Clay',26)
                y+=u(1.512,4.081)
        for y in (-68.12,-53.1,-44.51,-30.2,-19.6,-11.42,8.47,28.91,36.63,59.7,69.3):
            if side<0 and abs(y-41.)<5:continue
            if any(abs(y-o['p'][1])<1.33 and side*o['p'][0]>0 for o in plan.things if o['mesh'] in ('SweetFlag','MarshClub','Rushes')):continue
            plan.put('SweetFlag' if y<-15 else 'MarshClub',(side*12.57,y,-1.94),u(-4.,7.),u(.62,.918),'Plantings/Water',51)
