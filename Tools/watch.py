"""Public stair from Oil Lane and the high way behind Bridge Street.
World coordinates in metres. Three straight flights with turning platforms.
"""
X,Y=39.92,-26.38
FIRST,SECOND,TOP=5.91,10.26,13.64
EAST,WEST=45.36,34.48
OUT=(31.72,-29.56,TOP)
LOW=(13.886,-30.64,0.)
STAIRS=[
    ((EAST,-31.72),(EAST,-22.22),0.,FIRST,2.46,36),
    ((44.12,-20.83),(35.81,-20.83),FIRST,SECOND,2.54,27),
    ((WEST,-22.13),(WEST,-28.26),SECOND,TOP,2.44,21)]
PADS=[
    ('Cradle',44.13,46.59,-22.22,-19.47,FIRST),
    ('Hose',33.19,35.81,-22.13,-19.47,SECOND),
    ('Crown',33.19,35.87,-31.25,-28.26,TOP),
    ('Plinth',35.87,44.12,-31.25,-22.13,TOP),
    ('Alarm',31.14,33.19,-30.51,-28.65,TOP)]
HIGHWAY=[
    ('Turn',44.4,46.94,-9.68,-7.47,3.30),
    ('Apron',44.4,45.67,-7.47,-6.41,3.30),
    ('Tub',45.53,47.26,-11.78,-9.68,4.55),
    ('Cask',45.53,47.26,-15.38,-11.78,FIRST),
    ('Link',45.53,47.26,-19.47,-17.67,FIRST),
    ('Drying',18.46,23.32,-14.38,-8.88,5.21),
    ('OuterStop',18.34,18.54,-14.38,-8.88,5.89)]
POSTS=[(x,y) for x in (36.6,40.04,43.4) for y in (-30.47,-22.91)]
def replace(label,x,y):
    return label=='Warehouse' and abs(x-39.5)<.01 and y<0

def blockout(t):
    def slab(k,x0,x1,y0,y1,z,h=.24,mat='Deck'):
        t.slab('Watch_'+k,x0,x1,y0,y1,z,h,mat,dress=False)
    # No overlap between the ascending turning platforms and the city ramp.
    slab('Foundation',35.87,44.12,-31.25,-22.13,TOP-.23,TOP-.23,'Brick')
    for i,(a,b,z0,z1,w,_) in enumerate(STAIRS):
        t.ramp('Watch_Steps'+str(i+1),a,b,z0,z1,w,.292,'Stone' if i==0 else 'Deck',dress=False)
    for k,*s in PADS+HIGHWAY:slab(k,*s,h=.724 if k=='OuterStop' else .24)
    slab('StopRail',21.53,23.40,-5.71,-5.54,4.385,2.185,'Timber')
    for x,y in POSTS:t.box('Watch_Post',(x,y,TOP+1.79),(.284,.284,3.58),'Timber',dress=False)
    slab('Canopy',34.57,45.25,-31.93,-21.32,TOP+3.8,.38,'Tile')
    # A testable solid limit. The stage model will follow the same envelope.
    for k,x0,x1,y0,y1,z in [
       ('EastKerb',46.51,46.61,-22.22,-19.57,FIRST),
       ('WestKerb',33.19,33.29,-22.13,-19.47,SECOND),
       ('DrumRail',33.19,44.12,-31.25,-31.13,TOP),
       ('SouthRail',35.87,44.12,-22.27,-22.13,TOP),
       ('EastRail',43.98,44.12,-31.25,-22.13,TOP)]:
        slab(k,x0,x1,y0,y1,z+1.06,1.06,'Timber')
    for n,(a,b,lo,hi,w,steps) in enumerate(STAIRS):
        dx,dy=(w*.5-.06)*(b[1]-a[1]!=0),(w*.5-.06)*(b[0]-a[0]!=0)
        if n==2:dx=-dx
        t.ramp('Watch_Railing'+str(n+1),(a[0]+dx,a[1]+dy),(b[0]+dx,b[1]+dy),
               lo+.986,hi+.986,.11,.845,'Timber',dress=False)

ANCHOR={
    'WatchKeep':(39.995,-26.69,0.),
    'WatchChamber':(39.92,-26.624,TOP),
    'WatchEaves':(39.91,-26.625,17.435),
    'WatchFlights':(40.,-26.60,0.),
    'WatchYard':(39.99,-31.94,0.),
    'WatchDrying':(20.85,-11.63,0.),
    'WatchTrestle':(46.07,-12.97,0.),
    'WatchCable':OUT,
}
CHAINS=[(35.094,-31.796,17.015,3,.94),(35.154,-21.77,16.94,3,.932),
        (44.78,-31.563,16.988,4,1.026),(44.789,-21.89,17.016,3,.926),
        (36.265,-26.62,16.579,1,.898),(42.724,-24.962,16.598,1,.857)]
def place(p):
    f='Bridge Street/High Watch'
    for key,at in ANCHOR.items():p.put(key,at,folder=f)
    for x,y,z,count,k in CHAINS:
        p.glow((x,y,z-.593*k),327 if count==1 else 511,5.476,2070)
    for x,y,z in [(40.01,-32.49,2.755),(46.73,-20.451,6.977),
                  (33.124,-19.574,11.37),(21.126,-8.493,4.463),(12.812,-31.785,2.064)]:
        p.glow((x,y,z),248,3.76,2190)
    p.block('Buckets',(37.241,-32.015,.533),(2.672,1.493,1.067))
    p.block('Ladders',(42.598,-32.16,1.55),(2.251,1.216,3.1))
    p.block('WatchDoor',(39.995,-31.418,1.5),(3.017,.29,3.))
    p.block('Records',(43.165,-27.427,TOP+.51),(.91,1.29,1.013))
    p.block('Pillar',(36.60,-26.68,TOP+1.38),(.31,.31,2.76))
    p.block('Pillar',(43.4,-26.68,TOP+1.38),(.31,.31,2.76))
    for x,y in [(33.035,-28.526),(33.15,-30.50),(12.954,-31.734),(12.833,-29.681)]:
        hi=TOP if x>20 else 0.
        p.block('Tackle',(x,y,hi+1.36),(.198,.198,2.72))
    for x,y in [(18.656,-14.15),(18.656,-9.106),(22.952,-9.106),(22.952,-14.15)]:
        p.block('LoftPost',(x,y,2.5),(.204,.204,5.))
