"""Shorter discharges at the shop front and streams from the eaves around both courts.
The integer part of V stores the *actual* fall in five-centimetre increments.
Rain paths coexist with a sheltered gallery and the main precipitation field.
"""
from bian_mesh import *
from bian_weather import pane
from bian_tea import pivot
from dye_yard import AX,HALL,LOFT,RILL
def panel(m,key,c,r,z,i,code):
    # 1-V on export. Keep all indices under 160 for half-precision mesh UV storage.
    st=[(i+a,1.-(code+b)) for a,b in ((.125,.875),(.875,.875),(.875,.125),(.125,.125))]
    m.face(key,m.ids([c-r-z,c+r-z,c+r+z,c-r+z]),st)
def strings(m,a,b,floor,n,density=1.,wind=.1):
    a,b=V(a),V(b);u=m.rng.uniform
    along=(b-a).normalized();normal=along.cross(Z)
    for j in range(n):
        t=(j+u(.19,.83))/n
        high=mid(a,b,t)+normal*u(-.022,.021)
        code=round((high.z-floor)*20.)
        assert 12<=code<180
        h=code*.05
        high.z=floor+h
        if m.rng.random()<.33:
            length=u(.114,1.185)*(.863 if h>4. else .467)
            k=m.rng.randrange(126);size=u(.008,.018)
            for d in (X,Y):pane(m,'Spout',high-Z*(.5*length-.011),d*size,Z*length*.5,k)
        count=round(u(1.24,4.66)*density)
        for i in range(count):
            src=high+along*u(-.03,.04)+normal*u(-.009,.011)
            # The mesh reserves the whole fall for the renderer's visible bounds.
            seed=m.rng.randrange(128)
            phase=(seed+.5)/128.
            shift=V((.02+.122*(((seed+.5)/256.*149.193)%1),
                     -.04+.052*(((seed+.5)/256.*318.537)%1),-h))
            pos=src+shift*(phase*phase)
            contact=src+shift
            length=u(.063,.161)*(1 if i<2 else .624)
            radius=u(.005,.011)*(.819 if i>1 else 1)
            for d in (X,Y):
                panel(m,'Runnel',pos,d*radius,Z*length,seed,code)
            # The first side wave coincides with the moment each drop reforms at the lip.
            if i<=2:
                theta=u(0,tau)
                along_ring=X*cos(theta)+Y*sin(theta)
                side=Z.cross(along_ring)
                R=u(.071,.122)
                panel(m,'Beading',contact+Z*u(.009,.013),along_ring*R,side*R,seed,code)
                for spark in range(2):
                    delta=u(0,tau)
                    s=V((cos(delta),sin(delta),0))
                    panel(m,'Crown',contact+s*u(.012,.029)+Z*.013,
                          Z.cross(s)*u(.006,.012),Z*u(.011,.027),seed+spark*128,code)
def author():
    m=Kit('FallsDyers')
    m.part='The lintel'
    strings(m,(-51.968,4.841,7.366),(-43.006,4.841,7.366),.012,46,1.327)
    m.part='Light well'
    # Four gentle discharges around the opening. Slip below the projecting eaves.
    strings(m,(-49.238,9.786,7.342),(-45.756,9.786,7.342),HALL+.008,17,1.2)
    strings(m,(-49.238,12.004,7.451),(-45.756,12.004,7.451),HALL+.008,16,1.13)
    strings(m,(-49.271,9.912,7.139),(-49.271,11.912,7.139),HALL+.008,8,.87)
    strings(m,(-45.711,9.912,7.139),(-45.711,11.912,7.139),HALL+.008,9,.868)
    m.part='Drying yard'
    strings(m,(-49.138,18.041,7.414),(-45.381,18.041,7.414),HALL+.008,21,1.126)
    strings(m,(-49.136,26.036,7.317),(-42.724,26.036,7.317),HALL+.008,28,.947)
    strings(m,(-49.147,18.123,7.276),(-49.147,25.964,7.276),HALL+.008,36,1.046)
    m.part='South roof and landing'
    strings(m,(-50.551,31.882,7.313),(-44.467,31.882,7.313),.297,32,1.057)
    strings(m,(-57.033,33.771,4.089),(-57.033,42.931,4.089),RILL+.008,41,1.217)
    return [pivot(m,(AX,18.,2.))]
