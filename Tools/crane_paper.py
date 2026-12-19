"""Backlit white ramie and gold wire. Shared by the four-light epilogue."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from surface_lib import Graph,materials
colors,emission=materials()
for key in ('HempPaper','VermilionSeal','InkPaper','WovenGold','BambooWhite','ColdPaper','ReedChar'):
    g=Graph(key,two=True)
    p=g.custom(3,"""
float crack=sin(ST.x*37.+sin(ST.y*12.71));
float filaments=sin(ST.x*593.+.61*crack)*cos(ST.y*401.);
float brass=pow(abs(cos(31.*ST.x+crack*1.184+.238*cos(ST.y*58.))),21.);
float shade=cos(ST.y*22.+.74*sin(ST.x*17.));
float silk=.92+.067*shade+.071*filaments-.157*brass;
return Hue*float3(1.,.92+.055*shade,.86+.139*shade)*silk;
""",'Rice and ramie',ST=g.get('TextureCoordinate'),Hue=g.color(colors[key]))
    gold=key=='WovenGold'
    g.output('BASE_COLOR',p)
    g.output('ROUGHNESS',.32 if gold else .462)
    g.output('METALLIC',.617 if gold else .026)
    g.output('SPECULAR',.455)
    g.result('EMISSIVE_COLOR',3,"""
float f=dot(normalize(N),normalize(V));
float blend=saturate(abs(f));
float back=.901+.131*sin(ST.y*7.32+ST.x*16.+T*2.8);
return Body*Glow*(back*.719+.541*pow(1.-blend,2.));
""",'Inner candle',N=g.get('PixelNormalWS'),V=g.get('CameraVectorWS'),Body=p,Glow=g.scalar(emission[key]),
                              ST=g.get('TextureCoordinate'),T=g.get('Time'))
    g.finish()
