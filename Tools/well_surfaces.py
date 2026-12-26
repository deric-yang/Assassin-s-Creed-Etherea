"""Two opaque surfaces for the enclosed river and the slit in its roof.
The channel has no boat contacts, rain arrays or world-height sampling.
"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from surface_lib import *

def pool():
    g=Graph('WellWater',normal_world=True)
    common=dict(P=g.get('WorldPosition'),Now=g.get('Time'),Nrm=g.tex(texture_name('lichen_rock','nor_dx'),'NORMAL'))
    chop=g.custom(3,"""
float2 q=P.xy*.01;
float2 u=q*.17+float2(.013,-.047)*Now;
float2 v=q.yx*.287-.036*Now;
float2 c1=Texture2DSample(Nrm,NrmSampler,u).rg*2.-1.;
float2 c2=Texture2DSample(Nrm,NrmSampler,v).gr*2.-1.;
float2 c3=Texture2DSample(Nrm,NrmSampler,q*.445+float2(-.031,.27)*Now+.027*c1).rg*2.-1.;
float bias=sin(4.92*q.x+2.183*q.y-Now*1.8+.34*c2.x);
float2 plane=float2(.0264*bias,.013*sin(7.23*q.y+.67*q.x+Now*1.82));
return normalize(float3(.156*c1+.113*c2+.085*c3+plane,1.));
""",'Dark current under the stairs',**common)
    g.output('NORMAL',chop)
    g.output('BASE_COLOR',(.009,.034,.033))
    g.output('SPECULAR',.625)
    g.output('ROUGHNESS',.158)
    # Approximate reflected lamp trails at the two banks behind the player
    # when the actual point sources go out of the screen reflection buffer.
    g.result('EMISSIVE_COLOR',3,"""
float2 q=P.xy*.01+float2(219.5,0.);
float3 direction=reflect(-Eye,Chop);
float2 bend=direction.xy*3.94/max(.212,direction.z);
float2 farPt=q+bend;
float shaft=1.-smoothstep(.072,3.8,abs(farPt.x+.417*sin(farPt.y*1.061)));
float f=smoothstep(.13,.729,sin(farPt.y*.297+.821*cos(farPt.x*.271)));
float light=(.19+.81*f)*shaft;
float x=abs(farPt.x)-3.37;
float y=abs(frac((farPt.y-1.4)*.18)-.5);
float hot=1.-smoothstep(.032,.644,length(float2(.54*x,y*3.14)));
float3 glow=float3(.861,.145,.031)*hot*hot+float3(.017,.132,.138)*light;
return float3(.002,.008,.009)+(.134+pow(1.-saturate(Eye.z),3.6))*glow;
""",'Broken vertical reflections',P=g.get('WorldPosition'),Eye=g.get('CameraVectorWS'),Chop=chop)
    g.finish()

def slit():
    # Below the plateau, not a second directional light.
    g=Graph('BreathLight',two=True)
    g.output('BASE_COLOR',(.016,.142,.172))
    g.output('ROUGHNESS',.427)
    g.result('EMISSIVE_COLOR',3,"""
float2 pt=P.xy*.01;
float3 dust=Texture2DSample(Cloud,CloudSampler,pt*.051+float2(.003,0.)*Now).rgb;
float2 local=pt+float2(220.,0.);
float z=abs(sin(local.y*.185+.497))*.53+abs(local.x*.097)+.325*dust.g;
float hot=1.-smoothstep(.19,1.32,z);
return float3(.082,.716,.831)*(.792+hot*3.)+float3(.642,.944,.981)*pow(hot,2.6)*5.41;
""",'Filtered moon in a mineral cleft',P=g.get('WorldPosition'),Cloud=g.tex(texture_name('lichen_rock','diff'),'COLOR'),Now=g.get('Time'))
    g.finish()

def accent(key,c,glow):
    g=Graph(key,two=True)
    g.output('BASE_COLOR',c)
    g.output('ROUGHNESS',.676)
    g.output('EMISSIVE_COLOR',[i*glow for i in c])
    g.finish()

def rice():
    # U holds the station along a folded petal with a two-unit offset
    # per tier, four for a lit boat and eight for the leaf on the water.
    # One shared, two-sided, opaque surface for the whole fleet.
    g=Graph('LotusRice',two=True)
    a=dict(St=g.get('TextureCoordinate'),Grain=mapset(g,'mud_forest')[0])
    common="""
float t=saturate((frac(St.x)-.08)/.84);
float side=abs(St.y*2.-1.)/ .914;
float centre=1.-smoothstep(.012,.048,side);
float lip=smoothstep(.96, .99,side);
float inner=fmod(floor(St.x*.5),2.);
float lit=step(4.,St.x);
float2 uv=float2(t,St.y);
float filterWidth=length(fwidth(uv));
float detail=1.-smoothstep(.006,.058,filterWidth);
float fibre=Texture2DSample(Grain,GrainSampler,uv*float2(1.39,.51)+.086*inner).r;
float band=cos(22.*side-2.7*t+1.3*fibre);
float thin=pow(.5+.5*band,7.);
float vein=(.083*band-.172*thin+.117*centre)*detail;
float fleck=smoothstep(.078,.232,fibre);
float pulp=.912+.15*fleck+vein;
float rim=smoothstep(.48,.998,t+.244*side*side+.042*band);
float3 wet=lerp(float3(.083,.186,.175),float3(.54,.574,.465),smoothstep(.034,.79,t+.31*inner));
wet=lerp(wet,float3(.071,.203,.204),.645*rim);
float3 warm=lerp(float3(.981,.577,.248),float3(.994,.84,.594),.69*inner+.21*t);
warm=lerp(warm,float3(.684,.084,.045),rim*(1.-.45*inner));
float3 albedo=lerp(wet,warm,lit)*pulp;
albedo=lerp(albedo,float3(.764,.377,.095),lip*(.286+.492*detail));
// The fan of veins and the tinted edge are registered to the actual
// folds in the leaves. Lose the fine ribbing at street distance.
float a=75.39822*St.y;
float fold=.5+.5*cos(a);
float primary=pow(fold,50.);
float veinlets=pow(.5+.5*cos(a*5.+2.73*sin(t*3.7)+3.*fibre),17.);
float tip=smoothstep(.881,.995,t);
float3 leaf=lerp(float3(.015,.053,.034),float3(.057,.144,.076),.58*t+.42*fold);
leaf*=.79+.21*fleck+.41*primary*detail+.149*veinlets*detail;
leaf=lerp(leaf,float3(.247,.245,.078),tip*(.285+.235*fleck));
float pad=step(8.,St.x);
albedo=lerp(albedo,leaf,pad);
"""
    g.result('BASE_COLOR',3,common+'return albedo;','Hand-dyed leaves and rolled edges',**a)
    g.result('EMISSIVE_COLOR',3,common+"""
float belly=(.567+.37*inner)*(1.-.569*t);
float3 reflected=float3(.179,.216,.232)*(.84+.29*t+.185*inner)+.05*rim;
return albedo*lerp(lerp(reflected,belly*(1.075-.373*rim),lit),.042,pad);
""",'Wick inside the open flower',**a)
    g.output('ROUGHNESS',.783)
    g.finish()

rice()
if '-PetalKit' not in u.SystemLibrary.get_command_line():
    pool()
    slit()
    accent('WickCore',(1.,.49,.106),7.1)
    accent('PaperAsh',(.74,.596,.378),.096)
if '-KitOnly=' in u.SystemLibrary.get_command_line():
    import import_kit
