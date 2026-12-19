"""Wet woven jacket, etched bronze and scuffed lacquer. No external art input."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from import_post import *
def atlas(name):
    stem='T_Post'+name
    p=garb/(stem+'.png')
    dst=attire+'/'+stem
    tag=hashlib.sha256(p.read_bytes()).hexdigest()
    t=u.load_asset(dst) if E.does_asset_exist(dst) else None
    if not t or E.get_metadata_tag(t,'Bian.Pattern')!=tag:
        task=u.AssetImportTask()
        task.filename=str(p)
        task.destination_path=attire
        task.destination_name=stem
        task.automated=True
        task.save=True
        task.replace_existing=True
        task.replace_existing_settings=True
        T.import_asset_tasks([task])
        t=u.load_asset(dst)
        assert t
        for k,v in dict(srgb=False,compression_settings=u.TextureCompressionSettings.TC_BC7,
                        mip_gen_settings=u.TextureMipGenSettings.TMGS_SIMPLE_AVERAGE,
                        address_x=u.TextureAddress.TA_WRAP,address_y=u.TextureAddress.TA_WRAP).items():
            t.set_editor_property(k,v)
        assert t.blueprint_get_size_x()==1024
        E.set_metadata_tag(t,'Bian.Pattern',tag)
        E.save_loaded_asset(t,False)
    return dst
def coat():
    g=Graph('NightPost',attire,two=True,skinned=True)
    bind=g.make('VertexInterpolator')
    g.link(g.get('PreSkinnedPosition'),bind)
    uv=[g.make('TextureCoordinate',coordinate_index=i) for i in range(4)]
    core=dict(U=uv[0],RG=uv[1],BM=uv[2],Finish=uv[3],Bind=bind,
              Weave=g.tex(atlas('Jacquard'),'LINEAR_COLOR'),Bead=g.tex(atlas('Dew'),'LINEAR_COLOR'))
    # The imported, measured U scale is in metres. Pattern is attached to the
    # rest pose. Large changes in dampness cover the material boundaries.
    common="""
float flipped=step(.5,RG.y);
float3 dye=float3(RG.x,lerp(RG.y,1.-RG.y,flipped),BM.x);
float metal=lerp(BM.y,1.-BM.y,flipped);
float cloth=smoothstep(.471,.596,Finish.x);
float2 uv=U*2.14;
float4 loom=Texture2DSample(Weave,WeaveSampler,uv);
float4 beads=Texture2DSample(Bead,BeadSampler,uv);
float2 scale=float2(Bind.x+.324*Bind.y,-Bind.z+.195*Bind.y);
float wear=Texture2DSample(Weave,WeaveSampler,scale*.0174).a;
float bead=saturate(beads.z*1.19-.038);
float water=smoothstep(.208,.88,wear+bead*.336);
"""
    g.result('BASE_COLOR',3,common+"""
float braid=loom.b*(.291+.16*water);
float3 soft=dye*(.62+.82*loom.r+braid)*float3(.834,.963,1.026);
float3 hard=dye*(.486+1.12*loom.g)*lerp(float3(.926,.822,.761),float3(1.10,1.062,1.058),metal);
float nick=max(0.,.52-beads.w);
hard+=nick*float3(.136,.139,.127)*metal;
float3 mixed=lerp(hard,soft,cloth);
return saturate(mixed*clamp(.845+wear*.47-.179*water-.18*bead,.497,1.47));
""",'Clouded iron and indigo silk',**core)
    g.result('METALLIC',1,common+'return metal;','Blackened brass',**core)
    g.result('ROUGHNESS',1,common+"""
float r=Finish.x+(loom.g-.455)*.192+(beads.w-.51)*.109;
r-=.104*cloth+.104*water+.182*bead;
return clamp(r,.128,.635);
""",'Damp wool, oiled leather and raindrops',**core)
    g.result('NORMAL',3,common+"""
float2 thread=(beads.rg-.5)*float2(1.68,1.68);
float2 grit=sin(float2(2431.,2408.)*U.xy)*sin(float2(2408.,2431.)*U.yx);
float filterWidth=max(length(ddx(U)),length(ddy(U)));
thread+=grit*cloth*.118*(1.-smoothstep(.0008,.00255,filterWidth));
return normalize(float3(thread*(.89+bead*.55),1.));
""",'Slanted weft',**core)
    g.output('SPECULAR',.466)
    return g.finish()
def run():
    mesh=fitting()
    mat=coat()
    slots=list(mesh.get_editor_property("materials"))
    for slot in slots:slot.set_editor_property('material_interface',mat)
    mesh.set_editor_property('materials',slots)
    assert E.save_loaded_asset(mesh,False)
    assigned=[str(s.material_interface.get_path_name()) if s.material_interface is not None else None for s in mesh.materials]
    assert assigned==[mat.get_path_name()]*2,assigned
    u.EditorLoadingAndSavingUtils.save_dirty_packages(True,True)
    u.log('BIAN POST ATTACHED '+mat.get_path_name())
run()
