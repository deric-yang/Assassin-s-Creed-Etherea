"""Route study. Orthographic collision envelopes and active street pitches."""
from town import *
from PIL import Image,ImageDraw,ImageFont
import numpy as np
def draw(x1,y1,x2,y2,name,scale=9,plan=False):
    p=Image.new('RGB',(round((x2-x1)*scale),round((y2-y1)*scale)),(26,36,40))
    d=ImageDraw.Draw(p)
    def q(x,y,*a):return round((x-x1)*scale),round((y-y1)*scale)
    def poly(x,y,dx,dy,rad):
        c,s=cos(rad),sin(rad)
        return [q(x+u*c-v*s,y+u*s+v*c) for u,v in [(-dx,-dy),(-dx,dy),(dx,dy),(dx,-dy)]]
    d.rectangle([q(-13.,y1),q(13.,y2)],fill='#25374e')
    for row in Layout().boxes:
        x,y,z=row['p'];sx,sy,sz=row['size']
        if not row['block'] or z-sz/2>2.3 or z+sz/2<.19:continue
        d.polygon(poly(x,y,sx/2,sy/2,radians(row['yaw'])),'#524b42' if row['name'].endswith('_Deck') or z<.15 else '#9d8e73')
    rows=json.loads((ROOT/'Content/River/Data/Riverfolk.json').read_text())['residents']
    def actor(r):
        a=[q(*s) for s in r['places']]
        if r.get('boat')!=None or r.get('grade',{}).get('knots',[[0.,0.]])[0][1]>2.1:return
        if len(a)>1:d.line(a+a[:1],'#53787a',2)
        for x,y in a:
            d.ellipse((x-3,y-3,x+3,y+3),'#f3b15d' if len(a)==1 else '#65a9bd')
    for r in rows:actor(r)
    font=ImageFont.truetype('C:/Windows/Fonts/consola.ttf',12)
    step=5 if scale>12 else 10
    for x in range(x1,x2,step):
        for y in range(y1,y2,step):
            u,v=q(x,y)
            d.line((u-2,v,u+2,v),'#7b8590');d.line((u,v-2,u,v+2),'#7b8590')
            if x%20==0 or y%20==0:d.text((u+2,v+1),f'{x},{y}',fill='#b7bec1',font=font,stroke_width=1,stroke_fill='#122023')
    if plan:
        import kin_plan
        kin_plan.render(d,q)
    target=ROOT/'QA/Kin'
    target.mkdir(parents=True,exist_ok=True)
    p.save(target/(name+'.png'))
if __name__=='__main__':draw(-70,-90,142,86,'Street',6)
