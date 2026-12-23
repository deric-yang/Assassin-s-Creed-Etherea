"""Sunlit brass and silk stretched over frames in the four stairwells."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from surface_lib import Graph


def make():
    g=Graph('RisingLantern', two=False, fx=True)
    pat=g.tex('/Game/River/People/NightHeron/T_Scour','MASKS')
    weave=g.make('TextureCoordinate', coordinate_index=1)
    attr=g.get('TextureCoordinate')
    paint=g.get('VertexColor')
    gain=g.make('ScalarParameter',parameter_name='Glow',default_value=.42,
                use_custom_primitive_data=True,primitive_data_index=0)
    tex=g.custom(4,"""
float4 s=Texture2DSample(Cut,CutSampler,Silk*.531);
float4 t=Texture2DSample(Cut,CutSampler,Silk*.164+float2(.371,.73));
float fray=smoothstep(.49,.93,s.g*.59+s.a*.22+t.b*.32);
float facing=.72+.28*s.r+.201*s.g+.071*t.b;
return float4(Tint.rgb*facing+fray*(.024+Tint.rgb*.154),s.r-.5);
""",'Dye and thin spots',Tint=paint,Cut=pat,Silk=weave)
    g.result('BASE_COLOR',3,'return Colour.rgb;','Pigments',Colour=tex)
    # The sign separates paper from metal within a single mesh section.
    g.result('METALLIC',1,'return saturate(P.x);','Gilt',P=attr)
    g.result('ROUGHNESS',1,'return saturate(P.y+Colour.w*.19);','Wear',P=attr,Colour=tex)
    g.output('SPECULAR',.43)
    g.result('EMISSIVE_COLOR',3,"""
float rim=pow(1.-saturate(abs(dot(N,V))),2.4);
float tissue=max(0.,-P.x)*Glow*(1.07-rim*.67);
return Colour.rgb*(tissue+(.16+.06*rim)*pow(saturate(P.x),3.));
""",'Transmitted light',P=attr,Colour=tex,N=g.get('PixelNormalWS'),V=g.make('CameraVectorWS'),Glow=gain)
    g.finish()


if __name__=='__main__':
    make()
