"""Offline coverage and tissue masks for the existing 3-D fir boughs.

RGBA encodes the height in the spray, chlorophyll, ligneous tissue and
coverage. One 512² mask, including mips under 350 KiB on BC3. All needles
and stems are generated here, no source photography or runtime simulation.
"""
from pathlib import Path
from math import sin,cos
from random import Random
import numpy as np
from PIL import Image,ImageDraw
from scipy.ndimage import distance_transform_edt

ROOT=Path(__file__).resolve().parents[1]


def build():
    n=512
    size=n*4
    rng=Random(7228)
    u=rng.uniform
    raster=Image.new('RGBA',(size,size))
    pen=ImageDraw.Draw(raster)
    def stroke(a,b,r,t,pigment):
        v=b-a
        w=1j*v/max(.001,abs(v))
        corners=[(round(q.real*size),round(q.imag*size)) for q in (a+w*r,b+w*t,b-w*t,a-w*r)]
        pen.polygon(corners,fill=tuple(min(255,max(0,int(v*255+.5))) for v in pigment)+(255,))
    def stem(f):
        return complex(.006+f*.836,.497+.024*sin(f*7.2)+.051*sin(f*3.14))
    def branch(points,w,tail,h):
        for i,(p,q) in enumerate(zip(points,points[1:])):
            k=(w-tail)/(len(points)-1)
            stroke(p,q,w-i*k, w-(i+1)*k, (.33*h+.141,.14,1))
            stroke(p,q,(w-i*k)*.48,(w-(i+1)*k)*.42,(.47*h+.21,.13,.89))
    spray=[]
    for side in (-1,1):
        for j in range(6):
            s=.104+j*.136+u(-.039,.027)+side*.027
            p=stem(s)
            size_factor=1.-abs(s-.406)**1.86*1.74
            v=complex(u(.124,.253),side*u(.314,.382))*size_factor
            if side==1:v+=complex(0,-.074)
            h=u(.31,.604)
            spray.append((h,p,v,side))
    def needles(p,v,h,r,j):
        for i in range(23):
            t=u(.0,.93)
            a=p+v*t
            angle=(u(.126,1.64)-.051)*(1 if i%2==0 else -1)
            l=r*u(.465,1.12)
            b=a+v/abs(v)*complex(cos(angle),sin(angle))*l
            # Keep the tips within the padded chart, including the bend.
            if not .018<b.real<.986 or not .021<b.imag<.976:continue
            width=u(.00187,.0045)
            colour=h+u(-.16,.111)+.078*t
            green=u(.31,.87)+.14*(j%3==1)
            middle=a+(b-a)*complex(.506,u(-.119,.097))
            stroke(a,middle,width*.6,width,(colour*.86,green,.02))
            stroke(middle,b,width,.00096,(colour+.081,green,.021))
    branch([stem(i/18) for i in range(19)],.014,.003,.67)
    for h,p,v,side in sorted(spray,key=lambda r:r[0]):
        def off(t):
            return p+v*complex(t,side*.048*sin(4.31*t))
        branch([off(i/8) for i in range(9)],.008,.004,h)
        for j in range(9):
            a=off(.119+j*.108)
            d=(-1 if j%2 else 1)*u(.11,1.049)
            b=v*complex(cos(d),sin(d))*u(.141,.318)
            if j==8:b=.111*v
            branch([a,a+b],.004,.002,h)
            needles(a,b,h+u(-.021,.24),u(.058,.119),j)
    for j in range(9):
        p=stem(.146+.096*j)
        needles(p,complex(.052,u(-.033,.021)),u(.5,.822),.075,j)
    pixels=np.array(raster)
    # Real coverage survives reduction. Dilation of the three tissue
    # channels prevents a dark outline in lower mips.
    alpha=pixels[:,:,3].astype('f4')/255
    packed=pixels[:,:,:3].astype('f4')*alpha[:,:,None]
    a=alpha.reshape(n,4,n,4).mean((1,3))
    colour=packed.reshape(n,4,n,4,3).mean((1,3))/np.maximum(.0001,a[:,:,None])
    row,col=distance_transform_edt(a==0,return_distances=False,return_indices=True)
    data=np.concatenate((colour[row,col],(a*255)[:,:,None]),axis=2)
    path=ROOT/'Design/T_Pines.tga'
    Image.fromarray(np.round(data).astype('u1')).save(path)
    print(path,round(float(a.mean()),3),round(float(a[:,0].mean()),3))
    if (ROOT/'QA/Eaves').exists():
        Image.fromarray(np.round(a*255).astype('u1')).save(ROOT/'QA/Eaves/Needles.png')


if __name__=='__main__':
    build()
