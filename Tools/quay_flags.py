"""River approach, reclaimed flags under a thin film of rain.
Uses the same texture receipts, shelter projection and height units as spring.py.
"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from spring import *
import rain_cover

def flag():
    g=Graph('RiverFlag',normal_world=True)
    P=g.get('WorldPosition')
    N=g.get('VertexNormalWS')
    U=g.get('TextureCoordinate')
    Eye=g.get('CameraPositionWS')
    cut=mapset(g,'rock_face')
    pit=mapset(g,'rock_pitted_mossy')
    soil=mapset(g,'mud_forest')
    scale=g.tex(texture_name('rock_pitted_mossy','disp'),'MASKS')
    rough=g.custom(4,"""
float3 p=P*.01;
float patina=abs(1.-U.y);
float shoulder=saturate(floor(patina)*.5);
float2 uv=p.xy*float2(.461,-.461)+float2(frac(U.y),frac(U.y)*.431);
float2 whorls=p.xy*float2(.242,-.242);
float2 screen=(p.xy+p.z*float2(.045,-.019)+float2(96.,128.))/256.;
float delta=Texture2DSampleLevel(Cover,CoverSampler,screen,0).r*32.-4.-p.z;
float exposed=1.-smoothstep(.31,1.042,delta);
float flat=smoothstep(.894,.9991,N.z);
float fillet=1.-smoothstep(.0012,.026,U.x);
float grit=Texture2DSample(Pit,PitSampler,uv*1.26+float2(.081,.264)).r;
float patch=Texture2DSample(Pit,PitSampler,whorls).r;
float soil=Texture2DSample(Soil,SoilSampler,whorls*1.652+.321).r;
float broad=.291*sin(p.x*.941+sin(.773*p.y))+.218*cos(p.y*1.367-p.x*1.143)+.196*sin(p.y*3.9+p.x*.35);
float erratic=Texture2DSample(Soil,SoilSampler,whorls*6.33+.663).r;
float stain=saturate((.711-patch+soil*2.9+.225*broad+.283*fillet+erratic*1.94)*1.839-.449
                        +shoulder*(.262+smoothstep(.41,.669,patch)*.56));
float low=1.25-P.z;
float depth=.393+low*.601+broad*.272+(.54-grit)*.338+(.561-patch)*.863+soil;
float pond=smoothstep(.383,.537,depth)*exposed*flat*(1.-.46*fillet);
return float4(uv,pond,stain);
""",'Pitted stone and exposed water table',P=P,N=N,U=U,Pit=scale,Soil=soil[0],Cover=rain_cover.tex(g))
    common="""
float2 uv=G.xy;
float wet=G.z;
float silt=G.w;
float rim=1.-smoothstep(.0012,.021,U.x);
"""
    g.result('BASE_COLOR',3,common+"""
float3 rock=Texture2DSample(Grain,GrainSampler,uv).rgb;
float3 patina=Texture2DSample(Pit,PitSampler,uv*1.323+float2(.16,.18)).rgb;
float3 soil=Texture2DSample(Soil,SoilSampler,uv*1.535+.173).rgb;
float glow=dot(rock,float3(.37,.44,.19));
float colour=saturate(frac(U.y)+.417*(patina.g-.43));
float3 ash=lerp(float3(.814,.886,.94),float3(1.18,1.03,.893),colour)*glow;
ash*=.737+.498*colour;
ash*=clamp(.665+patina.g*.967,.61,1.51);
float3 green=lerp(soil*float3(.915,1.38,1.78),float3(.017,.022,.009),.221);
ash=lerp(ash,green,silt*(.691+.296*rim));
ash*=lerp(.59,1.,smoothstep(.026,1.05,P.z));
ash*=lerp(1.,.645,rim);
ash*=lerp(1.,.625,wet);
return max(.003,ash);
""",'Worn slate and grit deposited in the chipped arrises',G=rough,U=U,P=P,Grain=cut[0],Pit=pit[0],Soil=soil[0])
    g.result('ROUGHNESS',1,common+"""
