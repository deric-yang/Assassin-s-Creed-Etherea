"""Prepare a self-contained item catalogue and audit each acquisition path."""
import argparse
import json
from pathlib import Path
from reeds import ROOT, SOURCE, columns, build, key

OUT=ROOT/'Content/River/Data/Parcels.json'
CATEGORIES=['衣装','兵刃','证物','信札','珍玩','异物']
# Sale prices in small string money. The grocer accepts one lot per item.
MARKET={'CloudSilk':5,'GoldKnife':4,'Firefly':3}
START=['Heron','Reed','OldJian','ReedDagger']
RESPONSES=['Mare','ClayPrint','EarCup','MoonHares','Overstep','SeamBowl','FoldGauge','PeelWeight','FirstFare']
NIGHT=['DoubleFan','WildGoose','InkFlask','CenserBird','BrokenOath','LarkSong','LarkSilk','LarkNote','LarkPass',
       'AshHull','AshLink','AshPlan','AshCrowd','AshFlood']


def bundle():
    seen={}
    for line in (SOURCE/'Relics.txt').read_text(encoding='utf8').splitlines():
        if not line or line.startswith('//'): continue
        if line.startswith('@'):
            category=CATEGORIES.index(line[1:])
            continue
        k,name,form,color,place,note,action,content=columns(line,8)
        assert k not in seen and name and place and len(color)==6 and len(note)>20,(name,note)
        assert all(x['title']!=name for x in seen.values())
        assert bool(content)==(category==3)
        if category<2 or category==5:assert action
        assert len(note)<93 and len(content)<149 and len(action)<53,(name,action)
        seen[key(k)]=dict(id=k,title=name,kind=category,form=key(form),dye=int(color,16),
                          found=place,about=note,effect=action,letter=content,price=MARKET.get(k,0),own=k in START)
    markers=[]
    for line in (SOURCE/'Buried.txt').read_text(encoding='utf8').splitlines():
        if not line or line.startswith('//'):continue
        k,how,*stop=line.split()
        assert k in seen and len(stop)==6 and how in ('chest','leaf'),line
        markers.append(dict(item=k,chest=how=='chest',stop=list(map(float,stop))))
    placed=[p['item'] for p in markers]
    assert len(placed)==len(set(placed))
    tales=build()['tales']
    for t in tales:assert t['clue'] in placed
    gifts={g for t in tales for s in t['scenes'] for g in s['items']}
    routes=placed+START+RESPONSES+NIGHT+list(MARKET)+list(gifts)
    assert len(set(routes))==len(routes) and set(routes)==set(seen),set(seen)^set(routes)
    assert 4+sum(2 for p in markers if p['chest']) >= sum(MARKET.values())+4
    return dict(version=1,goods=list(seen.values()),caches=markers)


if __name__=='__main__':
    arg=argparse.ArgumentParser(description=__doc__)
    arg.add_argument('--verify',action='store_true')
    obj=bundle()
    b=(json.dumps(obj,ensure_ascii=False,indent=1)+'\n').encode()
    if arg.parse_args().verify:assert OUT.read_bytes()==b
    else: OUT.write_bytes(b)
    print(len(obj['goods']),'items',len(obj['caches']),'placed',sum(r['chest'] for r in obj['caches']),'chests')
