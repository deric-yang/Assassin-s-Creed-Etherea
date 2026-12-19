import hashlib,zipfile,urllib.request,sys,time,json
from pathlib import Path
url='https://github.com/WaviestSun/atelier-packs/releases/download/packs-2/Universal-Animation-Library-2-Standard.zip'
name=Path('Local/UAL2.zip')
f=Path('SourceAssets/Quaternius/UAL2')
f.mkdir(parents=True,exist_ok=True)
sha='4008ea208a604773a2b2177d965f0f5d3195498b5bf838c3f5785d68e95f2a68'
for n in range(5):
 try:
  if name.exists() and hashlib.sha256(name.read_bytes()).hexdigest()==sha:break
  with urllib.request.urlopen(url,timeout=240) as res,name.open('wb') as w:
   print(res.status,res.headers.get('Content-Length'),flush=True)
   while data:=res.read(1024*128): w.write(data)
  assert hashlib.sha256(name.read_bytes()).hexdigest()==sha
  break
 except Exception as ex:print(type(ex).__name__,getattr(ex,'code',None),flush=True);time.sleep(5)
assert hashlib.sha256(name.read_bytes()).hexdigest()==sha
with zipfile.ZipFile(name) as z:
 names=z.namelist()
 print(names[:24])
 hashes={}
 for entry in names:
  if entry.endswith(('UAL2_Standard.glb','License.txt','README.txt','UAL2_Standard_RM.glb')):
   path=f/Path(entry).name
   path.write_bytes(z.read(entry))
   hashes[path.name]=hashlib.sha256(path.read_bytes()).hexdigest()
(f/'provenance.json').write_text(json.dumps(dict(author='Quaternius',source='https://quaternius.com/packs/universalanimationlibrary2.html',mirror=url,archive_sha256=sha,files=hashes),indent=2))
