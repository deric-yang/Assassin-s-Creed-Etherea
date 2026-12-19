"""Materials specific to leather, the wet training ground and stage metalwork."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from surface_lib import *
import rain_cover

FINISHES=('BallHide','DyedHide','RedHide','DrumSkin','Burnished','ClayField')

def pitch():
    g=Graph('ClayField',two=False,normal_world=True)
    mud,n,r=mapset(g,'mud_forest')
    vein,n2,r2=mapset(g,'rock_face')
    args=dict(P=g.get('WorldPosition'),Mud=mud,Mottle=vein,Grime=r)
    common="""
float2 p=P.xy*.01;
float2 x=p-float2(37.24,-51.95);
float2 q=mul(float2x2(.78248,-.622676,.622676,.78248),p);
float2 warp=Texture2DSample(Grime,GrimeSampler,q*.235).rg;
float2 u=p*.5368+warp*.071;
float2 v=q*float2(.831,.614);
float3 dirt=Texture2DSample(Mud,MudSampler,u).rgb;
float3 veins=Texture2DSample(Mottle,MottleSampler,v).rgb;
float patches=Texture2DSample(Mud,MudSampler,q*.177).r;
float grit=Texture2DSample(Mottle,MottleSampler,u*2.15).g;
float track=1.-smoothstep(1.08,3.47,abs(length(x*float2(.44,1.))-3.463)+patches*4.);
float foot=saturate(track+.747*(1.-smoothstep(1.18,3.79,length(float2(abs(x.x)-8.81,x.y)))));
float edge=smoothstep(.784,1.03,max(abs(x.x)/12.14,abs(x.y)/6.47)+(patches-.046)*.812);
// Disconnected sole impressions rotate in stretched cells. Noise wears the edges
// and interrupts the trail wherever the clay has already turned into a puddle.
float2 tile=mul(float2x2(.48,-.877,.877,.48),p)*float2(2.077,1.662);
float2 loc=frac(tile)-.5;
float3 hash=frac(float3(floor(tile).xyx)*float3(.1031,.1030,.0973));
hash+=dot(hash,hash.yzx+33.33);
float2 slip=frac((hash.xx+hash.yz)*hash.zy);
float angle=slip.y*1.712-.856;
float2 sho=mul(float2x2(cos(angle),-sin(angle),sin(angle),cos(angle)),loc+float2(.096,-.194)*(slip.x-.5));
float boot=max(1.-smoothstep(.87,1.087,length((sho-float2(.01,-.064))*float2(9.1,6.67))+grit*1.734),
               1.-smoothstep(.813,1.08,length((sho-float2(-.008,.114))*float2(11.09,13.88))+grit*.714));
boot*=foot*smoothstep(.29,.72,slip.x)*.784;
float stale=saturate(.513+sin(p.x*1.42+p.y*.52)*.119+cos(p.y*2.126+p.x*.34)*.122+2.763*(patches-.053));
float water=smoothstep(.651,.786,stale+edge*.106+boot*.218-.861*veins.g-.316*dirt.g);
"""
    g.result('BASE_COLOR',3,common+"""
float3 dry=clamp(.398*dirt*float3(2.933,3.843,5.667)+veins*float3(.31,.525,.747)+float3(.062,.037,.021),.016,.317);
float3 bare=lerp(dry,float3(.137,.089,.052)*(.512+grit*5.111),.377*foot);
float3 clay=lerp(bare,bare*float3(.469,.604,.671),stale*.675+.277*water);
return lerp(clay,clay*float3(.641,.773,.731),edge)*(.917-.317*boot);
""",'Clay, worn paths and old footprints',**args)
    g.result('NORMAL',3,common+"""
float2 a=Texture2DSample(Bump,BumpSampler,u).rg*2.-1.;
float2 b=Texture2DSample(StoneN,StoneNSampler,v).rg*2.-1.;
float2 cell=p*2.68;
float2 d=frac(cell)-.5;
float tick=frac(dot(floor(cell),float2(.1749,.71521)));
float t=frac(tick*14.28+.746*Clock);
float dist=length(d);
float burst=sin((dist-t*.431)*131.)*(1.-smoothstep(.007,.086,abs(dist-t*.431)))*(1.-t)*step(.411,tick);
float2 rain=d/max(dist,.002)*burst;
float2 normal=(a*.653+float2(.785*b.x+.626*b.y,-.626*b.x+.785*b.y)*.381)*(.751-.328*foot)*(1.-.948*water);
float2 indent=float2(ddx(boot),ddy(boot));
return normalize(float3(normal+indent*.22+rain*(.006+.065*water),1.));
""",'Tamped loam and rain rings',Bump=n,StoneN=n2,Clock=g.get('Time'),**args)
    g.result('ROUGHNESS',1,common+"""
float gr=Texture2DSample(Grime,GrimeSampler,u).r;
return lerp(clamp(.429+gr*.176-.161*stale-.048*boot-.064*foot,.237,.719),.101+.052*gr,water);
""",'Wet troughs',**args)
    g.output('SPECULAR',.418)
    g.finish()

def hide(key,shade):
    bronze=key=='Burnished'
    membrane=key=='DrumSkin'
    g=Graph(key,two=True)
    base,bump,grit=mapset(g,'rock_face' if bronze else 'mud_forest')
    # Per-vertex UVs move with the props. No world-locked noise on spinning balls.
    args=dict(T=g.get('TextureCoordinate'),D=base,G=grit)
    common="""
float2 u=T*float2(4.842,4.712);
float2 v=T*float2(.914,.861);
float a=Texture2DSample(D,DSampler,u).r;
float b=Texture2DSample(G,GSampler,v).r;
float pat=saturate(.082+.211*b+1.33*a);
"""
    colour=fmt(shade)
    expr=('return '+colour+'*(.718+.411*pat+.159*b);' if bronze else
          'return '+colour+'*(.783+.26*b+.44*pat);' if membrane else
          'return '+colour+'*(.557+.29*b+1.111*pat);')
    g.result('BASE_COLOR',3,common+expr,'Worn highlights',**args)
    g.result('ROUGHNESS',1,common+('return .24+.147*pat;' if bronze else 'return .337+.185*pat+.087*b;'),'Dappled polish',**args)
    g.result('NORMAL',3,"""
float2 n=Texture2DSample(NMap,NMapSampler,T*4.74).rg*2.-1.;
return normalize(float3(n*Gain,1.));
""",'Pores',NMap=bump,T=args['T'],Gain=g.scalar(.086 if bronze else .156 if membrane else .316))
    if bronze:g.output('METALLIC',.757)
    g.finish()

def make():
    colors,_=materials()
    for key in FINISHES[:-1]:hide(key,colors[key])
    pitch()
    u.EditorLoadingAndSavingUtils.save_dirty_packages(True,True)
    u.log('BIAN Peony Shed surfaces')

if __name__=='__main__':
    rain_cover.prepare()
    make()
