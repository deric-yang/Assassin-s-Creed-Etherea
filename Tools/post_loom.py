"""Tileable loom, worn lacquer and hanging rain. Purely procedural masks, no photographs."""
from pathlib import Path
from PIL import Image
from scipy.ndimage import gaussian_filter,zoom
import numpy as np
from math import pi
ROOT=Path(__file__).resolve().parents[1]
DEST=ROOT/'SourceAssets/Characters/FerryRunner/Mantle'
N=1024
rng=np.random.default_rng(1667)
def field(n,m=None):
    return zoom(rng.standard_normal((n,m or n),dtype='f'),(N/n,N/(m or n)),mode='grid-wrap',grid_mode=True)
def blur(x,n):return gaussian_filter(x,n,mode='wrap')
def tile(x):return (x+.5)%1-.5
def mark(x,half=.024):
    return np.maximum(0.,1.-np.abs(x)/half)
def run():
    y,x=np.mgrid[:N,:N].astype('f')/N
    tide=field(4)*.43+field(12)*.32+field(37)*.19+field(87)*.15+field(340)*.157
    stain=field(7)*.39+field(39)*.206+field(65)*.217
    s=x+.0016*field(6)+.00033*field(87)
    t=y+.0017*field(7)+.00039*field(64)
    warp=np.cos(2*pi*(127*t+.035*np.sin(s*2*pi*17)))
    weft=np.sin(2*pi*(131*s+.041*np.cos(t*2*pi*9)))
    diamond=np.abs(tile(8*(s+t)))+np.abs(tile(8*(s-t)))
    hole=np.maximum(mark(diamond-.71,.043),mark(diamond-.78,.018))
    # Repeat a little wheel of waterlily petals picked out in pale weft.
    dx=tile(8*(s+t));dy=tile(8*(s-t))
    r=np.hypot(dx,dy)
    a=np.arctan2(dx,dy)
    petal=.132+.12*abs(np.cos(a*3.))
    lotus=mark(r-petal,.023)+.53*mark(r-.86*petal,.036)+mark(r-.073,.026)
    motif=blur(lotus+.86*hole,.88)
    cloth=(.52+.102*warp+.112*weft+.124*weft*warp+.102*tide+.103*stain)
    clay=field(34,851)*.193+field(17,256)*.23+field(217)*.099+field(476)*.18
    scratches=blur(np.maximum(-1.206-field(72,860),0.)*.605,(4.,.39))
    bronze=.483+.221*tide+.125*stain+.304*clay-.636*scratches
    # Ellipsoid drops and short wicking tails. Wrap both axes before taking
    # derivatives so the tangent-space normal has no texture boundary.
    wet=np.zeros_like(x)
    bead=np.zeros_like(x)
    for i in range(2705):
        radius=1.25+rng.random()**4*5.1
        length=radius*(.91+rng.random()**3*1.19)
        h=int(length*1.65+1)
        X,Y=rng.integers(0,N,2)
        j,k=np.mgrid[-h:h+1,-h:h+1]
        dy=j/length
        dx=(k+.08*j)/radius*(.98-.127*dy)
        a=np.maximum(0.,1.-dy*dy-dx*dx)
        loc=((j+Y)%N,(k+X)%N)
        wet[loc]=np.maximum(wet[loc],np.clip(5*a,0.,1.))
        bead[loc]=np.maximum(bead[loc],np.sqrt(a)*(.517+radius*.093))
    height=blur(weft*warp*.069+cloth*.136+clay*.171+bead*.72+motif*.172,.657)
    def slope(axis):return .5+.825*(np.roll(height,1,axis)-np.roll(height,-1,axis))
    def export(name,data):
        pix=np.stack(data,axis=2)
        Image.fromarray(np.uint8(np.clip(pix,0,1)*255.+.5)).save(DEST/('T_Post'+name+'.png'))
    export('Jacquard',(cloth,bronze,motif,.51+tide*.265+stain*.197))
    export('Dew',(slope(1),slope(0),blur(wet,.666),np.clip(.516+clay*.33-scratches*.542,.0,1.)))
if __name__=='__main__':run()
