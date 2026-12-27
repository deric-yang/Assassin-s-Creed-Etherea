"""Hot springs above Fengle. Two surface ripples, a short flume and a few
backlit convection ribbons. All four driven by a shared serving clock.
"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from surface_lib import *

def stopcock():
    path=BASE+'/MPC_Showers'
    if E.does_asset_exist(path):return u.load_asset(path)
    factory=next(getattr(u,x)for x in ('MaterialParameterCollectionFactoryNew','MaterialParameterCollectionFactory')if hasattr(u,x))
    a=T.create_asset('MPC_Showers',BASE,u.MaterialParameterCollection,factory())
    keys=[]
    for key,value in [('Steam',0.),('Scent',0.)]:
        p=u.CollectionScalarParameter()
        p.set_editor_property('parameter_name',key)
        p.set_editor_property('default_value',value)
        keys.append(p)
    a.set_editor_property('scalar_parameters',keys)
    assert E.save_loaded_asset(a,False)
    return a

def pins(g):
    a=stopcock()
    t=dict(Clock=g.get('Time'),P=g.get('WorldPosition'),UV=g.get('TextureCoordinate'),Eye=g.get('CameraPositionWS'))
    for k in ('Steam','Scent'):
        t[k]=g.make('CollectionParameter',collection=a,parameter_name=k)
    return t

def tile():
    g=Graph('SteamWater',normal_world=True)
    t=pins(g)
    # A flume lands at (0,0) in water coordinates, in metres. Let light break
    # up across the wave fronts and retain a porcelain edge below the surface.
    wave="""
float2 d=float2(UV.x,1.-UV.y);
float2 p=P.xy*.01;
float r=length(d);
float curr=Clock*(1.+.004*sin(Clock*.35));
float a=sin(p.x*11.7+curr*1.525)*cos(p.y*9.2-curr*1.317);
float b=sin(p.y*14.3-curr*2.05)*sin(10.5*p.x+17.*p.y-curr*1.675);
float c=cos(32.*r-11.*curr+b*.87)*exp(-1.488*r);
float foam=1.-smoothstep(.034,.228+.037*Steam,r+.047*b+.023*a);
float2 sheen=cos(float2(37.66,24.78)*p.xy+float2(2.,-1.5)*Clock+a*.764);
float2 flow=(float2(a,b)*.046+sheen*.012+d/max(r,.001)*c*(.382+.326*Steam));
float3 n=normalize(float3(flow,1.));
float3 deep=lerp(float3(.0091,.078,.073),float3(.143,.046,.064),Scent);
float3 pearl=lerp(float3(.74,.976,.891),float3(.993,.817,.706),Scent);
"""
    g.result('BASE_COLOR',3,wave+"""
float2 cell=abs(frac((p+flow*.12)*3.84)-.5);
float grout=smoothstep(.471,.495,max(cell.x,cell.y));
float sun=pow(saturate(.48+.282*a+.26*b+.157*sheen.y),4.);
return deep*(.83+.23*a-.158*grout)+pearl*(.092*sun+.573*foam);
""",'Submerged celadon',**t)
    g.result('NORMAL',3,wave+'return n;','Waves under the spout',**t)
    g.result('EMISSIVE_COLOR',3,wave+"""
float3 look=normalize(Eye-P);
float fr=pow(1.-saturate(dot(look,n)),3.);
float3 ray=reflect(-look,n);
float2 sky=p+ray.xy/max(.2,ray.z)*2.47;
float braid=pow(.5+.5*cos(3.917*sky.x)*cos(sky.y*2.34),15.);
float amber=pow(saturate(dot(ray,normalize(float3(.31,.414,1.)))),42.);
return pearl*(.009+.094*foam+.052*fr+.212*braid*(fr+.21))+
       deep*(.323+.084*a+.198*Steam)+float3(.92,.523,.253)*(.336*amber+.078*braid);
