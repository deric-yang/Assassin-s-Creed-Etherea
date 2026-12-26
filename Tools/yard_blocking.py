"""A self-contained blocking sheet for two potential visitors to White Alley.

Read only the game's room plan and navigation graph. Both routes are
authoring previews. The actors in a real quest still need collision,
timed speech, animation and an in-engine test.
"""
from argparse import ArgumentParser
from math import dist
import json

from yard_circuit import lanes, route
from yard_routes import ROOT, HEAD, BED, NOOK, axis, plates

TEMPLATE = ROOT/'Design/Survey/Meet.html'
PAGE = ROOT/'Docs/Design/Blocking.html'

# Anchor by level and surveyed position, never by the C++ declaration order.
# These are route marks *inside* the openings, not spawn positions.
ANCHORS = (
    ('East', '东门内', -206.32, 69.03, BED),
    ('Paper', '纸船旁', -201.13, 81.05, BED),
    ('Bend', '纸作院梯脚', -211.73, 87.28, BED),
    ('Studio', '糊作间', -204.9, 101.5, BED),
    ('Side', '东墙小巷', -193.76, 102.61, BED),
    ('Elm', '寄魂堂背后', -211.77, 136.6, BED),
    ('Wolf', '寄魂堂', -209.62, 126.86, BED),
    ('Pond', '后池信案', -220.48, 127.47, BED),
    ('Landing', '鱼灯后阶下', -227.6, 113.46, BED),
    ('Kiln', '青泥窑', -227.6, 101.5, BED),
    ('Shelf', '归舟窗', -227.07, 90.53, BED),
    ('Clay', '冥器铺', -227.6, 81, BED),
    ('Rise', '鹿灯前阶下', -227.6, 69.03, BED),
    ('West', '西门内', -244.81, 69.03, NOOK),
    ('Deer', '鹿灯前阶上', -238.97, 69.03, NOOK),
    ('Shop', '棺材铺', -249.82, 81, NOOK),
    ('Wood', '漆作院', -250, 89.8, NOOK),
    ('Lacquer', '漆作', -249.82, 101.5, NOOK),
    ('Stock', '柏木行', -249.82, 126.12, NOOK),
    ('Back', '柏木行背后', -255.82, 136.7, NOOK),
    ('Fish', '鱼灯后阶上', -238.97, 113.46, NOOK),
    ('Store', '封泥库', -227.6, 101.5, NOOK),
    ('Loft', '留样阁', -211.73, 101.5, NOOK),
)


def plan():
    graph,_=lanes()
    # Only the alleys visible on the two sheets. A route cannot shorten
    # itself by leaving the diagram through one of the two entrance gates.
    points=sorted(p for p in graph if p[1]>=HEAD)
    ids={p:n for n,p in enumerate(points)}
    roads={v:{u:d for u,d in graph[v].items() if u in ids} for v in points}
    edges=sorted((ids[v],ids[u]) for v in points for u in roads[v] if v<u)
    anchors={}
    for key,label,x,y,z in ANCHORS:
        v=min(points,key=lambda p:dist((x,y,z),p))
        if dist(v,(x,y,z))>.08 or v[2]!=z:
            raise ValueError('Check the story position at '+label)
        anchors[key]=(ids[v],label)
    if len({i for i,_ in anchors.values()})!=len(ANCHORS):
        raise ValueError('Duplicate mark')
    coords=[]
    for p in points:
        if p[2] not in (BED,NOOK):
            raise ValueError('New floor requires a new plate')
        coords.append([*p,*axis(p,BED),*axis(p,NOOK),int(p[2]==NOOK)])
    # Paths are frozen with the displayed plates. An offline reader can
    # recompute times without installing the project or loading a service.
    paths={}
    for key,(i,_) in anchors.items():
        targets={}
        for end,(j,_) in anchors.items():
            path=[i]+[ids[p] for p,_ in route(roads,points[i],points[j])]
            if path[-1]!=j or len(set(path))!=len(path):
                raise ValueError((key,end,path))
            targets[end]=path
        paths[key]=targets
    return dict(points=coords,edges=edges,anchors=anchors,paths=paths)


def render():
    data=plan()
    text=TEMPLATE.read_text('utf-8')
    for key,content in [('<!--plate-->',plates()),('/*lanes*/null',
            json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c'))]:
        if text.count(key)!=1:raise ValueError(key)
        text=text.replace(key,content)
    print(f"{len(data['points'])} marks, {len(data['edges'])} links, {len(data['anchors'])**2} paths including waits")
    return text.encode('utf-8')


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__)
    ap.add_argument('--check',action='store_true')
    args=ap.parse_args()
    result=render()
    if args.check:
        if PAGE.read_bytes()!=result:
            raise ValueError(f'Regenerate {PAGE.name} after the room and route sheets')
    else:
        PAGE.write_bytes(result)
