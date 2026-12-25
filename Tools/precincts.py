"""North bench and the western monastery, in surveyed world metres.
Geometry, gameplay anchor points and route fixtures use this one plan.
"""
import json,math
from math import sin,cos,radians,atan2,degrees,hypot
from pathlib import Path
import sutra_plan as sp
import grotto
import chambers
import cup_banks

ROOT=Path(__file__).resolve().parents[1]
# The two existing pilgrim lanes meet the new precincts at side doors.
PASSAGES={0:(1,14.89),2:(-1,37.36)}
# +X facing the garden where the last sky bridge lands.
PINNACLE=(-163.,-133.,0.,17.,0.)
BASE=22.10
# x1,x2,y1,y2,top. The deep slot between east and west is open below the walk.
TERRACES={
 'School':(-96.65,-49.7,-148.,-89.31,.015),
 'Aisle':(-93.5,-61.,-138.,-119.,1.25),
 'Drum':(-96.5,-85.,-119.,-106.,2.45),
 'Gate':(-135.,-97.,-63.,-40.,3.),
 'Kings':(-135.,-97.,-106.,-79.,9.2),
 'Cells':(-168.,-143.,-62.,-37.,6.8),
 'Bell':(-176.,-151.,-102.,-78.,15.2),
 'Grotto':grotto.LEDGE,
 'Scripture':(-136.,-104.,-145.,-122.,16.),
 'Peak':(-182.,-145.,-150.,-120.,BASE),
}
# Jump between the main landings or take the parallel covered side galleries.
# Type, near end, far end, width. All ends refer to the TOP surface.
LINKS=[
 ('stone',(-72.,-115.5,.015),(-72.,-119.,1.25),6.),
 ('stone',(-63.,-143.,.015),(-63.,-138.,1.25),3.),
 ('stone',(-80.,-112.5,.015),(-85.,-112.5,2.45),4.),
 ('stone',(-90.75,-124.,1.25),(-90.75,-119.,2.45),3.),
 ('tower',(-94.45,-99.35,.015),(-94.45,-106.,2.45),2.81),
 ('stone',(-116.,-31.,.012),(-116.,-40.,3.),6.),
 ('wood',(-135.,-50.,3.),(-143.,-50.,6.8),4.1),
 ('stone',(-116.,-63.,3.),(-116.,-79.,9.2),6.6),
 ('wood',(-163.,-62.,6.8),(-163.,-78.,15.2),4.42),
 ('wood',(-135.,-92.,9.2),(-151.,-92.,15.2),4.6),
 ('wood',(-163.,-102.,15.2),(-163.,-120.,BASE),4.54),
 ('stone',(-116.,-106.,9.2),(-116.,-122.,16.),5.2),
 ('wood',(-136.,-133.,16.),(-145.,-133.,BASE),4.31),
 # Quieter route between the forest and the western academy tower.
 ('wood',(-96.5,-112.5,2.45),(-101.,-112.5,4.32),3.4),
 ('wood',(-101.,-112.5,4.32),(-108.74,-112.5,8.15),3.4),
 ('stone',(-110.4,-111.0,8.15),(-110.4,-106.,9.2),3.2),
 # A sloping cloister from the tea arbour back to the lower bell courtyard.
 ('wood',(-128.,-63.,3.),(-128.,-79.,9.2),3.36),
]
# X/Y width, eave height. Axial doors on all four sides.
HALLS={
 'Lectern':(-72.,-128.,1.25,20.,13.,5.41),
 'Copy':(-56.18,-128.,.015,9.,16.,4.24),
 'Study':(-87.75,-131.,1.25,8.52,10.09,4.1),
 'Books':(-90.75,-112.5,2.45,9.21,10.11,5.48),
 'Tea':(-68.,-97.,.015,11.,7.45,3.34),
 'Devas':(-116.,-50.,3.,25.,13.6,7.7),
 'Abbey':(-116.,-92.,9.2,28.24,17.44,10.5),
 'Dormitory':(-155.5,-50.,6.8,17.43,14.15,5.82),
 'Belfry':(-163.,-92.,15.2,15.41,12.12,7.36),
 'Library':(-118.,-133.,16.,22.82,14.514,6.63),
}
# Statues occupy bays; a player can pass both in front and behind.
FIGURES=[
 ('Lutenist',-125.,-46.79,3.,-25.,4.3,3.07),
 ('DragonKing',-107.,-46.79,3.,-155.,4.3,3.07),
 ('Lokapala',-125.,-53.21,3.,25.,4.3,3.07),
 ('ParasolKing',-107.,-53.21,3.,155.,4.3,3.07),
 ('Vairocana',-116.,-95.43,9.2,90.,5.85,6.38),grotto.IMAGE]
