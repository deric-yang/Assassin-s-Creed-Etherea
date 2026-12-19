"""Aging specific to the dye house. Compile in UE after the rain depth bake."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from surface_lib import *
import rain_cover,light_table

def hardwood(key):
    g=Graph(key,two=True)
    plate,platen,rough=mapset(g,'worn_planks')
    oil,oiln,r=mapset(g,'fine_grained_wood')
    dust,_,_=mapset(g,'mud_forest')
    args=dict(U=g.get('TextureCoordinate'),P=g.get('WorldPosition'),N=g.get('VertexNormalWS'),
              Wood=plate,Veins=oil,Chalk=dust,Atlas=rain_cover.tex(g))
    # UV y follows grain along the structural members. World coordinates retain vertical
    # runnels and tide stains across neighbouring strips of wood.
    common="""
float3 p=P*.01;
float2 grain=U*float2(.783,.372);
float2 uv=U*float2(2.109,.819);
float2 surface=float2(dot(p.xy,float2(.725,-.683)),p.z);
float2 sr=(p.xy+p.z*float2(.045,-.019)+float2(96.,128.))/256.;
float roof=Texture2DSampleLevel(Atlas,AtlasSampler,sr,0).r*32.-4.-p.z;
float shelter=smoothstep(.24,1.391,roof);
float3 a=Texture2DSample(Wood,WoodSampler,grain).rgb;
float3 v=Texture2DSample(Veins,VeinsSampler,uv).rgb;
float2 dirt=Texture2DSample(Chalk,ChalkSampler,surface*float2(.341,.198)+p.xy*.179).rg;
float pores=Texture2DSample(Chalk,ChalkSampler,uv*float2(1.798,.869)).r;
float wash=saturate(.322+.126*sin(p.x*7.821+p.y*5.263)+.253*cos(.417+p.y*2.93+p.x*3.61+p.z*4.)+dirt.r*3.55);
float runnel=Texture2DSample(Veins,VeinsSampler,surface*float2(2.837,.147)+a.gg*.234).g;
float foot=1.-smoothstep(.33,1.292,p.z-.258*wash+3.341*dirt.r);
float wet=clamp(.26+.283*N.z+.28*wash+foot*.226-.224*shelter+(runnel-.023)*13.,0.,1.);
float pale=saturate((a.r-.101)*3.8+(v.r-.05)*11.1);
float split=saturate((.046-v.r)*41.8+(.092-a.g)*4.94);
float chip=smoothstep(.563,.789,frac(.163+wash*.457+a.g*.58)+(pores-.015)*1.866+.11*split);
"""
    base="""
float3 core=(a+v*.94)*float3(.785,.929,1.093);
float3 age=lerp(float3(.429,.361,.297)*(.394+.455*v.g),core*.352,.644+.323*split);
float3 elm=lerp(age,core*.882,pale*.578+.149);
elm*=1.-.319*wet;
float3 moss=lerp(float3(.074,.093,.053),float3(.127,.141,.103),pale);
"""
    if key=='OldLacquer':
        base+="""
float3 pigment=lerp(float3(.062,.011,.008),float3(.231,.047,.021),.71*pale+.193*wash);
pigment*=.732+.213*wash+.154*chip;
float3 paint=lerp(pigment,elm,chip*.92+split*.07);
return lerp(paint,moss*.684,foot*wash*.558);
"""
    else:base+="""
return lerp(elm,moss*.634,foot*wash*.68);
"""
    g.result('BASE_COLOR',3,common+base,'Age, splash marks and worn areas',**args)
    g.result('NORMAL',3,common+"""
float2 first=Texture2DSample(PineN,PineNSampler,grain).rg*2.-1.;
float2 second=Texture2DSample(OilN,OilNSampler,uv).rg*2.-1.;
float2 crease=float2(ddx(chip),ddy(chip));
return normalize(float3((first*.429+second*.439)*(.811+.594*chip-.263*wet)+crease*.049,1.));
""",'Beaten wood and fine grain',PineN=platen,OilN=oiln,**args)
    g.result('ROUGHNESS',1,common+"""
float r=Texture2DSample(PlateR,PlateRSampler,grain).r;
float b=Texture2DSample(OilR,OilRSampler,uv).r;
return clamp(.462+(r-.645)*.497+(b-.651)*.214+.119*chip+.044*split-.279*wet,.17,.827);
""",'Water film and patina',PlateR=rough,OilR=r,**args)
    g.output('SPECULAR',.481)
    g.finish()
def silk_lamp(key):
    g=Graph(key,two=True)
    dirt,relief,_=mapset(g,'mud_forest')
    args=dict(P=g.get('WorldPosition'),N=g.get('VertexNormalWS'),U=g.get('TextureCoordinate'),Ash=dirt)
    common="""
float2 st=U*float2(1.173,1.218);
float2 streaks=Texture2DSample(Ash,AshSampler,st*.682).rg;
float2 dust=Texture2DSample(Ash,AshSampler,st*3.418).rg;
float d=abs(N.z);
float rib=pow(abs(cos(U.y*91.63+sin(U.x*7.36)*.184)),6.);
float sh=1.-.141*rib;
float age=smoothstep(.105,.236,streaks.r+1.31*dust.g+.009*cos(U.x*7.+U.y*19.));
float weave=.766+.179*cos(U.y*429.)*cos(U.x*563.);
float ink=smoothstep(.025,.184,dust.r+.049*streaks.r);
float warm=sh*(1.-.39*age)*(1.-.212*ink);
"""
    g.result('BASE_COLOR',3,common+"""
return lerp(float3(.226,.018,.009)*sh*weave,float3(.041,.016,.011),age*.741+ink*.24);
""",'Dust in red silk',**args)
    if key=='EmberPaper':
        g.result('EMISSIVE_COLOR',3,common+"""
float t=Clock*3.02+dot(P,float3(.031,.022,.009));
float coal=1.6+.083*sin(t)+.022*cos(t*2.278)+.024*sin(t*.626);
float breath=pow(1.-.973*d,3.0)*(.635+.521*warm)*weave;
float3 amber=float3(4.915,.371,.059)*pow(saturate(breath),2.675);
float3 deep=float3(.847,.031,.003)*(.197+.711*breath);
return (amber+deep)*warm*coal*(1.+.197*Night);
""",'Buried flame',Clock=g.get('Time'),Night=light_table.phase(g),**args)
    g.result('ROUGHNESS',1,common+'return .512+.141*age+.094*ink-.092*rib;','Silk and paper',**args)
    g.output('SPECULAR',.412)
    g.finish()
for key in ('OldLacquer','Elm'):hardwood(key)
for key in ('DrySilk','EmberPaper'):silk_lamp(key)
u.EditorLoadingAndSavingUtils.save_dirty_packages(True,True)
u.log('BIAN workshop lamps and wood')
