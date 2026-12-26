"""Bring in face controls. Share the original skeleton, movement library and wardrobe."""
import json, unreal as u
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
ASSETS=ROOT/'SourceAssets/Characters'
E=u.EditorAssetLibrary
manager=u.InterchangeManager.get_interchange_manager_scripted()
def load(p):
    if not E.does_asset_exist(p):raise ValueError('Missing '+p)
    return u.load_asset(p)
def add(name,variant,bind=None):
    folder='/Game/River/People/'+name
    src=ASSETS/name/'Prepared'/variant/(name+'.glb')
    rev=json.loads((src.parent/'measurements.json').read_text())
    previous=ROOT/'QA'/name/variant/'import.json'
    base=load(bind or folder+'/SK_'+name)
    dest=folder+'/'+variant
    key='SK_'+name+variant
    path=dest+'/'+key
    if '-ForceMien' in u.SystemLibrary.get_command_line() or not E.does_asset_exist(path) or not previous.exists() or json.loads(previous.read_text())['sha256']!=rev['sha256']:
        pipe=u.InterchangeGenericAssetsPipeline()
        pipe.set_editor_property('import_offset_uniform_scale',1.0)
        pipe.animation_pipeline.set_editor_property('import_animations',False)
        common=pipe.common_skeletal_meshes_and_animations_properties
        common.set_editor_property('skeleton',base.skeleton)
        pipe.set_editor_property('asset_name',key)
        pipe.mesh_pipeline.set_editor_property('import_static_meshes',False)
        pipe.mesh_pipeline.set_editor_property('import_skeletal_meshes',True)
        pipe.mesh_pipeline.set_editor_property('import_morph_targets',True)
        pipe.material_pipeline.set_editor_property('import_materials',False)
        pipe.material_pipeline.texture_pipeline.set_editor_property('import_textures',False)
        params=u.ImportAssetParameters()
        params.is_automated=True;params.replace_existing=True
        params.override_pipelines=[u.SoftObjectPath(pipe.get_path_name())]
        data=u.InterchangeManager.create_source_data(str(src))
        if not manager.import_asset(dest,data,params):raise ValueError('Interchange import '+name)
        u.EditorLoadingAndSavingUtils.save_dirty_packages(True,True)
    mesh=load(path)
    if mesh.skeleton!=base.skeleton:raise ValueError('Unshared rig')
    morphs=[m.get_name() for m in mesh.get_editor_property('morph_targets')]
    u.log('BIAN face '+str((name,morphs)))
    assert sorted(morphs)==sorted(rev['targets']),(name,morphs)
    mesh.set_editor_property('materials',base.get_editor_property('materials'))
    E.save_loaded_asset(mesh,False)
    previous.parent.mkdir(exist_ok=True,parents=True)
    previous.write_text(json.dumps(dict(asset=path,sha256=rev['sha256'],skeleton=mesh.skeleton.get_path_name(),
                  targets=morphs),indent=2))


if __name__=='__main__':
    entries=({r['model']:['MienStem'] for r in json.loads((ROOT/'Design/Stem.json').read_text())} if '-Serve' in u.SystemLibrary.get_command_line()
             else {'Fisher':['MienDrumGrip']} if '-DrumGrip' in u.SystemLibrary.get_command_line()
             else json.loads((ROOT/'Design/mien.json').read_text())['imports'])
    for name,variants in entries.items():
        for variant in variants:add(name,variant)
    u.log('BIAN actor controls '+str(len(entries)))
