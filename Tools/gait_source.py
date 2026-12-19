"""Retrieve selected 100STYLE motion files. Keep the originals and individual checksums."""
import argparse,hashlib,json,os,pathlib,re,subprocess,struct,io,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/'SourceAssets/Stride/100STYLE'
URL='https://theorangeduck.com/media/uploads/Geno/100style-retarget/bvh.zip'
SIZE=4675218694
SLICE=524288
def chunk(path,offset,end):
    if path.exists() and path.stat().st_size==end-offset:return
    path.parent.mkdir(exist_ok=True,parents=True)
    tmp=path.with_suffix(path.suffix+'.part')
    subprocess.run(['curl.exe','--retry','3','--retry-all-errors','--max-time','300','-fsSL',
                    '--proto','=https','--range',f'{offset}-{end-1}','--max-filesize',str(end-offset),
                    '-o',str(tmp),URL],check=True)
    assert tmp.stat().st_size==end-offset
    tmp.replace(path)
class Archive:
    def __init__(self):
        self.n=SIZE
        file=BASE/'index.tail'
        chunk(file,SIZE-SLICE,SIZE)
        self.cache=[(SIZE-SLICE,file.read_bytes())]
        self.pos=0
        self.z=zipfile.ZipFile(self)
    def tell(self):return self.pos
    def seek(self,n,whence=0):
        self.pos=n+[0,self.pos,self.n][whence]
        return self.pos
    def seekable(self):return True
    def read(self,n=-1):
        start=self.pos
        end=min(self.n,self.pos+n) if n>=0 else self.n
        if start>=end:return b''
        for offset,raw in self.cache:
            if offset<=start and end<=offset+len(raw):
                self.pos=end
                return raw[start-offset:end-offset]
        raise ValueError((start,end))
    def get(self,name):
        match=[p for p in self.z.infolist() if Path(p.filename).name==name]
        assert len(match)==1,name
        asset=match[0]
        assert re.fullmatch('[a-zA-Z0-9_-]+[.]bvh',name)
        start=asset.header_offset
        end=min(self.n,start+asset.compress_size+4096)
        payload=BASE/'Ranges'/f'{start}-{end-1}.partzip'
        chunk(payload,start,end)
        self.cache.append((start,payload.read_bytes()))
        raw=self.z.read(asset)
        self.cache.pop()
        assert len(raw)==asset.file_size and raw.startswith(b'HIERARCHY')
        (BASE/name).write_bytes(raw)
        record=dict(archive=URL,file=asset.filename,start=start,end=end-1,crc32='%08x'%asset.CRC,
                    source_sha256=hashlib.sha256(raw).hexdigest(),
                    dataset='The 100STYLE Dataset - Ian Mason',source='https://www.ianxmason.com/100style/',
                    retarget='Daniel Holden',distribution='https://github.com/orangeduck/100style-retarget',
                    license='CC BY 4.0',terms='https://creativecommons.org/licenses/by/4.0/')
        (BASE/(name+'.json')).write_text(json.dumps(record,indent=2)+'\n',encoding='utf-8')
        print(name,len(raw),record['crc32'],flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('names',nargs='*')
    a=p.parse_args()
    arc=Archive()
    if not a.names:
        print(len(arc.z.namelist()),arc.z.namelist()[:3])
        print(','.join(sorted(set(Path(n).name.split('_')[0] for n in arc.z.namelist() if n.endswith('bvh')))))
    for s in a.names:arc.get(s)
