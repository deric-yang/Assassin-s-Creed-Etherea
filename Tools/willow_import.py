"""Import the reviewed willow ledger. No new animation libraries or skeletons."""
import hashlib,json,re,sys
from pathlib import Path
import unreal as u
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'Tools'))
import mien_import as mien
E=u.EditorAssetLibrary
path=ROOT/'Design/Willow.json'
approved=json.loads(path.read_text(encoding='utf8'))
line=u.SystemLibrary.get_command_line()
names=re.search(r'-Willow=([a-zA-Z0-9,]+)',line)
assert names, 'Select one or more approved roles using -Willow='

def prepare(role,stock):
    work=ROOT/'SourceAssets/Characters'/role/'Prepared'
    src=work/'Willow'/(role+'.glb')
    from willow_textiles import extract
    maps=extract(src,stock,'/Game/River/People/'+role+'/Willow')
    for form,info in stock['variants'].items():
        model=work/form/(role+'.glb')
        assert hashlib.sha256(model.read_bytes()).hexdigest()==info['sha256']
        mien.add(role,form)
    u.log_warning('BIAN WILLOW '+str((role,stock['source'],maps)))
for key in names[1].split(','):prepare(key,approved[key])
import wardrobe
u.EditorLoadingAndSavingUtils.save_dirty_packages(True,True)
