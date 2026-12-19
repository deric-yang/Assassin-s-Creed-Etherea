"""Falling folds on the airing floors. Sticks stay fixed, the lower hems catch a breeze.
For the exported card, U is the loom index and width, V increases down the cloth in UE.
"""
from bian_colour import *
from bian_eaves import strew,run,patch,crown
from bian_paving import scatter
from bian_rigging import pole
import dye_yard as yard

def cloth(m,origin,along,out,length,width,stamp,roll=False,old=False):
    # A loose front over a supported rear hem. Unequal lengths and real tears.
    c=V(origin);u=m.rng.uniform
    far=1 if length<1.23 else 1.268
    ns=ceil(width*46)
    height=ceil(length*17)
    start=u(-.06,.017);shape=u(.58,1.12);a0=u(0,6.28);wind=u(.018,.154)
    r=.042 if roll else .031
    ends=[u(-.007,.008) for t in range(ns+1)]
    if old:
        for _ in range(11):
            idx=m.rng.randrange(1,ns)
            ends[idx]-=u(.02,.168)*min(1.,length)
            ends[idx-1]-=u(.012,.034)*min(1.,length)
    def line(k,t):
        a=k/ns
        f=(a-.5)
        horiz=width*f
        fl=t*t*(3.-2.*t)
        sag=t*(.056+.066*shape)*(1.-4*f*f)*(.57+.42*sin(a0))
        phase=a0+(a*25.2+.42*sin(a*10.3))*(.873+.206*shape)+1.93*t
        fold=.029*sin(phase)+.014*cos(2.49*phase)+.039*sin(11.781*a+2.12*t)
        lift=(a-.5)*start*t+ends[k]*t**9
        drape=fl*(.887+.082*cos(9*a+t)+.161*sin(t*4.5))
        dilate=t*(.411-drape)*.11
        return c+along*(horiz*(1.-dilate)+fl*start) + out*(r+.006+fold*(.181+fl)+wind*drape) - Z*(length*t+lift+sag)
    rows=[]
    for a in arc(pi,0,6):
        row=[c+along*(width*(k/ns-.5))+out*((r+.006)*cos(a))+Z*((r+.006)*sin(a)) for k in range(ns+1)]
        rows.append((m.ids(row),.009*(1-a/pi)))
    for t in arc(1./height,1.,height-1):
        rows.append((m.ids([line(k,t) for k in range(ns+1)]),.009+t*.99))
    for j in range(len(rows)-1):
        upper,v=rows[j];lower,h=rows[j+1]
        for k in range(ns):
            a=stamp+.01+.976*k/ns;b=stamp+.01+.976*(k+1)/ns
            quad=[upper[k],upper[k+1],lower[k+1],lower[k]]
            # Y up in Blender UV space. GLB stores texture distance down the cloth.
            m.face('FloatingSilk',quad,[(a,1-v),(b,1-v),(b,1-h),(a,1-h)],True)
    if roll:
        m.rod('Woad',c-along*width*.5,c+along*width*.5,.041,18)
    # A fixed seam and triangular loops cover the ties.
    for s in [-1,0,1]:
        t=.941*s*.49
        q=c+along*t*width
        m.rod('Cord',q-.011*along,q+.011*along,r+.019,10)

