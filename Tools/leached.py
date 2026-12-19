"""Blue course stone. Distance-to-edge coordinates come from each Blender bevel.
Reference calibration in millimetres. Moss grows at clean-out drains and in pits.
"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from surface_lib import *
import rain_cover,light_table

def pavement():
    g=Graph('RainStone',normal_world=True)
    granite,grain,rough=mapset(g,'rock_pitted_mossy')
    lic,licN,_=mapset(g,'lichen_rock')
    root,rootN,_=mapset(g,'moss_wood')
    dust,_,_=mapset(g,'mud_forest')
    relief=g.tex(texture_name('rock_pitted_mossy','disp'),'MASKS')
    args=dict(P=g.get('WorldPosition'),N=g.get('VertexNormalWS'),U=g.get('TextureCoordinate'))
    # Turn planar axes through the vertical risers. Heights in the calibration set
    # centre on 0.58 with darker, more porous cracks below the mean.
    projection="""
float3 p=P*.01;
float2 ab=abs(N.xy);
float2 plane=abs(N.z)>.58?p.xy*float2(1.,-1.):float2((ab.x>ab.y?p.y:p.x),-p.z);
float2 v=plane*float2(.589,.619);
float2 s=plane*float2(.366,.542)+float2(1.16,2.46);
float2 trail=float2(plane.x*.631+plane.y*.269,plane.y*.631-plane.x*.269);
float2 weather=plane*.1519;
float tone=U.y;
float up=smoothstep(.797,.992,N.z);
"""
    moisture=g.custom(4,projection+"""
float3 grit=Texture2DSample(Pits,PitsSampler,v).rgb;
float old=Texture2DSample(Dust,DustSampler,weather).r;
float patina=Texture2DSample(Lime,LimeSampler,s).g;
float relief=Texture2DSample(StoneH,StoneHSampler,v).r;
float creep=Texture2DSample(Green,GreenSampler,trail*.712).g;
float edge=1.-smoothstep(.014,.126,U.x+.053*(grit.r-.286));
float drain=1.-smoothstep(.06,.383,abs(abs(p.x+47.5)-2.196)+old);
float skirt=smoothstep(1.236,2.37,abs(p.x+47.5)+.194*grit.r);
float ledge=1.-smoothstep(.012,.054,U.x);
float pit=1.-smoothstep(.296,.558,relief);
float sheen=saturate(1.67-pit*1.47+.262*tone-grit.r*.801);
float moss=smoothstep(.212,.591,patina+creep+.274*old+.117*pit+.161*edge);
moss*=saturate(.73*drain+.552*skirt+.581*edge+.359*pit+.32*(1.-up));
float2 pixel=(p.xy+p.z*float2(.045,-.019)+float2(96.,128.))/256.;
float h=Texture2DSampleLevel(Atlas,AtlasSampler,pixel,0).r*32.-4.;
float k1=Texture2DSampleLevel(Atlas,AtlasSampler,pixel+float2(.00134,-.00224),0).r*32.-4.;
float k2=Texture2DSampleLevel(Atlas,AtlasSampler,pixel+float2(-.00143,.00245),0).r*32.-4.;
float direct=1.-smoothstep(.03,.523,h-p.z);
float nearRain=1.-smoothstep(.041,.842,min(k1,k2)-p.z);
float splash=.21+.642*direct+.233*nearRain+.236*drain+.391*old+.22*ledge;
float film=saturate(splash-.186*skirt+.084*sin(.917*p.y));
float rain=smoothstep(.05,.68,film);
float low=Texture2DSample(StoneH,StoneHSampler,weather).r;
float fill=1.-smoothstep(.16,.287,relief*.42+low*.36-.253*film-.247*old+.081*tone);
float pools=saturate(fill*rain*sheen*up*(1.-edge*.846)*(1.-moss*.884));
return float4(film,moss,pools,edge);
""",'Shelter, algae, gravity and mortar',Pits=granite,Dust=dust,StoneH=relief,Lime=lic,Green=root,Atlas=rain_cover.tex(g),**args)
    inputs=dict(**args,State=moisture)
    core=projection+"""
