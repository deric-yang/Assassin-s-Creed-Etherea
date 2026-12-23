"""Distribution of plant communities on the north-west bank, using the
same sampled ground, ledges & spans as the playable level.
"""
import math,random
import precincts as pl
from foothill import earth,nearby
from gorge import woody
SHELVES=('Gate','Cells','Kings','Bell','Scripture','Peak')

class NullPlan:
    def put(self,*args,**kwargs):pass
    def block(self,*args):pass

def place(s):
    # The Blender author and the placement pass use identical seed points.
    # Texture and fracture size are in world metres on all six banks.
    beds=[]
    skyline=[]
    s.put('CloudSpur',(0,0,0),folder='Scree/Western rock')
    s.put('FallsSpring',(0,0,0),folder='North and west/Fall',limit=185.,shadow=False)
    s.put('HangingFern',(0,0,0),folder='North and west/Fern banks',limit=156.,shadow=False)
    woody(s)
    rng=random.Random(92306)
    u=rng.uniform
    def plant(name,x,y,z,k,distance,group='Shade',collision=0.,h=1.,shade=True):
        a=u(-180.,180.)
        s.put(name,(x,y,z),a,k,'Scree/'+group,distance,shadow=shade)
        if collision>0.:
            s.block('Copse_Trunk' if h>3. else 'Copse_Outcrop',(x,y,z+h*.373),
                    (collision,collision,h),a)
    def ground(x,y):return pl.contour(x,y) if x>=-182. and -150.22<y<-22. else earth(x,y)
    def safe(x,y,r):
        if abs(x+110.4)<r+3.43 and abs(y+112.5)<r+4.3:return False
        if abs(x+179.)<6+r and abs(y+70.)<3.23+r:return False
        if any(max(a-x,x-b,c-y,y-d)<r for a,b,c,d,h in pl.TERRACES.values()):return False
        if any(min(a[0],b[0])-w*.5-r<x<max(a[0],b[0])+w*.5+r and
               min(a[1],b[1])-w*.5-r<y<max(a[1],b[1])+w*.5+r for _,a,b,w in pl.LINKS):return False
        return True
    # Rooted by clusters. On steep slopes the boulder goes first. On
    # softer banks the leader may be a lone tree or seed-bearing shrub.
    for j in range(826):
        x=u(-182.16,-101.141);y=u(-150.527,-32.54)
        if not safe(x,y,.87):continue
        z=ground(x,y)
        if z<.52:continue
        dx=ground(x+.41,y)-ground(x-.41,y)
        dy=ground(x,y+.41)-ground(x,y-.41)
        steep=math.hypot(dx,dy)
        k=u(.763,1.472)
        if steep>.726 and safe(x,y,k):
            plant('ScreeStone',x,y,z,k,149.,'Joints',k,k*1.16)
        elif j%5!=2 and safe(x,y,1.07):
            plant('ScreeFan',x,y,z,.761*k,76.,'Shingle',shade=False)
        if j%5 in (0,1,4) and safe(x,y,2.723) and steep<1.69:
            scale=u(.493,1.282)
            plant('TemplePine',x,y,z-.36*scale,scale,159.,'Umbrella',.518*scale,5.117*scale+.726)
        # The mass of shade leaves has a few holes. Azaleas grow only
        # where a sunward shoulder or a change of grade catches the light.
        for n in range(4):
            a=x+u(-1.886,1.887);b=y+u(-1.741,1.727)
            if not safe(a,b,.741):continue
            p=ground(a,b)
            if p<.413:continue
            pink=dx<-.21 and (j+n)%6==0
            plant('WildAzalea' if pink else 'RockFern',a,b,p,u(.62,1.24),62.,'Brush',shade=pink)
    # Break masonry corners with buttresses extending into natural rock
    # where the visible terrace would otherwise read as a rectangular box.
    for key in SHELVES:
        x1,x2,y1,y2,t=pl.TERRACES[key]
        for side in range(4):
            for j in range(16):
                a=u(0.,1.)
                x=(x1-1.2 if side==0 else x2+1.2) if side<2 else x1+(x2-x1)*a
                y=(y1-1.2 if side==2 else y2+1.2) if side>=2 else y1+(y2-y1)*a
                if not safe(x,y,.945):continue
                z=ground(x,y)
                d=t-z
                if d<1.16:continue
                size=u(.87,1.33)
                aspect=u(.78,1.24)
                direction=u(-166.,179.)
                beds.append((key,side,x,y,z,t,size,aspect,direction))
                # Keep the original fern's seed draws. Its new roots will
                # be placed on the actual triangular face, after meshing.
                u(.717,1.247);u(-180.,180.)
    # Retain openings around the three gates. Foliage at the upper rim
    # can be seen both from the floor and from the roof of the belfry.
    for j in range(53):
        x=u(-183.67,-176.6)
        y=u(-101.49,-78.47)
        if j%4==0 and x< -181.:
            plant('TemplePine',x,y,23.041,u(.49,.879),162.,'Crest',.323,4.11)
        else:
            plant('RockFern' if j%5 else 'WildAzalea',x,y,23.16,u(.461,.816),83.,'Crest',shade=False)
    for j in range(19):
        y=u(-72.56,-66.294)
        x=u(-180.65,-170.)
        if abs(y+69.814)<1.77:continue
        plant('WildAzalea' if j%3==0 else 'RockFern',x,y,ground(x,y),u(.69,1.311),98.,'Crest')
    # The upper ravine is outside the playable map. The tree lines end
    # below the summit to give the peaks a broken silhouette at sunset.
    for j in range(536):
        x=u(-248.,-187.47);y=u(-159.,-33.)
        if any(abs(x-a)<w+1.37 and abs(y-b)<d+1.994 for a,b,_,w,d,*_ in nearby(x,y) if a<-196.):continue
        z=earth(x,y)
        if z<6.55:continue
        if j%3==0:
            skyline.append((x,y,z,u(1.24,3.11),u(1.73,2.93),u(4.,12.77),u(-180.,180.)))
        else:
            plant('TemplePine' if x>-217. and j%3==1 else 'Cypress',x,y,z-.913,u(.446,1.032),216.,'Clouds',shade=False)
    for key in SHELVES:
        s.put('RidgeFoot'+key,(0.,0.,0.),folder='Scree/Abutments')
    s.put('RidgeCrevices',(0.,0.,0.),folder='Scree/Fern banks',shadow=False)
    s.put('RidgeTeeth',(0.,0.,0.),folder='Scree/Snags',shadow=False)
    return beds,skyline