def display():
    m=Kit('Lengths');u=m.rng.uniform
    # A shallow rod returns into each pair of structural posts.
    def rail(p,dirn,width,out,proj,layout,susp=0.,fray=False):
        c=V(p)+out*proj
        for sign in (-1,1):
            q=c+dirn*sign*width*.5
            if susp:
                m.rod('Cord',q,q+Z*susp,.009)
                lash(m,q,dirn,.042,4,.006)
            else:
                m.rod('Oak',q-out*(proj+.071),q+out*.096,.033,8,.021)
                m.rod('Timber',q-out*proj-Z*.193,q,.017,7)
                lash(m,q,dirn,.049,4,.006)
        m.rod('Bamboo',c-dirn*(width*.5+.126),c+dirn*(width*.5+.14),.029,10,.025)
        for j,(v,w,d,t) in enumerate(layout):
            cloth(m,c+dirn*v,dirn,out,d,w,t,j%2==1,fray)
    m.part='Street colours'
    rail((-47.508,5.382,5.212),X,4.721,-Y,.251,
             [(-1.886,.543,.912,3),(-1.32,.414,1.088,4),(-.036,1.356,1.524,10),(1.276,.437,.961,0),(1.784,.373,1.377,13)],fray=True)
    # Short tasselled lengths above the lintel, clear of all traversable heights.
    rail((-43.843,5.422,3.319),X,2.425,-Y,.212,
             [(-.692,.462,.576,2),(-.159,.45,.673,6),(.367,.397,.621,7),(.87,.381,.578,9)],fray=True)
    m.part='Finishing room'
    rail((-43.896,16.192,3.271),X,1.925,-Y,0.,
             [(-.664,.376,1.476,1),(-.261,.361,1.45,1),(.293,.486,1.149,4),(.729,.248,1.497,3)],.513)
    rail((-51.199,15.333,3.216),X,2.237,Y,0.,
             [(-.721,.47,1.233,3),(-.218,.412,.776,2),(.448,.699,1.247,6)],.493)
    rail((-47.413,12.423,5.195),X,4.559,-Y,.231,
             [(-1.838,.641,1.702,0),(-1.14,.439,1.316,10),(1.357,.494,1.236,8),(1.893,.433,1.44,11)])
    m.part='Wet lengths and new skeins'
    rail((-49.871,22.27,5.245),Y,6.723,X,.288,
             [(-2.784,.69,1.95,1),(-1.982,.649,1.223,10),(-1.267,.594,1.438,10),
             (.339,1.111,1.59,2),(1.481,.812,1.136,2),(2.28,.437,1.641,1),(2.812,.49,1.761,7)])
    rail((-47.514,26.462,5.202),X,4.73,-Y,.322,
             [(-1.578,.812,1.401,2),(-.677,.619,1.366,9),(1.629,1.052,1.302,5)])
    rail((-46.328,31.248,5.211),X,6.982,Y,.291,
             [(-2.859,.652,1.64,7),(-2.051,.817,1.942,10),(.674,.381,1.339,3),(1.371,.889,2.216,0),(2.372,.847,2.18,1)],fray=True)
    rail((-52.541,24.111,5.274),Y,6.982,-X,.282,
             [(-2.853,.628,1.735,2),(-.19,.683,1.341,6),(.718,.735,1.642,6),(1.827,.721,3.038,5),(2.661,.884,3.282,5)])
    rail((-43.844,30.103,3.256),X,2.312,-Y,.169,
             [(-.472,.848,1.063,7),(.342,.642,1.44,2),(.886,.231,1.534,2)],fray=True)
    return pivot(m,ORIGIN)

