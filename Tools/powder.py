"""Local dust and soft spray. Texture coordinate 1 carries life and density."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from surface_lib import *
g=Graph('Suspended',two=True,fx=True)
g.m.set_editor_property('blend_mode',u.BlendMode.BLEND_TRANSLUCENT)
g.m.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT)
g.result('EMISSIVE_COLOR',3,'return Tint.rgb * 1.13;','Light in fine grains',Tint=g.get('VertexColor'))
g.result('OPACITY',1,"""
float2 p=(UV-.5)*2.;
float f=1.-dot(p,p);
float2 uv=UV*.247+float2(Life.y*.064,Life.y*.139);
float4 d=Texture2DSample(Grain,GrainSampler,uv);
float n=saturate(d.r*.77+d.g*.47+d.a*.29);
return smoothstep(.0,.79,f+n*.42-.31)*saturate(f)*Life.x*(.39+.74*n);
""",'Powder',UV=g.get('TextureCoordinate'),Life=g.make('TextureCoordinate',coordinate_index=1),Grain=g.tex('/Game/River/People/NightHeron/T_Scour','MASKS'))
g.finish()
