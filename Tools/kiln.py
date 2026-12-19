"""Fired pan tiles with dry breaks, iron slip and shaded seams."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from surface_lib import *
def make():
    g=Graph('FiredClay',two=True)
    rock,bump,rs=mapset(g,'rock_face')
    pits,pitted,pr=mapset(g,'rock_pitted_mossy')
    ground,fibre,wr=mapset(g,'mud_forest')
    uv=g.get('TextureCoordinate')
    v=g.custom(4,"""
float id=floor(U.x);
float t=1.-U.y;
return float4(saturate((frac(U.x)-.078)/.844),frac(t),floor(t+.001),id);
""",'Face role and firing sample',U=uv)
    m=g.custom(4,"""
float3 p=P*.01;
float2 j=XY.xy;
float pan=fmod(XY.z,2.);
float cut=step(1.5,XY.z);
float lot=frac(.391731*XY.w+.204145);
float side=abs(j.x*2.-1.);
float2 local=j*float2(.221,.373)+float2(lot,frac(lot*7.773));
float2 grain=float2(p.x+p.z*.352,p.y-p.z*.782);
float2 large=grain*.246;
float2 fine=grain*.977;
float clay=Texture2DSample(Rock,RockSampler,fine+float2(.163,.231)).r;
float gap=Texture2DSample(Silt,SiltSampler,large).r;
float dust=Texture2DSample(Silt,SiltSampler,grain*1.39).g;
float crumble=Texture2DSample(Pit,PitSampler,local*.667+large).g;
// Four linear samples from the raw 16-bit maps. The custom sampler in
// this D3D12 import supplies the source colour values in the gamma domain.
float4 mats=pow(saturate((float4(clay,gap,dust,crumble)+.055)/1.055),2.4);
clay=mats.x; gap=mats.y; dust=mats.z; crumble=mats.w;
float pooling=smoothstep(.105,.216,dust*1.68+.441*clay+gap*1.566+.035*pan+.036*side);
float grow=smoothstep(.271,.411,1.565*gap+1.864*dust+.511*clay+.043*side+.029*j.y-.133*cut);
float moisture=saturate(.943+.086*pooling-.128*side-.163*pan-.39*cut-.443*grow);
float soot=saturate(clay*3.934+dust*3.46+crumble*.58);
return float4(lot,moisture,soot,grow);
""",'Runoff and sheltered moss',P=g.get('WorldPosition'),XY=v,Rock=rock,Pit=pits,Silt=ground)
    g.result('BASE_COLOR',3,"""
float cut=step(1.5,UV.z);
float pan=fmod(UV.z,2.);
float side=abs(UV.x*2.-1.);
float shade=1.-.49*smoothstep(.64,.96,UV.y)-.174*smoothstep(.6,1.,side);
float rim=1.-smoothstep(.029,.116,UV.y);
float kiln=frac(UV.w*.21767+.43);
float fired=saturate(UV.w*.009);
float3 base=lerp(float3(.021,.026,.035),float3(.109,.113,.124),fired);
base*=lerp(float3(.842,.926,.98),float3(1.18,1.015,.946),M.x);
base*=.463+.801*M.z+.146*kiln;
float3 edge=lerp(float3(.054,.046,.04),float3(.188,.149,.122),M.z);
base=lerp(base,edge,cut*(.185+.473*kiln));
float3 bacteria=lerp(float3(.017,.024,.01),float3(.146,.15,.039),.141+.694*M.z);
float3 clay=lerp(base,bacteria,M.w*(.462+.427*side));
return clay*max(.177,shade+.184*rim-.161*pan)*(1.-.24*M.y);
""",'Wet slip, exposed biscuit and sediment',UV=v,M=m)
    g.result('ROUGHNESS',1,"""
float cut=step(1.5,UV.z);
float side=abs(UV.x*2.-1.);
float thin=1.-smoothstep(.02,.234,UV.y);
return clamp(.476-.407*M.y+.064*M.z+.195*M.w+.057*side-.027*thin+.145*cut,.091,.896);
""",'Water on the shoulders',UV=v,M=m)
    g.result('NORMAL',3,"""
float2 q=float2(P.x+.412*P.z,P.y+.571*P.z)*.01136;
float2 tap=UV.xy*float2(.376,.461)+float2(frac(UV.w*.29),frac(UV.w*.593));
float2 rough=Texture2DSample(Bump,BumpSampler,q*.91).rg*2.-1.;
float2 stone=Texture2DSample(Pits,PitsSampler,tap+q*.027).rg*2.-1.;
float2 lichen=Texture2DSample(Soil,SoilSampler,q*2.21).rg*2.-1.;
float2 pits=rough*(.868-.587*M.y)+stone*(.154+.27*M.z)+lichen*(.563*M.w+.154);
return normalize(float3(pits,1.));
""",'Potter marks and fired pits',P=g.get('WorldPosition'),UV=v,M=m,Bump=bump,Pits=pitted,Soil=fibre)
    from light_table import phase
    g.result('EMISSIVE_COLOR',3,"""
float3 normal=normalize(N);
float3 view=normalize(Eye-P);
float cosine=saturate(dot(normal,view));
float3 reflected=2.*cosine*normal-view;
float skylight=smoothstep(.017,.156,reflected.z)*smoothstep(.19,.659,normal.z);
float fresnel=.039+.961*pow(1.-cosine,4.83);
float seam=reflected.y*.17+reflected.x*.122;
float cloud=exp(-43.6*pow(abs(reflected.z-.324-seam),2.));
float opening=exp(-108.*pow(abs(reflected.z-.255-seam),2.));
float pan=step(.99,UV.z);
float fillet=(1.-smoothstep(.016,.168,UV.y));
float wet=saturate(.739*M.y+.21*M.z+.234*fillet-.247*pan-.483*M.w);
float brite=skylight*(.061+cloud*.693+opening*.424)*wet*wet*fresnel*smoothstep(.016,.144,cosine);
return brite*lerp(float3(.962,1.15,1.295),float3(.162,.19,.293),Hour);
""",'The bright edge of cloud',P=g.get('WorldPosition'),Eye=g.get('CameraPositionWS'),N=g.get('VertexNormalWS'),Hour=phase(g),UV=v,M=m)
    g.output('SPECULAR',.521)
    g.finish()
    g=Graph('KilnMoss',two=True)
    ground,fiber,wr=mapset(g,'mud_forest')
    g.result('BASE_COLOR',3,"""
float3 m=Texture2DSample(Dust,DustSampler,P.xy*.05431+P.z*.0173).rgb;
return lerp(float3(.017,.019,.011),float3(.131,.126,.044),saturate(m.r*6.76+m.g*4.52));
""",'Moss on the lee side',Dust=ground,P=g.get('WorldPosition'))
    g.output('ROUGHNESS',.686)
    g.output('SPECULAR',.205)
    g.finish()
if __name__ in ('__main__','__builtin__') or 'kiln.py' in u.SystemLibrary.get_command_line():make()
