"""Scan the shipped Mandarin names, lines, and all Chinese HUD literals."""
from pathlib import Path
import re, json, hashlib, collections
from fontTools.ttLib import TTFont
from carved_type import FACES, codes, face
home=Path(__file__).resolve().parents[1]
river=home/'Content/River'
src=home/'Source/Bianjing'
out=home/'QA/Scroll'
out.mkdir(parents=True,exist_ok=True)
ttfs=['LXGWWenKai-Medium','MaShanZheng-Regular','ZhiMangXing-Regular']
known={}
for stem in ttfs:
    raw=(river/'Type'/(stem+'.ttf')).read_bytes()
    f=next((home/'SourceAssets/Script').glob('*/'+stem+'.ttf'))
    orig=json.loads(f.with_name('Receipt.json').read_text())
    assert hashlib.sha256(raw).hexdigest()==orig[f.name]['sha256']
    assert f.with_name('OFL.txt').read_bytes()==(river/'Type'/('OFL-'+stem+'.txt')).read_bytes()
    known[stem]=set(TTFont(f).getBestCmap())
for stem in FACES:
    assert known[stem]==codes(stem),stem
inscriptions=set()
for module in (home/'Tools').glob('bian_*.py'):
    inscriptions.update(re.findall(r'[\u3400-\u9fff]',module.read_text(encoding='utf8')))
fallback=''.join(sorted(c for c in inscriptions if face(c).stem!=FACES[0]))
notes={}
for name in ('Riverfolk','Responses','Vellum','Visitors','Reeds','Parcels'):
    notes[name]=json.dumps(json.loads((river/'Data'/(name+'.json')).read_text(encoding='utf-8-sig')),ensure_ascii=False)
for gl in ('River*.cpp','River*.inl','River*.h'):
    for p in src.glob(gl):
        notes[p.name]=''.join(re.findall(r'TEXT\("([^"\n]+)"\)',p.read_text(encoding='utf-8-sig')))
missing=collections.defaultdict(dict)
for name,line in notes.items():
    if not line: continue
    for face,codes in known.items():
        unknown=sorted({c for c in line if ord(c)>127 and ord(c)not in codes})
        if unknown:missing[face][name]=''.join(unknown)
body=(src/'RiverHUD.cpp').read_text(encoding='utf8').split('    FString Place(')[1].split('    FString Guidance(')[0]
location=re.findall(r'TEXT\("([^"]+)"\)',body)
marks=re.findall(r'TEXT\("([^"]+)"\)',(src/'RiverInk.inl').read_text(encoding='utf8'))[0]
assert all(c in marks for c in ''.join(location))
results={'inscription_fallback':fallback,'fonts':ttfs,'locations':location,'unique':len({c for line in notes.values() for c in line if '\u3400'<=c<='\u9fff'}),'missing':missing}
(out/'Type.json').write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding='utf8')
print(len(location),'names',results['unique'],'characters. Carved in WenKai:',fallback)
if missing[ttfs[0]]:raise SystemExit('body typeface missing a character')
