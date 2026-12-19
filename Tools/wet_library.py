"""Acquire the local original CC0 panels, retaining attribution and digest receipts."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import json,hashlib,urllib.request,time,sys
ROOT=Path(__file__).resolve().parents[1]
LIB=ROOT/'SourceAssets/Materials'
CAT=ROOT/'Local/SurfaceCatalog.json'
UA='RainOnTheBian/1.0 (Blender and Unreal study)'
KEYS=('rock_tile_floor','mud_forest','worn_planks','bark_willow','fine_grained_wood','brick_moss_001')
def get(url):
    assert url.startswith(('https://api.polyhaven.com/','https://dl.polyhaven.org/')),url
    for i in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':UA}),timeout=60) as r:return r.read()
        except Exception:
            if i==3:raise
            time.sleep(1+i)
def acquire(key):
    directory=LIB/key
    directory.mkdir(exist_ok=True,parents=True)
    table=directory/'files.json'
    if not table.exists():table.write_bytes(get('https://api.polyhaven.com/files/'+key))
    content=json.loads(table.read_bytes())
    record=catalog[key]
    (directory/'metadata.json').write_text(json.dumps(record,indent=2))
    rows=[]
    for channel in ['Diffuse','nor_dx','Rough','Displacement']:
        short={'Diffuse':'diff','Rough':'rough','Displacement':'disp'}.get(channel,channel)
        if channel not in content:
            if channel=='Displacement':continue
            raise ValueError((key,channel,list(content)))
        file=content[channel]['2k']['png']
        name=directory/(key+'_'+short+'_2k.png')
        if name.exists():data=name.read_bytes()
        else:data=get(file['url'])
        assert len(data)==file['size'] and data[:4]==b'\x89PNG',(file['url'],len(data))
        if file.get('md5'):assert hashlib.md5(data).hexdigest()==file['md5']
        name.write_bytes(data)
        rows.append(dict(url=file['url'],path=name.relative_to(ROOT).as_posix(),bytes=len(data),sha256=hashlib.sha256(data).hexdigest()))
        print(key,short,len(data),flush=True)
    data=dict(asset=key,page='https://polyhaven.com/a/'+key,license='CC0-1.0',license_url='https://polyhaven.com/license',authors=record['authors'],api_credit='Powered by Poly Haven',files=rows)
    (directory/'provenance.json').write_text(json.dumps(data,indent=2))
    return data
if __name__=='__main__':
    CAT.parent.mkdir(exist_ok=True,parents=True)
    if not CAT.exists():CAT.write_bytes(get('https://api.polyhaven.com/assets?t=textures'))
    catalog=json.loads(CAT.read_bytes())
    with ThreadPoolExecutor(max_workers=3) as pool:
        out=list(pool.map(acquire,sys.argv[1:] or KEYS))
    lines=['# Wet surfaces','', 'Powered by [Poly Haven](https://polyhaven.com/). Source maps are [CC0 1.0](https://polyhaven.com/license). Each folder retains the downloaded metadata, original maps, URLs and checksums.', '']
    for f in sorted(LIB.glob('*/provenance.json')):
        item=json.loads(f.read_text())
        lines.append('- ['+item['asset']+']('+item['page']+') by '+', '.join(item['authors']))
    (LIB/'CREDITS.md').write_text('\n'.join(lines)+'\n',encoding='utf8')