""",'Lantern glints',**t)
    g.output('ROUGHNESS',.164)
    g.finish()

def airy(key):
    g=Graph(key,two=True,fx=True)
    for prop,value in (('blend_mode',u.BlendMode.BLEND_TRANSLUCENT),
            ('shading_model',u.MaterialShadingModel.MSM_UNLIT),
            ('disable_depth_test',False),('enable_responsive_aa',True),('output_translucent_velocity',True)):
        g.m.set_editor_property(prop,value)
    return g,pins(g)

def water():
    g,t=airy('SteamJet')
    a="""
float v=1.-UV.y;
float h=6.283185*UV.x;
float roll=(v-.641*Clock)*32.+.441*sin(h*3.7+15.*Clock);
float v0=.5+.5*cos(roll*2.3+h*4.);
float v1=.5+.5*cos(roll*.243+h);
float v2=pow(saturate(.5+.365*sin(v*96.-54.*Clock)+.224*cos(.42*roll+h*7.)),3.);
"""
    g.result('WORLD_POSITION_OFFSET',3,a+"""
float bulge=(.374+.456*Steam)*smoothstep(.01,.81,v);
return float3((float2(cos(h),sin(h))*(.53+.281*v0+.018*v1)+float2(cos(14.*Clock),sin(15.*Clock))*.51)*bulge,0.);
""",'Broken silver column',**t)
    g.result('EMISSIVE_COLOR',3,a+'return float3(.654,.881,.842)*(.265+.51*v0+.283*v1+v2);','Water flashes',**t)
    g.result('OPACITY',1,a+'return saturate(.178+.175*v2+.216*v1+.128*v0+.134*Steam);','Clear water',**t)
    g.finish()

def drops():
    # Each tapered side of a drop and the ring it leaves share one section.
    # The row of UVs carries the lifetime, so no per-drop materials or lights.
    g,t=airy('PoolPearl')
    g.result('EMISSIVE_COLOR',3,"""
float rim=1.-abs(UV.x*2.-1.);
float f=lerp(.231,1.13,rim);
return f*lerp(float3(.713,.937,.912),float3(1.,.834,.756),Scent);
""",'Water pearls',UV=t['UV'],Scent=t['Scent'])
    g.result('OPACITY',1,'return saturate(UV.y*(1.-abs(UV.x*2.-1.)));','Brief arcs',UV=t['UV'])
    g.finish()

def mist():
    g,t=airy('SteamCloud')
    # Measured opacity gives each whorl a dark side without an additive white
    # rectangle behind it. Offset the sample origin per sheet to break repetition.
    t['Grain']=mapset(g,'mud_forest')[0]
    code="""
float v=1.-UV.y;
float u=UV.x;
float seed=floor(u);
u=frac(u);
float h=v-.381*Clock+seed*1.271;
float curve=sin(5.17*h+2.3*seed+1.08*u);
float2 a=float2(u+.147*curve,v-.164*Clock);
float n=Texture2DSample(Grain,GrainSampler,a*float2(.167,.267)+seed*.725).r;
float k=Texture2DSample(Grain,GrainSampler,float2(a.y*.218,.271*a.x+.024*Clock)+.662*seed).r;
float smoke=smoothstep(.038,.237,.74*n+.288*k+.048*curve);
float2 edge=float2(u-.5+.06*curve,v-.42)*float2(2.2,1.83);
float rim=max(0.,1.-dot(edge,edge));
float fade=smoothstep(.018,.226,v)*(1.-smoothstep(.514,.922,v))*smoothstep(48.,127.,length(Eye-P));
return float4(lerp(float3(.546,.784,.762),float3(.879,.74,.662),Scent)*(.391+.262*smoke),
       fade*rim*rim*(.022+.089*smoke)*(.65+.632*Steam)*(1.-.73*smoothstep(2156.,2216.,P.z)));
"""
    data=g.custom(4,code,'Coiling steam',**t)
    g.result('EMISSIVE_COLOR',3,'return Silk.xyz;','Soft back light',Silk=data)
    g.result('OPACITY',1,'return Silk.w;','Steam density',Silk=data)
    g.finish()

if __name__ in ('__main__','__builtin__') or 'steam_finish.py' in u.SystemLibrary.get_command_line():
    tile()
    water()
    mist()
    drops()
    u.log('BIAN made bath surfaces')
