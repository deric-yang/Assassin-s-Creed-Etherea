"""Fitted river clothes, guard plates and sword on the travelling skeleton."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from surface_lib import *
garb=ROOT/'SourceAssets/Characters/FerryRunner/Windward'
folder='/Game/River/People/FerryRunner'
attire=folder+'/Post'
def fitting():
    original=u.load_asset(folder+'/Flow/SK_Wanderer')
    package=attire+'/SK_Windward'
    path=garb/'Windward.glb'
    signature=hashlib.sha256(path.read_bytes()).hexdigest()
    assert signature==json.loads((garb/'Windward.json').read_text())['hash']
    record=ROOT/'QA/WindwardMesh.json'
    prev=json.loads(record.read_text()) if record.exists() else {}
    fresh='-FreshLivery' in u.SystemLibrary.get_command_line()
    if fresh or prev.get('hash')!=signature or not E.does_asset_exist(package):
        pipe=u.InterchangeGenericAssetsPipeline()
        pipe.set_editor_property('asset_name','SK_Windward')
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
def run():
    mesh=fitting()
    mat=u.load_asset(attire+'/M_NightPost')
    assert mat
    slots=list(mesh.get_editor_property("materials"))
    for slot in slots:slot.set_editor_property('material_interface',mat)
    mesh.set_editor_property('materials',slots)
    assert E.save_loaded_asset(mesh,False)
    assigned=[str(s.material_interface.get_path_name()) if s.material_interface is not None else None for s in mesh.materials]
    assert assigned==[mat.get_path_name()]*2,assigned
    u.EditorLoadingAndSavingUtils.save_dirty_packages(True,True)
    u.log('BIAN WINDWARD ATTACHED '+mat.get_path_name())
run()
