"""The mirrored eye samples a linear HDR target. The patina is world-fixed."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from surface_lib import Graph,u,texture_name
g=Graph('BronzeGlass',two=True,fx=True)
g.m.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT)
g.result('EMISSIVE_COLOR',3,"""
float2 t=UV*2.-1.;
float rim=smoothstep(.81,1.,length(t));
float speck=frac(sin(dot(floor(UV*614.),float2(51.715,77.23)))*27251.);
float gloss=pow(saturate(.5+.52*sin(t.x*3.3+t.y*3.85)),3.);
float grime=Texture2DSample(Dust,DustSampler,UV*1.7).r;
float3 patina=lerp(float3(.14,.16,.097),float3(.65,.53,.31),gloss*.57+speck*.06+.36*grime);
// Slight polished concavity centred on the face, like a dressing glass.
float2 offset=UV-float2(.5,.455);
float2 aperture=clamp(float2(.5,.455)+offset*(.646+.083*dot(t,t)),.001,.999);
float4 reflection=Texture2DSample(Glass,GlassSampler,aperture);
float3 wash=lerp(reflection.rgb*float3(1.26,1.127,.898),patina,saturate(reflection.a+.036+rim*.51));
return max(wash,0.)*(.93+.07*speck+.09*grime)+patina*.044;
""",'Tin bronze with hairline oxidation',
    UV=g.get('TextureCoordinate'),
    Glass=g.make('TextureObjectParameter',texture=u.load_asset(texture_name('rock_pitted_mossy','disp')),
        sampler_type=u.MaterialSamplerType.SAMPLERTYPE_MASKS,parameter_name='Face'),
    Dust=g.tex(texture_name('rock_pitted_mossy','disp'),'MASKS'))
g.finish()