TREES=[(-129.,-60.54,3.),(-100.14,-81.93,9.2),(-132.48,-124.02,16.),
       (-79.58,-114.86,.015),(-62.15,-102.56,.015),(-88.5,-143.12,.015),
       (-155.4,-82.55,15.2),(-171.5,-124.55,BASE)]
WILLOWS=[(-101.51,-43,3.),(-132.1,-83.4,9.2),(-99.57,-102.4,9.2),(-177.,-138.,BASE),(-54.,-143.,.015),
                  (-58.1,-95.,.015),(-84.978,-93.164,.015),(-147.,-59.,6.8),(-132.,-141.,16.),(-107.3,-123.73,16.)]
BURNERS=[(-120.3,-58.53,3.),(-110.5,-82.14,9.2),(-125.61,-124.43,16.),(-155.42,-99.18,15.2)]
# Four-corner stairs of the reading tower. Its veranda is a second vista.
READ_TOP=7.93
LADDERS=[
 ((-90.75,-106.,2.45),(-90.75,-100.95,5.19)),
 ((-87.94,-100.95,5.19),(-87.94,-106.65,READ_TOP))]
# Stair rails on the two long sides, shared landing sides and a short rail
# between the two stair mouths. Keep the cross-landing route unobstructed.
def school_edges():
    for a,b in LADDERS:
        for d in (-1.,1.):
            yield ((a[0]+d,*a[1:]),(b[0]+d,*b[1:]))
    for polyline in (
            ((-91.75,-100.95),(-91.75,-98.57),(-86.94,-98.57),(-86.94,-100.95)),
            ((-89.75,-100.95),(-88.94,-100.95))):
        for p,q in zip(polyline,polyline[1:]):
            yield ((*p,5.19),(*q,5.19))
    for a,b in ((-96.19,-88.94),(-86.94,-85.31)):
        yield ((a,-106.71,READ_TOP),(b,-106.71,READ_TOP))
# Locations of solid objects for the first route pass.
TABLES=[
 (-72.,-130.21,1.25,3.74,1.08,.936),(-58.28,-133.,.015,3.1,1.28,.84),
 (-67.,-97.,.015,1.42,1.42,.8),(-156.1,-54.27,6.8,5.5,1.26,.82),
 (-118.,-137.72,16.,5.16,1.5,.93),(-165.94,-94.21,15.2,2.17,2.17,3.45),
 (-116.,-90.78,9.2,6.76,1.27,1.21)]
for x in chambers.LECTURE_X:
    for y in chambers.LECTURE_Y:TABLES.append((x,y,1.25,1.63,.751,.79))
# Wall lines of the outer courtyards. Segments leave several cross-entries.
WALLS=[
 (-97.,-148.,-49.58,-148.,.015,2.68),(-49.58,-148.,-49.58,-136.34,.015,2.68),
 (-97.,-148.,-97.,-115.,.015,2.68),(-97.,-110.,-97.,-89.,.015,2.68),
 (-97.,-89.,-75.,-89.,.015,3.23),(-97.,-89.,-97.,-21.44,0.,3.04),
 (-182.,-150.,-147.,-150.,BASE,2.6),(-136.,-145.,-104.,-145.,16.,2.41),
 (-182.,-150.,-182.,-120.,BASE,2.57)]
