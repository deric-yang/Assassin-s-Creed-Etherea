"""Reimport the linear rain height field as a nonstreamed, point-sampled texture."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from surface_lib import *
FROM=ROOT/'Design/T_RainCover.png'
COVER=BASE+'/Textures/T_RainCover'
def prepare(high=False):
    FROM=ROOT/'Design'/('T_HighCover.png' if high else 'T_RainCover.png')
    COVER=BASE+'/Textures/'+FROM.stem
    receipt=json.loads((ROOT/'QA'/('highcover.json' if high else 'shelter.json')).read_text())
    h=hashlib.sha256(FROM.read_bytes()).hexdigest()
    assert receipt['passAll'] and h==receipt['sha256']
    texture=u.load_asset(COVER) if E.does_asset_exist(COVER) else None
    if not texture or E.get_metadata_tag(texture,'Bian.Fingerprint')!=h:
        task=u.AssetImportTask()
        task.filename=str(FROM)
        task.destination_path=BASE+'/Textures'
        task.destination_name=FROM.stem
        task.automated=True
        task.save=True
        task.replace_existing=True
        task.replace_existing_settings=True
        T.import_asset_tasks([task])
        texture=u.load_asset(COVER)
    assert texture
    attrs=dict(srgb=False,compression_settings=u.TextureCompressionSettings.TC_GRAYSCALE,
               mip_gen_settings=u.TextureMipGenSettings.TMGS_NO_MIPMAPS,never_stream=True,
               filter=u.TextureFilter.TF_NEAREST,address_x=u.TextureAddress.TA_CLAMP,address_y=u.TextureAddress.TA_CLAMP)
    for k,v in attrs.items():texture.set_editor_property(k,v)
    E.set_metadata_tag(texture,'Bian.Fingerprint',h)
    E.save_loaded_asset(texture,False)
    sizes=[texture.blueprint_get_size_x(),texture.blueprint_get_size_y()]
    assert sizes==[receipt['size']]*2,sizes
    u.log('BIAN rain mask '+str(sizes)+' '+h+' '+str(texture.get_editor_property('compression_settings')))
def tex(g,high=False):
    names=[x for x in dir(u.MaterialSamplerType) if x.replace('_','')=='SAMPLERTYPELINEARGRAYSCALE']
    assert names,dir(u.MaterialSamplerType)
    return g.tex(BASE+'/Textures/T_HighCover' if high else COVER,names[0][len('SAMPLERTYPE_'):])
if 'rain_cover.py' in u.SystemLibrary.get_command_line():prepare()
