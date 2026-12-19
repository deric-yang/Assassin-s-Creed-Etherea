"""Material study under the same light as the likeness contact sheet."""
from likeness_studio import *
import mien_paint

def plate(names,tag='Threads',px=256,columns=5):
    palette=mien_paint.assign()
    w,h=px+3,px+37
    poster=Image.new('RGB',(w*columns,len(names)*h),'#19222a')
    draw=ImageDraw.Draw(poster)
    title=ImageFont.truetype('C:/Windows/Fonts/georgia.ttf',16)
    note=ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',13)
    for j,n in enumerate(names):
        actors=[r for r in assigned if r['skin']==n]
        p=np.array([palette[t['id']] for t in actors])
        assert len(actors)>=columns
        order=[]
        for values in (p[:,3],p[:,0],-p[:,0],p[:,2],-p[:,2]):
            order.append(next(i for i in np.argsort(-values) if i not in order))
        screen=Lens(n,px,paint=True)
        for i,t in enumerate(order):
            role=actors[t]
            xy=(w*i,j*h)
            sample=screen.render([0.]*5+role['profile'],yaw=3 if j%2 else -4,pitch=3.4,scale=6.21,focus=6,colours=p[t])
            poster.paste(sample,xy)
            draw.text((xy[0]+8,xy[1]+px+7),role['id'],font=title,fill='#d8bc89')
            draw.text((xy[0]+65,xy[1]+px+9),n,font=note,fill='#dde3de')
        print('LOOK',n,flush=True)
        screen.close()
    poster.save(PANELS/(tag+'.jpg'),quality=97,subsampling=0)
if __name__=='__main__':plate(sys.argv[2:] or ['Musician','Embroiderer','Fisher','Traveller','Matron'],sys.argv[1])
