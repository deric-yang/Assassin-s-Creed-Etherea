"""Tight plots on the bridge approach and the oil lane.

Dimension the roof trim only. The beams, windows, plank crossings and
skylight openings stay put. Handedness is evaluated in town coordinates.
"""

# name, levels, model, existing party wall, directions of the next roof
VARIANTS={
    'ReedEast':(2,0,'',(-1,)), 'ReedMiddle':(2,1,'',(-1,1)),
    'ReedWest':(2,2,'',(1,)), 'OilNorth':(1,4,'',(-1,)),
    'OilSouth':(1,4,'',(1,)), 'OilLoft':(1,5,'',(1,)),
    'OilScreen':(1,5,'Right',(-1,))
}

def named(q):
    x,y=q['x'],q['y']
    if q['name']=='BridgeStreet' and y<0:
        return {0:'ReedEast',1:'ReedMiddle',2:'ReedWest'}[q['kind']]
    if q['name']=='OilLane' and y<0:
        if x==80.75: return 'OilNorth' if q['yaw']==90 else 'OilSouth'
        if x==89.: return 'OilLoft' if q['yaw']==90 else 'OilScreen'
    return ''

def adjust(y,ends):
    # Bring the turned tile on each gable just beyond the 4.2 m
    # half-width of the wall. Retain the full pitch in the next bay.
    if abs(y)<2.65 or (1 if y>0 else -1) not in ends:return y
    return (1 if y>0 else -1)*(2.65+(abs(y)-2.65)*.746)

def verge(m,start,key):
    ends=VARIANTS[key][3]
    def point(x,y,z):
        # Kit.ids mirrors the local Y for glTF export.
        return (x,-adjust(-y,ends),z)
    m.v[start:]=[point(*v) for v in m.v[start:]]
    m.name=key
    for side in ends:
        bound=max(-side*y for x,y,z in m.v[start:])
        assert 4.<=bound<4.263,(key,side,bound)

def fit(q,y):
    name=named(q)
    return adjust(y,VARIANTS[name][3]) if name else y
