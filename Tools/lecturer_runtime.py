"""Optional offline text backend for the academy. No account or credential needed.
Install only the published Vulkan/CPU release and model with matching integrity digests.
"""
import argparse,hashlib,shutil,zipfile
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from http.client import HTTPException
from urllib.request import Request, urlopen
import time
ROOT=Path(__file__).resolve().parents[1]
RUNTIME='Local/Scholar'
SOURCES={
    'vk.zip':('https://github.com/ggml-org/llama.cpp/releases/download/b8602/llama-b8602-bin-win-vulkan-x64.zip','7c9f6b885468894fe334fa7a66221309f1ac2904d5ae876bd0f0f2181636351e'),
    'qwen.gguf':('https://huggingface.co/unsloth/Qwen3-4B-Instruct-2507-GGUF/resolve/a06e946bb6b655725eafa393f4a9745d460374c9/Qwen3-4B-Instruct-2507-Q4_K_M.gguf','3605803b982cb64aead44f6c1b2ae36e3acdb41d8e46c8a94c6533bc4c67e597')}
CPU=('alderlake','cannonlake','cascadelake','cooperlake','haswell','icelake','ivybridge',
     'piledriver','sandybridge','sapphirerapids','skylakex','sse42','x64','zen4')
NAMES=['llama-server.exe','ggml-vulkan.dll','llama.dll','mtmd.dll','ggml-base.dll','ggml.dll','libomp140.x86_64.dll',
       *('ggml-cpu-'+x+'.dll' for x in CPU)]
LICENSES=['llama-cpp','Qwen3','OpenMP']

def digest(src):
    h=hashlib.sha256()
    with src.open('rb') as f:
        for block in iter(lambda:f.read(1048576),b''):h.update(block)
    return h.hexdigest()

def model_parts(url,path,size,expected,block=8*1024**2):
    # HF's signed URLs expire. Resolve the pinned revision for each
    # missing span, so a retry never depends on the previous redirect.
    folder=path.with_suffix(path.suffix+'.parts')
    folder.mkdir(exist_ok=True)
    def span(i):
        lo=i*block
        hi=min(size,lo+block)-1
        part=folder/str(i)
        if part.is_file() and part.stat().st_size==hi-lo+1:
            return part
        for retry in range(5):
            try:
                request=Request(url+f'?download=true&span={i}&try={retry}',
                                headers={'Range':f'bytes={lo}-{hi}','Accept-Encoding':'identity'})
                with urlopen(request,timeout=70) as response:
                    if response.status!=206 or response.headers.get('Content-Range')!=f'bytes {lo}-{hi}/{size}':
                        raise ValueError('Range mismatch')
                    data=response.read(hi-lo+2)
                if len(data)!=hi-lo+1:
                    raise ValueError('Short range')
                temp=part.with_suffix('.tmp')
                temp.write_bytes(data)
                temp.replace(part)
                return part
            except (OSError,ValueError,HTTPException):
                if retry==4:
                    raise RuntimeError(f'Model part {i} unavailable. Rerun --download to resume.') from None
                time.sleep(1+2*retry)
    total=(size+block-1)//block
    with ThreadPoolExecutor(max_workers=6) as pool:
        parts=[]
        for i,item in enumerate(pool.map(span,range(total)),1):
            parts.append(item)
            if i%10==0 or i==total:
                print(f'{path.name} {i}/{total}',flush=True)
    final=folder/'complete.part'
    with final.open('wb') as dest:
        for part in parts:
            with part.open('rb') as f:
                shutil.copyfileobj(f,dest,1048576)
    if digest(final)!=expected:
        # Discard only the pieces written or checked for this revision,
        # so a corrupt span cannot poison subsequent installs.
        final.unlink()
        for part in parts:
            part.unlink()
        raise ValueError('Model digest mismatch. Retry --download.')
    final.replace(path)
    for part in parts:
        part.unlink()

def need(file,online):
    folder=ROOT/'Local/ScholarFetch'
    folder.mkdir(parents=True,exist_ok=True)
    cache_name='qwen4.gguf' if file=='qwen.gguf' else file
    path=folder/cache_name
    url,expected=SOURCES[file]
    if online and (not path.is_file() or digest(path)!=expected):
        if file=='qwen.gguf':
            model_parts(url,path,2497281120,expected)
            return path
        tmp=folder/(cache_name+'.part')
        try:
            with urlopen(url,timeout=90) as res,tmp.open('wb') as f:
                shutil.copyfileobj(res,f,length=1048576)
        except (OSError,HTTPException):
            raise RuntimeError('Runtime download interrupted. Retry --download.') from None
        if digest(tmp)!=expected:raise ValueError('Unexpected digest '+file)
        tmp.replace(path)
    if not path.is_file() or digest(path)!=expected:raise ValueError('Missing or corrupt '+file)
    return path
def install(dest=ROOT,online=False,engine_only=False):
    folder=dest/RUNTIME
    folder.mkdir(exist_ok=True,parents=True)
    with zipfile.ZipFile(need('vk.zip',online)) as z:
        for key in NAMES:
            with z.open(key) as f,(folder/key).open('wb') as out:shutil.copyfileobj(f,out)
    for name in LICENSES:
        file=name+'.txt'
        shutil.copyfile(ROOT/'Docs/Licenses'/file,folder/file)
    if not engine_only:
        shutil.copyfile(need('qwen.gguf',online),folder/'qwen.gguf')
        if digest(folder/'qwen.gguf')!=SOURCES['qwen.gguf'][1]:raise ValueError('Copy not verified')
    print('Windows runtime verified.' if engine_only else 'Windows runtime and model verified.')
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--download',action='store_true')
    p.add_argument('--runtime-only',action='store_true')
    p.add_argument('--stage')
    a=p.parse_args()
    dest=ROOT
    if a.stage:
        dest=(ROOT/'Distribution'/a.stage/'Windows/Bianjing').resolve()
        if not dest.is_relative_to((ROOT/'Distribution').resolve()) or not (dest/'Binaries/Win64/Bianjing.exe').is_file():
            raise ValueError('Stage missing')
    install(dest,a.download,a.runtime_only)
