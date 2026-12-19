"""One shared matrix and impression for three original pearwood designs."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from surface_lib import *
from handscroll import load,folder

def page():
    for stem in ('Span','Pearl','Lotus'):
        assert load('T_Print'+stem, ROOT/'SourceAssets'/'Prints'/(stem+'.png'))==(1536,1024)
    g=Graph('Impression',two=True,fx=True)
    tex=g.make('TextureSampleParameter2D',parameter_name='Cut',
               texture=u.load_asset(folder+'/T_PrintSpan'),
               sampler_type=u.MaterialSamplerType.SAMPLERTYPE_COLOR)
    # The same face reads backwards in the wood and right-way round when
    # the near edge of the sheet is lifted. R is pressure, G the matrix,
    # B the few seconds while a fresh swipe is wet.
    body=g.custom(3,"""
float2 ij=floor(ST*float2(661,897));
float tie=sin(ST.y*318.+3.*sin(ST.x*27.31)+.2*sin(ST.x*57.32));
float fleck=frac(48.7823*frac(dot(ij,float2(.19851,.07319))));
float worn=saturate(1.-max(fwidth(ST.x)*355.,fwidth(ST.y)*256.));
float vein=sin(ST.y*271.+9.*sin(ST.x*3.41+ST.y*6.)+1.5*tie);
float grain=1.+(.086*(fleck-.5)+.028*vein)*worn+.022*tie;
float transfer=saturate(Press.r*(1.+worn*(fleck-.5)*.12));
float alpha=saturate(1.017-dot(Pigment,float3(.21,.72,.07)));
float backed=lerp(1.,.61,saturate(-Side));
float3 soot=float3(.019,.020,.021);
float3 sheet=lerp(float3(.82,.714,.531)*grain,soot,alpha*transfer*backed);
float3 plank=float3(.221,.094,.04)*(.863+.098*vein+.144*fleck*worn);
return lerp(sheet,lerp(plank,.51*soot,alpha),Press.g);
""","Fibre and carbon",Pigment=tex,ST=g.get('TextureCoordinate'),
        Press=g.get('VertexColor'),Side=g.get('TwoSidedSign'))
    g.output('BASE_COLOR',body)
    g.result('ROUGHNESS',1,"return .84-.34*Tint.g-.29*Tint.b;","New wet ink",Tint=g.get('VertexColor'))
    g.output('SPECULAR',.21)
    g.result('EMISSIVE_COLOR',3,"return Hue*(.098-.065*Paint.g);","Soft light through mulberry",
             Hue=body,Paint=g.get('VertexColor'))
    g.finish()
page()
