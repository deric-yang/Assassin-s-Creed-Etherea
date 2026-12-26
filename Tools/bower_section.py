"""Axes for the pear-shaped lute, in the seated player's bind frame.
Metres in rig space, X towards the left thumb, Y up, Z forward.
"""
from math import sin,cos
ANGLE=.476
TILT=.057
BASE=(-.090,.655,.292)
TWIST=.53
ACROSS=(cos(ANGLE),-sin(ANGLE),0.)
UP=(sin(ANGLE)*cos(TILT),cos(ANGLE)*cos(TILT),-sin(TILT))
FACE=(sin(ANGLE)*sin(TILT),cos(ANGLE)*sin(TILT),cos(TILT))
# The player's forearm turns the instrument into her body. Rotate
# around the string direction, so the neck still meets the left thumb.
ACROSS,FACE=(tuple(cos(TWIST)*u+sin(TWIST)*w for u,w in zip(ACROSS,FACE)),
             tuple(cos(TWIST)*w-sin(TWIST)*u for u,w in zip(ACROSS,FACE)))
def point(u,v,w):
    return tuple(o+a*u+b*v+c*w for o,a,b,c in zip(BASE,ACROSS,UP,FACE))
# Outline, radius and depth. The flat paulownia face looks toward the doors.
SECTIONS=[(.004,.018,.012),(.008,.049,.018),(.017,.077,.032),(.032,.103,.045),
          (.052,.128,.059),(.082,.149,.072),(.117,.161,.081),(.158,.164,.083),
          (.21,.157,.08),(.25,.144,.074),(.301,.12,.068),(.373,.084,.054),
          (.43,.057,.047),(.48,.04,.044),(.547,.032,.042),(.695,.029,.042),(.74,.025,.036)]
