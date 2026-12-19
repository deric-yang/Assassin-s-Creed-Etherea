"""Parametric dye blocks for a river merchant's picking-up sail.
All coordinates in the drawing are millimetres down the flat loom.
The painted bird and river are original. Pure source, no image input.
"""
from pathlib import Path
import json,math,hashlib
import numpy as np
from PIL import Image,ImageDraw
from scipy.ndimage import gaussian_filter
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'SourceAssets/Cloth'
W,H=1024,2048
WIDTH,DROP=2640.,4464.
def mark():
    pigment=Image.new('L',(W,H),0)
    pen=ImageDraw.Draw(pigment)
    def point(x,y):return (x/WIDTH+.5)*W,y/DROP*H
    def circle(x,y,r,c,r1=None):
        t=r1 if r1 else r
        pen.ellipse((point(x-r,y-t),point(x+r,y+t)),fill=c)
    def line(c,w,points):
        pen.line([point(x,y) for x,y in points],fill=c,width=max(1,int(w*W/WIDTH)),joint='curve')
    def brush(c,pts):
        pen.polygon([point(*p) for p in pts],fill=c)
    def sweep(c,start,*strokes):
        pts=[start]
        for a,b,to in strokes:
            x0,y0=pts[-1]
            for t in np.arange(1,21)*.05:
                g=1-t
                pts.append(tuple(g**3*p+3*g*g*t*q+3*g*t*t*r+t**3*s for p,q,r,s in zip((x0,y0),a,b,to)))
        brush(c,pts)
    # Oxide-printed bolt, patched selvedges and a narrow bracketed border.
    for y,h in [(0,110),(147,26),(213,9),(3948,18),(3991,42),(4359,105)]:
        brush(1,[(-1320,y),(1320,y),(1320,y+h),(-1320,y+h)])
    for s in [-1,1]:
        for x,w,c in [(1241,51,1),(1180,15,1),(1310,28,2)]:
            line(c,w,[(s*x,0),(s*x,DROP)])
        for k in range(16):
            y=296+226*k
            line(1,16,[(s*1180,y),(s*1123,y),(s*1123,y+73),(s*1179,y+73)])
    # Red solar disc, interrupted gold ring and low horizontal mist.
    circle(-104,1974,966,1)
    circle(-104,1974,930,0)
    circle(-104,1974,887,1)
    circle(-104,1974,675,3)
    circle(-104,1974,645,1)
    for x,y,r in [(-598,2200,612),(-761,2262,562),(736,1268,531),(594,1321,356),(2,2744,902),(-28,2668,354)]:
        circle(x,y,r,0,23 if r>560 else 12)
    # A diving fork-tailed swift. Build the wing in individual scimitar feathers.
    sweep(2,(-155,1965),
          ((-307,1660),(-803,1100),(-882,463)),
          ((-678,860),(-245,1324),(-13,1412)),
          ((253,1508),(305,1709),(292,1855)),
          ((66,1839),(-80,1940),(-155,1965)))
    for j in range(8):
        t=j/7.
        q=(-837+666*t,515+764*t)
        x,y=q
        sweep(2,(-241+435*t,1754),
              ((x+188,y+454),(x-20,y+141),(x-33,y-167+124*t)),
              ((x+97,y+173),(x+410-196*t,y+413),(-105+450*t,1652)),
              ((-8,1616),(-38,1725),(-241+435*t,1754)))
        sweep(0,(x+2,y+18),((x+55,y+229),(x+224,y+400),(x+322-131*t,y+532-173*t)),
              ((x+181,y+371),(x+29,y+165),(x+2,y+18)))
    sweep(2,(69,1874),((232,1795),(365,1896),(432,2065)),
          ((587,2460),(547,2811),(951,3313)),
          ((392,3074),(189,2552),(2,2374)),
          ((-99,2261),(-225,2183),(-280,1943)),
          ((-188,1887),(-65,1899),(69,1874)))
    for j in range(7):
        x=948-j*77;y=3363-j*71
        sweep(2,(78+j*49,2149-j*11),((283+j*57,2575),(442+j*21,2948),(x,y)),
              ((x-149,y-202),(x-284,y-381),(78+j*49,2149-j*11)))
        sweep(0,(x-80,y-143),((x-195,y-261),(x-267,y-448),(x-311,y-689)),
              ((x-262,y-498),(x-168,y-312),(x-80,y-143)))
    sweep(2,(-814,2018),((-640,1897),(-627,1804),(-423,1802)),
          ((48,1793),(559,1504),(1132,1138)),
          ((907,1425),(774,1584),(640,1718)),
          ((835,1731),(963,1777),(1149,1880)),
          ((736,1864),(541,1832),(249,1981)),
          ((-166,2203),(-355,1968),(-814,2018)))
    sweep(0,(-694,1966),((-553,1914),(-345,2015),(21,1891)),
          ((-248,2028),(-431,1978),(-694,1966)))
    circle(-540,1888,23,0);circle(-548,1887,11,2)
    # The wake is repeated at uneven offsets. Keep the cloth visible between prints.
    for k in range(3):
        y=3409+211*k
        for j in range(7):
            x=-1463+446*j+(-1)**k*91
            for r in (191,137,83,29):
                path=[(x+math.cos(a)*r,y-math.sin(a)*r*.828) for a in np.linspace(0,math.pi,34)]
                line(2 if k==1 else 1,23,path)
    for j in range(13):
        x=-1320+j*220
        line(1,28,[(x-103,4142),(x,4056),(x+103,4142),(x,4228),(x-103,4142)])
        circle(x,4142,46,1)
    return np.asarray(pigment)
