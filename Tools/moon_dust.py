"""Soft shafts from the open cliff. No new simulated fog volume."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from surface_lib import *

def dust():
    g=Graph('ShaftLight',two=True,fx=True)
    g.m.set_editor_property('blend_mode',u.BlendMode.BLEND_TRANSLUCENT)
    g.m.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT)
    g.result('EMISSIVE_COLOR',3,'return float3(.584,.693,.626);','Pale jade')
    # World time is shared by all pieces. Rim, foot and grazing cuts fade.
    g.result('OPACITY',1,"""
float s=floor(ST.x);
float f=frac(ST.x);
float v=ST.y;
float e=4.*f*(1.-f);
float core=e*e*smoothstep(.015,.33,v)*(1.-smoothstep(.43,.991,v));
float phase=Now*.163+s*.911;
float veil=.71+.11*sin(phase+f*18.)+.081*sin(phase*.66+f*49.1+v*1.82)+.10*sin(f*7.43+v*2.38-phase);
float facing=abs(dot(N,Eye));
float fade=smoothstep(129.,652.,distance(Cam,P));
return saturate(facing*fade*core*veil*(s<.2?.274:.164));
""",'Thin at the edges',ST=g.get('TextureCoordinate'),Now=g.get('Time'),
        N=g.get('PixelNormalWS'),Eye=g.get('CameraVectorWS'),Cam=g.get('CameraPositionWS'),P=g.get('WorldPosition'))
    g.finish()

dust()
