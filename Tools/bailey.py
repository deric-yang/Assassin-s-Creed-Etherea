"""Rampart end bays, access and stores. Positions in metres.
Positive local X looks along the rampart towards the main gate.
"""
from math import sin,cos,radians
from forks import local
from pathlib import Path
import json

SILL=10.6
# name, wall station, yaw, fired tile profiles (tuck, half width, half depth, rise, hip)
TOWERS=(('BellEnd',-89.,90.,((3.935,5.471,4.555,1.731,.38),)),
        ('BeaconEnd',82.,-90.,((3.655,5.341,4.563,1.344,1.),
                               (6.846,4.302,3.261,1.786,.61))))
# The body of the shallow quivers is against the battlements. The wider
# fire-lances and crossbows have their own braced stands.
STORES=('PikeStore','BoltStore','WindlassStore','LanceStore')
WIDTHS=((.318,.882,2.397),(.347,.538,1.084),(.459,.881,1.204),(.349,.782,1.993))
# Keep the outlook, both stairheads, and the two passing lanes open.
ROWS=(
    (-1,-80.4,2),(1,-77.3,3),(-1,-71.,0),(1,-61.37,1),
    (-1,-50.45,3),(1,-44.6,0),(-1,-38.43,1),(1,-34.07,2),
    (-1,-26.73,0),(-1,-19.14,2),(1,-15.49,3),(-1,-13.154,1),
    (1,-6.125,1),(-1,-4.372,3),(1,4.413,0),(-1,6.153,1),
    (1,12.109,2),(1,19.33,1),(-1,22.262,3),(1,27.485,0),
    (-1,33.816,1),(1,38.461,2),(-1,41.222,0),(1,48.546,1),
    (-1,57.221,2),(1,65.471,3),(-1,70.855,0),(1,74.021,1))
def racks():
    for s,y,k in ROWS:
        d,w,h=WIDTHS[k]
        x=57.5+s*(3.304-d)
        yield dict(key=STORES[k],at=[x,y,SILL+.015],yaw=0. if s<0 else 180.,
                   shape=[d,w,h],kind=k)

def blockout(t):
    # Replace the two visible primitive lane stops left by the blockout.
    t.boxes[:]=[o for o in t.boxes if o['name']!='Limit_Wall']
    for name,y,yaw,sheets in TOWERS:
        point=lambda u,v:(local(57.5,y,yaw,u,v,0.)[:2])
        def box(key,u,v,z,du,dv,h,mat='Timber'):
            t.box('Postern_'+key,local(57.5,y,yaw,u,v,z+SILL),(du,dv,h),mat,yaw,dress=False)
        top=sheets[0][0]
        box('Back',-3.06,0.,1.847,.373,7.897,3.699,'Brick')
        box('Threshold',0.,0.,.054,6.355,6.546,.205,'Stone')
        box('CrossTie',0.,0.,top-.186,6.585,7.211,.432)
        box('Reserve',-2.,1.968,.661,1.131,1.611,1.013)
        box('Signal',-1.949,-1.816,1.203,1.08,1.728,2.108)
        for s in [-1,1]:
            box('Shield',.032,s*3.242,1.816,6.492,.314,3.66,'Brick')
            box('Wing',3.112,s*2.497,1.81,.278,1.539,3.68)
            box('Post',3.054,s*1.658,1.809,.334,.334,3.68)
        if len(sheets)>1:
            box('Drum',0.,0.,5.304,4.359,5.84,2.955,'Timber')
        for z,b,a,rise,hip in sheets:
            r=min(a,.87*b)
            runs=sorted({0.,.135,.30,.48,.7,.88,1.,hip})
            h=lambda u:SILL+z+.084+rise*(.47*u+.53*u*u)
            for s in [-1,1]:
                for u,v in zip(runs,runs[1:]):
                    t.ramp('Postern_Pitch',point(s*a*(1-u),0.),point(s*a*(1-v),0.),
                           h(u),h(v),2*(b-r*min(u,hip)),.225,'Tile',dress=False)
                    if v<=hip:
                        t.ramp('Postern_Hip',point(0.,s*(b-r*u)),point(0.,s*(b-r*v)),
                               h(u),h(v),2*a*(1-u),.221,'Tile',dress=False)
                box('Eaves',s*(a-.02),0.,z-.115,.235,2*b,.336)
                box('Fly',0.,s*(b-.012),z-.122,2*a,.229,.389)
            box('Ridge',0.,0.,z+rise+.159,.443,2*(b-r*hip),.362,'Tile')


def install(s):
    for name,y,yaw,sheets in TOWERS:
        s.put(name,(57.5,y,SILL),yaw,1,'Rampart/Watchhouses')
        for sign in [-1,1]:
            s.glow(local(57.5,y,yaw,3.478,sign*1.825,SILL+2.657),376,3.817,2550)
        s.glow((57.5,y,SILL+2.877),574,5.391,3150)
    # The night lamps show the stairs and the breaks between arms stands.
    for x,y in ((60.78,-54.915),(60.78,-28.08),(54.23,26.87),(60.78,45.64),
                (54.23,63.1),(54.23,-63.312),(54.23,-32.172),(60.78,69.73)):
        s.put('WatchCage',(x,y,SILL+.715),0 if x<56. else 180.,1,'Rampart/Lanterns',104)
        s.glow((x,y,SILL+2.049),265,4.168,2510)

def export():
    root=Path(__file__).resolve().parents[1]
    p=root/'Content/River/Data/Bailey.json'
    p.write_bytes((json.dumps(dict(stores=list(racks())),indent=1)+'\n').encode())
if __name__=='__main__':export()
