"""Hand-set stones over the original, continuous traversal mesh."""
def lane(plan,start,end,breadth,seed,name):
    from math import hypot,atan2,degrees
    from random import Random
    x,y=start
    dx,dy=end[0]-x,end[1]-y
    d=hypot(dx,dy)
    n=max(round(d/7.2),1)
    rng=Random(seed)
    order=[]
    while len(order)<n:
        order.extend(rng.sample(range(6),6))
    for i in range(n):
        x0=x+dx*(i+.5)/n
        y0=y+dy*(i+.5)/n
        heading=degrees(atan2(dy,dx))+rng.choice((0.,180.))
        plan.put('Stoneway'+str(order[i]),(x0,y0,.0),heading,(d/n/7.2,breadth/8.64,1.),
                 folder='Old Street/'+name,limit=56,shadow=False)

def place(plan):
    lane(plan,(-60.2,0.),(-17.,0.),8.64,102,'West Approach')
    lane(plan,(17.,0.),(129.42,0.),8.64,83,'Gate Road')
    # End the cut stone at the two bridge aprons. Between crossings
    # the cambered towpaths remain earthen (loam.py).
    for sign,bank in ((-1,'West'),(1,'East')):
        lane(plan,(15.01*sign,-62.),(21.93*sign,-62.),4.877,733+sign,bank+' Reed')
    lane(plan,(21.93,-61.16),(51.85,-61.16),4.831,397,'Show Lane')
    lane(plan,(-44.12,-62.),(-21.93,-62.),4.877,386,'Pepper Lane')
    lane(plan,(67.25,-36.),(126.15,-36.),7.43,71,'Oil Street')
    lane(plan,(67.25,36.),(124.01,36.),7.43,79,'Potters North')
    lane(plan,(47.69,-38.31),(47.69,-4.32),4.24,117,'Silk Lane')
    lane(plan,(47.69,4.32),(47.69,78.),4.24,123,'Warehouse Row')
