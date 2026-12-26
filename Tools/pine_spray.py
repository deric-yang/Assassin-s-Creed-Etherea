"""One branch mask shared by the evergreen crowns on all three ridges."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from surface_lib import *

def import_spray():
    src=ROOT/'Design/T_Pines.tga'
    digest=hashlib.sha256(src.read_bytes()).hexdigest()
    key=BASE+'/Textures/T_Pines'
    tree=u.load_asset(key) if E.does_asset_exist(key) else None
    if not tree or E.get_metadata_tag(tree,'Bian.Fingerprint')!=digest:
        task=u.AssetImportTask()
        task.filename=str(src)
        task.destination_path=BASE+'/Textures'
        task.destination_name='T_Pines'
        task.automated=True
        task.save=True
        task.replace_existing=True
        task.replace_existing_settings=True
        T.import_asset_tasks([task])
        tree=u.load_asset(key)
        assert tree
    tree.set_editor_property('srgb',False)
    tree.set_editor_property('compression_settings',u.TextureCompressionSettings.TC_MASKS)
    tree.set_editor_property('address_x',u.TextureAddress.TA_CLAMP)
    tree.set_editor_property('address_y',u.TextureAddress.TA_CLAMP)
    tree.set_editor_property('mip_gen_settings',u.TextureMipGenSettings.TMGS_SIMPLE_AVERAGE)
    E.set_metadata_tag(tree,'Bian.Fingerprint',digest)
    E.save_loaded_asset(tree,False)
    return key

def needles():
    path=import_spray()
    g=Graph('FirSpray',two=True)
    g.m.set_editor_property('blend_mode',u.BlendMode.BLEND_MASKED)
    g.m.set_editor_property('shading_model',next(getattr(u.MaterialShadingModel,x) for x in dir(u.MaterialShadingModel) if x.replace('_','')=='MSMTWOSIDEDFOLIAGE'))
    uvs=g.get('TextureCoordinate')
    w=g.get('WorldPosition')
    lut=g.custom(4,'return Texture2DSample(Branch,BranchSampler,UV);','Sprig tissues and needle coverage',Branch=g.tex(path,'MASKS'),UV=uvs)
    g.result('OPACITY_MASK',1,"""
float farTip=smoothstep(.009,.118,length(fwidth(U)));
return saturate(A.a*1.017+farTip*.081);
""",'Gaps between buds and needles',A=lut,U=uvs)
    tint=g.custom(3,"""
float3 p=P*.01;
float4 t=A;
float patch=.478+.237*cos(p.x*.962+p.y*1.17-p.z*.431)+.183*sin(p.z*1.312+p.y*1.48);
float variation=saturate(.31*t.g+.592*patch+.3*(t.r-.47)+.115*U.x);
float shade=clamp(.244+.853*t.r+.237*U.x+.171*sin(p.z*8.42+p.x*3.01),.23,1.53);
float3 newWood=float3(.096,.061,.033);
float3 tuft=lerp(float3(.012,.036,.029),float3(.089,.151,.052),variation);
return lerp(tuft*shade,newWood*(.181+t.r),t.b);
""",'Old growth and olive tips',A=lut,P=w,U=uvs)
    g.output('BASE_COLOR',tint)
    g.result('SUBSURFACE_COLOR',3,'return C*float3(.57,.68,.286);','Needle transmission',C=tint)
    g.output('ROUGHNESS',.642)
    g.output('SPECULAR',.183)
    g.result('WORLD_POSITION_OFFSET',3,"""
float3 p=P*.01;
float breeze=.73+.471*sin(1.268*p.x-.76*Now)+.304*cos(.726*p.y-Now*.871);
float stir=sin(p.z*3.734+Now*2.634+p.x*2.491);
return breeze*U.x*U.x*float3(1.16*cos(p.x*.74-Now*.874),.491*stir,.392*stir);
""",'Motion at the tip only',P=w,U=uvs,Now=g.get('Time'))
    g.finish()

if __name__=='__main__':
    needles()
