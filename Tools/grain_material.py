"""Bring in the original loom maps and assign a two-sided wet canvas shader."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from surface_lib import *
folder=ROOT/'SourceAssets/Cloth'
inputs=json.loads((folder/'Swift.json').read_text())['maps']
dirpath=BASE+'/Textures'
paths=[]
for k in ('T_SwiftDye','T_SwiftWeft'):
    path=dirpath+'/'+k
    p=ROOT/inputs[k]['file']
    assert hashlib.sha256(p.read_bytes()).hexdigest()==inputs[k]['sha256']
    t=u.AssetImportTask()
    t.filename=str(p);t.destination_path=dirpath;t.destination_name=k
    t.automated=True;t.save=True;t.replace_existing=True
    T.import_asset_tasks([t])
    im=u.load_asset(path)
    if not im:raise RuntimeError('Missing cloth '+path)
    weave=k.endswith('Weft')
    im.set_editor_property('srgb',not weave)
    im.set_editor_property('compression_settings',u.TextureCompressionSettings.TC_NORMALMAP if weave else u.TextureCompressionSettings.TC_DEFAULT)
    im.set_editor_property('lod_group',u.TextureGroup.TEXTUREGROUP_WORLD_NORMAL_MAP if weave else u.TextureGroup.TEXTUREGROUP_WORLD)
    E.save_loaded_asset(im)
    paths.append(path)
g=Graph('SwiftLoom',two=True)
cloth=g.tex(paths[0],'COLOR',False)
n=g.tex(paths[1],'NORMAL',False)
g.output('BASE_COLOR',cloth)
g.output('NORMAL',n)
g.output('SPECULAR',.293)
g.result('ROUGHNESS',1,'return .42+.29*saturate(C.g);','Dyed fibres',C=cloth)
g.result('EMISSIVE_COLOR',3,'return C*.021;','Transmitted sky',C=cloth)
g.finish()
u.log('BIAN Swift sky cloth bound to the individual pleats')