def step(a,b):
    dx=b[0]-a[0];dy=b[1]-a[1]
    length=hypot(dx,dy)
    return dx/length,dy/length,degrees(atan2(dy,dx)),length
def special(s,clay=False):
    # Give the four new halls usable under-eave volume and a full-height door.
    for name,(x,y,z,w,d,e) in HALLS.items():
        for k in (-1.,1.):
            for along in (0,1):
                length=(w if along else d)
                radius=(d if along else w)*.5
                slot=min(4.62,length*.53)
                for j in (-1.,1.):
                    side=j*(length+slot)*.25
                    cx,cy=(x+side,y+k*radius) if along else (x+k*radius,y+side)
                    wide=(length-slot)*.5+.045
                    s.box('Hall_'+name,(cx,cy,z+e/2),((wide if along else .32),(.32 if along else wide),e),'Vermilion' if name in ('Abbey','Devas') else 'Timber',dress=clay)
                head=min(e-.5,4.5)
                s.box('Hall_Crown',(x if along else x+k*radius,y+k*radius if along else y,z+(head+e)/2),
                      (slot if along else .32,.32 if along else slot,e-head),'Timber',dress=clay)
        if name!='Books':
            s.box('Hall_Roof',(x,y,z+e+.23),(w+.96,d+.96,.48),'Tile',dress=clay)
        else:
            s.slab('Hall_Rostrum',x-5.55,x+5.55,y-5.91,y+5.91,READ_TOP,.353,'Deck',dress=clay)
        for i in (-1,1):
            for j in (-1,1):
                s.box('Hall_Column',(x+i*(w*.5-.17),y+j*(d*.5-.17),z+e*.5),(.56,.56,e),'Vermilion',dress=clay)

def blockout(s):
    for name,(x1,x2,y1,y2,z) in TERRACES.items():
        s.slab('Court_'+name,x1,x2,y1,y2,z,max(.28,z+.08) if name!='Bypass' else .42,
               'Stone' if name not in ('Aisle','Drum') else 'Brick',dress=False)
    for x1,y1,x2,y2,z,h in WALLS:
        s.box('Precinct_Wall',((x1+x2)/2,(y1+y2)/2,z+h*.5),(abs(x2-x1)+.34,abs(y2-y1)+.34,h),'Lime',dress=False)
    for mode,a,b,w in LINKS:
        dx,dy,angle,l=step(a,b)
        s.ramp('Walk_'+mode,a,b,a[2],b[2],w,.32,'Deck' if mode=='wood' else 'Stone',dress=False)
        if mode=='tower':continue
        for k in (-1,1):
            def edge(q):return q[0]-k*dy*(w*.5-.09),q[1]+k*dx*(w*.5-.09)
            s.ramp('Walk_Edge',edge(a),edge(b),a[2]+.93,b[2]+.93,.167,.977,'Vermilion',dress=False)
    s.slab('Walk_Elbow',-112.22,-108.74,-114.21,-111.,8.15,.42,'Deck',dress=False)
    # The library staircase turns outside the south facade.
    for a,b in LADDERS:s.ramp('School_Step',a,b,a[2],b[2],2.22,.25,'Deck',dress=False)
    s.slab('School_Rest',-91.87,-86.82,-100.95,-98.46,5.19,.27,'Deck',dress=False)
    for x in (-91.651,-87.039):
        s.box('School_LandingPost',(x,-98.68,2.48),(.246,.246,4.94),'Timber',dress=False)
    for a,b in school_edges():
        s.ramp('School_Handrail',a,b,a[2]+.992,b[2]+.992,.148,.904,'Vermilion',dress=False)
    for x,y,z,w,d,h in TABLES:
        if x in chambers.LECTURE_X and y in chambers.LECTURE_Y:
            # Match the solid parts in bian_precincts.furniture. Leave
            # room under the apron for the reader's knees and shins.
            s.box('Court_Desk',(x,y,z+h-.059),(w,d,.118),'Timber',dress=False)
            for t in (-1,1):
                cy=y+t*(d*.5-.11)
                s.box('Court_Apron',(x,cy,z+h-.186),(w-.18,.095,.144),'Timber',dress=False)
                for a in (-1,1):
                    cx=x+a*(w*.5-.133)
                    s.box('Court_Leg',(cx,cy,z+h*.46),(.104,.104,h*.92),'Timber',dress=False)
        else:s.box('Court_Desk',(x,y,z+h*.5),(w,d,h),'Timber',dress=False)
    for name,x,y,z,a,h,w in FIGURES:
        if name=='WaterMoon':
            s.box('Temple_Statue',(x,y,z+.58),(3.38,3.823,1.16),'Stone',a,dress=False)
            s.box('Temple_Statue',(x,y,z+(h+1.76)*.5),(2.27,2.82,h-.56),'Stone',a,dress=False)
        else:
            s.box('Temple_Statue',(x,y,z+(h+.6)*.5),(w*.788,w*.77,h+.6),'Stone',a,dress=False)
    # Give the raised stone curbs a walkable, low octagonal footprint.
    for beds,width,height in ((TREES,2.492,.412),(WILLOWS,2.313,.276)):
        for x,y,z in beds:
            for a in (0.,45.):
                s.box('Court_Curb',(x,y,z+height*.5),(width,width*.382,height),'Stone',a,dress=False)
                s.box('Court_Curb',(x,y,z+height*.5),(width*.382,width,height),'Stone',a,dress=False)
    for x,y,z in TREES:s.box('WishingTree',(x,y,z+2.45),(.63,.63,4.90),'Timber',dress=False)
    for x,y,z in BURNERS:s.box('Censer',(x,y,z+.65),(1.48,1.48,1.34),'Vermilion',dress=False)
    special(s)
    grotto.blockout(s)
    chambers.layout(s)
    cup_banks.ground(s)
    # Reuse the unobstructed spiral (24 flights) at a true mountain datum.
    sp.tower(s,PINNACLE,BASE)

