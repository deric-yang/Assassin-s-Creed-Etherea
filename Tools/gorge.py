"""Measured courses of the two cloud banks, the watercourse and its plants.
The first outer column is buried. A shelf's head, tail and crest stay on
either side of the ballistic sheets. North is negative y. Units are metres.
"""
from math import sin,cos,exp
from random import Random
from precincts import blend

DROPS=[(-183.59,-70.37,34.61,22.277,1.316,2.621),
       (-179.819,-70.096,22.348,16.704,1.584,2.183),
       (-176.466,-69.814,16.784,12.069,1.461,2.438)]
# Normalised longitudinal section of stream bed. On the flanks the same
# section becomes three bands of rock, with considerable variation in dip.
BED=[(0.,-171.02,6.1),(.077,-172.6,11.86),(.127,-176.625,11.856),
     (.225,-176.39,16.556),(.236,-176.524,16.639),(.308,-179.986,16.563),
     (.438,-179.706,22.145),(.452,-179.932,22.22),(.512,-183.81,22.165),
     (.811,-183.53,34.424),(.832,-183.82,34.461),(.898,-187.7,34.521),
     (.905,-188.101,34.779),(.914,-188.352,36.435),(.926,-188.692,37.481),
     (.936,-189.444,37.692),(.942,-189.31,38.944),(.953,-189.845,39.778),
     (.96,-190.95,39.984),(.967,-192.348,39.516),(.976,-194.31,36.5),
     (.992,-197.83,23.342),(1.,-199.77,18.41)]

def slip(t):
    for (a,x,z),(b,q,h) in zip(BED,BED[1:]):
        if t<=b:
            f=max(0.,(t-a)/(b-a))
            return x+(q-x)*f,z+(h-z)*f
    return BED[-1][1:]

def strip(t,y):
    """At low t, the foot behind the grotto never reaches the inhabited
    chambers. At the opposite bank weathering exposes a long skirt of rock.
    """
    s=blend(-120.,-107.,y)*(1.-blend(-53.,-36.,y))
    above=blend(.14,.986,t)
    x,z=slip(t)
    bowl=abs(y+69.704+.824*t)
    r=blend(1.08,4.32,bowl)
    narrow=blend(-76.4,-72.,y)*blend(-66.6,-62.,y)
    horn=(5.87*exp(-((y+99.3)*.174)**2)+6.51*exp(-((y+76.9)*.296)**2)
          +9.74*exp(-((y+62.1)*.419)**2)+5.2*exp(-((y+90)*.54)**2))
    cave=blend(-74.,-77.62,y)
    f=(.463*cos(1.773*y+.231*z)+.379*sin(2.96*y+.194*z)+.286*cos(6.197*y-.511*z))
    mass=(2.81*sin(y*.438-.061*z)+.913*cos(.863*y+.116*z)+.46*sin(1.103*y-.435*z))
    seam=(.302*sin(z*2.68-.368*y)+.12*cos(z*4.57+.15*y))
    # Melt away below the far terraces, never form a vertical end cap.
    x+=r*(mass+f+seam-(1.-above)*2.11+horn*.34)+.048*f
    x+=narrow*(.093+1.84*(1.-t))
    z+=r*((mass+horn-3.26)*(.43+.788*above)-.451*f-.287*seam)+.045*seam
    if cave:
        x=(1.-cave)*x+cave*min(-184.591,x-10.6*(1.-t)**1.694-2.468*above)
        x-=cave*max(0.,1.-abs(t-.31)*3.)*.71
    z=z*s-1.62*(1.-s)
    return x,y,z

def outcrop_ok(x,y,z,r=0.):
    if not -114.<y<-47. or z<8.:return False
    if y< -76.37 and x+r> -184.83:return False
    if y> -64.66 and x+r> -170.349:return False
    if y< -102.38 and x+r> -181.:return False
    if abs(y+70.098)<1.283+r and z<36.47 and x>-187.91:return False
    return True

def colonies():
    """Tufts and low groves follow ledges. Their root positions are
    evaluated with the same strike, scale and orientation as the rock."""
    rnd=Random(431824)
    for j in range(261):
        t=rnd.choice([.263,.49,.861,.139,.73,.92,.71])+rnd.uniform(-.06,.043)
        y=rnd.uniform(-112.,-46.)
        x,y,z=strip(t,y)
        if not outcrop_ok(x,y,z,.78):continue
        yield x,y,z,j

def woody(s):
    rnd=Random(838122)
    u=rnd.uniform
    trees=[]
    for x,y,z,j in colonies():
        if j%7 in (3,4) and z>16.45 and outcrop_ok(x,y,z,1.73) and all(
                (x-a)**2+(y-b)**2+(z-c)**2>9.71 for a,b,c in trees):
            k=u(.34,.825)
            s.put('TemplePine',(x-.174,y,z-.237*k),u(-167.,154.),k,
                  'Scree/Cloud pines',196.,u(-8.,23.),u(-12.,13.))
            trees.append((x,y,z))
        # The steep face uses only contact-cast single plants. A flat
        # clump has roots at different radii and would hang off the edge.
        # Consume the old offsets to preserve the pine silhouettes.
        for _ in range(4): rnd.random()
    # A small stand leans out of the crevices flanking the middle plunge.
    for y,t,a,k in [(-67.12,.454,71,.67),(-73.2,.696,-27,.52),(-66.66,.827,20,.816),
                    (-74.52,.231,-35,.571),(-64.319,.739,74,.61),(-83.418,.551,87,.667)]:
        x,y,z=strip(t,y)
        s.put('TemplePine',(x-.134,y,z-.18),a,k,'Scree/Over water',167.,12.7,-12.936)
