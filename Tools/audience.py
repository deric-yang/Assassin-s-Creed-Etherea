"""Reserved seats and starting marks. Keep both staircases and the long aisle free."""
from peony import *
import math

PLAYERS={138:'Hauler',139:'Traveller',140:'Runner',141:'Fisher',142:'Embroiderer',143:'Musician',
         173:'Runner',174:'Traveller',175:'Woodworker',176:'ReedGirl',177:'Fisher',178:'SilkDyer'}
STANDS={162:'GateClerk',163:'Embroiderer',164:'Hostess',165:'InkMaster',166:'Musician',
        167:'Merchant',168:'Matron',169:'Baker',170:'ReedGirl',171:'Hauler',172:'RiverElder',
        187:'Herbalist',188:'Woodworker',
        189:'Hostess',190:'Fisher',191:'Merchant',192:'ReedGirl'}
SPECTATORS=['Potter','Merchant','InkMaster','ReedGirl','Matron','Woodworker',
            'Embroiderer','Hauler','GateClerk','Herbalist','Musician','Fisher',
            'Hostess','RiverElder','Traveller','Baker','SilkDyer','Runner']
SCORERS=['Potter','Woodworker','Baker','Musician','Traveller','GateClerk','InkMaster','Hostess']
def arrange(at,go,actors,preferred):
    def set_mark(i,x,y,z,yaw,act='Rest',prop='',**attrs):
        at(i,x,y,yaw,act,prop)
        actors[i].update(grade=dict(axis=0,knots=[[0.,z]]),**attrs)
    preferred.update(PLAYERS)
    preferred.update(STANDS)
    for i,kind in enumerate(SPECTATORS,144):preferred[i]=kind
    for i,kind in enumerate(SCORERS,179):preferred[i]=kind
    set_mark(138,CX,-76.247,1.207,90)
    set_mark(139,CX-8.493,BEAM_Y,WIRE,0)
    set_mark(140,CX+3.691,-76.97,1.207,102)
    set_mark(141,CX-4.541,-78.332,1.207,63)
    set_mark(142,CX+5.274,-79.787,1.207,114,'Call')
    set_mark(143,CX-2.881,-76.468,1.207,77)
    for r,(x,y,w,h) in enumerate(tiers()):
        for k in range(3):
            j=144+r*3+k
            set_mark(j,x+(k-1)*1.298+(.067 if j%2 else -.042),y-.504,0.,-90,
                     seat=round(h*1.076,4))
    # Keep feet outside rail posts. Middle of the front balcony is reserved
    # for the player, who can also watch from either side of the runway.
    for n,(x,y,yaw) in enumerate([
            (25.51,-71.072,-22),(25.58,-68.988,-31),(31.681,-65.64,-68),(32.684,-65.52,-74),
            (45.895,-73.857,-164),(46.,-70.738,-148),(39.18,-65.53,-106),(40.379,-65.646,-121)]):
        set_mark(162+n,x,y,DECK,yaw,('Nod','Point','Talk','Rest')[n%4])
    set_mark(170,24.069,-64.232,0.,54,'Call')
    set_mark(171,47.515,-64.144,0.,110,'Wave')
    set_mark(172,34.688,-63.716,0.,60,'Nod')
    for n,(x,y,yaw) in enumerate([(SHOT[0],RY,0),(RECEIVE[0],RY,180),
            (32.75,-55.91,49),(41.72,-47.981,-127),(42.89,-55.983,119),(31.58,-47.92,-62)]):
        set_mark(173+n,x,y,PITCH,yaw)
    n=179
    for k in (-1,1):
        for j in (-1,1):
            for a in (-1,1):
                set_mark(n,RC+j*4.84+a*.832,RY+k*(6.19-.504),PITCH,-90*k,seat=.50249)
                n+=1
    # The tea seller serves the near team between the tea awning and the
    # red bench. The entire route is west of the shadow players' sightline.
    go(187,[(22.484,-43.612),(30.351,-44.181)],'Wave','',False,True)
    go(188,[(19.864,-78.018),(19.864,-61.634),(19.864,-46.789),(19.864,-61.705)],'Rest','Bundle',False,True)
    set_mark(189,TEA_X-.336,-40.312,0.,-73,'Call')
    set_mark(190,HIDE_X+.456,-40.408,0.,-108,'Nod')
    set_mark(191,SHADOW_X+3.176,-42.108,0.,-128,'Talk')
    set_mark(192,SHADOW_X-3.129,-42.092,0.,-54,'Rest')
