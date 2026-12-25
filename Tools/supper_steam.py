"""Low, untinted water vapour. S.y is height, floor(S.x) staggers the columns."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from surface_lib import Graph,u

g=Graph('SoupHeat',two=True,fx=True)
for key,value in [('blend_mode',u.BlendMode.BLEND_TRANSLUCENT),
                  ('shading_model',u.MaterialShadingModel.MSM_UNLIT),
                  ('disable_depth_test',False),('enable_responsive_aa',True)]:
    g.m.set_editor_property(key,value)
pin=dict(T=g.get('Time'),S=g.get('TextureCoordinate'))
g.result('OPACITY',1,"""
float h=saturate(S.y);
float x=2.*frac(S.x)-1.;
float f=T*2.27-9.*h+3.833*floor(S.x);
float d=.16*sin(f)+.13*cos(f*1.41+h)+.16*h;
float width=.19+.27*h;
float b=(x-d)/width;
float c=(x+.7*d)/(.56*width);
float veil=.148*exp(-b*b)+.089*exp(-c*c);
return veil*smoothstep(.0,.1,h)*(1.-smoothstep(.13,.96,h))*(1.-smoothstep(.65,1.,abs(x)))*(.72+.28*cos(f*1.21));
""","Thin moving curtains",**pin)
g.result('EMISSIVE_COLOR',3,'return float3(.687,.634,.527);','Warm light')
g.finish()
