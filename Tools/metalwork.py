"""Dull casts and burnished fillets. Measured local UVs stay with animated props."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from surface_lib import Graph,fmt,mapset,materials
import unreal as u

def cast(key):
    colors=materials()[0]
    bright=key=='Brass'
    g=Graph(key,two=True)
    uv=g.get('TextureCoordinate')
    diff,relief,rough=mapset(g,'rock_face')
    # Shared pits, runnels and paper-thin patina. Fit to the measured red/green
    # averages of rock_face so the deepest mottles still keep a warm edge.
    mask=g.custom(3,"""
float2 q=UV*float2(1.58,.94);
float3 a=Texture2DSample(Pores,PoresSampler,q).rgb;
float b=Texture2DSample(Pores,PoresSampler,q*4.96+.53).g;
float v=Texture2DSample(Pores,PoresSampler,q*.31+.235).r;
float soot=saturate(.79-2.66*a.r-2.41*b+.31*v);
float green=smoothstep(.38,.69,soot+.116*cos(q.x*6.19+.88*sin(q.y*4.3)));
return float3(saturate(.27+2.96*a.r+1.77*b),green,saturate((a.g-b)*5.82+.43));
""",'Mottle and oxidised hollows',UV=uv,Pores=diff)
    stain=(.109,.143,.086) if bright else (.021,.049,.046)
    g.result('BASE_COLOR',3,"""
float3 grain=Base*(.592+.613*Age.x+.214*Age.z);
return lerp(grain,Oxide*(.627+.56*Age.z),Age.y*.89);
""",'Fouled brass' if bright else 'Iron scale',Age=mask,Base=g.color(colors[key]),Oxide=g.color(stain))
    g.result('ROUGHNESS',1,"return clamp(.232+.211*(1.-Age.x)+.316*Age.y+.13*(Age.z-.53),.18,.716);",'Exposed ridges',Age=mask)
    g.result('METALLIC',1,"return .811-Age.y*.623;",'Surface conversion',Age=mask)
    g.result('NORMAL',3,"""
float2 a=Texture2DSample(Grain,GrainSampler,UV*float2(1.58,.94)).rg*2.-1.;
float2 b=Texture2DSample(Grain,GrainSampler,UV*6.365).rg*2.-1.;
return normalize(float3(a*.161+b*.087,1.));
""",'Fine cast pits',UV=uv,Grain=relief)
    g.finish()

if __name__ in ('__main__','__builtin__') or 'metalwork.py' in u.SystemLibrary.get_command_line():
    for k in ['Iron','Brass']:cast(k)
