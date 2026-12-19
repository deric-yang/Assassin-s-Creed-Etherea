import urllib.request,hashlib,pathlib,json,time
src='https://github.com/WaviestSun/atelier-packs/releases/download/characters-1/'
dest=pathlib.Path('SourceAssets/Quaternius/UAL1')
dest.mkdir(parents=True,exist_ok=True)
hashes={'UAL1_Standard.glb':'69591853d817488edaa8fd9bf8fc1d821eaeaf789f8627b3cd23b41c4ed67997','License.txt':'6d01f55c6e4c49a2c9963e147e561945ae2c83958c8ca667d90a6bffdbfac061'}
for k,h in hashes.items():
 f=dest/k
 if f.exists() and hashlib.sha256(f.read_bytes()).hexdigest()==h:continue
 for i in range(5):
  try:
   with urllib.request.urlopen(src+k,timeout=180) as r:buffer=r.read()
   assert hashlib.sha256(buffer).hexdigest()==h
   f.write_bytes(buffer);print(k,len(buffer),flush=True);break
  except Exception as e:print(type(e).__name__,flush=True);time.sleep(3)
 assert f.is_file()
(dest/'provenance.json').write_text(json.dumps(dict(author='Quaternius',source='https://quaternius.com/packs/universalanimationlibrary.html',mirror=src,files=hashes),indent=2))
