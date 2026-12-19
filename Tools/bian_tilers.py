"""Repair scaffold on Tea Road. Physical treads in town.Layout.tilers."""
from bian_mesh import *
from bian_carpentry import board
from bian_goods import *
from bian_rigging import *

def trays(m,x,y,z,n=5):
    for j in range(n):
        q=V((x+m.rng.uniform(-.009,.009),y+m.rng.uniform(-.007,.007),z+j*.032))
        for i in range(3):
            profile=[]
            for t in (0,.21,.31):
                pts=[]
                for a in arc(.23,pi-.23,8):
                    pts.append(q+V((t,(i-1)*.164+.086*cos(a),.082*sin(a))))
                for a in arc(pi-.23,.23,8):
                    pts.append(q+V((t,(i-1)*.164+.069*cos(a),.064*sin(a))))
                profile.append(pts)
            m.profile('Tile' if m.rng.random()<.764 else 'Glaze',profile)
    for f in [.063,.259]:
        m.pipe('Straw',[(x+f,y-.26,z),(x+f,y-.25,z+n*.033+.04),
            (x+f,y-.20,z+n*.033+.055),(x+f,y+.18,z+n*.033+.055),
            (x+f,y+.25,z+n*.033+.024),(x+f,y+.26,z)],.009,5)

def author():
    m=Kit('Tilers')
    u=m.rng.uniform
    # Origin at western toe, on the centre of the run.
    for seg,(x0,x1,h) in enumerate([(0.,1.62,1.13),(1.65,3.8,2.36)]):
        m.part='Trestles'
        for a in (x0+.124,x1-.124):
            m.beam('Charred',(a,-.778,h-.17),(a,.778,h-.17),.167,.162)
            for b in (-.603,.603):
                m.post('Timber',a,b,.024,h-.105,.088,10,.075)
                m.post('Oak',a,b,.061,.18,.104,10)
                m.post('Stone',a,b,0,.072,.123,10)
                for t in [h-.305,.312]+([1.103] if seg else []):
                    lash(m,(a,b,t),Z,.091,4,.012)
                m.rod('Oak',(a-.103,b,h-.183),(a+.103,b,h-.183),.024,9)
            pole(m,(a-.09,-.60,.21),(a-.09,.60,h-.266),.054)
        for side in (-1,1):
            y=side*.612
            for t in [.25,h-.203]+([1.02] if seg else []):
                m.beam('Charred',(x0+.006,y,t),(x1-.006,y,t),.126,.168)
            pole(m,(x0+.115,y*1.107,.223),(x1-.12,y*1.107,h-.198),.053)
            if seg:pole(m,(x1-.115,y*.886,.24),(x0+.154,y*.886,h-.224),.053)
        m.part='Treads'
        for j in range(7):
            y=(j-3)*.2172
            key=m.rng.choice(['Oak','Deck','Timber','Deck'])
            board(m,key,(x0+u(-.011,.012),y,h),(x1+u(-.009,.011),y,h),.212,.103)
        # Double binding at the free edge serves as the visual cue for a handhold.
        pole(m,(x0-.018,-.758,h-.123),(x0-.018,.758,h-.123),.047)
        for y in (-.558,-.259,.21,.552):
            lash(m,(x0-.018,y,h-.123),Y,.056,6,.0104,key='Straw')
        m.part='Stores'
        if not seg:
            crate(m,.573,-.26,.018,.684,.56,.546)
            trays(m,.416,-.236,.564,5)
            bundle(m,1.112,.287,.018,.697)
        else:
            for j in range(5):
                board(m,'Timber',(1.734,(j-2)*.215,1.115),(3.73,(j-2)*.215,1.115),.209,.098)
            for j in range(4):
                trays(m,1.84+.404*j,.274,1.116,5+j%3)
            crate(m,2.30,-.22,.014,.917,.733,.79)
            weave(m,3.239,.12,.024,.71)
            coil(m,(2.314,-.089,.812),.243,5,.016)
            # A perfunctory apron of slats and drying cord opens the face toward the street.
            for j in range(19):
                y=-.46+j*.036
                pole(m,(3.584,y,.119),(3.49,y,.911+u(-.05,.074)),.017)
            for x in [2.087,3.254]:
                m.pipe('Straw',[(x,.697,2.116),(x-.12,.71,1.77),(x-.027,.705,1.56),(x+.112,.687,1.643),
                    (x+.041,.71,2.134)],.012,6)
            awl(m,(3.439,-.58),2.362,.36)
    return [m]
