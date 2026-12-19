"""Resist-stitched blue cloth, damp torn silk on rails and a thin film over dye."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from surface_lib import *

def blue(key,moving):
    g=Graph(key,two=True)
    if moving:
        # Vertex gusts reach < 11 cm in X and < 5 cm in Y. Give Nanite
        # enough room to cull folds without invalidating the whole shed.
        g.m.set_editor_property('max_world_position_offset_displacement',13.0)
    stain,grain,_=mapset(g,'mud_forest')
    data=dict(U=g.get('TextureCoordinate'),Dust=stain)
    # The hanging lengths store height fraction (top to foot), their width plus
    # a coarse die index in u. Folded lengths keep the measured UVs of the profile.
    warp="""
float2 uv=float2(frac(U.x)*1.206, U.y*2.16);
float id=floor(U.x);
float f=frac(.7161*id+.113);
""" if moving else """
float2 uv=U*1.09;
float f=.423;
"""
    common=warp+"""
float silt=Texture2DSample(Dust,DustSampler,uv*.701+f).r;
float grime=Texture2DSample(Dust,DustSampler,uv*1.531).g;
float speck=Texture2DSample(Dust,DustSampler,uv*4.02).r;
float d=saturate(.553+silt*6.86-6.217*grime-1.64*speck);
float2 cp=(uv+float2(silt-.046,grime-.022)*.127)/.291;
float2 st=frac(cp+.5)-.5;
float2 edge=abs(st);
float2 corner=.5-edge;
float dist=length(st);
float wave=cos(6.*atan2(st.y,st.x+.00001));
float halo=.201+.073*wave+.011*sin(dist*63.+cp.y);
float curl=abs(dist-halo);
float stem=abs(abs(st.x)-abs(st.y))+.173*(.52-dist);
float2 tiny=frac(cp*10.+.5)-.5;
float rad=length(tiny);
float fly=1.-smoothstep(.021,.036,curl);
float petal=1.-smoothstep(.012,.023,abs(dist-.064));
float star=1.-smoothstep(.023,.048,abs(length(corner)-.132));
float ray=(1.-smoothstep(.045,.089,stem))*step(.302,dist);
float stamp=max(max(fly,petal),max(ray,star));
stamp=max(stamp,(1.-smoothstep(.097,.156,rad))*smoothstep(.215,.37,dist)*.84);
float wear=clamp(.831+2.13*(silt-.052)+4.057*(grime-.021)-1.557*speck,.062,1.);
float printed=stamp*wear;
float2 weave=cos(uv*float2(3121.7,2174.1));
float2 mip=saturate(1.-fwidth(uv)*273.);
float weft=.9+.073*dot(weave,mip);
float3 cotton=lerp(float3(.315,.244,.184),float3(.721,.641,.489),d);
float3 dye=lerp(float3(.009,.026,.047),float3(.063,.134,.186),.711*d);
"""
    if moving:
        common+="""
float rim=min(frac(U.x),1.-frac(U.x));
float border=max(1.-smoothstep(.003,.008,abs(rim-.05)),1.-smoothstep(.003,.007,abs(U.y-.943)));
if(f>.726){
    dye*=float3(4.1,.246,.133);
    printed*=.127;
}else if(f<.207){
    dye=cotton*.561;
    cotton=float3(.046,.091,.115);
    printed*=.692;
}
printed=max(printed,border*wear);
dye*=1.-.621*smoothstep(.843,.942,U.y+grime*3.261);
"""
    g.result('BASE_COLOR',3,common+"""
return lerp(dye,cotton,printed*.816)*weft;
""",'A resist of linked flowers',**data)
    g.result('ROUGHNESS',1,warp+"""
float stain=Texture2DSample(Dust,DustSampler,uv*.441).r;
return clamp(.542+stain*1.41-.18*smoothstep(1.433,2.174,uv.y),.398,.861);
""",'Damp hems',**data)
    g.result('NORMAL',3,warp+"""
float2 woven=Texture2DSample(Warp,WarpSampler,uv*1.631).rg*2.-1.;
return normalize(float3(woven*.134,1.));
""",'Slub yarn',U=data['U'],Warp=grain)
    if moving:g.result('WORLD_POSITION_OFFSET',3,"""
float id=floor(U.x);
float t=Clock*.827+id*1.632;
float f=smoothstep(.04,1.,U.y);
float gust=.519+.169*cos(Clock*.67)+.162*sin(Clock*1.03+1.72);
float a=U.y*3.35-t*3.401;
float b=cos(a+frac(U.x)*.81);
float c=sin(a*.739+id*.649-frac(U.x)*1.54);
float z=2.-1.44*c*b;
return float3(4.1+3.74*b+4.196*c,1.847*b-1.19+1.942*c,z)*f*gust;
""",'The lower hem catches wind',U=data['U'],Clock=g.get('Time'))
    g.output('SPECULAR',.34)
    g.finish()

def liquor():
    g=Graph('MotherVat',two=True)
    _,surface,_=mapset(g,'rock_face')
    d=dict(P=g.get('WorldPosition'),Clock=g.get('Time'),Skin=surface)
    common="""
float2 p=P.xy*.01;
float2 a=Texture2DSample(Skin,SkinSampler,p*.561+float2(Clock*.0023,0)).rg-.5;
float2 b=Texture2DSample(Skin,SkinSampler,p*1.792+float2(-.0032,.0024)*Clock).rg-.5;
float skin=saturate(length(a-b*.27)*4.422-.33);
"""
    g.result('BASE_COLOR',3,common+'return lerp(float3(.006,.015,.029),float3(.072,.099,.127),skin);','Scum on the dye',**d)
    g.result('NORMAL',3,common+'return normalize(float3(a*.225+b*.117,1.));','Soft current',**d)
    g.result('ROUGHNESS',1,common+'return .097+.313*skin;','Surface film',**d)
    g.output('SPECULAR',.437)
    g.finish()

blue('Reserve',False)
blue('FloatingSilk',True)
liquor()
u.EditorLoadingAndSavingUtils.save_dirty_packages(True,True)
u.log('BIAN resist and immersion')
