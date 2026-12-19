"""Finishes shared by the party service and garden. Rebuild independently of the wet library."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from surface_lib import *
def make():
    g=Graph('LotusLeaf',two=True)
    q=dict(UV=g.get('TextureCoordinate'),P=g.get('WorldPosition'),Noise=mapset(g,'mud_forest')[0])
    g.result('BASE_COLOR',3,"""
float2 v=(UV-.5)*2.445;
float r=length(v);
float a=atan2(v.y,v.x+1.e-6);
float3 s=Texture2DSample(Noise,NoiseSampler,UV*.783).rgb;
float m=Texture2DSample(Noise,NoiseSampler,P.xy*.0012).g;
float ribs=abs(sin(9.*a+.165*r));
float vr=1.-smoothstep(.017,.052+fwidth(ribs)*.48,ribs*max(.09,r));
float glint=abs(sin(53.*r+ribs*4.5+.372*sin(a*36.)+s.g*3.2));
float ven=1.-smoothstep(.0,.098,glint);
float3 green=lerp(float3(.033,.091,.03),float3(.107,.209,.066),saturate(m*2.37));
float3 base=green*(.467+s.g*2.03+r*.156+.176*ven);
base=lerp(base,float3(.206,.29,.079),saturate(.432*vr+.817*(1.-smoothstep(.027,.148,r))));
float edge=smoothstep(.952,1.138,r+.035*sin(a*12.)+s.r*.187);
return lerp(base,float3(.191,.141,.04)*(.326+2.*s.g),edge*.681);
""",'Radial venation and fading margin',**q)
    g.result('ROUGHNESS',1,"""
float a=Texture2DSample(Noise,NoiseSampler,UV*.371).r;
return .216+.561*min(.439,a);
""",'Waxy upper surface',UV=q['UV'],Noise=q['Noise'])
    g.result('NORMAL',3,"""
float2 v=UV-.5;
float r=length(v);
float a=atan2(v.y,v.x+1.e-6);
float k=18.*a+.78*r;
float groove=sin(k)*(.012+.094*pow(saturate(.5+.5*cos(k)),4.))*smoothstep(.012,.07,r);
return normalize(float3(float2(-v.y,v.x)*groove/max(r,.008),1));
""",'Fold at primary rib',UV=q['UV'])
    g.output('SPECULAR',.527)
    g.finish()
    g=Graph('Pond',normal_world=True)
    fields=dict(P=g.get('WorldPosition'),Clock=g.get('Time'))
    g.result('BASE_COLOR',3,"""
float2 q=P.xy*.00439;
float s=Texture2DSample(Silt,SiltSampler,q).g;
float rock=Texture2DSample(Silt,SiltSampler,q*1.76).b;
float d=min(181.-abs(P.x+2495.),135.-abs(P.y-1737.));
return lerp(float3(.073,.123,.079),float3(.009,.048,.059),smoothstep(-4.,64.,d+rock*19.))*(.58+s*2.9);
""",'Drowned stone',P=fields['P'],Silt=mapset(g,'mud_forest')[0])
    g.result('NORMAL',3,"""
float2 v=P.xy*.01;
float2 slope=float2(.031*sin(v.x*11.+v.y*23.+Clock*3.37)+.019*cos(v.y*43.-Clock*5.376),
                    .023*sin(v.x*23.+v.y*34.+Clock*2.64)+.021*cos(v.x*13.-Clock*.965));
[unroll] for (int j=0;j<2;++j)
{
    float2 cell=v*(1.974+float(j)*.789)+float(j)*.723;
    float2 id=floor(cell);
    float h=frac(52.982*frac(dot(id,float2(.06711056,.00583715))));
    float t=frac(Clock*(.738+h*.541)+h);
    float2 across=frac(cell)-(.338+frac(h*float2(11.137,5.962))*.321);
    float rad=length(across);
    float diff=rad-.381*t;
    slope+=across/max(.006,rad)*.111*cos(129.*diff+1.4)*exp(-abs(diff)*18.)*smoothstep(.019,.094,t)*(1.-t)*(1.-smoothstep(.251,.39,rad));
}
return normalize(float3(slope,1.));
""",'Enclosed water and raindrop rings',**fields)
    g.output('ROUGHNESS',.126)
    g.output('SPECULAR',.612)
    g.finish()
    g=Graph('Hare',two=True)
    # Axial streaks are locked to the UV chart. World triplanar sampling would
    # make them crawl across the clay as the player picks up the bowl.
    a=mapset(g,'rock_face')[0]
    args=dict(U=g.get('TextureCoordinate'),Stain=a)
    vein="""
float h=saturate(U.y);
float n=Texture2DSample(Stain,StainSampler,U*float2(3.1,.19)).g;
float s=Texture2DSample(Stain,StainSampler,U*float2(1.61,.53)).r;
float whisker=cos(6.283185*(U.x*113.+n*.36+h*.04));
float d=saturate(1.-fwidth(U.x)*98.);
float crystal=saturate((n-.093)*6.12+.28*whisker*d);
float foot=smoothstep(.073,.766,h+.106*s);
float heat=lerp(.136,1.,foot);
float ore=lerp(crystal,.29,1.-d)*heat;
float edge=smoothstep(.738,.994,h)*.166;
"""
    g.result('BASE_COLOR',3,vein+"""
return lerp(float3(.014,.009,.008),float3(.231,.116,.044),ore*ore+.052*edge)+edge*float3(.112,.067,.03);
""",'Iron in the glaze',**args)
    g.result('ROUGHNESS',1,vein+"return .133+.146*ore+.085*(1.-heat)+.056*s;",'Vitrified slip',**args)
    g.output('SPECULAR',.604)
    g.finish()
    for name,hue in [('Porcelain',(.631,.709,.597)),('Lotus',(.927,.357,.621)),('Whisk',(.633,.616,.328))]:
        g=Graph(name,two=True)
        uv=g.get('TextureCoordinate')
        g.result('BASE_COLOR',3,"""
float dotty=Texture2DSample(TextureA,TextureASampler,UV*.571).r;
float shade=Texture2DSample(TextureA,TextureASampler,UV*4.47).g;
float3 al=Pigment*(.799+dotty+.245*shade);
"""+("return lerp(al,float3(.889,.742,.786),saturate(UV.y*.94));" if name=='Lotus' else "return al;"),'Body',UV=uv,Pigment=g.color(hue),TextureA=mapset(g,'rock_face')[0])
        g.output('SPECULAR',.512)
        g.output('ROUGHNESS',dict(Lotus=.393,Whisk=.283,Porcelain=.167)[name])
        if name=='Lotus':g.output('EMISSIVE_COLOR',(.035,.011,.025))
        g.finish()
    g=Graph('FreshWater',two=True)
    g.output('BASE_COLOR',(.447,.394,.291))
    g.output('ROUGHNESS',.094)
    g.result('EMISSIVE_COLOR',3,"""
if(P.z<54.)return float3(.021,.094,.106);
float v=.5+.5*cos(P.z*3.85-Clock*31.4);
return lerp(float3(.107,.184,.167),float3(.834,.712,.325),v*v);
""",'Droplets',Clock=g.get('Time'),P=g.get('WorldPosition'))
    g.finish()
if __name__ in ('__main__','__builtin__') or 'tea_surfaces.py' in u.SystemLibrary.get_command_line():make()
