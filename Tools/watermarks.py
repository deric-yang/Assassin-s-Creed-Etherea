"""Moss and water bearing shadows on the sluice, wheel and stone channel.
Masonry projects by face, while all rotating grain uses authored timber UVs.
"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from surface_lib import *
import leat_surface

def facing(key,gain,salt):
    g=Graph(key,normal_world=True)
    tex,norm,r=mapset(g,'rock_pitted_mossy')
    lichen,sharp,r2=mapset(g,'lichen_rock')
    moss,hair,_=mapset(g,'moss_wood')
    mud=mapset(g,'mud_forest')[0]
    common="""
float3 p=.01*P;
float2 wall=float2(dot(p.xy,float2(.759,.631)),-p.z);
float2 course=abs(N.z)>.758?p.xy:wall;
float2 m=course*float2(.681,.858)+float2(.17,.61)*S;
float2 b=course*float2(.288,.647)+float2(.53,.43)*S;
float2 nat=wall*float2(.641,.43);
float2 bed=p.xy*.143;
float2 slip=Texture2DSample(Silt,SiltSampler,bed+wall*.147).rg;
float copper=Texture2DSample(Oxide,OxideSampler,nat+bed).g;
float2 waterline=float2(1.,.12)*sin(.892*course.x+.31*sin(course.x*1.73));
float pores=Texture2DSample(Rock,RockSampler,m).g;
float crack=saturate((.139-pores)*7.91);
float above=p.z+1.85+(slip.x-.051)*1.69-.423*copper+.065*waterline.x;
float soak=1.-smoothstep(.022,.362+slip.x*3.22,above);
float salt=1.-smoothstep(.015,.085,abs(above-.349));
float fleck=Texture2DSample(Silt,SiltSampler,wall*float2(1.82,.893)+slip*.398).r;
float cloud=Texture2DSample(Oxide,OxideSampler,nat*float2(1.138,.437)+p.xy*.172).g;
float roll=.083*sin(wall.x*4.314+.882*cos(wall.x*9.32)+4.928*slip.r+wall.y*2.742)+.058*cos(wall.x*11.917+2.19*pores+fleck);
roll+=clamp(.87*cloud+.98*fleck-.104,-.13,.133);
float fade=1.-smoothstep(.416,1.361,p.z+1.574-.237*roll);
float root=1.-smoothstep(.004,.166,abs(p.z+.13-.24*slip.r));
float green=saturate(1.378*copper+crack*.364+slip.g*1.41+.08);
float weeds=smoothstep(.474,.868,green+roll*.886+fade*.238+root*.187);
"""
    fields=dict(P=g.get('WorldPosition'),N=g.get('VertexNormalWS'),S=g.scalar(salt),Silt=mud,Oxide=moss,Rock=tex)
    g.result('BASE_COLOR',3,common+"""
float3 slate=Texture2DSample(Lichen,LichenSampler,b).rgb;
float3 chips=Texture2DSample(Rock,RockSampler,m*2.671).rgb;
float3 growth=Texture2DSample(Oxide,OxideSampler,nat+bed).rgb;
float3 stone=lerp(slate*.432+chips*.283,float3(.86,.939,.989)*pores*.69,.517);
float3 footing=(stone*Tint+float3(.006,.009,.007))*(.86-.346*soak+.142*salt);
float3 stain=lerp(float3(.029,.039,.013),growth*float3(.389,.473,.262),.816)*(.666+fade*.171);
return lerp(footing,stain,weeds*.814);
""",'Grey-blue courses, scouring and algae',Lichen=lichen,Tint=g.scalar(gain),**fields)
    g.result('ROUGHNESS',1,common+"""
float r=Texture2DSample(Rough,RoughSampler,m).r;
return clamp(.512+.364*(r-.728)+weeds*.19-soak*.358-.113*saturate(N.z)+.07*crack,.114,.891);
""",'Water stain and trapped moisture',Rough=r,**fields)
    g.result('NORMAL',3,common+"""
