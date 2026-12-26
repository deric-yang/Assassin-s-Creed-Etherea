"""Offline textile graph. One mask sampler, two materials across the cast."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from surface_lib import *
asset=BASE+'/Textures/T_HairpinSilk'
source=ROOT/'SourceAssets/Architecture/T_HairpinSilk.png'
if not E.does_asset_exist(asset) or '-SilkReweave' in u.SystemLibrary.get_command_line():
    t=u.AssetImportTask()
    t.filename=str(source);t.destination_path=BASE+'/Textures'
    t.destination_name='T_HairpinSilk';t.replace_existing=True
    t.automated=True;t.save=True
    T.import_asset_tasks([t])
tex=u.load_asset(asset)
tex.set_editor_property('srgb',False)
tex.set_editor_property('compression_settings',u.TextureCompressionSettings.TC_MASKS)
tex.set_editor_property('lod_group',u.TextureGroup.TEXTUREGROUP_CHARACTER)
tex.set_editor_property('never_stream',False)
E.save_loaded_asset(tex)
def make(outer=False):
    g=Graph('SilkVeil' if outer else 'SilkSatin',two=True,fx=True)
    if outer:
        g.m.set_editor_property('blend_mode',u.BlendMode.BLEND_TRANSLUCENT)
        g.m.set_editor_property('translucency_lighting_mode',u.TranslucencyLightingMode.TLM_SURFACE)
    def dye():
        return g.custom(3,"""
float3 ground=Paint.rgb*(.274+Weave.r*Weave.r*1.53);
float3 figure=ground+Weave.b*.21*(sqrt(max(ground*1.69,.001))-ground);
float3 gold=float3(.858,.578,.225)*(.39+.643*Weave.r);
return lerp(figure,gold,saturate(Weave.g*.929));
""",'Flowering scroll',Paint=g.get('VertexColor'),Weave=g.tex(asset,'MASKS',False))
    woven=dye()
    g.output('BASE_COLOR',woven)
    g.result('EMISSIVE_COLOR',3,'return C*.037;','Thread',C=woven)
    if outer:
        g.result('OPACITY',1,'return saturate(.25+Pattern.b*.276+Pattern.g*.54);','Gauze',Pattern=g.tex(asset,'MASKS',False))
    else:
        g.result('ROUGHNESS',1,'return .621-.25*Pattern.g-.119*Pattern.b;','Split silk',Pattern=g.tex(asset,'MASKS',False))
        g.result('METALLIC',1,'return Pattern.g*.52;','Gold thread',Pattern=g.tex(asset,'MASKS',False))
    g.finish()
for outer in [False,True]:make(outer)
