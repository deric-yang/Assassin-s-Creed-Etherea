"""A thin current at the ember, widening into strands in a crosswind."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from surface_lib import Graph,u

g=Graph('Sandalwood',two=True,fx=True)
for key,value in [('blend_mode',u.BlendMode.BLEND_TRANSLUCENT),
                  ('shading_model',u.MaterialShadingModel.MSM_UNLIT),
                  ('disable_depth_test',False),('enable_responsive_aa',True),
                  ('output_translucent_velocity',True)]:
    g.m.set_editor_property(key,value)
inputs=dict(T=g.get('Time'),S=g.get('TextureCoordinate'))
g.result('WORLD_POSITION_OFFSET',3,"""
float h=S.y;
float p=S.x*.0412;
float v=T*1.28-h*8.7+p;
float k=h*h;
return float3((29.+22.*cos(.47*T))*k+h*(sin(v)*13.+cos(v*2.2)*2.4),11.*sin(v*1.32)*h+cos(v*2.87)*h*3.,0.);
""",'Crosswind',**inputs)
g.result('OPACITY',1,"""
float d=2.*frac(S.x)-1.;
float h=S.y;
float t=T*.67-h*5.23+floor(S.x);
float w=.38+h*.34;
float n=.08+.28*h;
float a=exp(-pow(abs(d+n*sin(t*3.4))/w,2.));
float b=exp(-pow(abs(d-n*cos(t*2.1))/(.31*w),2.));
float mist=(a*.29+b*.23)*(.63+.27*sin(t)+.1*cos(t*2.71));
return saturate(mist*(1.-smoothstep(.26,1.,h))*smoothstep(.0,.08,h)*(1.-smoothstep(.69,1.,abs(d))));
""",'Parting strands',**inputs)
g.result('EMISSIVE_COLOR',3,'return float3(.48,.532,.54)*(.93+.22*S.y);','Pale smoke',S=inputs['S'])
g.finish()
