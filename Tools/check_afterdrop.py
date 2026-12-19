"""Independent checks on paired rain contacts in the exported GLB and the roof map."""
from pathlib import Path
import hashlib,json,struct,numpy as np
from PIL import Image
ROOT=Path(__file__).resolve().parents[1]
KIT=ROOT/'SourceAssets/Architecture'

def meshes():
    data=(KIT/'SM_Rain.glb').read_bytes()
    assert hashlib.sha256(data).hexdigest()==json.loads((KIT/'kit.json').read_text())['Rain']['sha256']
    n=struct.unpack_from('<I',data,12)[0]
    doc=json.loads(data[20:20+n])
    for p in doc['meshes'][0]['primitives']:
        def attr(key,k):
            a=doc['accessors'][p['attributes'][key]]
            v=doc['bufferViews'][a['bufferView']]
            assert not v.get('byteStride')
            return np.frombuffer(data,'<f',count=k*a['count'],offset=28+n+v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,4,k)
        yield attr('POSITION',3)[:,:,[0,2,1]],attr('TEXCOORD_0',2)

def audit():
    (rain,st),(points,uv)=meshes()
    assert np.array_equal(uv.astype('f2').astype('f4'),uv)
    pos=rain.astype('d').mean(axis=1)[::4]
    assert np.allclose(rain.astype('d').mean(1)[1::4],pos,atol=1.e-6)
    ids=np.floor(st[::4,0,0])
    count=len(ids)
    band=np.floor(uv[:,:,1]*.5)
    assert np.array_equal(band[:,0],np.repeat(np.arange(4),count))
    assert (np.tile(ids,4)[:,None]==np.floor(uv[:,:,0])).all()
    delta=np.array([(np.mod(uv[:,:,0],1.)-.5)/.375,1.-2.*(uv[:,:,1]-2.*band)]).transpose(1,2,0)*.025
    sign=points.astype('f8')
    sign[:,:,:2]-=delta
    err=abs(sign-np.tile(pos,(4,1))[:,None]).max()
    assert err<.000005,err
    field=ROOT/'Design/T_RainCover.png'
    meta=json.loads((ROOT/'QA/shelter.json').read_text())
    assert meta['sha256']==hashlib.sha256(field.read_bytes()).hexdigest() and meta['passAll']
    mask=np.asarray(Image.open(field)).astype('f8')*(32./65535.)-4.
    lean=np.array([.045,-.019])
    phase=(ids.astype('d')+.5)/256.
    assert abs(pos[:,2]-(24.42-phase*27.)).max()<.000002
    velocity=np.array([1.215,-.513,-27.])
    height=[]
    residuals=[]
    tears=0
    for i in range(-5,9):
        for j in range(-6,6):
            cell=np.array([18.*i,18.*j])
            q=cell+pos[:,:2]+pos[:,2,None]*lean
            grid=(q+[96.,128.])*16.
            k=grid.astype(int)
            active=((grid>=0)&(grid<4096)).all(1)
            z=mask[k[active,1],k[active,0]].clip(min=-1.85)
            hit=np.column_stack([q[active]-z[:,None]*lean,z])
            age=(24.42-z)/27.
            predicted=pos[active]+[*cell,0]+(age-phase[active])[:,None]*velocity
            height.append(z)
            residuals.append(np.linalg.norm(hit-predicted,axis=1))
            # Simulate centimetre vertex rounding at each corner in single precision.
            verts=(points[:count]*100+np.float32([*cell,0])*100)*.01
            start=verts[:,:,:2]-delta[:count]+verts[:,:,2,None]*np.float32(lean)
            lookup=((start+np.float32([96.,128.]))*16).astype(int)
            tears+=int(np.any(lookup!=lookup[:,:1],axis=(1,2)).sum())
    h=np.concatenate(height)
    rate=(.478+.163*np.mod(phase*149.193,1.))*8./9.
    report=dict(contacts_per_cell=count,quads=len(points),max_anchor_mm=float(err*1e3),receiver_tests=len(h),
        max_offset_mm=float(max(u.max() for u in residuals)*1e3),ground=int(np.sum(abs(h)<.07)),canal=int(np.sum(h<-1.84)),
        elevated=int(np.sum(h>1.)),above_range=int(np.sum(h>24.39)),grid_tears=tears,events_per_m2_s=float(rate.sum()/324.))
    print(report)
    assert report['max_offset_mm']<.002 and not tears and not report['above_range']
    (ROOT/'QA/RainContacts.json').write_text(json.dumps(report,indent=2))
if __name__=='__main__':audit()
