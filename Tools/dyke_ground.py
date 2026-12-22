"""A single triangulation for Chaos, orchard placement and camera checks.

Heights are in metres. Include both faces of the nearest hills, but keep
the more distant silhouettes out of gameplay. Coordinates are UE X,Y,Z.
"""
from functools import lru_cache
from math import floor
from pathlib import Path
import hashlib,json,struct

OUT=Path(__file__).resolve().parents[1]/'SourceAssets'/'Architecture'
RIDGES=[('Headwaters',31.,0.,-.30),('OrchardRidge',0.,0.,0.)]

def triangles(key):
    f=(OUT/('SM_'+key+'.glb')).read_bytes()
    catalog=json.loads((OUT/'kit.json').read_bytes())
    assert hashlib.sha256(f).hexdigest()==catalog[key]['sha256'],key
    size=struct.unpack_from('<I',f,12)[0]
    doc=json.loads(f[20:20+size])
    assert len(doc['nodes'])==1 and not set(doc['nodes'][0])&{'rotation','translation','matrix','scale'}
    def data(n):
        a=doc['accessors'][n]
        v=doc['bufferViews'][a['bufferView']]
        assert not v.get('byteStride')
        code={5121:'B',5123:'H',5125:'I',5126:'f'}[a['componentType']]
        columns={'SCALAR':1,'VEC3':3}[a['type']]
        start=28+size+v.get('byteOffset',0)+a.get('byteOffset',0)
        return struct.unpack_from('<'+str(columns*a['count'])+code,f,start)
    for prim in doc['meshes'][0]['primitives']:
        assert prim.get('mode',4)==4
        coords=data(prim['attributes']['POSITION'])
        idx=data(prim['indices'])
        for a,b,c in zip(*[iter(idx)]*3):
            # Undo Blender's export axis remap, then the game Y reflection.
            yield tuple((coords[i*3],coords[i*3+2],coords[i*3+1]) for i in (a,c,b))

def bank_faces():
    for key,u,v,w in RIDGES:
        for tri in triangles(key):
            if max(a[2] for a in tri)+w<-.025:continue
            t=tuple((x+u,y+v,z+w) for x,y,z in tri)
            xs,ys,zs=zip(*t)
            if min(xs)>187 or min(ys)>251 or max(xs)<-187 or max(ys)<-251:continue
            if min(ys)>-157 and max(ys)<157 and max(xs)<160:continue
            yield t

@lru_cache(maxsize=1)
def ground_grid():
    table={}
    for a,b,c in bank_faces():
        x,y,z=a
        u,v,w=b[0]-x,b[1]-y,b[2]-z
        r,s,t=c[0]-x,c[1]-y,c[2]-z
        cross=u*s-v*r
        if abs(cross)<1.e-9:continue
        rec=x,y,z,u,v,w,r,s,t,1./cross
        for i in range(floor(min(x,b[0],c[0])*.2),floor(max(x,b[0],c[0])*.2)+1):
            for j in range(floor(min(y,b[1],c[1])*.2),floor(max(y,b[1],c[1])*.2)+1):
                table.setdefault((i,j),[]).append(rec)
    return table

def ground(X,Y):
    h=0.
    for x,y,z,u,v,w,r,s,t,det in ground_grid().get((floor(X*.2),floor(Y*.2)),()):
        a=((X-x)*s-(Y-y)*r)*det
        b=(u*(Y-y)-v*(X-x))*det
        if min(a,b)>=-1.e-6 and a+b<=1.000001:
            h=max(h,z+w*a+t*b)
    return h

def slope(X,Y,r=1.):
    return ((ground(X+r,Y)-ground(X-r,Y))/(2*r),
            (ground(X,Y+r)-ground(X,Y-r))/(2*r))
