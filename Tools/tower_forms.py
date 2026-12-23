"""Profiles shared by the wall volumes, the contact surface and its baked shell.

Coordinates are metres above the base, before rotation into each court.
A radius is a polygon's apothem. Keep the four return stairs inside every plan.
"""
from math import pi, cos, sin

PREFIX=('Sutra','Tide','Votive','Incense')
SIDES=(8,4,6,8)
# The final octagonal terrace and bell tie remain compatible with the common stair.
BAY=(6.635,5.576,6.822,6.725)
SETBACK=(.181,.073,.156,.192)


def radius(i,j):
    return BAY[i]-SETBACK[i]*j


# A sweep is (sides, outer edge, root, elevation at eave, rise, corner lift,
# construction). The base of a second roof is hidden under the drum above.
def ledges(i,j):
    bank=profiles(i,j)
    if j!=5:return bank
    # A full height roof here ended above the upper floor and lifted the
    # capsule at the top landing. Tuck the roll under its 246 mm timber deck.
    out=[]
    for n,a,b,z,rise,bend,key in bank:
        target=min(4.687,z+rise)
        d=z+rise-target
        out.append((n,a,b,z-d*.62,rise-d*.38,bend,key))
    return out


def profiles(i,j):
    r=radius(i,j)
    if i==0:
        if j==6:return [(8,7.93,.106,4.087,3.851,.757,'moon')]
        return [(8,r+2.26,r-.438,4.087,1.346,.757,'moon')]
    if i==1:
        if j==6:
            return [(4,7.21,3.322,4.121,1.827,.889,'wave'),
                    (4,5.627,.965,6.718,2.69,1.087,'wave')]
        if j%2:return [(4,r+2.644,r-.294,3.747,1.62,.806,'wave')]
        return [(4,r+1.467,r-.258,4.249,.776,.328,'beam')]
    if i==2:
        if j==6:return [(6,7.271,3.756,4.041,1.216,.128,'chalk')]
        if j in (1,3,5):return [(6,r+1.074,r-.233,4.411,.933,.108,'chalk')]
        return []
    if j==6:
        return [(8,7.826,5.442,4.151,1.129,.267,'rust'),
                (8,6.294,4.073,5.736,.948,.251,'rust'),
                (8,5.187,2.639,7.221,.909,.225,'rust'),
                (8,4.058,1.738,8.548,.884,.185,'rust'),
                (8,2.931,.561,9.753,.862,.147,'rust')]
    if j<2:return [(8,r+1.526,r-.273,4.091,1.207,.344,'rust')]
    return [(8,r+1.497,r-.15,2.612,.91,.383,'rust'),
            (8,r+1.293,r-.286,4.399,.915,.307,'rust')]


def coronet(style):
    """Solid parts of the crown and lightning mast, also in the contact mesh.
    Each polygon is specified by sides and an ascending run of (z, apothem).
    """
    if style==0:
        return [(12,[(7.873,.62),(10.306,.443),(12.389,.274),(14.49,.078)])]
    if style==1:
        return [(4,[(5.664,3.431),(5.982,3.491),(6.897,3.412),(7.396,3.218)]),
                (4,[(9.13,1.029),(9.534,1.069),(9.901,.363),(11.341,.091)])]
    if style==2:
        return [(6,[(5.038,3.89),(5.36,3.829),(5.484,3.96),(5.742,3.43),
                     (5.969,3.287),(6.192,3.489),(6.573,2.578)]),
                (24,[(6.497,2.61),(6.74,2.42),(7.269,2.71),(7.885,2.744),
                     (8.601,2.578),(9.262,2.14),(9.65,1.582),(9.784,.991),
                     (10.261,1.039),(10.421,1.41),(10.862,1.201),(12.964,.363),
                     (13.313,.538),(13.611,.355),(14.24,.062)])]
    return [(8,[(5.097,5.57),(5.786,5.556),(6.267,5.413)]),
            (8,[(6.378,4.215),(7.302,4.181),(7.795,4.037)]),
            (8,[(7.874,2.793),(8.653,2.755),(9.099,2.581)]),
            (8,[(9.216,1.887),(9.911,1.846),(10.206,1.66)]),
            (8,[(10.371,.682),(11.132,.682),(11.277,.32),(12.96,.261),
                (13.388,.319),(14.545,.042)])]


def sector(sweep,k,t,u):
    n,outer,inner,z,rise,tip,_=sweep
    phi=pi/n
    theta=k*2*phi
    r=outer+(inner-outer)*t
    y=(2*u-1)*r*sin(phi)/cos(phi)
    return (cos(theta)*r-sin(theta)*y,sin(theta)*r+cos(theta)*y,
            z+rise*(.336*t+.664*t*t)+tip*abs(u*2-1)**4.4*(1.-t)**2)


def point(site,p):
    x,y,z=p
    a=site[2]*pi/180.
    return (site[0]+cos(a)*x-sin(a)*y,site[1]+sin(a)*x+cos(a)*y,z)
