"""Unreal 5.8. Import the standalone runner bind and the motion banks.
The previous meshes and clip packages remain intact for comparison.
"""
import unreal as u
from pathlib import Path
import hashlib,json
ROOT=Path(__file__).resolve().parents[1]
SOURCE=ROOT/'SourceAssets/Characters'
E=u.EditorAssetLibrary
M=u.InterchangeManager.get_interchange_manager_scripted()
ARGS=u.SystemLibrary.get_command_line()
def load(path):
    if not E.does_asset_exist(path):raise ValueError('Missing '+path)
    return u.load_asset(path)
def pull(src,dest,asset=None,skeleton=None,anims=False):
    pipe=u.InterchangeGenericAssetsPipeline()
    pipe.set_editor_property('import_offset_uniform_scale',1.)
    if asset:pipe.set_editor_property('asset_name',asset)
    pipe.animation_pipeline.set_editor_property('import_animations',anims)
    common=pipe.common_skeletal_meshes_and_animations_properties
    if skeleton:common.set_editor_property('skeleton',skeleton)
    if anims:
        common.set_editor_property('import_only_animations',True)
        pipe.animation_pipeline.set_editor_property('custom_bone_animation_sample_rate',60)
    else:
        pipe.mesh_pipeline.set_editor_property('import_static_meshes',False)
        pipe.mesh_pipeline.set_editor_property('import_skeletal_meshes',True)
        pipe.mesh_pipeline.set_editor_property('import_morph_targets',True)
    pipe.material_pipeline.set_editor_property('import_materials',False)
    pipe.material_pipeline.texture_pipeline.set_editor_property('import_textures',False)
    params=u.ImportAssetParameters()
    params.is_automated=True;params.replace_existing=True
    params.override_pipelines=[u.SoftObjectPath(pipe.get_path_name())]
    data=u.InterchangeManager.create_source_data(str(src))
    if not M.import_asset(dest,data,params):raise ValueError('Cannot import '+str(src))
    u.EditorLoadingAndSavingUtils.save_dirty_packages(True,True)
def read(source):
    d=json.loads(source.read_text())
    assert 'sha256' in d,source
    return d
def changed(record,d,src,paths):
    assert hashlib.sha256(src.read_bytes()).hexdigest()==d['sha256'],src
    return '-ForceFlow' in ARGS or not record.exists() or read(record)['sha256']!=d['sha256'] or any(not E.does_asset_exist(f) for f in paths)
def body(folder,source,receipt):
    base=load(folder+'/SK_FerryRunner')
    name='SK_Wanderer'
    asset=folder+'/Flow/'+name
    d=read(source/'body.json')
    src=source/'Wanderer.glb'
    if changed(receipt,d,src,[asset]):
        pull(src,folder+'/Flow',name,load(asset).skeleton if E.does_asset_exist(asset) else None)
    result=load(asset)
    assert result.skeleton and result.skeleton!=base.skeleton
    morphs=[t.get_name() for t in result.get_editor_property('morph_targets')]
    assert sorted(morphs)==sorted(d['targets']),(morphs,d['targets'])
    result.set_editor_property('materials',base.get_editor_property('materials'))
    E.save_loaded_asset(result,False)
    receipt.write_text(json.dumps(dict(sha256=d['sha256'],asset=asset,skeleton=result.skeleton.get_path_name(),morphs=morphs),indent=2))
    return result
def install(name,rev='Flow'):
    folder='/Game/River/People/'+name
    src=SOURCE/name/'Prepared'/rev
    out=ROOT/'QA'/name/rev
    out.mkdir(exist_ok=True,parents=True)
    receipt=out/'import.json'
    d=read(src/'motion.json')
    mesh=body(folder,src,out/'body.json') if name=='FerryRunner' else load(folder+'/SK_'+name)
    dest=folder+'/Flow/Moves'
    f=src/(name+'.glb')
    paths={k:dest+'/'+name+k for k in d['animations']}
    if changed(receipt,d,f,paths.values()):
        pull(f,dest,None,mesh.skeleton,True)
    clips={}
    for k,path in paths.items():
        obj=load(path)
        assert obj.get_editor_property('skeleton')==mesh.skeleton
        expect=d['animations'][k]
        length=obj.get_play_length()
        assert abs(expect['seconds']-length)<.0045,(path,length,expect['seconds'])
        props=dict(seconds=round(length,6))
        if hasattr(obj,'get_number_of_sampled_keys'):
            props['keys']=int(obj.get_number_of_sampled_keys())
            assert props['keys']==expect['frames'],(path,props['keys'],expect['frames'])
        if hasattr(obj,'get_sampling_frame_rate'):
            props['sample_hz']=str(obj.get_sampling_frame_rate())
        clips[k]=props
    u.log('BIAN_FLOW '+name+' '+str(len(clips))+' '+str(next(iter(clips.values()))))
    receipt.write_text(json.dumps(dict(sha256=d['sha256'],source=f.relative_to(ROOT).as_posix(),skeleton=mesh.skeleton.get_path_name(),clips=clips),indent=2))
if __name__=='__main__':
    cast=['FerryRunner'] if '-CourierOnly' in ARGS else list(json.loads((ROOT/'Design/flow.json').read_text()))
    for name in cast:install(name)
    u.log('BIAN_FLOW actors '+str(len(cast)))
