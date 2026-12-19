"""Light through linen, ink and hide. Recreate after the general surface pass."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from surface_lib import *
PANEL="""
float2 st=ST.xy;
float2 u=(st-0.5)*2.0;
float2 paper=st*float2(678.,297.);
float2 fw=max(float2(0.001,0.001),fwidth(paper));
float2 weave=cos(paper*6.283185)*saturate(1-fw*2);
float2 p=paper*.447;
float k=sin(dot(floor(p),float2(15.2331,7.9678)))*579.3;
float linen=0.977+0.018*(weave.x+weave.y)+(frac(k)-.5)*.071*saturate(1.36-.32*(fw.x+fw.y));
float2 v=u+float2(.018*sin(Clock*.412),.031*cos(Clock*.391));
float d=dot(v,v*float2(.829,.693));
float fade=saturate(.673+.45*(1.-d));
float2 left=v+float2(.413,.143);
float2 right=v+float2(-.381,.167);
float glow=.19+.628*exp(-dot(left,left)*1.897)+.574*exp(-dot(right,right)*1.671);
float flare=1.+.016*sin(Clock*5.43)+.005*cos(Clock*12.031)+.009*sin(Clock*2.912);
float edge=smoothstep(.875,1.,max(abs(u.x),abs(u.y)));
float3 dye=lerp(Hue,float3(.78,.133,.02),.536*saturate(d)+.19*edge);
return dye*Amount*linen*glow*fade*flare;
"""
PIGMENT="""
float2 puv=ST*197.;
float2 a=sin(puv)*saturate(1.-fwidth(puv)*.378);
float flicker=.997+.011*sin(Clock*5.431)+.003*cos(Clock*11.031);
return Hue*Amount*flicker*(1.+.011*(a.x+a.y));
"""
def make():
    colors,emission=materials()
    for key in ('PaperScreen','HideInk','HideRed','HideLight','HideBlue','HideGold','HideClay','HideMist','HideHills'):
        g=Graph(key,two=True)
        g.m.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT)
        panel=key=='PaperScreen'
        g.result('EMISSIVE_COLOR',3,PANEL if panel else PIGMENT,'Silk light' if panel else 'Puppet dye',
                  ST=g.get('TextureCoordinate'),Clock=g.get('Time'),Hue=g.color(colors[key]),Amount=g.scalar(emission[key]))
        g.finish()
if __name__=='__main__':make()
