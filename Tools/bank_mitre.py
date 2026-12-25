"""Horizontal joinery for the forked wharves.

Keep a single owner for every patch of stone, even at angled junctions.
The input shapes are convex (survey trapezoids, slab outlines, paving
strips); fragments remain convex. No editor plug-in or runtime tessellation.
"""
from math import hypot


def bounds(shape):
    x,y=zip(*shape)
    return min(x),min(y),max(x),max(y)


def signed(shape):
    return .5*sum(p[0]*q[1]-p[1]*q[0] for p,q in zip(shape,shape[1:]+shape[:1]))


def cleaned(shape):
    out=[]
    for a,b in zip(shape,shape[-1:]+shape[:-1]):
        if hypot(a[0]-b[0],a[1]-b[1])>.00008:
            out.append(a)
    if len(out)<3 or abs(signed(out))<.000005:return []
    return out if signed(out)>0 else out[::-1]


def split(subject,a,b):
    # Sign relative to the oriented cutting edge. The intersection point
    # is evaluated only once and belongs to both halves.
    dx,dy=b[0]-a[0],b[1]-a[1]
    def side(p):
        return dx*(p[1]-a[1])-dy*(p[0]-a[0])
    inside,outside=[],[]
    last=subject[-1]
    t=side(last)
    for p in subject:
        v=side(p)
        if (v>=0)!=(t>=0):
            k=t/(t-v)
            w=(last[0]+(p[0]-last[0])*k,last[1]+(p[1]-last[1])*k)
            inside.append(w)
            outside.append(w)
        (inside if v>=0 else outside).append(p)
        last,t=p,v
    return cleaned(inside),cleaned(outside)


def subtract(shape,cutter):
    keep,rest=[],shape
    for a,b in zip(cutter,cutter[1:]+cutter[:1]):
        rest,part=split(rest,a,b)
        # Completely disjoint. Keep the original, without unnecessary cuts.
        if not rest:return [shape]
        if part:keep.append(part)
    return keep


class Mason:
    def __init__(self):
        self.occupied=[]

    def mark(self,points):
        mask=cleaned([tuple(p[:2]) for p in points])
        if mask:self.occupied.append((bounds(mask),mask))

    def pieces(self,points):
        face=cleaned([tuple(p[:2]) for p in points])
        if not face:return []
        left,bottom,right,top=bounds(face)
        out=[face]
        for (x,y,X,Y),mask in self.occupied:
            if x>=right or y>=top or X<=left or Y<=bottom:continue
            out=[part for p in out for part in subtract(p,mask)]
            if not out:break
        return out
