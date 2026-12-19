"""Report the actual UE mesh flags for recurring, shadow casting parts."""
import unreal as u
import json
from pathlib import Path
from collections import Counter
ROOT=Path(__file__).resolve().parent.parent
instances=json.loads((ROOT/'Design/city.json').read_text())['objects']
kit=json.loads((ROOT/'SourceAssets/Architecture/kit.json').read_text())
counts=Counter(r['mesh'] for r in instances)
shadows=Counter(r['mesh'] for r in instances if r['shadow'])
report={}
slots={}
for key,number in sorted(counts.items()):
    path='/Game/River/Kit/SM_'+key
    geo=u.load_asset(path)
    settings=geo.get_editor_property('nanite_settings')
    enabled=settings.get_editor_property('enabled')
    uses=[]
    for i in range(len(geo.static_materials)):
        mat=geo.get_material(i)
        if not mat:continue
        name=mat.get_name()
        uses.append(name)
        if name in slots:continue
        blend=mat.get_editor_property('blend_mode')
        side=mat.get_editor_property('two_sided')
        slots[name]=dict(mode=str(blend).split('.')[-1].split(':')[0],two=side)
    n=kit[key]['triangles']
    report[key]=dict(path=path,category=kit[key]['category'],triangles=n,count=number,casters=shadows[key],
         total=n*number,shadowed=n*shadows[key],enabled=enabled,slots=uses)
dest=ROOT/'QA/mesh_lighting.json'
dest.write_text(json.dumps(dict(meshes=report,slots=slots),indent=1))
u.log('BIAN kit '+str(len(report))+' flags checked')
