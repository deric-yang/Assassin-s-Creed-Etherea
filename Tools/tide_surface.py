"""Bow water on both sides of a loaded hull. Use the same long waves as the reach."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from surface_lib import *
from current import waves,field

seed="""
float idx=floor(St.x);
float side=fmod(idx,2.)*2.-1.;
float speed=lerp(Velocity,Spent,step(idx,1.5)*smoothstep(2.91,13.74,St.y));
float stroke=saturate(speed*.47);
float drift=frac(idx*.753617);
float pace=frac(idx*.381966);
float height=frac(idx*.13421);
float crosshull=(frac(St.x)-.0625)/.875;
float along=St.y;
float across=crosshull*(1.05+.143*max(0.,along))-.17;
float span=.414+height*.261;
float age=frac(Clock/span+drift)*span;
float launch=(.641+pace*1.391)*pow(max(stroke,.001),.737);
float up=(launch-4.905*age)*age;
float stretch=along-.79*Clock+side*3.721;
float winding=.475*sin(1.611*stretch+.147*along)+.325*cos(stretch*.743-.245*Clock+.929*side);
float noise1=sin(3.772*stretch+3.48*winding+1.118*across+.816*Clock);
float noise2=cos(2.197*stretch-1.732*winding+.918*across+1.594*side-.237*Clock);
float toe=across-.082-.024*noise1-.032*noise2-.029*winding;
float ridge=toe-.194*max(0.,along-.863)-.115*winding;
float lifted=.89*exp(-2.117*abs(ridge))+.28*exp(-7.*abs(toe));
"""
move=seed+"""
float clearing=smoothstep(-.327,.084,along)*(1.-smoothstep(8.,17.89,along));
float heightcm=12.2*stroke*stroke*lifted*clearing*
  (.732+.147*noise1+.123*noise2)*(1.-.594*smoothstep(1.,7.,along));
float3 scroll=float3(0.,0.,heightcm);
if(idx>1.5){
  // Relative to the deck an unbound bead loses much of the hull's forward speed.
  float l=(.417+.774*height)*age*stroke;
  scroll=100.*float3(-side*l*Heading,-.83*Velocity*age*Heading,clamp(up,-.076,.38));
}
"""+waves(True,True).replace("return float3(","return scroll+float3(")

foam=seed+"""
float visible=1.-smoothstep(26.,70.,length(EyePos-P)*.01);
float alive=visible*smoothstep(.08,.713,speed);
if(idx>1.5){
  float2 part=float2((frac(St.x)-.5)/.375,St.y*2.-1.);
  return .937*alive*smoothstep(.0,.048,up)*(1.-smoothstep(.03,1.,dot(part,part)));
}
float reach=smoothstep(-.32,.025,along)*(1.-smoothstep(13.,17.947,along));
float flow=along+(.19*across)-Clock*1.381*max(.617,Velocity*.537)+side*12.2267;
float shear=.19*noise1+.104*noise2+.037*sin(flow*6.81+side*4.);
flow+=.367*shear+.071*sin(across*6.71+winding);
float tip=15.*across+sin(8.*flow)*.431+winding;
float streak=.413*sin(19.7*flow+tip)+.283*sin(32.8*flow-tip*1.5)+.247*cos(53.24*flow+.87*tip);
float c=(1.1+streak*.413);
float bubbles=0.;
float2 cell=float2(13.*flow,27.*across+.621*sin(flow*36.+side));
float2 root=floor(cell);
float2 local=frac(cell);
float best=2.;
[unroll] for(int j=-1;j<=1;++j) {
  [unroll] for(int i=-1;i<=1;++i) {
    float2 d=float2(i,j);
    float2 q=root+d;
    float2 h=frac(float2(dot(q,float2(.29831,.642718)),dot(q,float2(.57241,.75173))));
    h=frac((h+float2(.471,.322))*12.47*(h.yx+.18));
    float2 v=d-local+h;
    best=min(best,dot(v,v));
  }
}
float micro=1.-smoothstep(.02,.241,abs(sqrt(best)-.279));
float weight=(1.-smoothstep(.21,.58,length(fwidth(cell))));
bubbles=lerp(.41,.764*micro+.236*step(.4,best),weight);
float tongue=saturate(.489+.325*streak+.48*bubbles);
float arc=abs(ridge+.066*streak);
float lineDetail=1.-smoothstep(.015,.184*c,arc);
float roll=exp(-4.1*abs(across-.391*max(0.,along-.061)-.073*streak));
float foam=exp(-5.414*abs(toe+.047*streak));
float turb=sin(2.71*flow+8.263*ridge+1.392*noise1)+.57*sin(flow*5.384+7.992*across+.33*noise2)
          +.44*cos(2.916*along-3.689*Clock-13.25*ridge);
float vanish=smoothstep(-.713,1.095,turb+.192*streak);
float bands=cos(22.*ridge+4.107*shear+1.84*noise2-.671*Clock+.311*streak);
float wash=.184*exp(-1.18*arc)*smoothstep(.435,.982,bands);
float trailing=smoothstep(10.,12.638,along);
float hollow=1.-smoothstep(0.,.167,abs(across-.249-.389*trailing+streak*.097));
float zone=smoothstep(.81,6.91,along);
float stripe=(foam*(.858-.33*trailing)+lineDetail*.614)*lerp(1.,.214+vanish,zone)
             +(roll*.411+wash+trailing*(hollow*.432+.135*foam))*(.19+vanish);
stripe*=1.-.497*zone*(1.-trailing);
float curtain=smoothstep(.001,.082,crosshull)*(1.-smoothstep(.89,.997,crosshull));
return .937*reach*curtain*alive*stroke*saturate(stripe*tongue)*(.574+.42*exp(-.227*max(along,.0)));
"""
def make():
    g=Graph('Tideskin',two=True,fx=True)
    g.m.set_editor_property('blend_mode',u.BlendMode.BLEND_TRANSLUCENT)
    g.m.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT)
    g.m.set_editor_property('enable_responsive_aa',True)
    g.m.set_editor_property('disable_depth_test',False)
    d=dict(St=g.get('TextureCoordinate'),Clock=g.get('Time'),P=g.get('WorldPosition'),
       Velocity=g.make('ScalarParameter',parameter_name='Velocity',default_value=1.82),
       Spent=g.make('ScalarParameter',parameter_name='Spent',default_value=1.82))
    g.result('WORLD_POSITION_OFFSET',3,move,'Only the drops leave the shoulders',
             **d,**field(g),Heading=g.make('ScalarParameter',parameter_name='Heading',default_value=1.))
    g.result('OPACITY',1,foam,'Needle foam, broken crests and far flecks',**d,EyePos=g.get('CameraPositionWS'))
    g.result('EMISSIVE_COLOR',3,seed+"""
float3 ice=lerp(float3(.347,.527,.578),float3(.128,.195,.338),Evening);
return ice*(idx>1.5?1.816:1.04+.21*noise2);
""",'Blue glass',**d,Evening=g.make('ScalarParameter',parameter_name='Evening',default_value=0.))
    g.finish()

if __name__=='__main__':
    make()
    u.EditorLoadingAndSavingUtils.save_dirty_packages(True,True)
