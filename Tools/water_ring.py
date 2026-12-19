"""The offering creates one impulse on the displaced canal. Life is measured in seconds."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from surface_lib import *
from current import waves

def impulse():
    g=Graph('Disturbance',two=True,fx=True)
    g.m.set_editor_property('blend_mode',u.BlendMode.BLEND_TRANSLUCENT)
    g.m.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT)
    g.m.set_editor_property('enable_responsive_aa',True)
    g.m.set_editor_property('disable_depth_test',False)
    args=dict(St=g.get('TextureCoordinate'),Life=g.make('ScalarParameter',parameter_name='Life',default_value=0.))
    seed="""
float index=floor(St.x);
float m=frac(index*.748153);
float span=frac(index*4.3196);
float dt=max(.0,Life-.027*span);
float v=.51+1.271*m;
"""
    hop="""
if(index>.5){
 float theta=2.4*index;
 float speed=.251+.518*span;
 return 100.*float3(float2(cos(theta),sin(theta))*speed*min(dt,.53),max(-.06,(v-4.905*dt)*dt));
}
"""
    g.result('WORLD_POSITION_OFFSET',3,seed+hop+waves(True),'Falling beads and matching surface',**args,P=g.get('WorldPosition'),Clock=g.get('Time'))
    g.result('OPACITY',1,seed+"""
float2 uv=float2((frac(St.x)-.5)/.375,St.y*2.-1.);
float R=length(uv);
if(index>.5){
 return .836*(1.-smoothstep(.08,1.,R))*smoothstep(.0,.016,dt)*(1.-smoothstep(v*.15,v*.214,dt));
}
float rr=1.46*R+.006*sin(uv.x*36.+Life*2.)+.007*cos(uv.y*32.+uv.x*21.);
float D=.162+Life*(.932-.186*Life);
float first=1.-smoothstep(.002,.023+.014*Life,abs(rr-D));
float second=1.-smoothstep(.001,.02+.012*Life,abs(rr-.819*D));
float third=1.-smoothstep(.002,.019+.009*Life,abs(rr-.649*D));
float caustic=.60+.17*cos(uv.x*44.-uv.y*16.+Life*.84)+.159*sin(uv.y*53.+uv.x*12.6);
return .915*caustic*(first+second*.622+third*.337)*smoothstep(0.,.107,Life)*(1.-smoothstep(.124,2.047,Life));
""",'Contact rings and fading beads',**args)
    g.result('EMISSIVE_COLOR',3,seed+"""
if(index>.5)return lerp(float3(.506,.741,.744),float3(2.58,1.47,.67),m);
return lerp(float3(1.191,.719,.382),float3(.316,.417,.476),smoothstep(0.,.79,Life));
""",'Warm flash at the wick',**args)
    g.finish()

if __name__=='__main__':
    impulse()
    u.EditorLoadingAndSavingUtils.save_dirty_packages(True,True)
