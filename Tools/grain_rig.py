"""Batten hinges of the lighter Swift. All parts share one loom registration.
Yaw zero, bow +X, heights over the keel. Each pleat has two 286 mm leaves.
"""
from math import cos,sin,radians,acos,sqrt,pi
from grain_clock import HINGE,ANGLE
from grain_plan import HELMS
import canal
WIDTH=1.316
TOP=6.355
FACE=.168
GAP=.558
CLOSED=.084
PLEAT=.286
WHEEL=(HELMS[1][0]+.571,HELMS[1][1],HELMS[1][2]+1.145)
def width(v):return WIDTH-.105*(1-v)
def on_axis(pt,angle,origin=HINGE):
    x,y,z=pt
    c=cos(angle);s=sin(angle)
    return (origin[0]+x*c-z*s,origin[1]+y,origin[2]+z*c+x*s)
def spans(q):
    z=TOP
    for j in range(8):
        w=max(0.,min(1.,q*1.378-(7-j)*.054))
        f=w*w*(3.-2.*w)
        h=GAP+(CLOSED-GAP)*f
        a=acos(h*.5/PLEAT)
        yield j,z,h,a
        z-=h
def groups(q):
    """Child position, local pitch radians, local scale."""
    unit=(1.,1.,1.)
    yield 'TideSpar',(0.,0.,0.),0.,unit
    for j,z,h,a in spans(q):
        yield 'TideBatten',(FACE,0.,z),0.,unit
        yield f'TideFold{2*j+1:02}',(FACE,0.,z),a,unit
        yield f'TideFold{2*j+2:02}',(FACE+PLEAT*sin(a),0.,z-h*.5),-a,unit
    yield 'TideBatten',(FACE,0.,z-h),0.,unit
    # The edge of the lower yard hoists from a line through each bridle.
    for s in [-1.,1.]:
        yield 'TideLine',(FACE-.024,s*1.352,z-h),0.,(1.,1.,TOP+.063-z+h)
def crab(q,fold):
    # Ten quarter turns to take up the sail, eight while the mast is moving.
    return (q*10.+fold*8.)*.25
def write_cpp():
    from pathlib import Path
    out=Path(__file__).resolve().parents[1]/'Source/Bianjing/GrainLayout.inl'
    C=lambda p:', '.join('%.6f'%(100.*x) for x in p)
    lines=['#pragma once','// Generated from Tools/grain_rig.py. UE centimetres.','namespace Swift','{']
    for name,p in zip(('Front','Aft','Drum'),[*HELMS,WHEEL]):
        lines.append(f'    const FVector {name}({C(p)});')
    for name,x in zip(('Height','Reach','Drop','Close','Leaf'),(TOP,FACE,GAP,CLOSED,PLEAT)):
        lines.append(f'    constexpr double {name}={100*x:.6f};')
    lines.append('}')
    out.write_text('\n'.join(lines)+'\n',encoding='utf8')
if __name__=='__main__':write_cpp()
