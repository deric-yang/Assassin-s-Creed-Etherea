"""Bronze, steel and painted wood share a batched part-colour material."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from surface_lib import *
def make():
    g=Graph('Handwork',two=False,fx=True)
    # Local texture coordinates baked on the part. No crawling world-space scratches.
    uv=g.make('TextureCoordinate',coordinate_index=1)
    dust=g.tex('/Game/River/People/NightHeron/T_Scour','MASKS')
    score=g.custom(4,"""
float4 s=Texture2DSample(Pattern,PatternSampler,Detail);
float4 h=Texture2DSample(Pattern,PatternSampler,Detail*.413+float2(.372,.612));
float3 tint=C.rgb;
float metal=saturate(Param.x);
float abrasion=smoothstep(.46,.93,s.b*.6+s.a*.28+h.r*.27);
float bloom=.62+.31*s.r+.17*s.g+.15*h.r+.09*s.a;
float3 rubbed=lerp(tint*1.1+float3(.008,.005,.002),tint*1.42+.126,metal);
return float4(tint*bloom+abrasion*rubbed*lerp(.373,.19,metal),saturate(Param.y+(s.r-.5)*.24-abrasion*.13));
""",'Age on worked surfaces',Param=g.get('TextureCoordinate'),Detail=uv,Pattern=dust,C=g.get('VertexColor'))
    g.result('BASE_COLOR',3,'return Paint.rgb;','Paint',Paint=score)
    g.result('METALLIC',1,'return saturate(Param.x);','Metal',Param=g.get('TextureCoordinate'))
    g.result('ROUGHNESS',1,'return Paint.w;','Worked edge',Paint=score)
    g.output('SPECULAR',.48)
    g.result('EMISSIVE_COLOR',3,'return Tint.rgb * pow(saturate(Param.x),4.) * (.12+.03*pow(1.-abs(dot(N,V)),3.));',
        'Cool light on the bevel',Tint=g.get('VertexColor'),Param=g.get('TextureCoordinate'),N=g.get('PixelNormalWS'),V=g.make('CameraVectorWS'))
    g.finish()
    g=Graph('EdgeWind',two=True,fx=True)
    g.m.set_editor_property('blend_mode',u.BlendMode.BLEND_ADDITIVE)
    g.m.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT)
    hue=g.get('VertexColor')
    g.result('EMISSIVE_COLOR',3,'return Tint.rgb * 1.8;','Blade glint',Tint=hue)
    g.result('OPACITY',1,"""
float p=saturate(Age.x);
float w=saturate(Age.y);
float v=smoothstep(.0,.62,w)*smoothstep(1.,.944,w);
float t=(1.-p)*(1.-p);
return t*(.16*v+.496*pow(v,7.)*smoothstep(.813,.964,w)+.51*smoothstep(.81,.997,w));
""",'Contrail',Age=g.get('TextureCoordinate'))
    g.finish()
if __name__=='__main__':make()
