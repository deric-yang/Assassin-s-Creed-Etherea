"""Share each alternate's original movement skeleton and colour maps."""
import sys,hashlib,json,re
from pathlib import Path
import unreal as u
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'Tools'))
from willow_textiles import extract
from mien_import import add
entries=json.loads((ROOT/'Design/Silhouettes.json').read_bytes())
scope=re.search(r'-Faces=([A-Za-z0-9,]+)',u.SystemLibrary.get_command_line())
if scope:
    selected=set(scope[1].split(','))
    assert selected<=entries.keys(),selected-entries.keys()
    entries={label:fit for label,fit in entries.items() if label in selected}
for label,fit in entries.items():
    role=fit['role']
    src=ROOT/'SourceAssets/Characters'/label/'Prepared/Stand'/(label+'.glb')
    family='/Game/River/People/'+role
    bind=family+('/Small/SK_'+role+'Small' if fit['small'] else '/SK_'+role)
    shared=extract(src,fit,'/Game/River/People/'+fit['source']+'/Textile')
    who,form=(role,'Sapling') if fit['small'] else (label,'Portrait')
    body=ROOT/'SourceAssets/Characters'/who/'Prepared'/form/(who+'.glb')
    assert hashlib.sha256(body.read_bytes()).hexdigest()==fit['portrait']['sha256']
    add(who,form,bind)
    u.log_warning('BIAN PORTRAIT '+who+' '+str(shared))
import wardrobe
# A second mesh carries the two shaft grips. Keep the material and shared
# 23-joint skeleton of the approved alternate instead of duplicating either.
if 'ShieldFoot' in entries:
    add('ShieldFoot','Armed','/Game/River/People/ShieldFoot/Portrait/SK_ShieldFootPortrait')
u.EditorLoadingAndSavingUtils.save_dirty_packages(True,True)
