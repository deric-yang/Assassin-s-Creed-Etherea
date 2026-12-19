"""Metre-space line travel shared by the courier rig and Blender scene.
The matching UE runtime in RiverWatch.cpp uses centimetres.
"""
def ease(t,a,b):
    q=max(0.,min(1.,(t-a)/(b-a)))
    return q*q*(3.-2.*q)

LIFE=6.0
START=.97
SPAN=4.07
TA,TB=2.08,1.69
V=1./(SPAN-(TA+TB)/2)
DX=.150
HALF=.411
PALM=1.707
HEIGHT=3.053
SAG=.337
def phase(t):
    u=max(0.,min(SPAN,t-START))
    if u<TA:return .5*V*u*u/TA
    if u>SPAN-TB:return 1.-.5*V*(SPAN-u)**2/TB
    return V*(u-.5*TA)

def raise_roller(t):
    return .848*ease(t,.855,1.382)-.340*ease(t,1.416,2.51)-.508*ease(t,3.886,5.004)
