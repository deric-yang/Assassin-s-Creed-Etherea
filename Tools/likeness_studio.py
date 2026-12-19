"""Identity comparisons with matched camera, material, lighting and expression.
Uses actual on-disk glTF controls and assigned coefficients. No crowd apparel.
"""
from mien_lens import Lens,PANELS,ROOT,Image
from mien_kit import load,CHANNELS
from PIL import ImageDraw,ImageFont
import json,sys,numpy as np
assigned=json.loads((ROOT/'Content/River/Data/Likeness.json').read_text())['actors']
def sheet(names,tag='Proportions',px=246):
    columns=5
    w,h=px+2,px+41
    poster=Image.new('RGB',(w*columns,len(names)*h),'#19222a')
    draw=ImageDraw.Draw(poster)
    title=ImageFont.truetype('C:/Windows/Fonts/georgia.ttf',16)
    note=ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',13)
    for j,n in enumerate(names):
        actors=[r for r in assigned if r['skin']==n]
        p=np.array([r['profile'] for r in actors])
        assert len(actors)>=columns
        # Two ranges of jaw, eye and bridge. Keep one neutral in each row.
        order=[np.linalg.norm(p,axis=1).argmin()]
        for target in ([-1,1,1,1],[1,-1,-1,-1],[-1,-1,1,-1],[1,1,-1,1]):
            order.append(next(i for i in np.argsort(np.linalg.norm(p-target,axis=1)) if i not in order))
        screen=Lens(n,px)
        disk=load(n,'Mien')
        controls=np.stack([disk.attrs['POSITION']]+[disk.morphs[k] for k in CHANNELS])
        assert np.max(np.abs(controls-screen.mesh.shape))<.000003
        screen.mesh.shape=controls
        for i,t in enumerate(order):
            role=actors[t]
            xy=(w*i,j*h)
            sample=screen.render([0.]*5+role['profile'],yaw=3 if j%2 else -4,pitch=3.4,scale=6.21,focus=6)
            poster.paste(sample,xy)
            draw.text((xy[0]+8,xy[1]+px+8),role['id'],font=title,fill='#d8bc89')
            draw.text((xy[0]+69,xy[1]+px+11),n,font=note,fill='#dde3de')
        print('LOOK',n,flush=True)
        screen.close()
    poster.save(PANELS/(tag+'.jpg'),quality=97,subsampling=0)
if __name__=='__main__':sheet(sys.argv[2:] or ['Baker','Fisher','Traveller','Matron'],sys.argv[1])