def routes():
    # Each line is walked continuously both ways. Ends double as respawn
    # points for a failed route; no teleporting on any successful path.
    result={}
    def add(label,*points):result[label]=points
    add('SchoolGate',(-37.11,-94.,0.),(-37.11,-104.9,0.),(-44.86,-106.84,0.),(-53.,-106.84,.015),(-72.,-106.84,.015),
        (-72.,-115.5,.015),(-72.,-121.,1.25),(-72.,-128.46,1.25))
    add('Woodblocks',(-72.,-128.41,1.25),(-72.,-118.96,1.25),(-72.,-115.,.015),(-56.18,-115.,.015),
        (-56.18,-139.6,.015),(-63.,-144.,.015),(-63.,-137.,1.25),(-72.,-137.,1.25),
        (-72.,-132.3,1.25))
    add('Poems',(-65.,-106.84,.015),(-68.,-105.,.015),(-68.,-98.26,.015),(-69.07,-97.,.015),
        (-79.,-97.,.015),(-94.45,-98.8,.015),(-94.45,-106.67,2.45),
        (-90.75,-106.71,2.45),(-90.75,-112.5,2.45))
    add('Gallery',(-72.,-112.5,.015),(-79.,-112.5,.015),(-85.63,-112.5,2.45),(-90.75,-112.5,2.45),
        (-90.75,-106.29,2.45),(-90.75,-99.81,5.19),(-87.94,-99.81,5.19),(-87.94,-107.7,READ_TOP),(-90.75,-111.78,READ_TOP))
    add('Library',(-72.,-121.03,1.25),(-87.75,-121.03,1.25),(-87.75,-131.,1.25),(-87.75,-124.86,1.25),
        (-90.75,-124.86,1.25),(-90.75,-117.8,2.45),(-90.75,-112.5,2.45))
    add('SouthKings',(-116.,-12.,0.),(-116.,-31.,.012),(-116.,-41.,3.),(-116.,-50.,3.),
        (-116.,-62.,3.),(-116.,-80.,9.2),(-116.,-88.44,9.2))
    add('CloudSpur',(-116.,-50.,3.),(-135.,-50.,3.),(-144.,-50.,6.8),(-155.5,-50.,6.8),
        (-163.,-50.,6.8),(-165.79,-50.,6.8),(-165.78,-59.,6.8),(-163.,-61.,6.8),
        (-163.,-79.,15.2),(-163.,-92.,15.2))
    add('SideAisle',(-116.,-61.98,3.),(-128.,-61.98,3.),(-128.,-79.99,9.2),
        (-120.4,-81.51,9.2),(-116.,-81.71,9.2),(-116.,-88.,9.2),(-121.,-88.,9.2),
        (-121.,-92.,9.2),(-133.,-92.,9.2),(-152.,-92.,15.2),(-163.,-92.,15.2))
    add('Ridge',(-163.,-92.,15.2),(-163.,-101.,15.2),(-163.,-122.,BASE),(-153.,-123.3,BASE),
        (-146.05,-126.,BASE),(-146.05,-133.,BASE),(-135.,-133.,16.),(-118.,-133.,16.),
        (-116.,-133.,16.),(-116.,-123.,16.),(-116.,-105.,9.2),(-116.,-99.43,9.2))
    add('Ferry',(-90.75,-112.5,2.45),(-96.32,-112.5,2.45),(-101.,-112.5,4.32),(-110.4,-112.5,8.15),
        (-110.4,-105.29,9.2),(-116.,-104.1,9.2),(-116.,-99.51,9.2))
    add('BehindLotus',(-116.,-99.51,9.2),(-121.,-99.51,9.2),(-121.,-88.,9.2),(-116.,-88.,9.2),
        (-111.,-88.,9.2),(-111.,-99.51,9.2),(-116.,-99.51,9.2))
    def at(x,y,z=0.):return [PINNACLE[0]+x,PINNACLE[1]+y,BASE+z]
    spiral=[at(16.89,0),at(8.65,0,sp.PLINTH),at(4.95,0,sp.PLINTH),at(3.53,-2.57,sp.PLINTH)]
    for i in range(25):
        a,b=sp.quarter(i,-sp.SPAN,-sp.SPAN)
        spiral.append(at(a,b,sp.PLINTH+sp.LIFT*i/4))
    spiral.extend([at(-4.22,-2.57,sp.LOFT),at(-4.85,-1.2,sp.LOFT),at(-4.85,1.45,sp.LOFT),at(-1.71,4.68,sp.LOFT),at(1.64,4.68,sp.LOFT),at(4.79,1.58,sp.LOFT),at(5.02,0,sp.LOFT)])
    add('Pinnacle',*spiral)
    result.update(grotto.lanes())
    result.update(chambers.paths())
    from cornlands import paths
    result.update(paths())
    from yardwork import walks
    result.update(walks())
    return result

