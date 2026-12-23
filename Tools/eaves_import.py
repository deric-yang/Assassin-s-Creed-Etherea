"""Unreal Interchange imports the review GLBs, then the corrected 60 Hz bank."""
from pathlib import Path
import unreal as u
import json,hashlib,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'Tools'))
import people, flow_import
E=u.EditorAssetLibrary
def shrine(key,source):
    folder='/Game/River/Shrine/'+key
    name='SM_'+key
    if not E.does_asset_exist(folder+'/'+name):
        pipe=u.InterchangeGenericAssetsPipeline()
        pipe.set_editor_property('asset_name',name)
        pipe.animation_pipeline.set_editor_property('import_animations',False)
        pipe.mesh_pipeline.set_editor_property('import_skeletal_meshes',False)
        pipe.mesh_pipeline.set_editor_property('import_static_meshes',True)
        params=u.ImportAssetParameters()
        params.is_automated=True
        params.override_pipelines=[u.SoftObjectPath(pipe.get_path_name())]
        data=u.InterchangeManager.create_source_data(str(source))
        if not people.manager.import_asset(folder,data,params):raise ValueError(key)
    mesh=people.load(folder+'/'+name)
    assert mesh.get_material(0) and mesh.get_bounds().box_extent.z>48.
    u.log('BIAN_EAVES '+key+' '+str(mesh.get_bounds().box_extent))
    for path in E.list_assets(folder,True,False):
        obj=people.load(path.split('.')[0])
        if isinstance(obj,u.Texture2D):obj.set_editor_property('max_texture_size',2048)
        if isinstance(obj,u.Material):obj.set_editor_property('used_with_nanite',True)
        E.save_loaded_asset(obj)
def install():
    cast=json.loads((ROOT/'Design/eaves_people.json').read_text())
    only=next((arg.partition('=')[2] for arg in u.SystemLibrary.get_command_line().split() if arg.startswith('-ShrineOnly=')),None)
    if only:
        assert only in cast and 'actions' not in cast[only],only
        cast={only:cast[only]}
    for key,info in cast.items():
        for job,item in info['jobs'].items():
            if 'sha256' in item:
                path=people.ASSETS/key/(job+'.glb')
                assert hashlib.sha256(path.read_bytes()).hexdigest()==item['sha256']
        if 'actions' in info:
            people.import_one(key,body_only=True)
            flow_import.install(key)
            for path in E.list_assets('/Game/River/People/'+key,True,False):
                obj=people.load(path.split('.')[0])
                if isinstance(obj,u.Texture2D):
                    obj.set_editor_property('max_texture_size',2048)
                    E.save_loaded_asset(obj)
        else:shrine(key,people.ASSETS/key/'model.glb')
    u.EditorLoadingAndSavingUtils.save_dirty_packages(True,True)
if __name__=='__main__':install()
