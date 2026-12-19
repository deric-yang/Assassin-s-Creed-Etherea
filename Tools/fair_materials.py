"""Backlit paper scales, folded red silk and gilded twine on the northern street."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from surface_lib import *

colors,emission=materials()
def make(key):
    g=Graph(key,two=True)
    uv=g.get('TextureCoordinate')
    body=g.custom(3,"""
float grain=sin(ST.x*253.)*cos(ST.y*279.);
float f=.015*sin(ST.x*52.+ST.y*11.);
float rib=saturate(.5+.496*cos(ST.y*17.+6.*f));
float wave=sin(ST.x*7.31+ST.y*23.+f+.381*sin(ST.y*61.13));
float fibres=saturate(.57+.17*grain+.24*wave+.061*cos((ST.x-ST.y)*361.));
float band=pow(abs(cos(ST.x*38.+1.183*wave)),6.);
return Hue*(.637+.247*fibres+.284*rib+.103*band);
""",'Dyed thread',ST=uv,Hue=g.color(colors[key]))
    g.output('BASE_COLOR',body)
    g.output('ROUGHNESS',.362 if key=='GoldCord' else .519)
    g.output('METALLIC',.571 if key=='GoldCord' else 0.)
    g.output('SPECULAR',.433)
    g.result('EMISSIVE_COLOR',3,"return Albedo*Amount;",'Transmitted light',
             Albedo=body,Amount=g.scalar(emission[key]))
    g.finish()
for k in ('RoseBrocade','GoldCord','ScaleLight','MoonScale','SeaFoam','JewelPaper'):make(k)
