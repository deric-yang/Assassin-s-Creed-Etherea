"""The oiled paper, stencils and bead spray of four hand umbrellas."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from spring import *
from particle_lib import fx

def canopy(key,n,petals):
    g=Graph(key,two=True,fx=True)
    tone=tones[key]
    common="""
float a=U.x*6.2831853;
float r=saturate(1.-U.y);
float2 ink=float2(cos(a),sin(a))*r;
float2 threads=ink*float2(2.88,1.74);
float repeat=frac(U.x*Ribs);
float crown=abs(repeat-.5);
float ridge=smoothstep(.382,.49,crown);
float lip=smoothstep(.955,.961,r);
float stripe=1.-smoothstep(.004,.009,min(abs(r-.89),abs(r-.212)));
float binding=1.-smoothstep(.006,.014,min(abs(r-.942),abs(r-.173)));
float grain=Texture2DSample(Silk,SilkSampler,threads).x;
float faint=Texture2DSample(Silk,SilkSampler,threads*4.9).x;
float tint=clamp(.53+grain*2.46+faint*1.21,.63,1.34);
"""
    d,norm,_=mapset(g,'fine_grained_wood')
    args=dict(Ribs=g.scalar(n),U=g.get('TextureCoordinate'),Silk=d)
    g.result('BASE_COLOR',3,common+"""
float2 frame=float2(frac(U.x*Ribs*.25)-.5,(r-.662)*1.41);
float phase=atan2(frame.y,frame.x);
float wave=.177+.094*cos(phase*Petals)+.017*cos(phase*Petals*2.);
float radial=length(frame);
float edge=1.-smoothstep(.003,.015,abs(radial-wave));
float blossom=1.-smoothstep(.0,.018,radial-wave);
float core=1.-smoothstep(.04,.058,radial);
float foil=1.-smoothstep(.002,.015,abs(radial-.333));
float fade=1.-smoothstep(.002,.026,length(fwidth(ink)));
float flecks=step(.943,cos(U.x*Ribs*6.283185))*step(.01,r-.858)*step(.006,.922-r);
float3 resin=lerp(Hue,Hue*float3(.39,.29,.21),.37*ridge+.72*lip+.87*binding);
float3 warm=float3(.512,.314,.123);
float3 paper=lerp(resin,warm,(stripe*.73+(.201*blossom+.41*edge+.729*core+.7*flecks)*fade));
return paper*tint*(.894+.234*r-.066*cos(6.283185*repeat));
""",'Gold-rim lotus print',Petals=g.scalar(petals),Hue=g.color(tone),**args)
    g.result('EMISSIVE_COLOR',3,common+"""
return Hue*tint*(.018+.017*r-.013*ridge);
""",'Thin oil layer',Hue=g.color(tone),**args)
    g.result('ROUGHNESS',1,common+"""
return clamp(.195+.071*ridge+.114*(1.-r)+.44*(grain-.148),.122,.55);
""",'Oiled on the crown',**args)
    g.result('NORMAL',3,common+"""
float2 n=Texture2DSample(SilkN,SilkNSampler,threads).rg*2.-1.;
return normalize(float3(n*.184+float2(.079*sin(repeat*6.283185),.031*sin(a*4.)),1.));
""",'Stretched on bamboo',SilkN=norm,**args)
    g.output('SPECULAR',.446)
    g.finish()

for name,ribs,k in [('MadderOil',24,5),('WoadOil',28,6),('AmberOil',32,8),('CeladonOil',24,4)]:
    canopy(name,ribs,k)
fx('TipDrop',"""
float age=frac(Clock*(1.45+randomB*.97)+phase*21.21);
float q=saturate((age-.41)/.59);
return float3(3.37,-1.36,-71.)*q*q+float3(0,0,-1.11+(.44-age)*2.);
""","""
float a=frac(Clock*(1.45+randomB*.97)+phase*21.21);
float q=saturate((a-.41)/.59);
float shape=length(uv*float2(1.29+.973*q,2.1-1.21*q));
float2 cell=(p.xy+p.z*float2(.045,-.019)+float2(96.,128.))/256.;
float roof=Texture2DSampleLevel(RainCover,RainCoverSampler,cell,0).r*32.-4.;
return (1.-smoothstep(.17,.96,shape))*smoothstep(.02,.39,a)*(1.-smoothstep(.57,.999,q))*(1.-smoothstep(4.,12.,dist))
     *(.174+.282*randomA)*(1.-smoothstep(.82,1.17,roof-p.z));
""",(.742,.86,.92))
u.EditorLoadingAndSavingUtils.save_dirty_packages(True,True)
