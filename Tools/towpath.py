"""Rebuild just the dressed foundations, keeping buildings untouched."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import unreal as u
import river_fields
import spring
river_fields.prepare('T_Loam',True)
river_fields.prepare('T_LaneWidth',True)
from precinct_floor import mountains
mountains()
spring.paving()
from surface_lib import Graph,BASE
g=Graph('Sole',two=True,fx=True)
g.m.set_editor_property('blend_mode',u.BlendMode.BLEND_TRANSLUCENT)
g.m.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT)
p=g.custom(3,"""
float2 q=UV*2.-1.;
float2 s=q*float2(.096,.064)+Life.y*float2(.714,.931);
float4 grain=Texture2DSample(Scuffs,ScuffsSampler,s);
float a=length(float2((q.x+.458)*2.93,q.y*2.31));
float b=length(float2((q.x-.319)*2.127,(q.y+.051)*1.846));
float c=length(float2(q.x*1.65,(q.y-.093)*3.695));
float shape=min(min(a,b),c)+.23*(grain.b-.52)+.16*(grain.r-.53);
float broken=smoothstep(.037,.728,grain.r+.313*grain.g+.12);
float press=1.-smoothstep(.654,1.074,shape);
float lip=smoothstep(.878,.997,shape)*(1.-smoothstep(.994,1.263,shape));
float sole=1.-.224*smoothstep(.831,.99,cos(43.68*q.x+3.09*abs(q.y)))*smoothstep(-.19,.31,q.x);
return float3((.576*press*sole+.296*lip)*broken*Life.x,lip,grain.g);
""",'Washed edges and rope-wound cloth soles',UV=g.get('TextureCoordinate'),Life=g.make('TextureCoordinate',coordinate_index=1),
        Scuffs=g.tex('/Game/River/People/NightHeron/T_Scour','MASKS'))
g.result('EMISSIVE_COLOR',3,'return lerp(float3(.0124,.0078,.0041),float3(.078,.05,.031),Print.y)*(.568+Print.z*.531);','Silt pressed into grit',Print=p)
g.result('OPACITY',1,'return Print.x;','Rain softens the heel',Print=p)
g.finish()
u.EditorLoadingAndSavingUtils.save_dirty_packages(True,True)