float2 a=Texture2DSample(Cuts,CutsSampler,m).rg*2.-1.;
float2 e=Texture2DSample(FaceN,FaceNSampler,b).rg*2.-1.;
float2 c=Texture2DSample(Hair,HairSampler,nat+bed).rg*2.-1.;
float2 grooves=.721*a+.186*e+.354*weeds*c;
float3 t=abs(N.z)>.758?float3(grooves.x,grooves.y,0.):float3(.759*grooves.x,.631*grooves.x,-grooves.y);
return normalize(N+t*(1.057-.318*soak));
""",'Hewn face and patches of life',Cuts=norm,FaceN=sharp,Hair=hair,**fields)
    g.output('SPECULAR',.443)
    g.finish()

def stock(key,value):
    g=Graph(key,two=True)
    x,n,r=mapset(g,'worn_planks')
    y,n2,r2=mapset(g,'fine_grained_wood')
    moss,hair,_=mapset(g,'moss_wood')
    common="""
float h=P.z*.01;
float2 beam=U*float2(.59,.34);
float2 cut=U*float2(3.279,.978);
float2 grain=U*float2(1.773,.572);
float3 plank=Texture2DSample(Wood,WoodSampler,beam).rgb;
float3 pores=Texture2DSample(Fibre,FibreSampler,cut).rgb;
float3 kelp=Texture2DSample(Moss,MossSampler,grain).rgb;
float radial=length((P.yz-float2(2684.,6.))*.01);
float splashing=smoothstep(1.569,2.323,radial)*Flow;
float water=1.-smoothstep(-1.63,.33,h+kelp.r*.58);
float rot=saturate((.116-plank.r)*4.925+(.071-pores.g)*9.57);
float spots=smoothstep(.117,.333,kelp.g-.609*kelp.r+rot*.14+plank.r*.463);
float film=saturate(.211+water*.54+.167*plank.g+.17*saturate(N.z)+.413*splashing);
"""
    args=dict(P=g.get('WorldPosition'),N=g.get('VertexNormalWS'),U=g.get('TextureCoordinate'),Wood=x,Fibre=y,Moss=moss,Flow=leat_surface.speed(g))
    g.result('BASE_COLOR',3,common+"""
float3 core=(plank*.288+pores*.447)*float3(.713,.832,.948);
float3 oak=(core+float3(.026,.018,.011))*(1.-.433*film)*Tint;
float3 mould=(kelp*float3(.238,.297,.195)+float3(.019,.022,.016))*(1.-.271*water);
return lerp(oak,mould,spots*(.184+.383*saturate(water+.676*splashing)));
""",'Oiled rubbing pieces, saturation and dark marks',Tint=g.scalar(value),**args)
    g.result('NORMAL',3,common+"""
float2 a=Texture2DSample(PrimaryN,PrimaryNSampler,beam).rg*2.-1.;
float2 b=Texture2DSample(PoresN,PoresNSampler,cut).rg*2.-1.;
float2 c=Texture2DSample(FuzzN,FuzzNSampler,grain).rg*2.-1.;
return normalize(float3((.491*a+.451*b+.257*c*spots)*(1.-.371*film),1.));
""",'Splinters on the rotating slats',PrimaryN=n,PoresN=n2,FuzzN=hair,**args)
    g.result('ROUGHNESS',1,common+"""
float a=Texture2DSample(Rough,RoughSampler,beam).r;
float b=Texture2DSample(GrainR,GrainRSampler,cut).r;
return clamp(.547+(a-.729)*.321+(b-.693)*.36+.068*spots-.399*film,.097,.762);
""",'Wheel and sliding boards',Rough=r,GrainR=r2,**args)
    g.output('SPECULAR',.492)
    g.finish()

for key,gain,phase in [('WaterMark',.973,.234),('WaterShadow',.839,1.073),('WaterSalt',1.084,2.187)]:
    facing(key,gain,phase)
for key,gain in [('WetElm',.992),('WetOak',.637)]:stock(key,gain)
u.EditorLoadingAndSavingUtils.save_dirty_packages(True,True)
u.log('BIAN banks and timber in moving water')
