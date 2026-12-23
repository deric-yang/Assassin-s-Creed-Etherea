"""Shared drop, contact and ballistic spray on the active nine-cell rain grid.
Works on absolute world positions in centimetres in UE. Blender stores metres.
"""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from surface_lib import *
import rain_cover,brollies

# Decode the measured corners once per vertex. The roof texture stores heights
# along (+.045,-.019,-1) so the lookup remains stable across a full trajectory.
CONTACT="""
float phase=(floor(St.x)+.5)/256.;
float dropPart=floor(St.y*.5);
float2 quad=float2((frac(St.x)-.5)/.375,1.-2.*(St.y-2.*dropPart));
float3 origin=P*.01-float3(quad*.025,0.);
float2 lean=float2(.045,-.019);
float2 q=origin.xy+lean*origin.z;
bool deep=(q.x< -69. || q.x>156. || abs(q.y)>94.);
float2 address=deep ? (q+float2(256.,256.))/512. : (q+float2(96.,128.))/256.;
float hi=deep ? Texture2DSampleLevel(HighCover,HighCoverSampler,saturate(address),0.).r*72.-4.
              : Texture2DSampleLevel(RainCover,RainCoverSampler,saturate(address),0.).r*32.-4.;
float tier=round((origin.z-24.42+27.*phase)/3.);
if(any(abs(address-.5)>.5) || hi>24.42+tier*3.)return float4(0.,0.,0.,-1.);
float ground=max(hi,-1.85);
float speed=(.478+.163*frac(phase*149.193))*(8./9.);
float since=frac(phase+Clock*speed-(24.42-ground)/27.)/speed;
if(since>.46)return float4(0.,0.,0.,-1.);
float3 hit=float3(q-lean*ground,ground);
if(length(hit-Eye*.01)>15.7)return float4(0.,0.,0.,-1.);
return float4(hit,since);
"""
OFFSET="""
float key=floor(St.x);
float r=frac(((key+.5)/256.)*318.537);
float u=frac((key+13.6)*.176691);
float dropPart=floor(St.y*.5);
float2 quad=float2((frac(St.x)-.5)/.375,1.-2.*(St.y-2.*dropPart));
float3 at=P*.01;
float t=Drop.w;
float water=1.-step(-1.81,Drop.z);
float3 anchor=Drop.xyz;
float3 back=Eye*.01-anchor;
float distanceToHit=length(back);
float2 gone=-.025*quad;
float life=(dropPart<.5?.335+.104*r:(dropPart<1.5?.091+.036*u:(dropPart<2.5?.161+.076*r:.104+.053*u)));
if(t<0. || t>=life || (dropPart>1.5 && distanceToHit>10.5))
    return float3(gone*100.,0.);
float a=t/life;
float2 right=normalize(float2(-back.y,back.x)+float2(.0003,.0006));
float3 d=float3(0.,0.,.009+.004*water);
if(dropPart<.5)
{
    // Follow shallow roof slopes. A parapet or sudden drop is an edge,
    // never a steep launch ramp for a water ring.
    float2 q=anchor.xy+anchor.z*float2(.045,-.019);
    bool wide=(q.x< -69. || q.x>156. || abs(q.y)>94.);
    float2 uv=wide ? (q+float2(256.,256.))/512. : (q+float2(96.,128.))/256.;
    float dxy=1./4096.;
    float dx=wide ? Texture2DSampleLevel(HighCover,HighCoverSampler,uv+float2(dxy,0.),0.).r*72.-4.
                  : Texture2DSampleLevel(RainCover,RainCoverSampler,uv+float2(dxy,0.),0.).r*32.-4.;
    float dy=wide ? Texture2DSampleLevel(HighCover,HighCoverSampler,uv+float2(0.,dxy),0.).r*72.-4.
                  : Texture2DSampleLevel(RainCover,RainCoverSampler,uv+float2(0.,dxy),0.).r*32.-4.;
    float2 grad=(max(-1.85,float2(dx,dy))-anchor.z)*(wide?8.:16.);
    float2 slope=clamp(grad,-.65,.65)*(1.-smoothstep(.688,2.096,abs(grad)));
    float radius=(.034+.121*sqrt(a))*(.772+.313*r+.526*water);
    d.xy=quad*radius;
    d.z+=dot(d.xy,slope)*(1.-water);
}
else if(dropPart<1.5)
{
    float w=(.011+.037*a)*(.73+r*.638);
    float h=(.031+.041*r)*4.*a*(1.-a);
    d.xy=right*quad.x*w;
    d.z+=h*(quad.y*.5+.5);
}
else
{
    // Parabolas return to the receiver under Earth gravity. The second
    // spray fan has a lower, wider arc. Wind bends the pair down river.
    float theta=key*2.39996+dropPart*2.464;
    float2 v=(dropPart<2.5?.36:.547)*(.56+.84*u)*float2(cos(theta),sin(theta));
    float radius=(.0046+.0057*r)*(1.-.582*a)*(dropPart<2.5?1.:.837);
    d.xy=right*quad.x*radius+t*(v+float2(.078,-.036));
    d.z+=4.905*t*(life-t)+quad.y*radius*(1.18+1.26*abs(2.*a-1.));
}
return (anchor+d-at)*100.;
"""
VEIL="""
if(Drop.w<0.)return 0.;
float key=floor(St.x);
float r=frac(((key+.5)/256.)*318.537);
float u=frac((key+13.6)*.176691);
float dropPart=floor(St.y*.5);
float2 uv=float2((frac(St.x)-.5)/.375,1.-2.*(St.y-2.*dropPart));
float3 p=Drop.xyz;
float dist=length(p-Eye*.01);
float life=(dropPart<.5?.335+.104*r:(dropPart<1.5?.091+.036*u:(dropPart<2.5?.161+.076*r:.104+.053*u)));
float a=Drop.w/life;
float fade=smoothstep(.011,.091,a)*(1.-smoothstep(.357,1.,a));
float visible=smoothstep(.491,1.18,dist)*(1.-smoothstep(dropPart>1.5?5.5:8.1,dropPart>1.5?10.:15.2,dist));
visible*=1.-smoothstep(9.,11.6,abs(p.z-Eye.z*.01));
if(visible*fade<=.002)return 0.;
"""
FINISH="""
float alpha=0.;
if(dropPart<.5)
{
    float rho=length(uv);
    float rough=sin(dot(uv,float2(12.,-.67))+key*4.13)*sin(uv.y*16.+a*3.6);
    float band=1.-smoothstep(.013,.098,abs(rho-.746+rough*.048));
    float echo=1.-smoothstep(.003,.068,abs(rho-.391-.164*a));
    float2 face=normalize(Eye.xy*.01-p.xy+.001);
    float side=dot(face,uv);
    float light=.23+.76*saturate(.5+side*1.12+rough*.73);
    float pool=1.-step(-1.81,p.z);
    alpha=(band+.31*echo)*(.29-.123*a)*light*(1.-pool*.177);
}
else if(dropPart<1.5)
{
    float x=uv.x;
    float y=uv.y*.5+.5;
    float finger=.68+.227*cos(x*19.+key*8.322)+.092*sin(41.*x+a*5.);
    float cup=abs(x)-(.311+y*.495);
    alpha=(1.-smoothstep(.014,.167,abs(cup)))*.749*(1.-smoothstep(finger-.18,finger+.042,y));
    alpha+=.212*exp(-y*8.1)*(1.-x*x);
    alpha*=.893-.397*smoothstep(1.79,1.83,-p.z);
}
else
{
    float radial=length(uv);
    alpha=(1.-smoothstep(.265,.821,radial))*(.734+.223*uv.y);
}
return saturate(visible*alpha*fade);
"""

