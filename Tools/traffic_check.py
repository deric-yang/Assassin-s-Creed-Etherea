"""A conservative clearance study using vertices of exported boats and the bottom of each timber crossing.
This is an offline model, not a navigation or physics engine simulation. Coordinates are metres.
"""
import json,math,sys,collections,functools
import numpy as np
from canal import *
from town import Layout,ROOT
sys.path.insert(0,str(ROOT/'Tools'))
from inspect_rig import GLB
@functools.lru_cache(None)
def geometry(name):
    g=GLB(ROOT/f'SourceAssets/Architecture/SM_{name}.glb')
    pos=[]
    for p in g.doc['meshes'][0]['primitives']:
        x=g.accessor(p['attributes']['POSITION'])[:,[0,2,1]]
        pos.append(x.astype(float))
    return np.unique(np.vstack(pos).round(5),axis=0)
def envelope(name):
    v=geometry(name)
    # Divide the crossing into vertical strips. Project each triangle conservatively after clipping it to strip bounds.
    lows=np.full(141,1e2)
    g=GLB(ROOT/f'SourceAssets/Architecture/SM_{name}.glb')
    for p in g.doc['meshes'][0]['primitives']:
        vertices=g.accessor(p['attributes']['POSITION'])[:,[0,2,1]]
        faces=vertices[g.accessor(p['indices']).reshape((-1,3))]
        # Clip the edges before taking the minimum. The foot of an eight-metre
        # inclined chord is well below the same chord at the shipping lane.
        edges=faces.reshape(-1,3)
        opposite=np.roll(faces,1,axis=1).reshape(-1,3)
        x=edges[:,0];z=edges[:,2]
        u=opposite[:,0];w=opposite[:,2]
        safe=np.where(abs(u-x)<.000001,1,u-x)
        for i in range(len(lows)):
            left=(i-70)*.1-.025;right=left+.15
            inside=(x>=left)&(x<=right)
            if inside.any():lows[i]=min(lows[i],z[inside].min())
            for cut in [left,right]:
                hit=((x<cut)&(u>cut))|((u<cut)&(x>cut))
                if hit.any():
                    q=z[hit]+((cut-x[hit])/safe[hit])*(w[hit]-z[hit])
                    lows[i]=min(lows[i],q.min())
    return lows,float(abs(v[:,1]).max())
def river():
    envelope_data=[(name,y,*envelope(name)) for name,y in [('Reed',-62),('Rainbow',0)]]
    worst={}
    observations=collections.Counter()
    for i in range(8):
        f=vessel(i,0)
        speed=f['speed']
        v=geometry(f['hull'])
        mastv=geometry('Mast')
        for name,bridge,limit,w in envelope_data:
            t0=((bridge-f['y'])/speed)%(VOLUME/abs(speed))
            for time in np.arange(t0-18/abs(speed),t0+18/abs(speed),.1):
                b=vessel(i,time)
                root=np.array([b['x'],b['y'],b['z']])
                mp,r= mast(b)
                part=np.array(crew(b))
                for section,coords in [('spar',np.array(mp)+(mastv*b['s'])@np.array(basis(*r))),('boat',root+(v*b['s'])@np.array(basis(b['yaw'],b['pitch'],b['roll']))),
                    ('head',np.array([part+[dx,dy,1.991*b['s']] for dx in [-.286,0,.286] for dy in [-.317,0,.317]]))]:
                    inside=coords[np.abs(coords[:,1]-bridge)<=w+.11]
                    if len(inside)==0:continue
                    idx=np.floor(inside[:,0]*10+70).astype(int)
                    assert min(idx)>=0 and max(idx)<len(limit)
                    gap=limit[idx]-inside[:,2]
                    at=gap.argmin()
                    key=name+'_'+section
                    observations[key]+=1
                    if key not in worst or worst[key]['gap_m']>gap[at]:
                        worst[key]=dict(gap_m=float(gap[at]),boat=i,time=round(float(time),4),location=inside[at].round(3).tolist(),fold=round(b['fold'],3))
    return dict(items=worst,samples=observations,minimum=min(row['gap_m'] for row in worst.values()))
def carts():
    L=Layout()
    solid=[r for r in L.boxes if r['block'] and r['p'][0]>50 and r['p'][2]-.5*r['size'][2]<2 and r['p'][2]+.5*r['size'][2]>.12]
    stats={}
    for i in [0,1]:
        key='Carriage' if not i else 'HandCart'
        d=geometry(key)
        worst=9e4
        stamp={}
        for t in np.arange(0,124,.1):
            q=cart(i,t)
            pts=d@np.array(basis(q['yaw'],0,0))+[q['x'],q['y'],0]
            P=np.array([[a,b,0] for a in [-1.28,0,1.28] for b in [-.41,.41]])@np.array(basis(q['heading'],0,0))+q['front']
            pts=np.vstack([pts,P])
            for entry in solid:
                x,y=entry['p'][:2]
                if abs(q['x']-x)>8+max(entry['size'])*.5 or abs(q['y']-y)>8+max(entry['size'])*.5:continue
                v=(pts-[x,y,0])@np.array(basis(-entry['yaw'],0,0))
                dxy=np.abs(v[:,:2])-np.array(entry['size'][:2])*.5
                clearance=np.max(dxy,axis=1).min()
                if clearance<worst:
                    worst=clearance
                    stamp=dict(time=round(float(t),4),item=entry['name'],center=[x,y],gap_m=float(clearance))
        stats[key]=stamp
    return stats
if __name__=='__main__':
    r=river();c=carts()
    print(json.dumps(dict(river=r,road=c),indent=1))
    (ROOT/'QA/traffic.json').write_text(json.dumps(dict(river=r,road=c),indent=1))
    assert r['minimum']>0 and all(p['gap_m']>0 for p in c.values())
