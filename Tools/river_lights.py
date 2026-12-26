"""Bake fixed lantern locations for the Bian's night highlights.

Read only the luminous islands of our own joinery, in metres. Rasterise a
field of incident colour at four representative heights over the reach.
Pixels are data samples, never a screen capture. The material uses them
with the reflected view ray, including ripples and the moving wake normal.
"""
from pathlib import Path
from functools import lru_cache
import struct,json,hashlib
from math import radians,cos,sin
from collections import Counter
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from PIL import Image
from placement import Scheme,Layout

ROOT=Path(__file__).resolve().parents[1]
KIT=ROOT/'SourceAssets/Architecture'
LEDGER=ROOT/'Content/River/Data/Quarters.txt'
# Linear radiance of paper, oiled silk and wax. Only large outdoor forms
# make the voyage across the water. Exclude the buried market entirely.
COLOUR={
    'FlameSilk':(1.,.106,.033),'Lamp':(.988,.141,.037),
    'JewelPaper':(1.,.226,.078),'HoneySilk':(1.,.487,.162),
    'Amber':(.889,.389,.131),'LagoonSilk':(.143,.589,.636),
    'FrostSilk':(.527,.682,.784),'ScaleLight':(.977,.273,.057),
    'SeaFoam':(.18,.726,.654),'MoonScale':(.538,.817,.738),
}
RANGE=32
HEIGHT=(-.23,2.38,5.98,9.69)
S=4
WIDTH=512*S
DEPTH=RANGE*2*S

@lru_cache(None)
def lanterns(key):
    p=KIT/('SM_'+key+'.glb')
    if not p.is_file():return ()
    pieces=[]
    with p.open('rb') as f:
        magic,version,size,n,kind=struct.unpack('<4sIII4s',f.read(20))
        assert magic==b'glTF' and version==2 and kind==b'JSON'
        data=json.loads(f.read(n))
        start=f.tell()+8
        def view(index,components):
            a=data['accessors'][index]
            z=data['bufferViews'][a['bufferView']]
            f.seek(start+z.get('byteOffset',0)+a.get('byteOffset',0))
            dtype=np.dtype({5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']])
            stride=z.get('byteStride',components*dtype.itemsize)
            return np.ndarray((a['count'],components),dtype=dtype,buffer=f.read(a['count']*stride),strides=(stride,dtype.itemsize))
        for mesh in data['meshes']:
            for pr in mesh['primitives']:
                kind=data['materials'][pr['material']]['name'].removeprefix('Mat_')
                if kind not in COLOUR:continue
                xyz=view(pr['attributes']['POSITION'],3)[:,[0,2,1]].astype(float)
                # Join duplicates split by UV seams or hard edges.
                unique,indices=np.unique(np.round(xyz,4),return_inverse=True,axis=0)
                ids=indices.reshape(-1)[view(pr['indices'],1).reshape(-1,3)]
                edges=coo_matrix((np.ones(ids.size,dtype=np.uint8),(ids.ravel(),np.roll(ids,1,axis=1).ravel())),
                    shape=(len(unique),)*2)
                count,groups=connected_components(edges,directed=False)
                for i in range(count):
                    island=unique[groups==i]
                    lo,hi=island.min(0),island.max(0)
                    if max(hi-lo)<.126 or max(hi-lo)>4.:continue
                    pieces.append((kind,(lo+hi)*.5,hi-lo))
    return pieces

def sources():
    scheme=Scheme(Layout())
    def poses():
        for o in scheme.things:
            yield o['mesh'],o['p'],o['yaw'],o['pitch'],o['roll'],o['scale']
        for row in LEDGER.read_text().splitlines():
            parts=row.split()
            if not parts or parts[0]!='bay':continue
            x,y,z,a,p,r,s,t,u,h,cut,zone,flag=map(float,parts[2:])
            if h==0. and zone==0.:
                yield parts[1],(x,y,z),a,p,r,(s,t,u)
    for name,point,yaw,pitch,roll,size in poses():
        if abs(point[0])>44. or abs(point[1])>268. or point[2]<-3.:continue
        if abs(pitch)+abs(roll)>.01:continue
        a=radians(yaw)
        for mat,centre,dims in lanterns(name):
            u,v,w=centre*size
            x,y,z=point
            x+=cos(a)*u-sin(a)*v
            y+=sin(a)*u+cos(a)*v
            z+=w
            diameter=max(dims*size)
            if 0.172<=diameter<=1.88 and abs(x)<29. and abs(y)<247. and -1.<z<13.:
                yield name,mat,float(x),float(y),float(z),float(diameter)

def paint(rows):
    field=np.zeros((len(HEIGHT)*DEPTH,WIDTH,3),dtype=np.float32)
    for name,mat,x,y,z,d in rows:
        layer=int(np.argmin(np.abs(np.array(HEIGHT)-z)))
        a,b=(y+256.)*S-.5,(x+RANGE)*S-.5
        # Far lamps are seen through a small amount of haze. Broaden
        # the warm wash without losing the point at the foot of the trail.
        spread=.172+.296*min(.84,d)+.067*abs(z-HEIGHT[layer])
        power=np.clip(1.34*d,.39,1.14)*np.interp(abs(x),[0.,11.,16.,24.,29.],[.84,1.,.87,.411,.268])
        k=spread*S
        reach=k*6.1
        sx=slice(max(0,int(a-reach)),min(WIDTH,int(a+reach+2)))
        sy=slice(max(0,int(b-reach)),min(DEPTH,int(b+reach+2)))
        du,dv=np.meshgrid(np.arange(sx.start,sx.stop)-a,np.arange(sy.start,sy.stop)-b)
        q=(du*du+dv*dv)/(k*k)
        weight=.937*np.exp(-.57*q)+.123*np.exp(-.078*q)
        field[layer*DEPTH:(layer+1)*DEPTH][sy,sx]+=power*weight[...,None]*np.array(COLOUR[mat])
    # Square-root code retains narrow, warm half-tones even on a dark
    # stretch of water. The rendering table is imported as linear masks.
    return np.rint(255.*np.sqrt(np.clip(field*.812,0.,1.))).astype(np.uint8)

def write():
    rows=sorted(sources())
    assert rows
    tex=ROOT/'Design/T_LanternReach.png'
    stats=Counter(k for k,*_ in rows)
    print('Sources',len(rows),len(stats),stats.most_common(9))
    data=paint(rows)
    Image.fromarray(data).save(tex)
    info=dict(size=[WIDTH,len(HEIGHT)*DEPTH],samples_per_metre=S,heights_m=HEIGHT,lamps=len(rows),
        islands={k:stats[k] for k in sorted(stats)},sha256=hashlib.sha256(tex.read_bytes()).hexdigest())
    (ROOT/'Design/LanternReach.json').write_bytes((json.dumps(info,indent=1)+'\n').encode())
if __name__=='__main__':
    write()
