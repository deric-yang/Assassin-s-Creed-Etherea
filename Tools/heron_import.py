"""Install the Heron's mesh, facial layer, hand shapes and original Tripo maps."""
from pathlib import Path
import sys,json,hashlib
sys.path.insert(0,str(Path(__file__).resolve().parent))
from surface_lib import Graph,T,E,u,ROOT
import flow_import as flow
from mien_eye import focus,ARCH

DIR='/Game/River/People/NightHeron'
SOURCE=ROOT/'SourceAssets/Characters/NightHeron/Prepared/Flow'
OUT=ROOT/'QA/NightHeron'
OUT.mkdir(exist_ok=True,parents=True)

def chart(rec):
    path=DIR+'/'+rec['name']
    src=SOURCE/rec['path']
    assert hashlib.sha256(src.read_bytes()).hexdigest()==rec['sha256']
    if not E.does_asset_exist(path) or '-HeronMaps' in flow.ARGS:
        t=u.AssetImportTask()
        t.filename=str(src);t.destination_path=DIR;t.destination_name=rec['name']
        t.automated=True;t.save=True;t.replace_existing=True
        T.import_asset_tasks([t])
    img=flow.load(path)
    norm=path.endswith('Normal')
    color=path.endswith('Colour')
    aggregate=u.TextureCompressionSettings
    img.set_editor_property('compression_settings',aggregate.TC_NORMALMAP if norm else aggregate.TC_DEFAULT if color else aggregate.TC_MASKS)
    img.set_editor_property('srgb',color)
    img.set_editor_property('max_texture_size',4096 if color else 2048)
    img.set_editor_property('flip_green_channel',norm)
    img.set_editor_property('lod_group',u.TextureGroup.TEXTUREGROUP_CHARACTER_NORMAL_MAP if norm else u.TextureGroup.TEXTUREGROUP_CHARACTER)
    E.save_loaded_asset(img,False)
    return path