def export():
    data=dict(names=sorted(routes()),routes=routes(),statues=FIGURES,trees=TREES,burners=BURNERS,cupCourse=cup_banks.channel())
    (ROOT/'Content/River/Data/Precincts.json').write_bytes((json.dumps(data,separators=(',',':'))+'\n').encode('utf8'))

if __name__=='__main__':export()

def roof_dims(name):
    x,y,z,w,d,e=HALLS[name]
    front=d<=w
    # The Books veranda is partly open to the sky beneath a smaller canopy.
    if name=='Books':return (x,y-.84,z+e,90.,10.84,9.54,2.04,True)
    span=max(d,w);deep=min(d,w)
    shrine=x< -97
    over=1.79 if shrine else 1.08
    return (x,y,z,90. if front else 0.,span+2.*over,deep+2.*over,.177*deep+(.876 if shrine else .51),shrine)
def elevation(name):
    return (3.79 if name=='Books' else HALLS[name][5])+.117

def blend(a,b,v):
    v=max(0.,min(1.,(v-a)/(b-a)))
    return v*v*(3.-2.*v)
def contour(x,y):
    # A forested saddle sits below the galleries. Cap it smoothly under
    # every inhabited floor. Away from the flights there are rock spurs.
    u=-x;v=-y
    spur=1.58*sin(.18*u+.11*v)+.9*cos(.25*v-.113*u)+.42*cos(.8*u-.4*v)+.143*sin(u*.86+v*1.08)
    h=blend(32,138,v)*(12.6+11.4*blend(110,174,u))+blend(24,64,v)*blend(131,163,u)*5.2
    h+=spur+7.1*blend(135.,138.,u)*blend(151.,145.,u)*blend(62.,78.,v)*blend(90.,80.,v)
    for _,(x1,x2,y1,y2,k) in TERRACES.items():
        r=max(x1-x,x-x2,y1-y,y-y2)
        if r<9.:
            h=min(h,k-.86+1.149*max(0.,r-.32)+.268*spur)
    for mode,a,b,w in LINKS:
        if max(a[0],b[0])>-95.:continue
        dx,dy,_,l=step(a,b)
        along=(x-a[0])*dx+(y-a[1])*dy
        apart=abs(-(x-a[0])*dy+(y-a[1])*dx)
        if -2.<along<l+2. and apart<w*.5+4.6:
            k=a[2]+(b[2]-a[2])*max(0.,min(1.,along/l))
            h=min(h,k-(.96 if mode=='stone' else 4.6)+max(0.,apart-w*.5-.98)*2.23+.173*spur)
    h=min(h,8.15+max(0.,abs(x+110.4)-2.6,abs(y+112.5)-3.25)*2.)
    return max(-.39,h*blend(24.6,34.7,v)*blend(97.,102.6,u)-.12)
