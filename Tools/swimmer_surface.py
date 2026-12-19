"""Pale broken wavelets, entrained air and a short fan of ballistic drops.
Reuse only the geometric patch, never the lantern's emissive wick material.
"""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from surface_lib import *
from current import waves,field

def cut():
    g=Graph('Scull',two=True,fx=True)
    g.m.set_editor_property('blend_mode',u.BlendMode.BLEND_TRANSLUCENT)
    g.m.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT)
    g.m.set_editor_property('enable_responsive_aa',True)
    g.m.set_editor_property('disable_depth_test',False)
    args=dict(St=g.get('TextureCoordinate'))
    for n,v in [('Life',0.),('Energy',.8),('Seed',.23)]:args[n]=g.make('ScalarParameter',parameter_name=n,default_value=v)
    seed="""
float index=floor(St.x);
float m=frac((index+Seed)*.748153);
float span=frac(index*4.3196+Seed*3.9);
float dt=max(.0,Life-.037*span);
float v=(.429+1.789*m)*Energy;
"""
    arc="""
if(index>.5){
 float theta=2.4*index+Seed*11.;
 float speed=.269+.741*span;
 return 100.*float3(float2(cos(theta),sin(theta))*speed*min(dt,.54)*Energy,max(-.052,(v-4.905*dt)*dt));
}
"""
    g.result('WORLD_POSITION_OFFSET',3,seed+arc+waves(True,True),'Lift from the same eight wave components as the canal',**args,**field(g),P=g.get('WorldPosition'),Clock=g.get('Time'))
    p="""
float2 uv=float2((frac(St.x)-.5)/.375,St.y*2.-1.);
float R=length(uv);
float2 st=uv*float2(15.,18.)+Seed*11.2;
float eddy=.41*sin(st.x*2.1+Life*4.)*cos(st.y*1.3-Life*6.2)+.19*cos(st.y+st.x*4.6+Life);
float breaks=sin(st.x*.86+Life*3.2)*cos(st.y+Life*2.5)+.38*sin(st.x*2.1+st.y*1.8);
// A soft disc inside a jittered cell leaves discrete beads at macro
// scale. A point hash on its own reads as a blocky grid in a close-up.
float2 cells=st*5.82;
float3 hash=frac(floor(cells.xyx)*float3(.1061,.11369,.13787));
hash+=dot(hash,hash.yzx+19.19);
hash=frac((hash.xxy+hash.yzz)*hash.zyx);
float rad=length(frac(cells)-.5-.272*(hash.yz-.5));
float drop=1.-smoothstep(.12,.49,rad);
float limit=1.-smoothstep(.32,1.59,max(fwidth(cells.x),fwidth(cells.y)));
float salt=lerp(.381,.19+hash.x*drop,limit);
"""
    g.result('OPACITY',1,seed+p+"""
if(index>.5){
 return saturate(.847*Energy)*(1.-smoothstep(.04,1.,R))*smoothstep(0.,.016,dt)*(1.-smoothstep(v*.13,.019+v*.214,dt));
}
float radius=1.46*R+.098*eddy+.016*breaks;
float front=.096+Life*(1.467-.467*Life);
float d=front-radius;
float cap=(1.-smoothstep(.007,.047+.031*Life,abs(d)))*(.64+.36*breaks);
float rill=(1.-smoothstep(.01,.086+.044*Life,abs(radius-.687*front)))*(.31+.35*eddy);
float foam=smoothstep(-.093,.12,d)*(1.-smoothstep(.217,.51,Life))*(.27+.19*eddy+salt*.39);
float dots=smoothstep(.79,.96,salt)*(1.-smoothstep(.0,.42,abs(d)));
float peak=smoothstep(0.,.056,Life)*(1.-smoothstep(.024,1.03,Life));
float fall=1.-smoothstep(.72,.95,R);
return saturate((cap*.76+rill*.59+foam+dots*.443)*(.72+.57*breaks)*peak*fall*Energy*.581);
""",'Breaking wavelets along the leading edge',**args)
    g.result('EMISSIVE_COLOR',3,seed+p+"""
if(index>.5)return lerp(float3(.184,.256,.267),float3(.89,1.036,1.06),m)*(.82+Energy*.35);
return lerp(float3(.089,.147,.146),float3(.335,.437,.441),saturate(.17+salt*.54+eddy*.476))*(1.-.337*saturate(Life));
""",'Sky reflection in broken water',**args)
    g.finish()
if __name__=='__main__':
    cut()
    u.EditorLoadingAndSavingUtils.save_dirty_packages(True,True)