def doublet(d,installed=False):
    if installed:
        normal,colour,orm=[DIR+'/T_Heron'+suffix for suffix in ('Normal','Colour','ORM')]
    else:
        normal,colour,orm=[chart(info) for info in d['textures']]
    g=Graph('NightHeron',folder=DIR,skinned=True)
    g.m.set_editor_property('used_with_morph_targets',True)
    relief=g.tex(normal,'NORMAL',False)
    source=g.tex(colour,'COLOR',False)
    spec=g.tex(orm,'MASKS',False)
    zone=g.make('TextureCoordinate',coordinate_index=1)
    eye=focus(g,d['landmarks'],zone,source)
    bind=g.make('VertexInterpolator')
    g.link(g.make('PreSkinnedPosition'),bind)
    from heron_age import travel,repairs,kicked_clay,soil_channel
    darn=repairs(g,bind)
    wear=travel(g,bind,zone,relief,spec)
    earth=kicked_clay(g,bind)
    from eaves_sun import wayfarer,raven
    locks=raven(g,bind,source,zone)
    exposed=wayfarer(g,zone,bind,eye)
    # Keep the embroidered cranes and darken the sun-exposed skin separately.
    g.result('BASE_COLOR',3,ARCH.replace('modulus','fmod')+"""
float3 C=Exposed.rgb;
float l=dot(C,float3(.24,.65,.11));
float dyed=(1.-smoothstep(.112,.237,l))*(1.-smoothstep(.015,.056,C.r-C.b))*saturate(1.+Zone.x);
float3 indigo=C*float3(.677,.948,1.23)+float3(.0009,.0022,.0037);
float3 albedo=lerp(C,indigo,dyed*(1.-.66*Metal.b));
// Keep skin, belt, metal, leather boots and the old repairs unchanged.
if(Tailor>.5)
{
    float3 tint=Tailor<1.5?float3(.046,.116,.066):Tailor<2.5?float3(.44,.419,.334):
        Tailor<3.5?float3(.123,.022,.073):float3(.321,.039,.027);
    float shoulder=smoothstep(92.,115.,Pos.z)*(1.-smoothstep(146.,153.,Pos.z));
    float hood=smoothstep(152.,166.,Pos.z)*(1.-smoothstep(-5.,-.1,Pos.y));
    float cut=saturate(shoulder+.78*hood)*saturate(1.-1.67*Metal.b)*step(Zone.x,1.5);
    float level=clamp(.218+10.36*l,.17,1.8);
    albedo=lerp(albedo,tint*level,saturate(dyed*cut)*.91);
}
float3 sun=dot(albedo,float3(.27,.61,.12))*float3(1.08,1.02,.91);
float3 faded=lerp(albedo,sun,.43)+float3(.021,.018,.012)*(.24+dyed);
albedo=lerp(albedo,faded,Wear.x*.91);
float3 scratches=lerp(float3(.088,.075,.061),float3(.254,.218,.161),saturate(.42+Metal.b*.69));
albedo=lerp(albedo,max(albedo,scratches),saturate(Wear.y*.66));
albedo=lerp(albedo,float3(.071,.042,.024),saturate(Wear.z*1.24));
albedo=lerp(albedo,float3(.139,.096,.069),Mend.a*.66);
float3 gusset=float3(.043,.025,.024)*(.72+.46*Wear.x)+.29*albedo;
albedo=lerp(albedo,gusset,Mend.r*.887);
albedo*=1.-.74*Mend.g;
albedo=lerp(albedo,float3(.278,.165,.09),Mend.b);
float3 loess=lerp(float3(.081,.043,.020),float3(.231,.153,.086),Earth.y);
return lerp(max(.00005,lerp(albedo*(1.-.18*Wear.x),loess,Earth.x*.92)),float3(.002,.0028,.0033)+.011*C,Locks);
""",'Thread and raven silk',Pos=bind,Tailor=soil_channel(g,'Tailor',8),Locks=locks,Exposed=exposed,Zone=zone,Metal=spec,Wear=wear,Mend=darn,Earth=earth)
    g.result('NORMAL',3,r"""
float damp=Zone.x>1.5?1.:saturate(-Zone.x*.79+Eye.w*.22);
float3 base=normalize(lerp(Relief,float3(0,0,1),damp));
// Recover the surface gradient in world centimetres. The sculpt and
// eyebrows use a fitted face chart independent of the original UV seams.
float3 surf=GetTranslatedWorldPosition(Parameters);
float3 sx=ddx(surf),sy=ddy(surf);
float3 N=Parameters.TangentToWorld[2];
float3 rx=cross(sy,N),ry=cross(N,sx);
float det=dot(sx,rx);
float3 slope=sign(det)*(ddx(Exposed.w)*rx+ddy(Exposed.w)*ry)/max(1.e-7,abs(det));
slope*=saturate(-Zone.x)*(1.-saturate(Eye.w*2.1));
float3 bump=TransformWorldVectorToTangent(Parameters.TangentToWorld,slope);
return normalize(base-float3(clamp(bump.xy,-.26,.26),0.));""",'Skin and cloth relief',Zone=zone,Relief=relief,Eye=eye,Exposed=exposed)
    g.result('METALLIC',1,'return Zone.x>1.5?0.:(1.-Locks)*saturate(1.+Zone.x)*saturate(ORM.b*.86+Wear.y*.23-Wear.z*.61)*(1.-Earth.x);','Iron and gold',Locks=locks,ORM=spec,Zone=zone,Wear=wear,Earth=earth)
    g.result('SPECULAR',1,'return lerp(lerp(.376,.478,Eye.w),.13,Locks);','Cornea',Locks=locks,Eye=eye)
    g.result('ROUGHNESS',1,"""if(Zone.x>1.5)return .38;
float r=lerp(clamp(ORM.g*.91,.307,.835),.596,saturate(-Zone.x*.79));
float damp=Wet*(1.-smoothstep(23.,148.,Pos.z));
r=clamp(r+Wear.x*.189-Wear.y*.242+Wear.z*.136,.246,.937);
r=lerp(r,.89,Mend.r*.8+Mend.a*.18);
r=lerp(r,.395+.508*Earth.y,Earth.x);
return lerp(lerp(lerp(r,r*.63,damp),.263,Eye.w),.762,Locks);""",'Damp hem',Locks=locks,ORM=spec,Zone=zone,Eye=eye,Pos=bind,Wear=wear,Mend=darn,Earth=earth,
        Wet=g.make('ScalarParameter',parameter_name='Wet',default_value=0.,use_custom_primitive_data=True,primitive_data_index=4))
    return g.finish()

def install():
    rig=flow.load('/Game/River/People/FerryRunner/Flow/SK_Wanderer').skeleton
    name='SK_Heron'
    asset=DIR+'/'+name
    d=flow.read(SOURCE/'body.json')
    f=SOURCE/'NightHeron.glb'
    receipt=OUT/'import.json'
    if flow.changed(receipt,d,f,[asset]):flow.pull(f,DIR,name,rig)
    mesh=flow.load(asset)
    assert mesh.skeleton==rig
    shapes=sorted(t.get_name() for t in mesh.get_editor_property('morph_targets'))
    assert shapes==sorted(d['targets']),shapes
    mat=doublet(d)
    slots=mesh.get_editor_property('materials')
    assert len(slots)==1
    slot=slots[0]
    slot.set_editor_property('material_interface',mat)
    mesh.set_editor_property('materials',[slot])
    E.save_loaded_asset(mesh,False)
    u.EditorLoadingAndSavingUtils.save_dirty_packages(True,True)
    receipt.write_text(json.dumps(dict(asset=asset,sha256=d['sha256'],skeleton=rig.get_path_name(),
        morphs=shapes,bounds=str(mesh.get_bounds().box_extent),material=mat.get_path_name()),indent=2))
    u.log('BIAN_HERON imported '+asset+' with '+str(len(shapes))+' morphs')
if __name__=='__main__':install()
