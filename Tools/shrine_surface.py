"""Persist the mesh usage before a Win64 cook."""
import unreal as u
e=u.EditorAssetLibrary
keys=e.list_assets('/Game/River/Shrine', True,False)+['/Game/River/Surfaces/M_AmberOil']
for key in keys:
    name=key.split('.')[0]
    if not ('tripo_material' in name or 'AmberOil' in name):continue
    obj=u.load_asset(name)
    if isinstance(obj,u.Material):
        obj.set_editor_property('used_with_nanite',True)
        u.MaterialEditingLibrary.recompile_material(obj)
        assert e.save_loaded_asset(obj,False),name
        u.log('BIAN MATERIAL '+name+' '+str(obj.get_editor_property('used_with_nanite')))