float film=State.x;
float moss=State.y;
float sheet=State.z;
float edge=State.w;
float crush=1.-smoothstep(.001,.022,U.x);
"""
    g.result('BASE_COLOR',3,core+"""
float3 chips=Texture2DSample(Pits,PitsSampler,v).rgb;
float3 chalk=Texture2DSample(Lime,LimeSampler,s).rgb;
float grains=Texture2DSample(Pits,PitsSampler,v*3.161).g;
float vein=Texture2DSample(Lime,LimeSampler,trail*2.236).g;
float powder=Texture2DSample(Dust,DustSampler,trail*.719).r;
float green=Texture2DSample(Green,GreenSampler,trail*.712).g;
float grain=smoothstep(.127,.536,chips.g+.31*grains-.083);
float old=saturate(chalk.g*2.981+.414*vein);
float3 core=lerp(float3(.023,.024,.027),float3(.188,.19,.198),grain)*(.664+.641*tone);
float3 fossil=chalk*float3(.254,.391,.531)+float3(.067,.076,.078);
float3 grit=lerp(core,fossil,.721*old)+float3(.352,.198,.071)*powder;
float3 leaf=lerp(float3(.026,.036,.008),float3(.176,.207,.088),smoothstep(.049,.363,green+.155*chalk.g));
float3 stone=lerp(grit,leaf,.871*moss);
float wear=.972-.343*edge+.261*crush+.24*old+.344*powder;
return stone*(1.-.294*film-.161*sheet)*wear;
""",'Slate, pale deposits and ochre moss',Pits=granite,Lime=lic,Dust=dust,Green=root,**inputs)
    g.result('ROUGHNESS',1,core+"""
float stone=Texture2DSample(GraniteR,GraniteRSampler,v).r;
float pit=Texture2DSample(Pits,PitsSampler,v*2.627).g;
float wear=stone*.548+.091+.174*moss+.087*edge-.038*crush+(.32-pit)*.291;
float wet=clamp(wear-.27*film-.069,.107,.774);
return lerp(wet,.057+.034*pit,sheet);
""",'Patches of bright reflection',GraniteR=rough,Pits=granite,**inputs)
    normal=g.custom(3,core+"""
float2 rock=Texture2DSample(Grit,GritSampler,v).rg*2.-1.;
float2 cuts=Texture2DSample(Grit,GritSampler,v*3.161).rg*2.-1.;
float2 cracks=Texture2DSample(Lichen,LichenSampler,s).rg*2.-1.;
float2 clump=Texture2DSample(MossN,MossNSampler,trail).rg*2.-1.;
float2 grooves=rock*.784+cuts*.352+cracks*.192+clump*moss*.271;
float3 tangent=abs(N.z)>.58?float3(grooves.x,-grooves.y,0.):(ab.x>ab.y?float3(0.,grooves.x,-grooves.y):float3(grooves.x,0.,-grooves.y));
float2 drops=0.;
float fade=1.-smoothstep(5.36,15.6,distance(P,Eye)*.01);
[branch] if(film*sheet*fade>.017)
{
    [unroll] for(int i=0;i<2;i++)
    {
        float2 q=p.xy*(2.23+i*.817)+float2(i*.607,i*.337);
        float2 id=floor(q);
        float k=frac(sin(dot(id,float2(71.563,45.372)))*7463.434);
        float2 offset=frac(q)-.5-.26*(frac(k*float2(81.934,24.191))-.5);
        float age=frac(Clock*(1.07+.43*k)+k*4.63+i*.743);
        float rad=length(offset)+.00001;
        float delta=rad-age*.791;
        float ring=cos(83.*delta)*exp(-279.*delta*delta)*max(0.,1.-age*1.966);
        drops+=offset/rad*ring*.193;
    }
}
return normalize(N+tangent*(1.-sheet*.863)+float3(drops*(.311+.688*sheet)*film*fade,0.));
""",'Pores, fine glints and fresh drops',Grit=grain,Lichen=licN,MossN=rootN,Eye=g.get('CameraPositionWS'),Clock=g.get('Time'),**inputs)
    g.output('NORMAL',normal)
    g.output('SPECULAR',.5)
    g.finish()

pavement()
u.EditorLoadingAndSavingUtils.save_dirty_packages(True,True)
u.log('BIAN wet quarried court')
