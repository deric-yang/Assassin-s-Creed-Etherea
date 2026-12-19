"""Streams of water leaving successive paddles. The rotation phase reaches
the material through MPC_Leat, including the pumping rate and the braking tail.
"""
from bian_mesh import *
from bian_weather import pane
from dye_yard import RILL
def author():
    m=Kit('FallsWheel')
    u=m.rng.uniform
    m.part='Rising edges'
    for row in range(3):
        for i in range(70):
            # Opposite ends of each scoop, and a broken sheet over the lip.
            x=u(-.559,.559) if row==2 else (-1 if row==0 else 1)*u(.478,.599)
            key=m.rng.randrange(256)
            phase=(key+.5)/256
            # 9-36 degrees beyond water level.
            a=-.87266+.487*phase
            q=V((x,2.364*cos(a),1.91+2.364*sin(a)))
            radius=u(.005,.014)
            long=Z*u(.039,.148)
            for d in [X,Y]:pane(m,'WheelDrip',q,d*radius,long,key)
    m.part='Breakers at the descending edge'
    for side in [1,-1]:
        for i in range(146):
            p=V((u(-.719,.719),side*u(1.186,1.647),.009))
            key=m.rng.randrange(128)+128*(side==1)
            theta=u(0,tau)
            d=X*cos(theta)+Y*sin(theta)
            pane(m,'WheelSpray',p,d*u(.009,.033),Z*u(.015,.046),key)
            if i%2==0:
                q=p+V((u(-.05,.05),u(-.22,.26),u(.008,.026)))
                pane(m,'WheelFrill',q,d*u(.098,.283),d.cross(Z)*u(.13,.282),key)
    m.part='Surface haze'
    for i in range(36):
        p=V((u(-.53,1.26),u(-1.77,2.09),u(-.084,.222)))
        theta=u(0,tau)
        d=X*cos(theta)+Y*sin(theta)
        pane(m,'WheelBreath',p,d*u(.417,.951),Z*u(.176,.691),m.rng.randrange(256))
    return [m]
