"""Unreal, explicitly selected props. No asset generation or HTTP in the editor."""
import hashlib,json,re,sys,shutil
from pathlib import Path
import unreal as u
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'Tools'))
import people
from surface_lib import Graph,T,M
E=u.EditorAssetLibrary
PATH='/Game/River/Foundry/'
from functools import lru_cache
@lru_cache(None)
def glaze():
    # A single shader for all the models. Interchange converts the glTF normal
    # to engine space during texture import. The other map holds linear O/R/M.
    path=PATH+'M_Enamel'
    if E.does_asset_exist(path) and '-Reglaze' not in u.SystemLibrary.get_command_line():
        return people.load(path)
    g=Graph('Enamel',folder=PATH[:-1])
    def pigment(name,kind,fill):
        return g.make('TextureSampleParameter2D',parameter_name=name,texture=fill,
                      sampler_type=getattr(u.MaterialSamplerType,'SAMPLERTYPE_'+kind))
    def scalar(key,val):
        return g.make('ScalarParameter',parameter_name=key,default_value=val)
    a=pigment('Pigment','COLOR',people.load('/Engine/EngineResources/DefaultTexture'))
    normal=next(people.load(q.split('.')[0]) for q in E.list_assets(PATH+'SoundingBronze') if '/NormalGL_' in q)
    n=pigment('Relief','NORMAL',normal)
    fill=next(people.load(q.split('.')[0]) for q in E.list_assets(PATH+'SoundingBronze') if '/ORM_' in q)
    b=pigment('Patina','MASKS',fill)
    g.output('NORMAL',n)
    g.result('BASE_COLOR',3,'return min(0.96,Col*Light);','Natural reflectance',Col=a,Light=scalar('Light',1.))
    g.result('ROUGHNESS',1,'return clamp(Field.g*0.81+Wear,0.27,0.96);','Surface wear',Field=b,Wear=scalar('Wear',.12))
    g.result('METALLIC',1,'return saturate(Field.b*Metal);','Oxidation',Field=b,Metal=scalar('Metal',.62))
    g.result('AMBIENT_OCCLUSION',1,'return lerp(0.43,1.0,Field.r);','Occlusion',Field=b)
    g.result('EMISSIVE_COLOR',3,"""
float paper=smoothstep(.281,.59,Col.r)*smoothstep(.138,.421,Col.g);
float light=.935+.042*sin(Time*.891)+.021*sin(Time*5.767);
return paper*Glow*float3(1.,.468,.126)*light*Col;
""",'Light caught in the silk',Col=a,Glow=scalar('Glow',0.),Time=g.get('Time'))
    return g.finish()

def dress(key,folder,mesh,maps):
    parent=glaze()
    name='MI_'+key
    path=folder+'/'+name
    inst=people.load(path) if E.does_asset_exist(path) else T.create_asset(name,folder,u.MaterialInstanceConstant,u.MaterialInstanceConstantFactoryNew())
    M.set_material_instance_parent(inst,parent)
    for field,src in [('Pigment','Color'),('Relief','NormalGL'),('Patina','ORM')]:
        M.set_material_instance_texture_parameter_value(inst,field,maps[src])
    tone={'SoundingBronze':(2.39,.148,.42),'WheatDray':(1.67,.12,.34),'FlaxLoad':(1.17,.14,.28),'RiceTies':(1.53,.15,.35)}.get(key,(1.05,.135,.38))
    if key in ('WhiteBachelor','WhiteMatron','CranePair','SaltHorse','ColdBoat','FrostChair','MoonPavilion',
               'LilyBier','WaxParasol','LatticeDragon','WickPagoda','ReedBones'):
        # Unpainted mulberry fibre stays rough and non-metallic under
        # the ice-coloured workshop lights.
        tone=(1.148,.274,.042)
    elif key=='BurnishedPall':tone=(1.76,.02,.678)
    elif key in ('SpiritGranary','SpiritStove','CloudUrn','EarthKeeper','HorseGuardian','PaleWagon'):
        tone=(1.205,.051,.191)
    for field,value in zip(('Light','Wear','Metal'),tone):
        M.set_material_instance_scalar_parameter_value(inst,field,value)
    glow={'DawnLight':8.4,'FeastCup':2.54,'StoneFirefly':3.18,'SilkCarp':2.16,'FireWheel':2.754,'GiltPike':.832,'MoonPhoenix':.612,'LampCrown':.773}.get(key,0.)
    M.set_material_instance_scalar_parameter_value(inst,'Glow',glow)
    M.update_material_instance(inst)
    for field,src in [('Pigment','Color'),('Relief','NormalGL'),('Patina','ORM')]:
        assert M.get_material_instance_texture_parameter_value(inst,field)==maps[src],field
    for field,value in zip(('Light','Wear','Metal'),tone):
        assert abs(M.get_material_instance_scalar_parameter_value(inst,field)-value)<.0001
    mesh.set_material(0,inst)
    E.save_loaded_asset(inst,False)
    E.save_loaded_asset(mesh,False)

