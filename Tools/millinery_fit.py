"""Measure the original 18 Tripo bind poses for optional clipped-on headwear.
Metres. Keep geometry relative to the head bone in Unreal's XYZ axes.
"""
from mien_shapes import POSES,ORIGIN,BASIS,UNIT
from mien_study import read_face,view,Bunch,NAMES,ROOT,Image,ImageDraw,np,json
from scipy.ndimage import gaussian_filter1d,maximum_filter1d
import sys,re
out=ROOT/'QA/Millinery'
out.mkdir(exist_ok=True)
def skull(name):
    data=read_face(name)
    s=data.doc['skins'][0]
    i=[data.doc['nodes'][j]['name'] for j in s['joints']].index('Head')
    m=np.linalg.inv(data.g.accessor(s['inverseBindMatrices'])[i].reshape(4,4).T)
    assert np.abs(m[:3,:3]-np.eye(3)).max()<.00001
    head=m[:3,3]
    engine=json.loads((ROOT/'QA'/name/'import.json').read_text())['bones']['Head']
    ue=np.array(list(map(float,re.findall(r'[xyz]: ([-.0-9]+)',engine))))/100
    assert np.max(abs(ue-head[[0,2,1]]))<.00005,(ue,head)
    xyz=data.model.vertices[:,[0,2,1]]-ue
    cfg=POSES[name]
    a=np.mean([cfg.left[:2],cfg.right[:2]],axis=0)
    centre=np.round(data.at,3)+(np.r_[a,0]-ORIGIN)@BASIS.T/UNIT
    eyes=centre[[0,2,1]]-ue
    z=eyes[2]
    cloud=xyz[(abs(xyz[:,2]-z-.016)<.037)&(data.weight>.65)]
    box=np.quantile(cloud,[.025,.975],axis=0)
    centre=np.array([eyes[0],box[:,1].mean(),z])
    cloud=xyz[(data.weight>.45)&(xyz[:,2]>z-.07)]-centre
    return data,ue,centre,cloud
def slices(name):
    data,origin,c,p=skull(name)
    xyz=data.model.vertices[:,[0,2,1]]-origin-c
    tri=xyz[data.model.faces[np.any(data.weight[data.model.faces]>.39,axis=1)]]
    tri=tri[tri[:,:,2].max(1)>=-.008]
    levels=np.arange(0,.251,.005)
    angles=np.arange(48)*np.pi/24
    rays=np.stack([np.cos(angles),np.sin(angles)],axis=1)
    def cross(a,b):return a[...,0]*b[...,1]-a[...,1]*b[...,0]
    def ring(h):
        pts=tri[(tri[:,:,2].max(1)>=h)&(tri[:,:,2].min(1)<h)]
        if not len(pts):return np.zeros(len(rays))
        a,b=pts,np.roll(pts,1,axis=1)
        ok=(a[:,:,2]<h)!=(b[:,:,2]<h)
        a,b=a[ok],b[ok]
        pairs=(a[:,:2]+(b-a)[:,:2]*((h-a[:,2:])/(b-a)[:,2:])).reshape(-1,2,2)
        a=pairs[:,0,None,:]
        b=pairs[:,1,None,:]-a
        den=cross(rays,b)
        den=np.where(abs(den)<1e-11,1,den)
        dist=cross(a,b)/den
        along=cross(a,rays)/den
        return np.where((along>=0)&(along<=1),dist,0.).max(axis=0)
    rings=np.stack([ring(h) for h in levels])
    # Bias curves towards the outer envelope to include a seam allowance.
    around=maximum_filter1d(rings,3,axis=0)
    soft=gaussian_filter1d(around,1.36,axis=1,mode='wrap')
    envelope=np.maximum(around*.27+soft*.73,around-.0026)
    tight=np.maximum(gaussian_filter1d(rings,1.,axis=1,mode='wrap'),rings-.003)
    result=dict(head=origin.round(6).tolist(),centre=c.round(6).tolist(),crown=round(float(p[:,2].max()),6),
          envelope=envelope.round(5).tolist(),tight=tight.round(5).tolist(),slices=rings.round(5).tolist())
    return result
def export():
    names=[n for n in NAMES if n!='FerryRunner']
    table={n:slices(n) for n in names}
    for n,q in table.items():
        print(n,q['crown'],np.array(q['envelope'])[10].min().round(4),np.array(q['envelope'])[10].max().round(4))
    (ROOT/'Design/fillets.json').write_text(json.dumps(table,separators=(',',':')))
def study(names):
    size=190
    cols=3
    panel=Image.new('RGB',(cols*(size*2+3),((len(names)+cols-1)//cols)*(size+2)),'#172128')
    paint=ImageDraw.Draw(panel)
    positions={}
    for i,name in enumerate(names):
        data,origin,c,p=skull(name)
        print(name,'%.3f'%p[:,2].max(),flush=True)
        at=origin+c+[0,0,.026]
        at=at[[0,2,1]]
        xx=i%cols*(size*2+3)
        yy=i//cols*(size+2)
        for j,angle in enumerate((0,90)):
            f=view(Bunch(geometry={'body':data.model}),angle,at,.413,size,size)
            panel.paste(f,(xx+j*size,yy))
        paint.text((xx+4,yy+5),name,fill=(238,215,163))
        positions[name]=dict(head=origin.tolist(),centre=c.tolist(),crown=float(p[:,2].max()))
    panel.save(out/'Study.jpg',quality=93)
    (out/'Centres.json').write_text(json.dumps(positions,indent=1))
if __name__=='__main__':
    if '--export' in sys.argv:export()
    else:study(sys.argv[1:] or [n for n in NAMES if n!='FerryRunner'])
