"""Three gateways at the head of the potters' row, all coordinates in metres.
+X through the pavilions, towards the inner court. Both stairways run uphill in +X.
"""
Y=36.
HIGH=4.92
HALF=6.78
STAIR=8.09
WIDE=2.34
FRONT=118.49
BACK=122.31
BEGIN=116.05
LAND=124.45
END=126.99
POSTS=(2.971,6.7)
GATE=5.032
SUMP=116.477
WINCH=120.46
TAKE=(113.825,Y,0.)
TRIGGER=(122.718,Y,HIGH)
PORT=(.0,-GATE,GATE)

def blockout(t):
    """The upper arcade is traversable under the larger centre canopy."""
    def slab(k,x1,x2,y1,y2,h,d,mat='Timber',solid=True):
        t.slab('Lantern_'+k,x1,x2,Y+y1,Y+y2,h,d,mat,dress=False,block=solid)
    def pair(k,x1,x2,y1,y2,*args):
        slab(k+'A',x1,x2,y1,y2,*args)
        slab(k+'B',x1,x2,-y2,-y1,*args)
    def bar(k,x,y,w,d,z,h,mat='Timber'):
        pair(k,x-w*.5,x+w*.5,y-d*.5,y+d*.5,z+h,h,mat)
    # Deep gates on a stone base. The exterior troughs take the head of
    # water between lanes, clear of each of the three playable openings.
    slab('Balcony',FRONT,BACK,-HALF,HALF,HIGH,.436,'Deck')
    slab('Rear',BACK,END,-HALF,HALF,HIGH,.241,'Deck')
    for i,dy in enumerate(POSTS):
        bar('GatePost'+str(i),FRONT+.283,dy,.562,.463,0.,9.14)
        # The central pair split into two uprights at the rail, leaving an
        # opening for the arms of each tender to reach the handwheel.
        bar('RearPost'+str(i),BACK-.24,dy,.42,.404,0.,HIGH if i==0 else 9.14)
        if i==0:
            for side,at in [('L',dy-.979),('R',dy+.979)]:
                bar('Upright'+side,BACK-.412,at,.188,.188,HIGH,3.864)
        bar('Frame'+str(i),END-.21,dy,.336,.361,0.,HIGH)
        bar('Foot'+str(i),FRONT+.27,dy,.761,.643,0.,.44,'Brick')
    shift=POSTS[0]
    bar('Pool',SUMP,shift,2.47,2.158,0.,.712,'Stone')
    bar('Reservoir',WINCH,shift,2.79,1.693,0.,11.65,'Brick')
    bar('Pump',121.64,shift,.838,2.163,HIGH,2.158)
    slab('Line',FRONT,FRONT+.163,-HALF,HALF,HIGH+1.04,1.04)
    slab('BackRail',END-.14,END,-STAIR-WIDE*.5,STAIR+WIDE*.5,HIGH+1.04,1.04)
    pair('Turn',LAND,END,HALF,STAIR+WIDE*.5,HIGH,.241,'Deck')
    pair('TurnRail',LAND,END,STAIR+WIDE*.5-.116,STAIR+WIDE*.5,HIGH+1.04,1.04)
    pair('GalleryRail',FRONT,LAND,HALF-.084,HALF+.062,HIGH+1.,1.)
    pair('Cladding',122.39,126.311,6.599,6.763,4.333,4.34,'Brick')
    pair('StairWall',FRONT+.26,LAND,HALF-.042,STAIR-WIDE*.5+.037,HIGH-.18,HIGH-.18,'Brick')
    bar('Shoe',END-.392,STAIR+.741,.361,.286,0.,HIGH,'Brick')
    bar('Strut',LAND-.397,STAIR+.837,.287,.302,0.,HIGH-.269,'Timber')
    for s in (-1,1):
        y=Y+STAIR*s
        def inclined(label,across,h,w,depth,key):
            t.ramp('Lantern_'+label,(BEGIN,y+across),(LAND,y+across),h,HIGH+h,w,depth,key,dress=False)
        inclined('Stair',0.,0.,WIDE,.294,'Deck')
        for hand in (-1,1):
            inclined('Rail',hand*(WIDE*.5-.061),1.06,.122,.913,'Timber')
        # Prevent entry under the low overhanging half of the flight.
        pair0=STAIR*s
        for i,(a,b) in enumerate(((.74,1.73),(1.73,2.77),(2.77,3.63),(3.63,4.64),(4.64,5.293))):
            h=HIGH*a/(LAND-BEGIN)-.176
            slab('Screen'+str(i),BEGIN+a,BEGIN+b,pair0-WIDE*.5+.051,pair0+WIDE*.5-.051,h,h,'Brick')
        slab('Grille',BEGIN+5.293,BEGIN+5.558,pair0-WIDE*.5,pair0+WIDE*.5,2.79,2.79,'Timber')
    # Light mechanism. Grey silhouettes stand in for the high structure.
    slab('Lintel',FRONT-.163,BACK+.23,-HALF-.15,HALF+.15,9.362,.412,'Deck')
    pair('Wing',FRONT-.321,BACK+.164,.93,HALF+.66,10.276,.946,'Timber',False)
    slab('Crest',119.16,121.65,-1.419,1.419,13.145,3.881,'Amber',False)
    pair('Jaw',116.917,FRONT+.316,2.166,3.793,7.766,1.53,'Amber',False)
    pair('Neck',117.759,118.675,3.779,6.516,8.128,1.256,'Amber',False)
    pair('Source',117.133,117.362,2.551,3.452,6.369,5.77,'Stone',False)

