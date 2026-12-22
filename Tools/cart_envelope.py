"""Compare delivery poses against the visible city meshes, in metres.

Independent of the engine's capsule and the simplified level hulls. Uses
source GLBs from the architectural workshop and scipy, trimesh and NumPy.
The test uses conservative oriented boxes, not the exact horse animation.
"""
from pathlib import Path
from functools import lru_cache
from collections import defaultdict
import argparse
import json
import numpy as np
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation
import trimesh

ROOT = Path(__file__).resolve().parents[1]

def data(file):
    return json.loads((ROOT / file).read_text(encoding='utf-8-sig'))

def transform(place):
    # Positive UE pitch turns X towards Z and positive roll turns Y down.
    a = (place['yaw'], -place['pitch'], -place['roll'])
    return Rotation.from_euler('ZYX', a, degrees=True).as_matrix() * np.array(place['scale'])

def shapes(routes):
    rows = np.concatenate([np.asarray(v['rows'])[:, :2] for v in routes.values()])*.01
    road = cKDTree(rows[::3])
    kit = data('SourceAssets/Architecture/kit.json')
    @lru_cache(maxsize=28)
    def mesh(name):
        path = ROOT / 'SourceAssets/Architecture' / ('SM_' + name + '.glb')
        return trimesh.load(path, force='mesh', process=False).triangles[:, :, [0,2,1]].copy()
    for item in data('Design/city.json')['objects']:
        name = item['mesh']
        mat = transform(item)
        origin = np.array(item['p'])
        low, high = np.asarray([kit[name][k] for k in ('min','max')])
        middle = origin + mat @ ((high + low)*.5)
        radius = np.abs(mat) @ ((high - low)*.5)
        if middle[2]-radius[2] > 2.64 or middle[2]+radius[2] < .10: continue
        if road.query(middle[:2])[0] > np.linalg.norm(radius[:2])+4.54: continue
        cells = mesh(name) @ mat.T + origin
        cells = cells[(cells[:,:,2].min(axis=1)<2.64) & (cells[:,:,2].max(axis=1)>.10)]
        if not len(cells): continue
        yield item, cells

def obstacles(routes):
    triangles, labels, places = [], [], []
    for item, cells in shapes(routes):
        labels.append(np.full(len(cells),len(places),dtype=np.int32))
        triangles.append(cells.astype(np.float32))
        places.append(item)
    return np.concatenate(triangles), np.concatenate(labels), places


def carts(route, small):
    p = np.asarray(route['rows'])
    xy = p[:,:2]*.01
    a = p[:,2]
    f = np.column_stack([np.cos(a), np.sin(a)])
    lead = 2.298 if small else 3.031
    # centre and half sizes. Keep wheel contact and axle level separate.
    if small:
        yield 'bed', xy, a, (.87, .659), (.47, 1.477)
        yield 'driver', xy+f*.85, a, (.516, .39), (.744, 2.234)
        yield 'wheels', xy, a, (.58, .667), (.10, 1.111)
        yield 'pole', xy+f*1.413, a, (.84, .386), (.54, .92)
        yield 'donkey', xy+f*lead, a+p[:,3], (.763,.285), (.10,1.49)
    else:
        yield 'bed', xy-f*.05, a, (1.299, .90), (.47,2.463)
        yield 'driver', xy+f*1.275, a, (.518, .465), (.715, 2.204)
        yield 'wheels', xy, a, (.58,.915), (.10,1.111)
        yield 'pole', xy+f*1.85, a, (1.13,.49), (.71,1.08)
        yield 'horse', xy+f*lead, a+p[:,3], (.95,.36), (.10,1.965)


def sat(points, extent):
    # Points are triangles in local coordinates. The 3 principal axes
    # were already tested. The 10 remaining separating axes are the face
    # normal and every cross product of an edge and an axis of the box.
    def separate(axis):
        d = np.einsum('nij,nj->ni', points, axis)
        r = np.abs(axis)@extent
        return (d.min(1)>r) | (d.max(1)<-r)
    edges = np.roll(points,-1,axis=1)-points
    clear = separate(np.cross(edges[:,0],edges[:,1]))
    for j in range(3):
        for axis in np.eye(3):
            clear |= separate(np.cross(edges[:,j],axis))
    return ~clear


