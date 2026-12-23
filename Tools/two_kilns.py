"""Two fired surfaces distinct from the roofs' signed tile atlas."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from surface_lib import *


def make():
    for brown in (True,False):
        g=Graph('RustTower' if brown else 'ChalkTower',two=True)
        crag,normal,_=mapset(g,'rock_face')
        earth,_,_=mapset(g,'mud_forest')
        variation=g.custom(4,"""
float2 q=(P.xy+P.z*float2(-.632,.783))*.01;
float3 pits=Texture2DSample(Clay,ClaySampler,U*.617+q*.216).rgb;
float2 wash=Texture2DSample(Silt,SiltSampler,q*.21).rg;
float2 film=Texture2DSample(Silt,SiltSampler,q*float2(3.51,.571)).rg;
float tone=saturate(pits.r*1.54-.127+.43*(film.r-.28));
float slip=saturate(.5+2.44*(wash.r-.24)+.716*(film.g-.25));
float marks=smoothstep(.435,.824,pits.g+.451*film.g);
return float4(tone,slip,marks,saturate(.58*slip+.274*tone+.515*film.r));
""",'Salt, pits, thin vertical streaks',Clay=crag,Silt=earth,P=g.get('WorldPosition'),U=g.get('TextureCoordinate'))
        if brown:
            g.result('BASE_COLOR',3,"""
float3 iron=lerp(float3(.047,.018,.011),float3(.254,.078,.026),A.x);
float3 glaze=lerp(iron,float3(.083,.077,.051),A.y*.664);
return lerp(glaze,float3(.379,.213,.081),A.z*.48);
""",'Brown lead glaze',A=variation)
            g.result('ROUGHNESS',1,'return lerp(.194,.546,A.w);','Iron glaze',A=variation)
            g.output('SPECULAR',.52)
        else:
            g.result('BASE_COLOR',3,"""
float3 clay=lerp(float3(.128,.111,.081),float3(.552,.478,.343),A.x);
float3 lime=lerp(clay,float3(.619,.579,.462),A.z*.264);
return lerp(lime,float3(.134,.125,.094),A.y*.473);
""",'Weathered light bricks',A=variation)
            g.output('ROUGHNESS',.739)
            g.output('SPECULAR',.239)
        g.result('NORMAL',3,"""
float2 p=Texture2DSample(Rock,RockSampler,U*.533).rg*2.-1.;
return normalize(float3(p.xy*.296,1.));
""",'Pitted clay',U=g.get('TextureCoordinate'),Rock=normal)
        g.finish()


if __name__ in ('__main__','__builtin__') or 'two_kilns.py' in u.SystemLibrary.get_command_line():make()