WIND=118.91
HEIGHT=6.217
MAST=(120.34,Y,12.231)
WHEELS=[(121.726,Y+sign*2.986,6.074) for sign in [-1,1]]
# The names are shared by Unreal, the source assembly and the roof sampler.
PARTS={
    'FeastGates':(120.78,Y,0.),'FeastFlight':(121.63,Y,0.),'FeastUpper':(121.64,Y,HIGH),
    'FeastEaves':(120.396,Y,9.429),'FeastSummit':(120.34,Y,10.39),
    'FeastScreens':(120.03,Y,HIGH),'FeastSources':(119.13,Y,0.),
    'FeastGardens':(116.477,Y,0.),
    'FeastAmber':(117.584,Y-3.063,6.928),'FeastAzure':(117.584,Y+3.063,6.928)
}
def place(p):
    for key,at in PARTS.items():
        p.put(key,at,folder='Inner market/Lantern Mountain')
    for s in (-1,1):
        for x,dy,z,power,r in [(117.833,6.28,3.819,301,4.64),(123.041,5.36,3.22,426,4.31),
                              (120.973,4.89,7.72,362,4.17),(125.547,8.81,6.48,158,3.338),
                              (116.029,8.997,1.38,138,3.152)]:
            p.glow((x,Y+dy*s,z),power,r,2190)
    for x,y,z in [(119.261,Y,3.875),(124.402,Y,3.88),(121.548,Y,8.16)]:
        p.glow((x,y,z),283,4.564,2120)

# Pivots are authored in the mesh, never recentered on their bounds.
ROLL_R=.461
ROLL_X=120.46
RETURN_Z=.839
DELIVERY_Z=7.947
MOTION={'FeastRoundel':MAST,'FeastReel':WHEELS[1],
        'FeastRoll':(ROLL_X,WHEELS[1][1],DELIVERY_Z),
        'FeastBucket':(ROLL_X,WHEELS[1][1]+ROLL_R,6.172)}

# Local axial coordinates at the snout. Positive along points out towards
# the arriving public. Positive lateral is to the left of an arriving viewer.
HEAD_X=117.584
HEAD_Y=3.063
HEAD_Z=6.928
TILT=.154
TURN=.271
NOZZLE=(1.061,0.,-.311)
def snout(s,along=0.,lateral=0.,up=0.):
    from math import sin,cos
    a=along*cos(TILT)+up*sin(TILT)
    z=up*cos(TILT)-along*sin(TILT)
    return (HEAD_X-a*cos(TURN)+s*lateral*sin(TURN),
            HEAD_Y*s-s*a*sin(TURN)-lateral*cos(TURN),HEAD_Z+z)