def inspect(routes, triangles, labels, places, show_all=False, margin=0.04):
    lo, hi = triangles.min(1), triangles.max(1)
    mid = (hi+lo)*.5
    radius = (hi-lo)*.5
    result = {}
    for name, route in routes.items():
        found = defaultdict(list)
        for body, xy, yaw, size, span in carts(route,name.startswith('Salt')):
            z = sum(span)/2
            extent = np.array([size[0]+margin, size[1]+margin, (span[1]-span[0])*.5])
            c,s = np.cos(yaw),np.sin(yaw)
            width = np.column_stack([abs(c),abs(s)])@extent[:2]
            depth = np.column_stack([abs(s),abs(c)])@extent[:2]
            # Broad phase per vehicle pose. Each triangle is assigned to
            # nearby poses. Keep the narrow phase bounded in dense markets.
            close = (lo[:,2]<span[1]) & (hi[:,2]>span[0])
            reach = np.linalg.norm(extent[:2])
            close &= np.all((hi[:,:2]>xy.min(0)-reach)&(lo[:,:2]<xy.max(0)+reach),axis=1)
            use = np.flatnonzero(close)
            tree = cKDTree(xy)
            distance = np.linalg.norm(radius[use,:2],axis=1)+np.linalg.norm(extent[:2])
            use = use[tree.query(mid[use,:2])[0]<=distance]
            for chunk in range(0,len(use),1000):
                block = use[chunk:chunk+1000]
                ids = tree.query_ball_point(mid[block,:2],np.linalg.norm(radius[block,:2],axis=1)+np.linalg.norm(extent[:2]))
                ni = np.repeat(block,[len(p) for p in ids])
                if not len(ni): continue
                t = np.concatenate(ids).astype(int)
                keep = (abs(mid[ni,0]-xy[t,0])<width[t]+radius[ni,0])&(abs(mid[ni,1]-xy[t,1])<depth[t]+radius[ni,1])
                if not keep.any(): continue
                ni,t=ni[keep],t[keep]
                pts = triangles[ni]-np.column_stack((xy[t], np.full(len(t),z)))[:,None,:]
                x,y=pts[:,:,0],pts[:,:,1]
                pts[:,:,0],pts[:,:,1] = x*c[t,None]+y*s[t,None], y*c[t,None]-x*s[t,None]
                keep = ((pts.min(1)<extent) & (pts.max(1)>-extent)).all(1)
                if not keep.any(): continue
                ni,t,pts=ni[keep],t[keep],pts[keep]
                overlap=sat(pts,extent)
                for label in np.unique(labels[ni[overlap]]):
                    # Airborne leaves and weather volumes have no physical surface.
                    if not show_all and places[label]['mesh'] in ('Leaves','FallsShade','FallsRidge','FallsGallery'):
                        continue
                    which=t[overlap & (labels[ni]==label)]
                    found[int(label),body].extend([int(which.min()),int(which.max())])
        result[name]=[]
        for (label,body),ticks in sorted(found.items()):
            first,last = min(ticks),max(ticks)
            site = places[label]
            mark = [round(x*.01,2) for x in route['rows'][first][:2]]
            result[name].append(dict(mesh=site['mesh'], anchor=site['p'], part=body, first=first, last=last, pos=mark))
        print(name,len(found),sorted(set(v['mesh'] for v in result[name])),flush=True)
    return result

if __name__=='__main__':
    arg=argparse.ArgumentParser(description=__doc__)
    arg.add_argument('--check',action='store_true')
    arg.add_argument('--all',action='store_true',help='also inspect rain and falling leaves')
    arg.add_argument('--margin',type=float,default=.04,help='horizontal buffer in metres (0 to .08)')
    arg.add_argument('--output',type=Path,default=ROOT/'QA'/'Carriages.json')
    opts=arg.parse_args()
    if not 0<=opts.margin<=.08:arg.error('--margin must be in [0,.08]')
    roads=data('Content/River/Data/Harness.json')
    cells,ids,city=obstacles(roads)
    print(len(cells),'triangles',len(city),'objects',flush=True)
    result=inspect(roads,cells,ids,city,opts.all,opts.margin)
    opts.output.parent.mkdir(parents=True,exist_ok=True)
    opts.output.write_text(json.dumps(result,indent=2)+'\n',encoding='utf8')
    if opts.check and any(result.values()):raise SystemExit('Inspect carriage clearances')