def imported_wrappers(folder):
    # The glTF importer writes a temporary MF_MetallicRoughness graph. Once
    # we pack ORM as Masks, that graph's Linear Color pin cannot cook. Only
    # detach a just-created wrapper after confirming nothing references it.
    pattern=re.escape(folder)+r'/tripo_material_[0-9a-fA-F-]{36}'
    if not E.does_directory_exist(folder):
        return set()
    return {obj for path in E.list_assets(folder,False,False)
            if re.fullmatch(pattern,obj:=path.split('.')[0])}


def retire(folder,created):
    for obj in sorted(created):
        if obj not in imported_wrappers(folder):
            raise RuntimeError('Unknown interchange package '+obj)
        used=E.find_package_referencers_for_asset(obj,True)
        if used:
            raise RuntimeError('Importer material is still referenced: '+obj)
        relative=Path(obj.removeprefix('/Game/')+'.uasset')
        src=ROOT/'Content'/relative
        digest=hashlib.sha256(src.read_bytes()).hexdigest()
        archive=ROOT/'QA/Interchange'/digest/relative
        archive.parent.mkdir(exist_ok=True,parents=True)
        if not archive.exists():
            shutil.copy2(src,archive)
        if hashlib.sha256(archive.read_bytes()).hexdigest()!=digest:
            raise RuntimeError('Check local import backup')
        if not E.delete_asset(obj):
            raise RuntimeError('Retire new importer wrapper '+obj)


def one(key,row):
    raw=ROOT/row.get('prepared',row['source'])
    assert hashlib.sha256(raw.read_bytes()).hexdigest()==row.get('runtime_sha256',row['sha256'])
    folder=PATH+key
    name='SM_'+key
    prior=imported_wrappers(folder)
    if not E.does_asset_exist(folder+'/'+name):
        pipe=u.InterchangeGenericAssetsPipeline()
        pipe.set_editor_property('asset_name',name)
        pipe.animation_pipeline.set_editor_property('import_animations',False)
        pipe.mesh_pipeline.set_editor_property('import_skeletal_meshes',False)
        pipe.mesh_pipeline.set_editor_property('import_static_meshes',True)
        pipe.mesh_pipeline.set_editor_property('collision',False)
        settings=u.ImportAssetParameters()
        settings.is_automated=True
        settings.override_pipelines=[u.SoftObjectPath(pipe.get_path_name())]
        data=u.InterchangeManager.create_source_data(str(raw))
        assert people.manager.import_asset(folder,data,settings),key
    mesh=people.load(folder+'/'+name)
    assert mesh.get_material(0) and len(mesh.static_materials)==1
    size=mesh.get_bounds().box_extent*2.
    dims=[size.x,size.y,size.z]
    assert all(abs(v-100*d)<.24 for v,d in zip(dims,row['extent_m'])),(key,dims,row['extent_m'])
    nan=mesh.get_editor_property('nanite_settings')
    nan.set_editor_property('enabled',True)
    if key in ('SoundingBronze','WheatDray','FlaxLoad'):
        # Avoid the undersampled silhouette at the first cut to the ropes.
        nan.set_editor_property('target_minimum_residency_in_kb',2048 if key=='SoundingBronze' else 1024)
        nan.set_editor_property('fallback_target',u.NaniteFallbackTarget.PERCENT_TRIANGLES)
        nan.set_editor_property('fallback_percent_triangles',1.0)
        nan.set_editor_property('fallback_relative_error',0.)
    mesh.set_editor_property('nanite_settings',nan)
    tex={}
    for path in E.list_assets(folder,True,False):
        obj=people.load(path.split('.')[0])
        if isinstance(obj,u.Texture2D):
            if obj.get_editor_property('max_texture_size')!=row['texture_cap']:
                obj.set_editor_property('max_texture_size',row['texture_cap'])
            prefix=obj.get_name().split('_')[0]
            if prefix=='ORM':
                obj.set_editor_property('srgb',False)
                obj.set_editor_property('compression_settings',u.TextureCompressionSettings.TC_MASKS)
            tex[prefix]=obj
        if isinstance(obj,u.Material) and not obj.get_editor_property('used_with_nanite'):
            obj.set_editor_property('used_with_nanite',True)
        E.save_loaded_asset(obj)
    dress(key,folder,mesh,tex)
    retire(folder,imported_wrappers(folder)-prior)
    u.log_warning('BIAN FOUNDRY '+str((key,dims,list(tex))))
def install():
    catalog=json.loads((ROOT/'Design/Foundry.json').read_text(encoding='utf8'))
    subset=re.search(r'-Pour=([A-Za-z0-9,]+)',u.SystemLibrary.get_command_line())
    for key in (subset.group(1).split(',') if subset else catalog):one(key,catalog[key])
    if '-KitOnly=' in u.SystemLibrary.get_command_line():
        import import_kit  # author reviewed geometry and corresponding supports in one editor session
    u.EditorLoadingAndSavingUtils.save_dirty_packages(True,True)
if __name__=='__main__':install()
