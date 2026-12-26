"""Import the original painted handscroll at 1:1. Keep navigation in game space."""
import hashlib
from pathlib import Path
import unreal as u
root = Path(__file__).resolve().parents[1]
T = u.AssetToolsHelpers.get_asset_tools()
E = u.EditorAssetLibrary
folder = '/Game/River/Scroll'
def load(stem, src, folder=folder):
    key = folder + '/' + stem
    signature = hashlib.sha256(src.read_bytes()).hexdigest()
    if not E.does_directory_exist(folder):
        E.make_directory(folder)
    t = u.load_asset(key) if E.does_asset_exist(key) else None
    if not t or E.get_metadata_tag(t, 'Bian.Pigment') != signature:
        job = u.AssetImportTask()
        job.filename = str(src)
        job.destination_path = folder
        job.destination_name = stem
        job.automated = True
        job.save = False
        job.replace_existing = True
        job.replace_existing_settings = True
        T.import_asset_tasks([job])
        t = u.load_asset(key)
        assert t, job.imported_object_paths
    for k,v in dict(srgb=True, compression_settings=u.TextureCompressionSettings.TC_EDITOR_ICON,
                    lod_group=u.TextureGroup.TEXTUREGROUP_UI, never_stream=True,
                    mip_gen_settings=u.TextureMipGenSettings.TMGS_NO_MIPMAPS,
                    address_x=u.TextureAddress.TA_CLAMP, address_y=u.TextureAddress.TA_CLAMP).items():
        t.set_editor_property(k,v)
    E.set_metadata_tag(t,'Bian.Pigment',signature)
    assert E.save_loaded_asset(t,False)
    w,h = t.blueprint_get_size_x(), t.blueprint_get_size_y()
    u.log(f'BIAN SCROLL {key} {w} x {h} {signature}')
    return w,h
def locations():
    # Validate against the exact grid used by the cooked HUD. Adding a row
    # for a new place must not require changing two different importers.
    import re
    ink=(root/'Source/Bianjing/RiverInk.inl').read_text('utf-8')
    m=re.search(r'InkColumns=(\d+),InkRows=(\d+)',ink)
    assert m,'Run Tools/ink_names.py to build the glyph grid'
    expected=tuple(int(n)*288 for n in m.groups())
    actual=load('T_Locations',root/'SourceAssets/Handscroll/Locations.png')
    assert actual==expected,(actual,expected)

def atlas():
    assert load('T_Bian',root/'SourceAssets'/'Handscroll'/'Bian.png') == (1672,941)
    locations()

def wayfare():
    import json
    src=root/'Design'/'Wayfare'
    manifest=json.loads((src/'Process.json').read_text('utf-8'))
    assert set(manifest['art'])=={'Bridge','Halls','Hills','Hollow','Crest'}
    for desc in manifest['art'].values():
        img=src/desc['file']
        assert hashlib.sha256(img.read_bytes()).hexdigest()==desc['sha256']
        size=load(img.stem,img,'/Game/River/Wayfare')
        assert size==(desc['width'],desc['height'])

if __name__=='__main__':
    if 'Wayfare' in u.SystemLibrary.get_command_line():
        wayfare()
    elif 'OnlyInk' in u.SystemLibrary.get_command_line():
        locations()
    else:
        atlas()
