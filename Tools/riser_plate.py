"""Orthographic side view from the final UE pose and the same deformed
vertices used to measure contact. This is a rig review, not a gameplay shot."""
from riser_review import *
from stride_studio import Studio,Image,ImageDraw,ImageFont
from PIL import ImageColor

def sheet(case,tag,counts=(7,3),joints=False,custom=None):
    r,m=replay(case)
    cols,rows=counts
    W=193;H=314
    page=Image.new('RGB',((W+1)*cols,(H+24)*rows),'#0e1416')
    font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',13)
    studio=Studio(r,W,H)
    draw=ImageDraw.Draw(page)
    if custom is None:
        custom=[(28.,141.),(480.,674.),(870.,1100.)]
    path=m.x+2911.
    height=r.h*1.397
    k=H/height
    for j,(a,b) in enumerate(custom):
        for ni,v in enumerate(np.linspace(a,b,cols)):
            i=np.argmin(abs(path-v)+np.maximum(0,m.time-13.)*400.)
            centre=np.array([-.01*m.y[i],m.P['pelvis'][i,1]-.069,m.x[i]*.01])
            pic=studio.render(m,i,angle=-90,pitch=0,centre=centre,height=height,joints=joints)
            graph=ImageDraw.Draw(pic,'RGBA')
            px=centre[2]*100.+np.arange(W)*100./k-W*.5*100./k
            py=H*.5-(stairs(px)/100.-centre[1])*k
            for w,y in enumerate(py):graph.line((w,y,w,H),fill=(195,166,108,38))
            graph.line(list(zip(range(W),py)),fill=(235,188,131,237),width=1)
            x=ni*(W+1);y=j*(H+24)
            page.paste(pic,(x,y))
            draw.text((x+7,y+H+2),'%d    %.3f    %d cm/s'%(i,m.time[i],m.speed[i]),font=font,fill='#dcc4a1')
    studio.close()
    page.save(CACHE/(tag+'.jpg'),quality=94,subsampling=0)
if __name__=='__main__':sheet(sys.argv[1],sys.argv[2],joints='-joints' in sys.argv)
