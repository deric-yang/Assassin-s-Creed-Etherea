"""Identify low roof returns inside the next shop's wall or roof.
Only tightly spaced, co-linear plots with simple pitched roofs qualify.
"""
from math import sin,cos,radians
import tea_house

SETBACK=.395
VARIANTS=((0,'Left'),(0,'Pair'),(3,'Pair'),(5,'Left'),(5,'Right'),(5,'Pair'),(7,'Right'),(7,'Pair'))
TYPES={'Left':(-1,),'Right':(1,),'Pair':(-1,1)}
def suffix(row,rows):
    kind=row['kind']%8
    if row['levels']!=1 or kind not in (0,3,5,7):return ''
    angle=radians(row['yaw'])
    c,s=cos(angle),sin(angle)
    ends=set()
    for o in rows:
        if o is row or o.get('replaced') or tea_house.special(o):continue
        if (o['yaw']-row['yaw'])%180:continue
        dx,dy=o['x']-row['x'],o['y']-row['y']
        if abs(dx*c+dy*s)>.64:continue
        lateral=-dx*s+dy*c
        gap=abs(lateral)-.5*(row['w']+o['w'])
        reach=.473*(row['w']/8.4)+(.317 if o['levels']==1 else -.031)*(o['w']/8.4)
        if not -.01<gap<reach:continue
        if o['levels']==1 and o['kind']%8 in (1,4,6):continue
        ends.add(1 if lateral>0 else -1)
    key='Pair' if len(ends)==2 else 'Left' if -1 in ends else 'Right' if ends else ''
    if key:assert (kind,key) in VARIANTS,(row,key)
    return key
