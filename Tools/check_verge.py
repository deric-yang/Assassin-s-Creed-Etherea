"""Verify the planted strip against the actual GLBs, paving, banks and route.
Run with Local/py/Scripts/python.exe Tools/check_verge.py [--walk folder].
"""
from collections import Counter
from hashlib import sha256
from itertools import groupby
from math import isfinite
from pathlib import Path
import argparse
import json
import re
import struct

import bian_verge as v


def at(blob,member):
    size,key=struct.unpack_from('<I4s',blob,member)
    return key,blob[member+8:member+8+size],member+8+size


def points(path):
    data=path.read_bytes()
    assert struct.unpack_from('<4sII',data)==(b'glTF',2,len(data)),path
    key,raw,n=at(data,12);assert key==b'JSON'
    block,bin_,end=at(data,n);assert block==b'BIN\x00' and end==len(data)
    gltf=json.loads(raw)
    assert len(gltf['meshes'])==1 and len(gltf['nodes'])==1
    assert not {'rotation','translation','scale','matrix'}.intersection(gltf['nodes'][0])
    for primitive in gltf['meshes'][0]['primitives']:
        acc=gltf['accessors'][primitive['attributes']['POSITION']]
        assert acc['componentType']==5126 and acc['type']=='VEC3'
        view=gltf['bufferViews'][acc['bufferView']]
        index=view.get('byteOffset',0)+acc.get('byteOffset',0)
        step=view.get('byteStride',12)
        for i in range(acc['count']):
            x,h,y=struct.unpack_from('<3f',bin_,index+i*step)
            yield x,y,h


def planted():
    city=json.loads((v.ROOT/'Design/city.json').read_bytes())
    originals=Counter()
    for row in city['objects']:
        x,y,h=row['p']
        if (12<=x<=22 and 84<=y<=141 and abs(h)<.01 and row['mesh'] in v.EDGES
            and row['folder'].startswith(('Fen/Weeds','Fen/Rushes'))):
            originals[row['mesh']]+=1
    assert originals==dict(FenGrass=17,Berm=12,Plantain=17),originals
    totals=Counter()
    sources=v.ROOT/'SourceAssets/Architecture'
    table=json.loads((sources/'kit.json').read_bytes())
    garden=(v.ROOT/'Source/Bianjing/RiverGarden.cpp').read_text(encoding='utf8').replace(' ','')
    groups=Counter()
    for k,x,y,h,r in v.survey():
        assert v.viable(x,y,r) and v.soil(x,y)>.704
        assert 0<h<1.08 and .104<=r<.62
        assert sum(lo<=y<hi for _,_,_,lo,hi in v.BEDS)==1
        groups[k]+=1
    assert set(groups)=={'sedge','dock','spike','flower','sorrel','rush'}
    for name,X,Y,lo,hi in v.BEDS:
        assert 'TEXT("%s"),{%d.,%d.,0.}'%(name,X*100,Y*100) in garden
        source=sources/('SM_'+name+'.glb')
        item=table[name]
        assert item['category']=='verge' and sha256(source.read_bytes()).hexdigest()==item['sha256']
        count=0
        roots={(round(x,4),round(y,4)) for k,x,y,h,r in v.survey() if lo<=y<hi}
        for dx,dy,h in points(source):
            x=X+dx;y=Y+dy
            count+=1
            assert all(isfinite(q) for q in (x,y,h))
            assert lo-.54<y<hi+.54 and 12.998<x<25.9 and -.057<h<1.15,(name,x,y,h)
            assert not v.forks.afloat(x,y) and v.dry(x,y,-.013),('bank',name,x,y,h)
            if h>.055:
                assert v.clear(x,y)>-.012 and v.pavement(x,y)>.044,(name,x,y,h,v.clear(x,y))
            if abs(h+.007)<.00007:
                roots.discard((round(x,4),round(y,4)))
        # Narrow grass has two points either side of its root. Folded
        # blades instead start with the shared point on the centre line.
        broad=[(x,y) for k,x,y,h,r in v.survey() if lo<=y<hi and k in ('dock','sorrel')]
        assert sum((round(x,4),round(y,4)) in roots for x,y in broad)<=1
        assert count>=item['vertices']*.88 and count<230000
        totals[name]=item['triangles']
    print('Original clumps',dict(originals),'Plantings',dict(groups))
    print('Triangles',dict(totals),sum(totals.values()))
    assert sum(totals.values())<85000,totals


def walk(folder):
    d=json.loads((folder/'report.json').read_bytes())
    assert d['pass'] and d['resets']==0 and d['case'].startswith('heronDawnHUDVerge')
    if not d['null_rhi']:
        for label in ('Gate','Rushes','Arch','Reed','Mile','Stones','Outskirts','Chip','Bridge','Back','Landing'):
            assert (folder/(label+'.png')).stat().st_size>40000,label
    where=folder.parents[2]
    files=[where/(d['case']+'.log'),where/'QA'/('play_'+d['case']+'.log')]
    logs=[f for f in files if f.is_file()]
    assert len(logs)==1,files
    body=logs[0].read_text(encoding='utf8',errors='replace')
    assert 'BIAN towpath dressing 3 drifts, 46 static clumps replaced' in body
    assert 'Ensure condition failed' not in body and 'Fatal error' not in body
    # RiverSound only emits individual pitch/gain records with WITH_EDITOR.
    if not d['null_rhi'] and logs[0].name.startswith('play_'):
        rows=re.findall(r'BIAN tread (\d+) (\w+) ([.0-9]+) ([.0-9]+) (\d+)',body)
        pools=[(k,len(list(g))) for k,g in groupby(r[1][:-1] for r in rows)]
        assert [key for key,n in pools]==['Loam','Stone','Board','Stone'] and min(n for _,n in pools)>=5,pools
        for i,(num,take,rate,gain,landed) in enumerate(rows):
            assert int(num)==i+1 and landed=='0',(num,take,landed)
            assert .94<=float(rate)<=1.054 and 0<float(gain)<=1.22,(num,take,rate,gain)
            assert all(row[1]!=take for row in rows[max(0,i-2):i]),(num,take)
        print('Footfalls',pools)
    assert d['on_foot']>=15
    print('Steps',d['on_foot'],'Pass',d['case'])


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--walk',type=Path)
    args=parser.parse_args()
    if args.walk:walk(args.walk)
    else:planted()