def make():
    rain_cover.prepare()
    rain_cover.prepare(True)
    g=Graph('Afterdrop',two=True,fx=True)
    g.m.set_editor_property('blend_mode',u.BlendMode.BLEND_TRANSLUCENT)
    g.m.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT)
    g.m.set_editor_property('disable_depth_test',False)
    g.m.set_editor_property('enable_responsive_aa',True)
    g.m.set_editor_property('output_translucent_velocity',True)
    g.m.set_editor_property('opacity_mask_clip_value',.124)
    args=dict(P=g.get('WorldPosition'),St=g.get('TextureCoordinate'),Eye=g.get('CameraPositionWS'),RainCover=rain_cover.tex(g),HighCover=rain_cover.tex(g,True))
    from current import waves
    # Use the displaced river beneath an impact. The metre offset stays
    # constant across each quad. Falling streaks use the still-water plane.
    river=waves(True).replace('P.xy*.01','hit.xy').replace('return float3(0.,0.,lift*(1.-.54*bank));','hit.z+=.01*lift*(1.-.54*bank);')
    code=CONTACT.replace('return float4(hit,since);','if(hit.z< -1.81){'+river+'}\nreturn float4(hit,since);')
    v=g.custom(4,code,'Rain time at the receiver',Clock=g.get('Time'),**args)
    g.result('WORLD_POSITION_OFFSET',3,OFFSET,'Crown and two gravity arcs',Drop=v,**args)
    bind=g.make('VertexInterpolator')
    g.link(v,bind)
    anchors,under=brollies.canopy(g)
    review=g.make('ScalarParameter',parameter_name='ImpactInspection',default_value=0.)
    ps=dict(Drop=bind,St=args['St'],Eye=args['Eye'],Proof=review)
    alpha=g.custom(1,VEIL+'{\n'+under+'}\n'+'if(Proof>1.5)return 0.;\nif(Proof>.5)return 1.;\n'+FINISH,
                   'Wet contact kept outside paper umbrellas',**anchors,**ps)
    g.output('OPACITY',alpha)
    g.result('EMISSIVE_COLOR',3,"""
if(Proof>.5)return float3(0.,9.,.05);
float warm=sin(Drop.x*.722+Drop.y*.891)+cos(Drop.y*1.09-Drop.x*.59);
float3 col=lerp(float3(.501,.692,.804),float3(.949,.716,.442),smoothstep(1.27,2.,warm));
float dropPart=floor(St.y*.5);
float2 xy=float2((frac(St.x)-.5)/.375,1.-2.*(St.y-2.*dropPart));
float shine=lerp(.04,1.29,smoothstep(-.24,.443,xy.y+.127*xy.x));
if(dropPart<.5)shine=.718+.246*sin(4.31*xy.x+7.79*xy.y);
else if(dropPart<1.5)shine=.281+smoothstep(-.83,-.136,xy.y+.314*sin(31.*xy.x))*.867;
return col*shine*(.581+.411*frac(St.x*.427));
""",'Sky and fire',**ps)
    g.finish()
if __name__ in ('__main__','__builtin__') or 'afterdrop.py' in u.SystemLibrary.get_command_line():make()
