"""Procedural sheets, ballistic spray, air curtain, ring packet and swim wake.
The two boats have independent epochs. WPO is in world centimetres."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from surface_lib import *
from current import waves
seed="""
// 32 columns, eight-texel gutters in each 64-unit cell.
float idx=floor(St.x)+32.*floor(St.y);
float2 uv=(frac(St)-.5)/.375;
float curveV=saturate(.5+.5*uv.y);
float a=idx*2.399963;
float2 radial=float2(cos(a),sin(a));
float2 tangent=float2(-radial.y,radial.x);
float ra=frac(.392823*idx);
float rb=frac(.883611*idx+.413);
float rc=frac(.601377*idx+.193);
float scale=sqrt(saturate(Energy));
float foamAge=Event-.123*rc;
float e=max(foamAge,0.);
float lift0=(2.13+3.822*ra*ra)*scale;
float peakTime=lift0/9.81;
float dropTime=Event-rb*.208;
float speedZ=(2.079+4.87*ra*ra)*scale;
float life=speedZ*.20387;
"""
warp=seed+"""
float3 scroll=float3(0.,0.,0.);
[branch] if(Crawl>.5){
 if(idx<270.5){
   float pulse=.59+.41*sin(6.516*Event-7.1*curveV);
   float w=abs(uv.x)*1.42;
   float r=w-.201-curveV*.728;
   scroll.z=Pulse*exp(-abs(r)*7.6)*6.7*pulse;
 }else{
   float age=frac(rb+Event*(2.1+.286*ra));
   float stroke=saturate(.36+.734*sin(Event*6.516-1.67));
   float time0=age*.324;
   float side=fmod(idx,2.)*2.-1.;
   float h=(1.87-.76*rc)*time0-4.905*time0*time0;
   scroll=100.*float3(side*time0*(1.09+ra),time0*(.61+.816*rb),max(0.,h))*stroke;
 }
}else if(idx<.5){
 float2 local=float2(uv.x*3.054,(curveV-.453)*6.411);
 float dist=length(local-float2(0.,Event*.226));
 float k=dist-(.116+1.727*Event*scale);
 scroll.z=7.63*scale*exp(-9.6*abs(k))*exp(-Event*.726);
 scroll.z+=4.616*scale*cos(24.67*k)*exp(-3.562*abs(k+.347))*exp(-Event*.72);
}else if(idx<56.5){
  float v=curveV;
  float h=max(0.,e*(lift0-4.905*e));
  float mask=1.-.126*uv.x*uv.x;
  float2 xy=radial*(.021+e*(.721+.991*rb)*(.349+.836*v))+
        tangent*(.109*v*(rb-.49)+.057*v*sin(8.41*v+11.4*e+idx));
  scroll=100.*float3(xy*scale+float2(0.,e*.338),v*h*mask);
}else if(idx<464.5){
  float u=clamp(dropTime,0.,life);
  float2 xy=radial*(u*(.767+1.388*rc)*scale)+float2(0.,u*(.24+.255*rb));
  float dz=max(0.,u*(speedZ-4.905*u));
  scroll=100.*float3(xy,dz);
  scroll.z+=uv.y*abs(speedZ*(1.-2.*u/life))*.111;
}else{
  float f=clamp(dropTime,0.,1.133);
  float2 xy=radial*f*(.494+1.081*ra)+float2(.011,f*.538);
  scroll=100.*float3(xy,.517*f*rc+.201*sin(f*2.56));
}
"""+waves(True).replace("return float3(","return scroll+float3(")

opacity=seed+"""
float dist=distance(P,EyePos)*.01;
float vis=smoothstep(.246,.963,dist)*Pulse;
struct FMixingWater{
 float hash(float2 p){
    float3 q=frac(float3(p.xyx)*float3(.1011,.11369,.13987));
    q+=dot(q,q.yzx+13.1314);
    return frac((q.x+q.y)*q.z);
 }
 float sampleAt(float2 p){
    float2 b=floor(p),s=frac(p);
    s=s*s*(3.-2.*s);
    return lerp(lerp(hash(b),hash(b+float2(1,0)),s.x),
                lerp(hash(b+float2(0,1)),hash(b+1.),s.x),s.y)*2.-1.;
 }
};
FMixingWater sea;
float2 sc=P.xy*.01+P.z*float2(-.006721,.00365);
float2 flow=sc-float2(.042,.287)*Event;
float swirl=sea.sampleAt(flow*3.211);
float2 turbulent=float2(flow.x*.79+flow.y*.613,flow.x*.613-flow.y*.79)*12.86+swirl*.617;
float rough=sea.sampleAt(turbulent+Event*float2(.75,.413));
float2 surf=flow*42.347+float2(swirl,rough)*1.762;
float flake=sea.sampleAt(surf);
float chop=swirl*.772+rough*.85+.744*flake;
[branch] if(Crawl>.5){
 if(idx>=270.5){
    float age=frac(rb+Event*(2.1+.286*ra));
    float stroke=saturate(.36+.734*sin(Event*6.516-1.67));
    return vis*.836*saturate(1.-dot(uv,uv))*smoothstep(0.,.176,age)*(1.-smoothstep(.55,.913,age))*stroke;
 }
 float2 local=float2(uv.x*1.42,4.34*curveV-1.09);
 float ripple=cos(27.42*length(local-float2(0.,-.284))-Event*17.+swirl*3.15+chop*1.17);
 float root=length(local*float2(1.,.942)+float2(.0,.237))+.039*rough;
 float ahead=exp(-12.*abs(root-.414+.031*chop));
 float splayed=abs(local.x)-.346-.257*(local.y+.17)+.044*swirl;
 float fringe=exp(-8.*abs(splayed+.047*chop));
 float wave=cos(37.*splayed+1.921*chop+3.12*Event);
 float wing=fringe*(.381+.172*wave+.275*chop)*smoothstep(-.37,.047,local.y)*(1.-smoothstep(.473,3.24,local.y));
 float smoke=exp(-max(0.,local.y)*1.218)*smoothstep(-.3,.25,local.y)*(1.-smoothstep(.089,.39,abs(local.x)))*smoothstep(.1,1.,chop);
 return vis*(1.-smoothstep(.848,1.,abs(uv.x)))*saturate(wing+.29*smoke+ahead*(.438+.172*ripple+.16*rough));
}
if(idx<.5){
 float2 local=float2(uv.x*3.054,(curveV-.453)*6.411-.226*Event);
 float r=length(local)+.055*swirl+.026*rough;
 float ridge=r-.118-1.721*Event*scale;
 float packets=exp(-3.87*abs(ridge+.274));
 float phase=cos(27.*ridge+1.026*chop);
 float ring=.761*exp(-13.844*abs(ridge));
 float trails=packets*smoothstep(.023,.954,phase)*.428;
 float core=exp(-r*r*(.932+3.74*exp(-10.54*Event)))*exp(-1.84*Event);
 float specks=core*(.479+.474*chop);
 float curls=exp(-1.07*Event)*exp(-3.24*abs(r-.646*sqrt(max(.0,Event))))*(.41+.316*chop);
 float wash=exp(-.317*Event)*(.743+.248*chop)*(ring+trails);
 float bound=1.-smoothstep(.82,1.,max(abs(uv.x),abs(uv.y)));
 return vis*bound*saturate(curls+specks+wash);
}
if(idx<56.5){
 float v=curveV;
 float rip=sin(7.16*uv.x+9.*v-4.532*Event+swirl)+.43*sin(17.16*uv.x-7.21*v+chop);
 float cut=.846+.117*rip+.116*chop-.227*uv.x*uv.x;
 float edge=smoothstep(0.,.18,cut-v);
 float centre=saturate(1.-uv.x*uv.x);
 float split=smoothstep(-.13,.896,.646-.516*rip+.369*chop-.16*v);
 return vis*centre*edge*split*(.339+.238*rc)*smoothstep(.0,.073,e)*(1.-smoothstep(1.013,1.926,e/peakTime));
}
if(idx<464.5){
 float u=dropTime/life;
 return vis*saturate((1.-dot(uv,uv))*1.317)*smoothstep(.027,.223,u)*(1.-smoothstep(.811,1.01,u));
}
float mist=1.-smoothstep(.04,.986,dot(uv,uv));
return vis*.148*mist*(.539+.22*swirl+.106*rough)*smoothstep(.033,.237,dropTime)*(1.-smoothstep(.361,1.131,dropTime));
"""
tint=seed+"""
float mist=step(464.5,idx);
float r=lerp(.991,1.623,ra)-.341*mist;
float3 ice=lerp(float3(.309,.519,.566),float3(.113,.215,.326),Evening);
float v=abs(sin(P.x*.134+P.y*.397+P.z*.135-Event*5.384));
float fleck=step(56.5,idx)*(1.-mist)*step(.5,abs(idx-270.));
float glint=pow(v,9.)*fleck*(.981+.561*rc);
return ice*(r+.123*v*fleck+glint)+float3(.069,.051,.031)*glint;
"""
def make():
    g=Graph('WetFeathers',two=True,fx=True)
    g.m.set_editor_property('blend_mode',u.BlendMode.BLEND_TRANSLUCENT)
    g.m.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT)
    g.m.set_editor_property('enable_responsive_aa',True)
    g.m.set_editor_property('disable_depth_test',False)
    d=dict(St=g.get('TextureCoordinate'),Clock=g.get('Time'),P=g.get('WorldPosition'))
    for k,r in [('Energy',1.),('Event',.19),('Crawl',.0),('Pulse',1.)]:
        d[k]=g.make('ScalarParameter',parameter_name=k,default_value=r)
    g.result('WORLD_POSITION_OFFSET',3,warp,'Crown, droplet trajectories and flutter kicks',**d)
    alpha=g.custom(1,opacity,'Hollow falling sheets and annular wave packet',EyePos=g.get('CameraPositionWS'),**d)
    fade=g.make('DepthFade',fade_distance_default=2.027)
    g.output('OPACITY',g.node('Multiply',A=alpha,B=fade))
    g.result('EMISSIVE_COLOR',3,tint,'Copper glint under the lamps',Evening=g.make('ScalarParameter',parameter_name='Evening',default_value=0.),**d)
    g.finish()
if __name__=='__main__':
    make()
    u.EditorLoadingAndSavingUtils.save_dirty_packages(True,True)
