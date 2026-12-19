"""Equip the gate watch with the clerk's face and new steel and leather."""
from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parent))
from surface_lib import *
import flow_import as flow
DIR='/Game/River/People/GateClerk'
SRC=ROOT/'SourceAssets/Characters/GateClerk/Prepared/Watch'
OUT=ROOT/'QA/NightHeron'
def make():
    g=Graph('Watch',folder=DIR+'/Watch',two=True,skinned=True)
    g.m.set_editor_property('used_with_morph_targets',True)
    p=g.get('TextureCoordinate')
    texture=g.tex('/Game/River/People/NightHeron/T_Scour','MASKS')
    shade=g.custom(4,"""
int layer=clamp((int)floor(P.x+.5),0,9);
const float3 Dyes[10]={float3(.049,.066,.072),float3(.20,.221,.221),float3(.52,.287,.102),
    float3(.39,.026,.016),float3(.154,.053,.023),float3(.322,.179,.087),float3(.086,.013,.009),
    float3(.063,.03,.019),float3(.32,.35,.34),float3(.032,.014,.008)};
float3 metal=Dyes[layer];
float4 field=Texture2DSample(Scour,ScourSampler,Detail*2.);
float4 grain=Texture2DSample(Scour,ScourSampler,Detail*5.);
float age=field.r*.63+grain.g*.46+field.a*.25;
float worn=smoothstep(.76,.96,age);
float3 base=metal*(.68+age*.58)*(.74+.31*P.y);
float3 weather=lerp(base,base*.56+float3(.054,.037,.013),worn*.76);
return float4(weather,.41+grain.r*.22-worn*.11);
""",'Blackened steel and washed leather',P=p,Detail=g.make('TextureCoordinate',coordinate_index=1),Scour=texture)
    g.result('BASE_COLOR',3,'return Facing.rgb;','Steel',Facing=shade)
    g.result('ROUGHNESS',1,'return P.x<2.7?Facing.w:saturate(Facing.w+.22);','Polish',P=p,Facing=shade)
    g.result('METALLIC',1,'return P.x<2.7?.724:.032;','Metal',P=p)
    g.result('EMISSIVE_COLOR',3,'return Facing.rgb*.078;','Fill',Facing=shade)
    g.output('SPECULAR',.49)
    return g.finish()
def run():
    base=flow.load(DIR+'/Mien/SK_GateClerkMien')
    d=flow.read(SRC/'body.json')
    out=OUT/'WatchImport.json'
    src=SRC/'Watch.glb'
    asset=DIR+'/Watch/SK_Watch'
    if flow.changed(out,d,src,[asset]):flow.pull(src,DIR+'/Watch','SK_Watch',base.skeleton)
    m=flow.load(asset)
    assert m.skeleton==base.skeleton
    mat=make()
    slots=m.get_editor_property('materials')
    names=[str(slot.get_editor_property('material_slot_name')) for slot in slots]
    assert len(slots)==2,names
    def tabs():
        return [str(s.get_editor_property('material_interface').get_path_name()) if s.get_editor_property('material_interface') else 'NULL' for s in m.get_editor_property('materials')]
    before=tabs()
    patched=[]
    for slot,name in zip(slots,names):
        slot.set_editor_property('material_interface',mat if 'lamellar' in name.lower() else flow.load(DIR+'/M_GateClerk'))
        patched.append(slot)
    m.set_editor_property('materials',patched)
    after=tabs()
    u.log('BIAN watch previous '+str(before)+' now '+str(after))
    assert all(x!='NULL' for x in after)
    E.save_loaded_asset(m,False)
    targets=sorted(i.get_name() for i in m.get_editor_property('morph_targets'))
    assert sorted(d['targets'])==targets,targets
    u.EditorLoadingAndSavingUtils.save_dirty_packages(True,True)
    out.write_text(json.dumps(dict(sha256=d['sha256'],asset=asset,slots=names,before=before,after=after,targets=targets,skeleton=m.skeleton.get_path_name()),indent=2))
if __name__=='__main__':run()