float rough=Texture2DSample(PitR,PitRSampler,uv*1.323+float2(.16,.18)).r;
float grains=Texture2DSample(Grain,GrainSampler,uv*4.91).g;
float matte=.352+1.16*(rough-.665)+.105*rim+.17*silt+.97*(grains-.06);
return saturate(lerp(matte,.081+.079*rough,wet));
""",'Polish on the exposed faces',G=rough,U=U,PitR=pit[2],Grain=cut[0])
    g.result('NORMAL',3,common+"""
float2 n=Texture2DSample(Grain,GrainSampler,uv).rg*2.-1.;
float2 broken=Texture2DSample(Pit,PitSampler,uv*1.323+float2(.16,.18)).rg*2.-1.;
float2 tiny=Texture2DSample(Grain,GrainSampler,uv*4.91).rg*2.-1.;
float2 ground=n*(.61+.412*rim)+broken*(.191+.21*silt)+tiny*.163;
float2 wave=0.;
float fade=1.-smoothstep(481.,1410.,distance(Eye,P));
[branch] if(fade>.01 && wet>.05)
{
    [unroll] for(int j=0;j<2;j++){
        float2 q=P.xy*(.01991+.00967*j)+.7184*j;
        float2 id=floor(q);
        float seed=frac(52.9821*frac(dot(id,float2(.06711,.00583))));
        float2 off=frac(q)-.5+.24*float2(frac(seed*31.)-.5,frac(seed*67.)-.5);
        float rad=length(off)+.0001;
        float age=frac(Clock*(1.217+.744*seed)+seed*8.524);
        float delta=rad-age*.367;
        float ripple=sin(delta*114.)*exp(-473.*delta*delta)*smoothstep(.0,.126,age)*(1.-age);
        wave+=off/rad*ripple*.136*fade;
    }
}
float3 dry=normalize(N+float3(ground.x,-ground.y,0));
return normalize(lerp(dry,float3(wave+float2(tiny.x,-tiny.y)*.021,1),wet));
""",'Micro relief and expanding impacts',G=rough,U=U,N=N,P=P,Eye=Eye,Clock=g.get('Time'),Grain=cut[1],Pit=pit[1])
    g.output('SPECULAR',.537)
    g.finish()

def litter():
    g=Graph('PlaneLeaf',two=True)
    g.result('BASE_COLOR',3,"""
float key=U.y;
float v=frac((U.y-.053*U.x)*69.);
float vein=1.-smoothstep(.018,.104,min(v,1.-v));
float3 dark=lerp(float3(.027,.023,.012),float3(.081,.012,.001),key);
float3 copper=lerp(float3(.073,.092,.021),float3(.293,.118,.029),key);
float edge=1.-smoothstep(.898,.992,U.x);
float mid=1.-smoothstep(.028,.108,U.x);
float gloss=Texture2DSample(Cut,CutSampler,P.xy*.122).r;
return lerp(dark,copper,.756*edge+.225*vein+.366*mid)*(.49+gloss*3.2);
""",'Curled plane leaves',U=g.get('TextureCoordinate'),P=g.get('WorldPosition'),Cut=mapset(g,'rock_face')[0])
    g.output('ROUGHNESS',.223)
    g.output('SPECULAR',.489)
    g.finish()
    g=Graph('Rill')
    g.result('BASE_COLOR',3,"""
float3 c=Texture2DSample(Earth,EarthSampler,P.xy*.021).rgb;
return float3(.004,.0051,.004)+c*float3(.231,.401,.641);
""",'Deep recesses and blackened silt',P=g.get('WorldPosition'),Earth=mapset(g,'mud_forest')[0])
    g.output('ROUGHNESS',.224)
    g.output('SPECULAR',.294)
    g.finish()

if __name__=='__main__':
    rain_cover.prepare()
    flag()
    litter()
    u.EditorLoadingAndSavingUtils.save_dirty_packages(True,True)
    u.log('BIAN river flagstones complete')