def loom():
    rg=np.random.default_rng(1440)
    n=rg.standard_normal((H,W),dtype='f4')
    def band(b=.1,c=.1):
        x=gaussian_filter(n,(b,c))
        return x/x.std()
    a,b=np.mgrid[:H,:W]
    warp=band(119,1.62)
    weft=band(.76,52)
    streak=band(24,11)
    weather=band(70,70)*.66+.24*band(18,4)+.33*band(2.5,2.5)+.43*n
    code=mark()
    rgb=np.array([[209,184,142],[177,54,26],[37,47,45],[214,145,62]],'f4')
    base=rgb[code]
    grain=.937+warp*.041+weft*.034+streak*.025+n*.031+weather*.047
    f=np.clip((weather-.933)*.315,0,.72)
    patina=np.clip(1.-(np.minimum(b,W-1-b)/73.),0,1.)
    rain=np.clip((a/H-.68)*1.91+warp*.14+streak*.083,0,.63)
    dye=((1.-f[:,:,None])*base+f[:,:,None]*rgb[0])
    clr=dye*(grain-.23*patina-.147*rain)[:,:,None]
    # Horizontal stitches where the battens meet, with an uneven running stitch.
    batt=np.minimum(a%(H//8),H//8-a%(H//8))
    clr[batt<12]*=.81
    for k in range(5):
        i=np.abs(b-(k+.5)*W/5.)
        clr[i<2.2]*=.76
        clr[(abs(i-5)<.92)&((a%9)<6)]*=1.168
    clr[(batt==8)&((b%12)<8)]*=1.21
    h=n*.016+.028*warp+.019*weft+.021*streak-.156*(batt<11)-.315*(batt<4)
    u,v=np.gradient(gaussian_filter(h,.43))
    normal=np.dstack([-v*2.74,-u*2.74,np.ones_like(h)])
    normal/=np.linalg.norm(normal,axis=-1,keepdims=True)
    images={'T_SwiftDye':clr,'T_SwiftWeft':(normal*.5+.5)*255.}
    OUT.mkdir(parents=True,exist_ok=True)
    info={}
    for key,m in images.items():
        path=OUT/(key+'.png')
        Image.fromarray(np.clip(m,0,255).astype('uint8')).save(path)
        info[key]=dict(file=path.relative_to(ROOT).as_posix(),sha256=hashlib.sha256(path.read_bytes()).hexdigest())
    (OUT/'Swift.json').write_text(json.dumps(dict(author='Tools/grain_mark.py',maps=info),indent=1))
    print('Swift textile',W,H,flush=True)
if __name__=='__main__':loom()
