"""Dry and submerged passes share the exact same posed mesh, colours and UVs.
Only show the lower pass behind the actual opaque, displaced canal surface.
"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from flare import Graph,mat,fader,split,ROOT,u
def build():
    dye=(ROOT/'Tools/MarbledCarp.ush').read_text()
    g=Graph('KoiPearl',fx=True)
    face=dict(S=g.get('TextureCoordinate'),Tint=g.get('VertexColor'),Site=g.get('WorldPosition'),Phase=g.get('Time'))
    pig=g.custom(3,dye+'return saturate(coat);','Scalloped scales, lateral line and pied silk',**face)
    g.output('BASE_COLOR',pig)
    g.result('ROUGHNESS',1,'return .187+.086*sin(S.x*79.-S.y*36.)+.045*saturate(S.x);','Overlapping wet scales',S=face['S'])
    g.output('METALLIC',.085)
    g.output('SPECULAR',.694)
    g.result('EMISSIVE_COLOR',3,'return .038*Albedo.rgb;','Warm reflection from the wharf',Albedo=pig)
    g.finish()
    g=mat('KoiDepth')
    g.m.set_editor_property('disable_depth_test',True)
    face=dict(S=g.get('TextureCoordinate'),Tint=g.get('VertexColor'),Site=g.get('WorldPosition'),Phase=g.get('Time'),
              Eye=g.get('CameraPositionWS'),Pixel=g.get('PixelDepth'),Scene=g.get('SceneDepth'),NormalAt=g.get('PixelNormalWS'),
              Lamp=fader(g,'Evening',0.))
    code="""
float3 view=normalize(Eye-Site);
float surface=Eye.z+(Site.z-Eye.z)*(Scene/max(.00001,Pixel));
float layer=surface-Site.z;
if(view.z<.03 || layer<.0001 || abs(surface+185.)>5.1 || layer>71.)return float4(0.,0.,0.,0.);
""" + dye + """
float fView=dot(view,NormalAt);
float haze=exp(-(.014*layer)/max(.381,view.z));
float bend=pow(saturate(.44+.56*ripple),2.);
float light=saturate(.36+.63*dot(NormalAt,normalize(float3(-.37,.21,.811))));
float sheen=pow(saturate(dot(NormalAt,normalize(view+float3(-.46,.23,1.)))),33.)*.144;
float3 reflected=coat*float3(.91,.954,.861)*(light*.86+.076+bend*.185)+float3(.96,.923,.84)*sheen;
reflected*=lerp(float3(.558,.693,.806),float3(.144,.205,.265),Lamp);
float3 weed=lerp(float3(.043,.078,.063),float3(.016,.024,.038),Lamp);
float3 veil=lerp(weed,reflected,haze);
float alpha=smoothstep(.031,.242,view.z)*smoothstep(.0,.345,layer);
alpha*=(.493+.507*haze)*(.81+.18*light)*(1.-smoothstep(29.,57.,layer))*(.87+.13*fView);
return float4(veil,saturate(alpha));
"""
    rgba=g.custom(4,code,'The river masks the shoal by actual depth',**face)
    split(g,rgba)
    g.finish()
if __name__=='__main__':
    build()
    u.EditorLoadingAndSavingUtils.save_dirty_packages(True,True)
    u.log('BIAN CARP surfaces ready')
