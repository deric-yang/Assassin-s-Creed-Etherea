"""Two sided, veined cover at the feet of bamboo and shop fronts."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from surface_lib import *
g=Graph('Wayside',two=True,fx=True)
g.m.set_editor_property('shading_model',next(getattr(u.MaterialShadingModel,x) for x in dir(u.MaterialShadingModel) if x.replace('_','')=='MSMTWOSIDEDFOLIAGE'))
tone=g.custom(3,"""
float2 q=UV;
float4 s=Texture2DSample(Pattern,PatternSampler,Detail*3.1);
float vein=pow(saturate(1.-abs(q.x)*2.),5.);
float ribs=pow(abs(sin(q.y*43.-abs(q.x)*5.)),13.);
float edge=smoothstep(.86,1.,abs(q.x));
return C.rgb*(.79+.23*s.a+.27*s.g+.24*edge+.22*vein+.088*ribs)*lerp(.75,1.23,q.y);
""",'Leaf skeleton',Detail=g.make('TextureCoordinate',coordinate_index=1),UV=g.get('TextureCoordinate'),Pattern=g.tex('/Game/River/People/NightHeron/T_Scour','MASKS'),C=g.get('VertexColor'))
g.output('BASE_COLOR',tone)
g.result('SUBSURFACE_COLOR',3,'return Tint*float3(.77,.88,.52);','Backlight',Tint=tone)
g.result('EMISSIVE_COLOR',3,'return Tint*.17;','Sky fill',Tint=tone)
g.output('ROUGHNESS',.57)
g.output('SPECULAR',.24)
g.result('WORLD_POSITION_OFFSET',3,"""
float wave=sin(Pos.x*.019+Pos.y*.008+Time*2.)+.38*sin(Pos.x*.057+Time*5.3);
return float3(.84,.36,-.17)*saturate(UV.y*UV.y)*wave;
""",'Flutters',Time=g.get('Time'),UV=g.get('TextureCoordinate'),Pos=g.get('WorldPosition'))
g.finish()
