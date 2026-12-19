"""Soft cloud light for the town. The renderer captures the hemisphere for indirect skylight."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from surface_lib import *
from placement import EFFECTS
for name in sorted(EFFECTS|{'Reach'}):
    mesh=u.load_asset('/Game/River/Kit/SM_'+name)
    if not mesh:continue
    nan=mesh.get_editor_property('nanite_settings')
    nan.set_editor_property('enabled',False)
    mesh.set_editor_property('nanite_settings',nan)
    E.save_loaded_asset(mesh,False)
    u.log('BIAN rain mesh '+name+' nanite '+str(mesh.get_editor_property('nanite_settings').get_editor_property('enabled')))
g=Graph('Monsoon',two=True)
g.m.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT)
g.m.set_editor_property('is_sky',True)
g.result('EMISSIVE_COLOR',3,'''float3 D = normalize(P-EyePos);
float h=saturate(D.z);
float2 uv=D.xy/(max(.0,h)+.085)*.652+Clock*float2(.0017,-.00092);
float sum=0.;
float amp=.59;
[unroll] for(int octave=0;octave<5;++octave){
    float2 g=floor(uv);
    float2 f=frac(uv);
    f=f*f*(3.-2.*f);
    float4 n=frac((g.x+g.y*117.+float4(0.,1.,117.,118.))*.1031);
    n*=n+33.33;n=frac(n*(n+n));
    sum+=amp*lerp(lerp(n.x,n.y,f.x),lerp(n.z,n.w,f.x),f.y);
    amp*=.5;
    uv=float2(uv.x*1.758+uv.y*1.202,uv.y*1.758-uv.x*1.202);
}
float patch=smoothstep(.17,.997,sum);
float halo=saturate(dot(D,normalize(float3(.764,-.389,.516))));
float silver=pow(halo,8.);
float3 sky=lerp(float3(1.58,1.82,1.78),float3(.74,.952,1.017),pow(h,.618));
sky=sky*(.546+.772*patch+.781*silver)+float3(3.76,3.64,3.33)*pow(halo,46.)*(.47+.71*patch);
float3 dying=lerp(float3(.522,.487,.684),float3(.218,.247,.436),pow(h,.51))*(.786+.43*patch+.21*silver);
return lerp(sky,dying,Hour)*lerp(.079,1.,smoothstep(-.138,.001,D.z));
''','Cloud ceiling',P=g.get('WorldPosition'),EyePos=g.get('CameraPositionWS'),Clock=g.get('Time'),Hour=g.make('ScalarParameter',parameter_name='LampHour',default_value=0.))
g.finish()
u.EditorLoadingAndSavingUtils.save_dirty_packages(True,True)
