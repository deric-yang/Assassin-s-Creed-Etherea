"""Trace the three linked stair streets, in either direction.
Between each pair of arrows the same pawn walks the entire loop.
Only the establishing views and independent route starts use place.
"""
import sys
import blaze_plan as p
from quarter_plan import real

X=[131.97,145.711,159.733,173.824]
Z=[.0]+[t.high for t in p.LANES]

ROUTES=[
    (36.,23.,31.65,-32.,-39.,-47.),
    (16.,.8,10.52,-11.36,-21.5,-26.),
    (-14.,41.,41.,51.),
]

def put(op,k,*values):
    print(' '.join([op,k,*map(real,values)]))

def trace(ys,i=0,pics=False):
    path=[]
    for k,y in enumerate(ys):
        h=len(ys)//2
        start=k if k<h else 2*h-k
        end=k+1 if k<h else start-1
        t=p.LANES[min(start,end)]
        assert y in [a for a,_ in t.streets]
        for n in (start,end):
            here=(X[n],y,Z[n])
            if not path or here!=path[-1]:path.append(here)
    for j,q in enumerate(path):
        count=str(100*i+j)
        tag=('Path'+count if pics else '-')
        if not j:
            put('place','-',*q,0,-7)
            put('wait',tag,4.593 if pics else .636)
        else:
            put('go',tag,*q,.314,.228,39.,-9.)
            if pics:put('wait','-',.182)
    return path

def camera(name,origin,target,angle=74.,duration=2.013):
    put('view',name,*origin,*target,angle,duration)

def vistas():
    put('place','-',125.9,36.,4.92,1.,-6.)
    put('wait','-',5.421)
    camera('Silhouette',(77.3,19.22,16.63),(148.,19.55,11.765),65.,2.3)
    camera('Climb',(127.619,36.,1.815),(175.767,28.844,21.779),82.)
    camera('Lantern',(117.813,54.86,12.71),(154.,32.47,12.577),68.)
    camera('Temple',(116.8,-28.175,14.228),(163.51,-15.,12.),66.)
    camera('Guild',(106.39,-1.087,9.226),(172.81,-2.49,17.112),74.)
    put('place','-',173.773,31.63,14.04,179.,-7.)
    put('wait','-',3.346)
    camera('North',(181.89,-66.734,39.627),(158.986,5.21,9.486),73.)
    camera('South',(179.879,67.15,38.417),(154.,.848,11.528),72.)
    camera('City',(173.535,32.181,16.016),(72.575,8.46,1.214),84.)
    camera('Beacons',(153.11,39.719,9.324),(178.761,30.,21.32),71.)
    camera('Rise',(146.168,22.99,6.312),(158.533,23.,10.574),78.)
    camera('Third',(159.841,31.68,10.75),(172.12,31.67,15.814),78.)
    camera('Trade',(145.998,-28.229,6.343),(152.938,.166,6.741),77.)
    camera('Shops',(131.887,15.722,1.876),(140.244,28.331,3.421),78.)
    camera('Junction',(173.489,-36.661,15.76),(177.64,-10.295,17.826),82.)

if __name__=='__main__':
    if '--survey' in sys.argv:vistas()
    else:
        for i,ys in enumerate(ROUTES):
            if '--main' in sys.argv and i:continue
            trace(ys[::-1] if '--reverse' in sys.argv else ys,i,'--views'in sys.argv)
