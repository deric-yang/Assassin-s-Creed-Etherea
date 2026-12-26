"""Import the simulated road and froth masks without gamma or auto colour transforms."""
from surface_lib import *
def prepare(name,linear_gray=False,size=None):
    source=ROOT/'Design'/(name+'.png')
    path=BASE+'/Textures/'+name
    h=hashlib.sha256(source.read_bytes()).hexdigest()
    tex=u.load_asset(path) if E.does_asset_exist(path) else None
    if not tex or E.get_metadata_tag(tex,'Bian.Fingerprint')!=h:
        t=u.AssetImportTask()
        t.filename=str(source)
        t.destination_path=BASE+'/Textures'
        t.destination_name=name
        t.automated=True
        t.save=True
        t.replace_existing=True
        t.replace_existing_settings=True
        T.import_asset_tasks([t])
        tex=u.load_asset(path)
        assert tex,path
    attrs={'srgb':False,'never_stream':True}
    if linear_gray:
        attrs.update(compression_settings=u.TextureCompressionSettings.TC_GRAYSCALE,
            mip_gen_settings=u.TextureMipGenSettings.TMGS_NO_MIPMAPS,filter=u.TextureFilter.TF_BILINEAR,
            address_x=u.TextureAddress.TA_CLAMP,address_y=u.TextureAddress.TA_CLAMP)
    else:
        attrs.update(compression_settings=u.TextureCompressionSettings.TC_MASKS,
            address_x=u.TextureAddress.TA_WRAP,address_y=u.TextureAddress.TA_WRAP)
    for k,v in attrs.items():tex.set_editor_property(k,v)
    E.set_metadata_tag(tex,'Bian.Fingerprint',h)
    E.save_loaded_asset(tex,False)
    assert [tex.blueprint_get_size_x(),tex.blueprint_get_size_y()]==list(size or [2048 if linear_gray else 1024]*2)
    u.log('BIAN '+name+' '+h)
def clay(g):
    kind=next(x for x in dir(u.MaterialSamplerType) if x.replace('_','')=='SAMPLERTYPELINEARGRAYSCALE')
    return g.tex(BASE+'/Textures/T_Loam',kind[len('SAMPLERTYPE_'):])
def road_distance(g):
    kind=next(x for x in dir(u.MaterialSamplerType) if x.replace('_','')=='SAMPLERTYPELINEARGRAYSCALE')
    tex=g.tex(BASE+'/Textures/T_LaneWidth',kind[len('SAMPLERTYPE_'):])
    return g.custom(1,'return 8.*Texture2DSampleLevel(Map,MapSampler,P.xy/float2(38400.,51200.)+.5,0.).r;',
                    'Metres to nearest cart track',Map=tex,P=g.get('WorldPosition'))
def air(g):return g.tex(BASE+'/Textures/T_WaterAir','MASKS')
