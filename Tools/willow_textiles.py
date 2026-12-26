"""Extract and share Tripo maps. Bound the mip budget in UE."""
import hashlib,json,struct,unreal as u
import mien_import as mien
E=u.EditorAssetLibrary

def extract(src,stock,home):
    raw=src.read_bytes()
    assert hashlib.sha256(raw).hexdigest()==stock['fitted']['sha256']
    n=struct.unpack_from('<I',raw,12)[0]
    doc=json.loads(raw[20:n+20])
    assert len(doc['images'])==3
    target=src.parent/'Pigments'
    target.mkdir(exist_ok=True,parents=True)
    maps=[]
    for i,image in enumerate(doc['images']):
        view=doc['bufferViews'][image['bufferView']]
        start=28+n+view.get('byteOffset',0)
        data=raw[start:start+view['byteLength']]
        suffix={'image/png':'.png','image/jpeg':'.jpg'}[image['mimeType']]
        assert data.startswith(b'\x89PNG' if suffix=='.png' else b'\xff\xd8\xff')
        key=stock['source']+'Surface'+str(i)
        f=target/(key+suffix)
        if not f.exists():f.write_bytes(data)
        assert f.read_bytes()==data
        addr=home+'/'+key
        if not E.does_asset_exist(addr):
            job=u.AssetImportTask()
            job.set_editor_property('automated',True)
            job.set_editor_property('filename',str(f))
            job.set_editor_property('destination_path',home)
            job.set_editor_property('save',True)
            u.AssetToolsHelpers.get_asset_tools().import_asset_tasks([job])
        tex=mien.load(addr)
        fmt=(u.TextureCompressionSettings.TC_NORMALMAP,u.TextureCompressionSettings.TC_DEFAULT,
             u.TextureCompressionSettings.TC_MASKS)[i]
        tex.set_editor_property('compression_settings',fmt)
        tex.set_editor_property('srgb',i==1)
        if i==0:tex.set_editor_property('flip_green_channel',True)
        tex.set_editor_property('max_texture_size',2048 if i==1 else 1024)
        assert E.save_loaded_asset(tex,False)
        maps.append(addr)
    return maps
