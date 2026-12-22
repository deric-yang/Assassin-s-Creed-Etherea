"""Two-pass Unreal Interchange import of character skins and matching baked motions."""
import json,sys
from pathlib import Path
import unreal as u
ROOT=Path(__file__).resolve().parents[1]
ASSETS=ROOT/'SourceAssets/Characters'
E=u.EditorAssetLibrary
manager=u.InterchangeManager.get_interchange_manager_scripted()
def load(p):
    if not E.does_asset_exist(p):raise ValueError('Missing '+p)
    return u.load_asset(p)
def import_one(name,rev='r01',extra=False,body_only=False):
    folder='/Game/River/People/'+name
    src=ASSETS/name/'Prepared'/rev/(name+'.glb')
    report=json.loads((src.parent/'motion.json').read_text())
    previous=ROOT/'QA'/name/rev/'import.json'
    refresh=extra and len(report['animations'])==1 and (not previous.exists() or json.loads(previous.read_text()).get('sha256')!=report['sha256'] or '-RefreshMoves' in u.SystemLibrary.get_command_line())
    def request(anims):
        pipe=u.InterchangeGenericAssetsPipeline()
        pipe.set_editor_property('import_offset_uniform_scale',1.0)
        pipe.animation_pipeline.set_editor_property('import_animations',anims)
        if anims:
            mesh=load(folder+'/SK_'+name)
            common=pipe.common_skeletal_meshes_and_animations_properties
            common.set_editor_property('skeleton',mesh.skeleton)
            common.set_editor_property('import_only_animations',True)
            if extra and len(report['animations'])==1:
                pipe.set_editor_property('asset_name',name+next(iter(report['animations'])))
        else:
            pipe.set_editor_property('asset_name','SK_'+name)
            pipe.mesh_pipeline.set_editor_property('import_static_meshes',False)
            pipe.mesh_pipeline.set_editor_property('import_skeletal_meshes',True)
        params=u.ImportAssetParameters()
        params.is_automated=True;params.replace_existing=refresh
        params.override_pipelines=[u.SoftObjectPath(pipe.get_path_name())]
        data=u.InterchangeManager.create_source_data(str(src))
        ok=manager.import_asset(folder+('/Moves' if anims else ''),data,params)
        if not ok:raise ValueError('Interchange import '+name)
        u.EditorLoadingAndSavingUtils.save_dirty_packages(True,True)
    if extra:
        mesh=load(folder+'/SK_'+name)
        needed={k:folder+'/Moves/'+name+k for k in report['animations']}
        plain=folder+'/Moves/'+name
        if len(needed)==1 and not E.does_asset_exist(next(iter(needed.values()))) and E.does_asset_exist(plain):
            seq=load(plain)
            assert isinstance(seq,u.AnimSequence) and seq.get_editor_property('skeleton')==mesh.skeleton
            assert abs(seq.get_play_length()-next(iter(report['animations'].values()))['seconds'])<.05
            assert E.rename_asset(plain,next(iter(needed.values())))
        if refresh or not all(E.does_asset_exist(v) for v in needed.values()):request(True)
        if len(needed)==1 and not E.does_asset_exist(next(iter(needed.values()))) and E.does_asset_exist(plain):
            assert E.rename_asset(plain,next(iter(needed.values())))
        details={}
        for key,clip in needed.items():
            obj=load(clip)
            assert isinstance(obj,u.AnimSequence) and obj.get_editor_property('skeleton')==mesh.skeleton
            assert abs(obj.get_play_length()-report['animations'][key]['seconds'])<.05
            details[key]=round(obj.get_play_length(),5)
        out=dict(asset=mesh.get_path_name(),source=src.relative_to(ROOT).as_posix(),sha256=report['sha256'],clips=details)
        dest=ROOT/'QA'/name/rev
        dest.mkdir(exist_ok=True,parents=True)
        (dest/'import.json').write_text(json.dumps(out,indent=2))
        u.log('BIAN_ADDITIONAL '+str(out))
        return
    if not E.does_asset_exist(folder+'/SK_'+name):request(False)
    mesh=load(folder+'/SK_'+name)
    if not body_only and (not E.does_directory_exist(folder+'/Moves') or not E.list_assets(folder+'/Moves',True,False)):request(True)
    details={}
    if name in ('Chestnut','Miller'):
        clips=[o.split('.')[0] for o in E.list_assets(folder+'/Moves',True,False)
               if isinstance(load(o.split('.')[0]),u.AnimSequence)]
        target=folder+'/Moves/'+name+'Walk'
        if len(clips)==1 and clips[0]!=target:
            assert E.rename_asset(clips[0],target)
    mats=[]
    for slot in mesh.materials:
        m=slot.material_interface
        if not m:raise ValueError('No material in '+name)
        mats.append(m.get_path_name())
        while isinstance(m,u.MaterialInstance):m=m.parent
        if m.get_path_name().startswith('/Game/'):
            m.set_editor_property('used_with_skeletal_mesh',True)
            u.MaterialEditingLibrary.recompile_material(m)
            E.save_loaded_asset(m,False)
    for path in E.list_assets(folder,True,False):
        o=load(path.split('.')[0])
        if isinstance(o,u.AnimSequence):
            assert o.get_editor_property('skeleton')==mesh.skeleton
            details[o.get_name()]=round(o.get_play_length(),4)
        if isinstance(o,u.Texture2D):
            o.set_editor_property('max_texture_size',2048 if name=='FerryRunner' else 1024)
        E.save_loaded_asset(o)
    actor=u.get_editor_subsystem(u.EditorActorSubsystem).spawn_actor_from_class(u.SkeletalMeshActor,u.Vector())
    c=actor.skeletal_mesh_component;c.set_skeletal_mesh_asset(mesh)
    bones={str(c.get_bone_name(i)):str(c.get_socket_transform(c.get_bone_name(i),u.RelativeTransformSpace.RTS_COMPONENT).translation) for i in range(c.get_num_bones())}
    u.get_editor_subsystem(u.EditorActorSubsystem).destroy_actor(actor)
    out=dict(asset=mesh.get_path_name(),source=src.relative_to(ROOT).as_posix(),sha256=report['sha256'],bounds=str(mesh.get_bounds().box_extent),bones=bones,clips=details,materials=mats)
    (ROOT/'QA'/name).mkdir(exist_ok=True,parents=True)
    (ROOT/'QA'/name/'import.json').write_text(json.dumps(out,indent=2))
    u.log('BIAN_SKIN '+str(out))
    assert body_only or all(name+k in details for k in report['animations']),(details,report['animations'].keys())
    u.EditorLoadingAndSavingUtils.save_dirty_packages(True,True)
if __name__=='__main__':
    inputfile=ROOT/'Design/import_people.json'
    for name,rev in json.loads(inputfile.read_text()).items():
        if '-Additional' in u.SystemLibrary.get_command_line():break
        if '-DraughtOnly' in u.SystemLibrary.get_command_line() and name not in ('Chestnut','Miller'):continue
        import_one(name,rev)
    if '-DraughtOnly' not in u.SystemLibrary.get_command_line():
        for dataset in ['extra_moves','tea_moves','scull_moves','ridge_moves','string_moves','sluice_moves','mill_moves',
                        'audience_moves','performance_moves','cuju_moves','landing_moves','lamp_moves','watch_moves','lantern_moves','grain_moves','halcyon_moves']:
            spec=ROOT/'Design'/(dataset+'.json')
            if not spec.exists():continue
            for name,rev in json.loads(spec.read_text()).items():
                for take in (rev if type(rev)==list else [rev]):
                    import_one(name,take,True)
