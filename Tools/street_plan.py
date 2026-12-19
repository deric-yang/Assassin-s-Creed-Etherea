"""Plot blocking volumes, light sources, props and authored walking routes from a test build."""
from PIL import Image,ImageDraw
from math import cos,sin,radians
from pathlib import Path
import json,sys
ROOT=Path(__file__).resolve().parents[1]
def view(west=-75,north=-90,w=222,h=176,scale=8):
    def read(path):return json.loads((ROOT/path).read_text(encoding='utf8'))
    city=read('Design/city.json')
    model=read('Design/layout.json')
    people=read('Content/River/Data/Riverfolk.json')
    art=Image.new('RGB',(w*scale,h*scale),'#1d2023')
    d=ImageDraw.Draw(art,'RGBA')
    def q(x,y,*a):return (x-west)*scale,(y-north)*scale
    d.rectangle([q(-13,-260),q(13,250)],'#23546a')
    for v in [*model['boxes'],*city['solids']]:
        if not v.get('block',True):continue
        x,y,z=v['p'];l,b,h=v['size']
        if z+h/2<=-1.98 or 'Foundation' in v['name']:continue
        a=radians(v['yaw']);c=cos(a);s=sin(a)
        face=[q(x+c*t*l/2-s*i*b/2,y+s*t*l/2+c*i*b/2) for i,t in [(-1,-1),(-1,1),(1,1),(1,-1)]]
        d.polygon(face,fill=(95,78,69,212) if z<2 else (92,108,110,175),outline='#899091')
    for m in city['objects']:
        x,y=q(*m['p'])
        d.ellipse([x-1,y-1,x+1,y+1],(185,196,209,141))
    for m in city['lights']:
        x,y=q(*m['p'])
        d.ellipse([x-3,y-3,x+3,y+3],(229,135,60,172))
    for p in people['residents']:
        line=[q(*t) for t in p['places']]
        if len(line)>1:d.line(line,(121,243,189,154),width=1+(scale>9))
        for x,y in line:d.ellipse([x-3,y-3,x+3,y+3],(90,219,186,168) if len(line)>1 else (253,209,107,230))
    for i in range(-100,170,10):
        a,b=q(i,i)
        d.line((a,0,a,art.height),(220,220,210,35))
        d.line((0,b,art.width,b),(220,220,210,35))
        d.text((a+2,2),str(i))
        d.text((2,b+2),str(i))
    art.save(ROOT/'QA/Plan.png')
if __name__=='__main__':view(*(int(i) for i in sys.argv[1:]))