def surround(x,y,h):
    if x> -121.5 or y> -11. or x< -233. or y< -185.:return h
    bound=max(-182.-x,-150.-y,y+21.44)
    base=contour(max(-182.,x),max(-150.,min(-21.44,y)))
    return h+(base-1.219-h)*(1.-blend(.21,26.,bound))
def place(s):
    from random import Random
    rng=Random(8228)
    # Retain the city's return walls. Remove matte structures that formerly
    # occupied the playable hillside and would show up inside a hall.
    def overlap(row):
        x,y,z=row['p']
        return row['folder'].startswith(('Horizon/','Beyond the walls')) and (
            (-196.2<x<-88. and -164.<y<-18.1) or (-102.<x<-46. and -155.<y<-92.))
    s.things[:]=[o for o in s.things if not overlap(o)]
    for name in HALLS:
        x,y,z,a,w,d,_,temple=roof_dims(name)
        s.put('Precinct'+name,(x,y,z),a,folder='Western halls' if temple else 'North academy')
        for i in (-1,1):
            for j in (-1,1):
                r=HALLS[name]
                s.glow((x+i*r[3]*.257,y+j*r[4]*.24,z+min(3.75,elevation(name)*.61)),
                       1456 if temple else 697,8.04 if temple else 5.48,2330+143*j)
    for model in ['TerraceWays','HillFittings','CollegeFittings','RidgeSoil','CourtyardWalls','Supplications','Cloisters']:
        s.put(model,(0.,0.,0.),folder='North and west/'+model)
    for model in ('CaveShell','CaveLamps'):
        s.put(model,(0.,0.,0.),folder='North and west/Water Moon')
    for x,y,h,power,radius,temp in [
            (-181.54,-97.38,2.963,1637,5.18,3049),(-179.61,-100.86,1.95,561,4.59,2114),
            (-180.05,-81.10,2.49,1521,5.26,2589),(-183.09,-90.15,1.883,676,3.41,2018),
            (-178.16,-87.71,2.011,732,3.68,2063),(-180.66,-90.849,5.613,1488,5.41,4112),
            (-174.969,-91.862,4.011,952,4.412,2198)]:
        s.glow((x,y,grotto.FLOOR+h),power,radius,temp)
    # First light sources on either side of each choice of path.
    for mode,a,b,w in LINKS:
        dx,dy,angle,length=step(a,b)
        if length<=5.5:continue
        for q in (a,b):
            s.glow((q[0]+dy*(w*.5-.19),q[1]-dx*(w*.5-.19),q[2]+2.19),283,4.56,2411)
    for x,y,z in BURNERS:
        s.glow((x,y,z+1.47),285,3.71,1856)
    for x,y,z in TREES:
        s.glow((x+.46,y-.57,z+2.126),269,4.91,2389)
    for k,x,y,z,a,h,w in FIGURES:
        s.glow((x+math.cos(radians(a))*w*.797,y+math.sin(radians(a))*w*.797,z+h*.863),
               1075 if w<4 else 1968,h*1.26,3250)
    # Trees with off-centre clumps stay on the scarp, with clearance around
    # the covered walks. The courtyard trees use single measured trunks.
    for i in range(210):
        x=rng.uniform(-191.,-101.4);y=rng.uniform(-150.7,-24.82)
        if x< -182.:continue
        if any(max(a-x,x-b,c-y,y-d)<3.38 for a,b,c,d,h in TERRACES.values()):continue
        if any(min(a[0],b[0])-6.<x<max(a[0],b[0])+6. and min(a[1],b[1])-6.<y<max(a[1],b[1])+6. for _,a,b,_ in LINKS):continue
        k=rng.uniform(.441,.889)
        s.put('TempleFir' if i%3 else 'TempleMaple',(x,y,contour(x,y)-1.27*k),rng.uniform(0,360),k,'Mountain groves',142.)
    # A scattered rear line roots the old cliff shrines. The crest
    # itself stays open, leaving the lanterns visible above the cedars.
    from foothill import earth, nearby
    flank=Random(98146)
    for j in range(145):
        x=flank.uniform(-215.,-188.2)
        y=flank.uniform(-155.,-29.)
        if any(abs(x-a)<w+3.37 and abs(y-b)<d+3.37 for a,b,_,w,d,*_ in nearby(x,y) if a<-196.):continue
        h=earth(x,y)
        if h<1.03:continue
        s.put('TempleFir' if j%6 else 'TempleMaple',(x,y,h-.88),flank.uniform(-180,180),
              flank.uniform(.327,.63),'Horizon/Outer ravine',166.,shadow=False)
    # Branches lean away from the walls. Consume the seeded rotations even
    # in sheltered bays so that changes here never rearrange other gardens.
    training={(-101.51,-43):(0.,.55,120.,.69),(-132.1,-83.4):(150.,.715,73.,.86),
              (-99.57,-102.4):(300.,.631,45.,.79),(-147.,-59.):(270.,.715,0.,.79),
              (-132.,-141.):(180.,.715,120.,.74),(-107.3,-123.73):(90.,.652,90.,.77)}
    for x,y,z in WILLOWS:
        leaf,k,angle,t=training.get((x,y),(rng.uniform(-45,45),.715,rng.uniform(0,360),.91))
        s.put('Willow0',(x,y,z+.018),leaf,k,'North and west/Willows',124.)
        s.block('Court_Willow',(x,y,z+1.88),(.621,.621,3.76))
        s.put('Thicket',(x-.44,y+.35,z),angle,t,'North and west/Willows',71.)
    import crags
    crags.place(s)
    chambers.place(s)
    cup_banks.place(s)
    x,y=PINNACLE[:2]
    def put(label,h=0,limit=0):
        s.put(label,(x,y,BASE+h),0,1,'Mountain summit',limit)
    put('SutraBase')
    put(sp.PREFIX[3]+'Relic',sp.PLINTH,65)
    put(sp.PREFIX[3]+'Crown',sp.LOFT)
    for j in range(sp.STORIES-1):
        z=sp.PLINTH+j*sp.LIFT
        put('SutraTurn',z,76)
        put(sp.PREFIX[3]+'Ring'+str(j),z)
        for i in range(4):
            u,v=sp.quarter(i,-1.395,-1.395)
            s.glow((x+u,y+v,BASE+z+i*sp.LIFT*.25+2.248),907,4.67,2215+235*(i%2))
    s.glow((x+3.72,y+1.22,BASE+sp.LOFT+2.128),1104,5.12,2349)
    s.glow((x-3.36,y-2.486,BASE+sp.LOFT+2.403),813,5.26,2482)
