"""One linear cover field shared by the road shader, shoes and planting.
One texel covers 18.75 by 15.625 cm. North is row zero, no mip levels.
Run with ordinary Python before rebuilding the dressed map and M_Street.
"""
from pathlib import Path
import hashlib,json
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
from placement import Layout,Scheme
from sutra_plan import COURTS,from_city
ROOT=Path(__file__).resolve().parents[1]
SIZE=2048
WIDTH,HEIGHT=384.,320.
def smooth(a,b,value):
    u=np.clip((value-a)/(b-a),0.,1.)
    return u*u*(3.-2.*u)
def build():
    plan=Scheme(Layout())
    t=(np.arange(SIZE,dtype=np.float32)+.5)/SIZE-.5
    x,y=t[None,:]*WIDTH,t[:,None]*HEIGHT
    ax=np.abs(x)
    rng=np.random.default_rng(129045)
    def soil(scale):
        r=gaussian_filter(rng.standard_normal((SIZE,SIZE),dtype=np.float32),scale)
        return r/r.std()
    edge=soil(1.41)*.138+soil(4.67)*.239+soil(13.)*.413
    out=19.65+np.sin(y*.209)*.894+np.cos(y*.41+x*.976)*.346+edge
    # Leave dressed stones at the market approaches. Vary both shoulders
    # of the clay track and run it round the mouth of the dyer's channel.
    bank=(1.-smooth(-.91,.76,ax-out))*smooth(12.43,13.41,ax)
    bank*=smooth(4.29,5.91,np.abs(y)+edge*.448)
    bank*=smooth(2.51,4.27,np.abs(y+62.)+edge*.36)
    dyer=(1.-smooth(4.16,5.73,np.abs(y-41.)+edge))*smooth(12.,15.,-x)*(1.-smooth(57.,60.,-x))
    dyer*=smooth(2.14,2.64,np.abs(x+47.5))*smooth(1.32,2.01,np.abs(x+34.17))
    dyer*=smooth(2.22,2.70,np.abs(y-41.))
    field=np.maximum(bank,dyer)
    # Garden earth and the orchard road. Keep a paved crossing at the gate
    # and exposed courts in front of each stone plinth.
    outskirts=np.maximum(smooth(81.,87.,y),smooth(87.,93.,-y))
    outskirts=np.maximum(outskirts,smooth(72.,77.,-x))
    outskirts=np.maximum(outskirts,smooth(126.,135.,x))
    for n,site in enumerate(COURTS):
        u,v=from_city(site,(x,y))
        d=site[3]
        walk=1.-smooth(1.96,3.41,np.abs(v-site[4])+.64*edge)
        if n==2:walk=walk*(1.-smooth(15.,19.,u)*smooth(1.,5.,d-u))
        court=1.-smooth(6.28,7.51,np.maximum(np.abs(u),np.abs(v))+.5*edge)
        outskirts*=1.-np.maximum(court,walk*smooth(4.,6.,u)*(1.-smooth(d,d+1.65,u)))
    field=np.maximum(field,outskirts)
    roads=[o for o in plan.things if o['mesh'].startswith('Stoneway')]
    assert roads
    for o in roads:
        a,b,_=o['p'];w,h,_=o['scale'];w*=3.6;h*=4.32
        if o['yaw']%180:w,h=h,w
        cols=np.flatnonzero(np.abs(x[0]-a)<=w+2.)
        rows=np.flatnonzero(np.abs(y[:,0]-b)<=h+2.)
        j=np.ix_(rows,cols)
        dist=np.maximum(abs(x[:,cols]-a)-w,abs(y[rows]-b)-h)
        field[j]*=smooth(.104,.54,dist)
        assert field[j][dist<=0.].max()==0.
    # Also read by River::Soil. Leave an irregular dusty seam just
    # outside the paving. The last texel is clamped beyond the survey,
    # so ease back to the natural surface along the south limit.
    from forks import PAVING
    for width,coords in PAVING:
        for (a,b),(u,v) in zip(coords,coords[1:]):
            dx,dy=u-a,v-b
            cols=np.flatnonzero((x[0]>min(a,u)-width-1)&(x[0]<max(a,u)+width+1))
            rows=np.flatnonzero((y[:,0]>min(b,v)-width-1)&(y[:,0]<max(b,v)+width+1))
            j=np.ix_(rows,cols)
            px=x[:,cols]-a;py=y[rows]-b
            mu=np.clip((px*dx+py*dy)/(dx*dx+dy*dy),0.,1.)
            r=np.hypot(px-mu*dx,py-mu*dy)-.51*width+edge[j]*.283
            field[j]*=np.maximum(smooth(-.035,.45,r),smooth(158.1,159.87,y[rows]))
    data=np.rint(field*255.).astype('uint8')
    out=ROOT/'Content/River/Data/Loam.bin'
    out.write_bytes(data.tobytes())
    Image.fromarray(data).save(ROOT/'Design/T_Loam.png')
    assert Image.open(ROOT/'Design/T_Loam.png').tobytes()==out.read_bytes()
    receipt=dict(size=SIZE,span=[WIDTH,HEIGHT],digest=hashlib.sha256(data.tobytes()).hexdigest(),
        area_m2=round(float(np.count_nonzero(data>=128))*HEIGHT*WIDTH/SIZE**2,2),slabs=len(roads))
    print(receipt)
    (ROOT/'QA').mkdir(exist_ok=True)
    (ROOT/'QA/Loam.json').write_text(json.dumps(receipt,indent=1))
if __name__=='__main__':build()
