"""Fetch unmodified fonts and their licenses for Chinese UI evaluation."""
from pathlib import Path
import hashlib,json,re,concurrent.futures,urllib.request,shutil
root=Path(__file__).resolve().parents[1]
storage=root/'SourceAssets'/'Script'
dest=root/'Content/River/Type'
def get(url):
    with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'Bianjing type study'}),timeout=70) as r:
        return r.read()
def pull(key):
    folder=storage/key; folder.mkdir(parents=True,exist_ok=True)
    data={}
    def collect(file,url):
        p=folder/file
        if not p.is_file():
            b=get(url)
            if file.endswith('.ttf'):assert len(b)>1000000 and b[:4]==b'\x00\x01\x00\x00',(url,len(b))
            if file=='OFL.txt':assert b'OPEN FONT LICENSE' in b.upper()
            p.write_bytes(b)
        data[file]=dict(url=url,sha256=hashlib.sha256(p.read_bytes()).hexdigest(),bytes=p.stat().st_size)
        return p
    if key=='lxgw':
        base='https://raw.githubusercontent.com/lxgw/LxgwWenKai/main/'
        collect('OFL.txt',base+'OFL.txt')
        for style in ('Medium','Regular'):
            name='LXGWWenKai-'+style+'.ttf'
            collect(name,base+'fonts/TTF/'+name)
    else:
        base=f'https://raw.githubusercontent.com/google/fonts/main/ofl/{key}/'
        collect('OFL.txt',base+'OFL.txt')
        info=collect('METADATA.pb',base+'METADATA.pb').read_text(encoding='utf-8')
        name=re.search(r'filename: "(.+\.ttf)"',info)[1]
        collect(name,base+name)
    (folder/'Receipt.json').write_text(json.dumps(data,indent=2))
    print(key,list(data))
def release(keys):
    dest.mkdir(parents=True,exist_ok=True)
    for name in keys:
        source=next(storage.glob('*/'+name+'.ttf'))
        assert (source.parent/'Receipt.json').is_file()
        shutil.copyfile(source,dest/source.name)
        shutil.copyfile(source.parent/'OFL.txt',dest/('OFL-'+name+'.txt'))
if __name__=='__main__':
    with concurrent.futures.ThreadPoolExecutor(3) as pool:
        jobs={k:pool.submit(pull,k) for k in ['zhimangxing','mashanzheng','longcang','liujianmaocao','lxgw']}
        for k,f in jobs.items():
            try:f.result()
            except Exception as e:print(k,e)
