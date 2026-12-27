"""Author one shared set of procedural textile masks. No input images."""
import math
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw
from math import sin,cos,pi,tau
from functools import lru_cache
ROOT=Path(__file__).resolve().parents[1]
TEX=ROOT/'SourceAssets/Architecture/T_HairpinSilk.png'
COLOURS={
'SilkTea':('0a4d65','378681','85cec8','e4edd7'),
'SilkWine':('6c1a23','b22e37','e77958','f2bb91'),
'SilkWelcome':('4a273a','88485a','c38087','f1d099'),
'SilkWillow':('056458','249775','65dfbe','edf4be'),
'SilkOriole':('94251d','dd522d','f99748','ffe697'),
'SilkPipe':('463254','835ca6','bc97db','ece2da'),
'SilkLute':('46192a','873951','e1a890','ffe7c9'),
'SilkFold':('142f55','334995','6495d0','bce7db'),
'SilkPearl':('721935','bb4459','f6a89b','fee4cf'),
'SpringBird':('023b46','08808b','3accca','e6ffe0'),
'MistPour':('8fbdc1','a6dadc','cadfd9','dbebe4'),
'SpringSong':('994320','d59336','ffd45a','fff2ce'),
'SpringSwift':('8d261b','dd4433','ff9954','ffedad'),
'RougePear':('391543','753b7f','cd95ba','fff6f6'),
'RougePeony':('811438','bd183e','e8787c','fff2cd'),
'RougeHost':('162e2c','1f615a','5b998b','e3e8c1'),
'RougeLap':('522430','93212b','d7784e','fbd996'),
'RougeWine':('792a21','b55a35','ecad50','ffebc5'),
}
def colour(name,u):
    chips=COLOURS[name]
    q=np.linspace(0.,1.,len(chips))
    K=np.array([list(bytes.fromhex(c))for c in chips])
    return np.stack([np.interp(np.asarray(u),q,v) for v in K.T],axis=-1)/255.
def pattern():
    # A flowering scroll above a border of waves and stepped thunder.
    # R ground, G foil, B figured silk. 4 repeats circle the skirt.
    S=3
    im=Image.new('RGB',(512*S,1024*S),(168,0,5))
    pen=ImageDraw.Draw(im)
    def points(p,n=0):
        return [(round(S*(x+n)),round(S*y)) for x,y in p]
    def line(p,w=2,t=(201,194,174),fill=None):
        for n in (-512,0,512):
            if fill:pen.polygon(points(p,n),fill=fill)
            pen.line(points(p,n),fill=t,width=max(1,round(S*w)),joint='curve')
    def flower(x,y,r,count=7,seed=0.,foil=1.):
        for u in [1.,.64,.34]:
            for k in range(count):
                a=k*tau/count+seed+.63*u
                trace=[]
                for b in np.linspace(-pi,pi,37):
                    d=r*u*(.561+.405*cos(b)-.037*cos(4*b))
                    e=r*u*.266*sin(b)
                    trace.append((x+cos(a)*d-sin(a)*e,y+sin(a)*d+cos(a)*e))
                line(trace,1.7,(208,int(foil*224),196),(153+int(20*cos(a)),int(foil*31),105))
        for t in np.arange(9)*tau/9:
            i,j=x+.11*r*cos(t),y+.11*r*sin(t)
            line([(x,y),(i,j)],2.5,(239,int(251*foil),223))
    def sprig(x,y,r,angle,tone):
        a=angle
        trace=[]
        for t in np.linspace(-pi,pi,35):
            d=r*(.5+.497*cos(t));e=r*(.173*sin(t)+.093*sin(2.*t))
            trace.append((x+cos(a)*d-sin(a)*e,y+sin(a)*d+cos(a)*e))
        line(trace,1.6,(164,tone,173),(145,tone//4,71))
        line([(x,y),(x+r*cos(a)*.86,y+r*sin(a)*.86)],1,(223,tone,213))
    for x in range(-128,640,128):
        for y in range(-130,900,166):
            line([(x,y),(x+64,y+83),(x,y+166),(x-64,y+83),(x,y)],1.35,(143,3,16))
            for a in np.arange(8)*pi/4:
                line([(x+64+13*cos(a),y+83+13*sin(a)),(x+64+20*cos(a),y+83+20*sin(a))],1.58,(194,12,38))
    for row in range(3):
        y=185+row*206
        for x in range(0,512,256):
            x+=(row%2)*128
            flower(x,y,31.,5,.317*row,.191)
            sprig(x+22,y+8,36,.64,46)
            sprig(x-8,y+19,31,2.05,37)
    for s in (-1,1):
        trace=[]
        for a in np.linspace(0,11.,119):
            r=115*np.exp(-.209*a)
            x=256+s*(129-r*cos(a))
            y=779-94*math.exp(-.187*a)*sin(a)
            trace.append((x,y))
        line(trace,3.,(197,156,145))
        for k,a in [(2,-1.668),(8,-.575),(21,1.133),(29,.55),(37,-.714),(61,-1.48)]:
            x,y=trace[k]
            sprig(x,y,73-k*.676,a if s>0 else pi-a,148)
        flower(256+s*112,708,29.,5,.829*s,.726)
    flower(256,776,81.,8,.21)
    flower(0,755,38.,6,1.116,.745)
    for k in range(16):
        x=k*32
        line([(x,852),(x+16,868),(x+32,852)],2.95,(211,227,203))
        for i in range(3):
            t=np.linspace(0,pi,29)
            r=15-i*4
            line(list(zip(x+16+r*np.cos(t),879-r*np.sin(t))),1.52,(224,139,176))
    for y in [0,8,17,21,56,70,75,875,881,885,901,911,964,968,979,998,1004,1017,1023]:
        line([(0,y),(512,y)],1.65 if y%3 else 3.92,(196,226,203))
    for x in range(0,512,64):
        for y in [24,918]:
            line([(x,y+27),(x+11,y+27),(x+11,y+5),(x+36,y+5),(x+36,y+20),(x+24,y+20),(x+24,y+13)],3.3)
            line([(x+46,y+2),(x+46,y+29),(x+64,y+29)],3.4)
            line([(x+53,y+2),(x+62,y+2),(x+62,y+16),(x+55,y+16)],2.6)
    v=np.asarray(im.resize((512,1024),Image.Resampling.LANCZOS),float)
    y,x=np.mgrid[:1024,:512]
    v[:,:,0]+=6.5*np.cos(x*pi)*np.cos(y*pi/2)+np.random.default_rng(154).normal(0,4.,x.shape)
    TEX.parent.mkdir(exist_ok=True,parents=True)
    Image.fromarray(np.clip(v,0.,255).astype('u1')).save(TEX)
if __name__=='__main__':pattern()
