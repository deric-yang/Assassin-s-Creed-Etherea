"""Attachable travelling kit on the existing courier skeleton. See mantle_fit.py."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from surface_lib import *
garb=ROOT/'SourceAssets/Characters/FerryRunner/Mantle'
folder='/Game/River/People/FerryRunner'
attire=folder+'/Post'
def fitting():
    original=u.load_asset(folder+'/SK_FerryRunner')
    package=attire+'/SK_NightPost'
    path=garb/'NightPost.glb'
    signature=hashlib.sha256(path.read_bytes()).hexdigest()
    assert signature==json.loads((garb/'Fittings.json').read_text())['digests']['NightPost']
    record=ROOT/'QA/NightPostMesh.json'
    prev=json.loads(record.read_text()) if record.exists() else {}
    fresh='-FreshLivery' in u.SystemLibrary.get_command_line()
    if fresh or prev.get('hash')!=signature or not E.does_asset_exist(package):
        pipe=u.InterchangeGenericAssetsPipeline()
        pipe.set_editor_property('asset_name','SK_NightPost')
        pipe.set_editor_property('import_offset_uniform_scale',1.)
        pipe.mesh_pipeline.set_editor_property('import_static_meshes',False)
        pipe.mesh_pipeline.set_editor_property('import_skeletal_meshes',True)
        pipe.material_pipeline.set_editor_property('import_materials',False)
        pipe.animation_pipeline.set_editor_property('import_animations',False)
        pipe.common_skeletal_meshes_and_animations_properties.set_editor_property('skeleton',original.skeleton)
        params=u.ImportAssetParameters()
        params.is_automated=True
        params.replace_existing=True
        params.override_pipelines=[u.SoftObjectPath(pipe.get_path_name())]
        data=u.InterchangeManager.create_source_data(str(path))
        assert u.InterchangeManager.get_interchange_manager_scripted().import_asset(attire,data,params)
        u.EditorLoadingAndSavingUtils.save_dirty_packages(True,True)
    coat=u.load_asset(package)
    assert isinstance(coat,u.SkeletalMesh)
    assert coat.skeleton==original.skeleton
    slots=[str(m.get_editor_property('material_slot_name')) for m in coat.materials]
    assert 'Mat_Mantle' in slots and 'Mat_Register' in slots,slots
    a=u.get_editor_subsystem(u.EditorActorSubsystem)
    preview=a.spawn_actor_from_class(u.SkeletalMeshActor,u.Vector())
    preview.skeletal_mesh_component.set_skeletal_mesh_asset(coat)
    comp=preview.skeletal_mesh_component
    bones=[str(comp.get_bone_name(i)) for i in range(comp.get_num_bones())]
    comp.set_skeletal_mesh_asset(original)
    ref=[str(comp.get_bone_name(i)) for i in range(comp.get_num_bones())]
    a.destroy_actor(preview)
    assert bones==ref,(bones,ref)
    summary=dict(asset=coat.get_path_name(),skeleton=coat.skeleton.get_path_name(),slots=slots,bones=bones,hash=signature)
    record.write_text(json.dumps(summary,indent=2))
    u.log('BIAN COAT '+str(summary))
    return coat
if __name__=='__main__':fitting()
