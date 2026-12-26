"""Stone plinths, lantern lanes and upper city above the festival.
The two 14 x 8 m paving patterns repeat in half-bay steps. Keep all
pivots local for draw distance and the shadow cache.
"""
import sys
from math import pi
from bian_mesh import *
from bian_revet import ashlar,bond,block,grass
from bian_fengle import paving,steps,banister
import blaze_plan as b

def sheet(odd):
    m=Kit('BlazeField'+str(int(odd)))
    # Recess the grout behind the chipped lip. The pale margin follows
    # a contour lane all the way from the garden end to the return.
    m.box('Brick',(7.,0.,-.16),(14.,7.997,.185))
    for a,d in [(0.,.397),(.581,2.762),(2.938,14.)]:
        paving(m,a,d,-4.,4.,.0,1.189 if odd else 1.345,.759 if odd else .694,.015)
    for x in [.482,2.848]:
        for i in range(8):
            block(m,'Brick' if i%2 else 'Rill',(x,i-3.5,.007),.179,.992,.094,.008)
            block(m,'Grey',(x,i-3.5,.012),.063,.064,.029,.007,.785)
    # Minute weeds caught at the base of a curb, outside the main path.
    for _ in range(7):
        grass(m,V((m.rng.uniform(.043,.277),m.rng.uniform(-3.93,3.93),-.017)),.089,9,False)
    return m

def foot(t,edge):
    m=Kit(('BlazeSide' if edge else 'BlazeFace')+str(t.index))
    a=3.5 if edge else 4.
    h=t.h
    m.box('Brick',(.124,0.,.5*h-.119),(.211,2*a-.007,h-.025))
    # Face towards -X. Deeper courses grade towards damp blue blocks.
    n=round((h-.534)/.352)
    d=(h-.534)/n
    for i in range(n):
        c=.24+(i+.5)*d
        tones=('Brick','Gritstone','Rill') if i<2 else ('Grey','Stone','Gritstone','Brick','Stone','Brick')
        for lo,hi in bond(m,-a,a,round(2.*a/(1.381 if i%5==0 else .997)),.43*(i%2),.097):
            ashlar(m,m.rng.choice(tones),V((m.rng.uniform(-.013,.009),.5*(lo+hi),c)),hi-lo-.009,d-.007,.016,.034,pi)
    for z,x,w,height,colour in [(.113,-.052,.307,.289,'Brick'),(.244,-.059,.267,.076,'Gritstone'),
                           (h-.334,-.048,.291,.064,'Grey'),(h-.25,-.068,.347,.097,'Brick'),
                           (h-.13,-.078,.416,.151,'Gritstone')]:
        m.box(colour,(x,0.,z),(w,2*a-.008,height))
    for i in range(7):
        block(m,'Rill' if i%3==0 else 'Grey',(-.105,(i-3)*2*a/7,h-.027),.371,2*a/7-.005,.082,.007)
    for s in (-1.,1.):
        y=(a-.569)*s
        for k,w,z,height,reach in [('Gritstone',.516,.273,.56,.239),('Brick',.361,(h+.117)*.5,h-.783,.162),
                                 ('Grey',.541,h-.534,.172,.215),('Rill',.628,h-.408,.111,.227)]:
            block(m,k,(-reach*.47,y,z+.5*height),reach*1.658,w,height,.025)
        for j in range(1,int(h)-1):
            m.box('Grey',(-.092,y,.526+j),(.298,.431,.119))
    return m

def stair(t,w):
    m=Kit(b.flight_name(t,w))
    for v in t.flight(0.,w):
        steps(m,v) if v.kind=='flight' else banister(m,v)
    # All levels share the same top-surface transform for the stairs,
    # rails and contact. Rebase the vertical coordinate for instancing.
    m.v=[(x,y,z-t.base) for x,y,z in m.v]
    return m

def rail(t):
    m=Kit('BlazeRail'+str(t.index))
    for v in t.rampart():banister(m,v)
    m.v=[(x,y,z-t.high) for x,y,z in m.v]
    return m

def author():
    parts={'BlazeField'+str(i):(sheet,i) for i in range(2)}
    for t in b.LANES:
        for w in [b.SLIM,b.WIDE]:parts[b.flight_name(t,w)]=(stair,t,w)
        for s in [0,1]:parts[('BlazeSide' if s else 'BlazeFace')+str(t.index)]=(foot,t,s)
        parts['BlazeRail'+str(t.index)]=(rail,t)
    for key,(fn,*args) in parts.items():
        if '--only' in sys.argv and key not in sys.argv:continue
        m=fn(*args)
        assert m.name==key
        yield m