def growth():
    m=Kit('ClingingVines')
    # Ivy catches around the eaves and along the downwind end of each join.
    m.part='Screens and eaves'
    for out,p,w,n,s,l in [
        (-Y,(-45.216,5.022,3.724),1.313,7,1.25,1.298),
        (-Y,(-49.638,5.102,3.841),.822,5,.886,.803),
        (-Y,(-48.94,5.112,3.875),.782,3,.91,.462),
        (Y,(-45.357,9.409,3.883),1.847,8,1.17,1.32),
        (-X,(-45.308,10.816,4.014),2.607,11,1.11,1.874),
        (-Y,(-49.419,12.338,3.998),1.275,6,.977,.967),
        (X,(-49.678,11.168,6.904),2.175,6,.991,2.36),
        (-Y,(-52.205,4.875,7.129),2.614,7,1.301,1.337),
        (-Y,(-45.313,4.88,7.181),.847,4,.967,1.13),
        (-Y,(-42.737,4.875,7.227),1.028,5,1.413,1.62),
        (Y,(-46.73,17.731,3.823),1.763,8,1.094,.82),
        (-Y,(-48.916,26.361,3.716),1.491,6,1.171,1.05),
        (X,(-49.641,19.168,3.949),1.331,6,1.11,1.061),
        (X,(-49.683,23.641,3.968),2.498,8,1.17,.972),
        (Y,(-44.804,31.521,3.987),2.141,8,.918,1.021),
        (-X,(-52.816,18.111,3.851),.917,5,1.085,1.231),
        (X,(-58.091,24.143,3.311),.972,5,1.114,1.276),
        (X,(-58.046,29.991,4.079),1.752,7,1.26,1.923),
        (X,(-58.101,35.019,3.866),2.343,7,1.14,2.376),
        (Y,(-52.219,38.726,-.026),.833,4,1.109,1.169),
        (Y,(-46.483,31.604,3.843),1.033,4,.928,1.525),
        (Y,(-49.578,31.492,3.874),2.632,9,1.1,.846),
        (-X,(-49.671,39.253,-.038),1.736,7,1.273,1.027),
        (-Y,(-49.844,43.31,-.081),1.371,6,.884,1.113)]:
        run(m,out,p,w,n,s,l)
    return pivot(m,ORIGIN)
def seams():
    m=Kit('LeatDebris');u=m.rng.uniform
    m.part='Wash from the eaves'
    for sign in [-1,1]:
        for yy,width in [(7.562,1.237),(10.852,1.969),(14.788,1.201),(19.19,1.624),(22.442,1.481),(25.553,1.49),(28.41,1.219),(30.151,.973)]:
            x=AX+sign*2.002
            strew(m,(x,yy,H+.002),Y,X,width,.429,int(width*31))
            strew(m,(x+.181*sign,yy,.363),Y,X,width,.079,int(width*21))
            if yy in (10.852,19.19,25.553):
                patch(m,V((x+sign*.37,yy,H)),Y,width*.837,11)
        for y in [5.531,9.227,12.546,17.463,25.974,26.654,29.947]:
            z=H if y>=6 else .015
            c=V((AX+2.383*sign,y,z))
            if y<6:
                c.y-=.554
            strew(m,c,Y,X,.412,.498,74)
        for y,w in [(10.15,1.416),(17.94,1.689),(22.099,1.723),(26.586,1.21)]:
            strew(m,(AX+sign*1.941,y,H+.002),Y,-sign*X,w,1.638,26)
    for name in ['Threshold','Garden','Landing','Shuttle','Wheel']:
        for i,(x,y,z,w,l,rise) in enumerate(yard.steps(name)):
            for s in [-1,1]:
                c=V((x+s*w*.412,y,z+.006))
                strew(m,c,X,Y,w*.087,l*.481,m.rng.randint(13,37))
                if name in ('Threshold','Garden'):
                    patch(m,c,X,w*.112,4)
            strew(m,(x,y,z+.003),X,Y,w*.471,l*.425,7)
    for x0,y0,z,s,sw in [(-47.538,4.631,.002,2.89,.434),(-47.6,32.953,.002,2.73,.467),(-47.592,34.824,.003,2.29,.34),
                            (-47.431,47.132,.004,2.732,.387),(-34.106,36.055,.004,2.311,.444)]:
        strew(m,(x0,y0,z),X,Y,s,sw,168)
        for e in [-1,1]:patch(m,V((x0+e*s,y0,z)),Y,sw,7)
    m.part='Broken vegetation in the service court'
    for side in [-1,1]:
        for y in (8.213,10.597,13.826,16.558):
            c=V((AX+side*4.787,y,H))
            patch(m,c,Y,1.117,6)
            strew(m,c,Y,X,1.019,.261,41)
        for y in (7.21,9.741,12.852,15.611,17.302,28.74):
            strew(m,(AX+side*4.29,y,LOFT+.012),Y,X,.945,.397,12)
    return pivot(m,ORIGIN)

def author():
    yield from (display(),growth(),seams())
