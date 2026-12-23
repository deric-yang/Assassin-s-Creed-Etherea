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
    far=ROOT/'Design/T_HighCover.png'
    record=json.loads((ROOT/'QA/highcover.json').read_text())
    assert record['sha256']==hashlib.sha256(far.read_bytes()).hexdigest() and record['passAll']
    upper=np.asarray(Image.open(far)).astype('f4')*(72./65535.)-4.
    mask=np.asarray(Image.open(field)).astype('f8')*(32./65535.)-4.
    lean=np.array([.045,-.019])
    phase=(ids.astype('d')+.5)/256.
    assert abs(pos[:,2]-(24.42-phase*27.)).max()<.000002
    velocity=np.array([1.215,-.513,-27.])
    height=[]
    residuals=[]
    tears=0
    tier_errors=0
    transfers=0
    max_jump=0.
    wraps=0
    max_wrap_alpha=0.
    for i in range(-12,12):
        for j in range(-12,12):
            cell=np.array([18.*i,18.*j])
            q=cell+pos[:,:2]+pos[:,2,None]*lean
            use_far=(q[:,0]<-69.)|(q[:,0]>156.)|(abs(q[:,1])>94.)
            addresses=np.where(use_far[:,None],(q+256.)*8.,(q+[96.,128.])*16.)
            u,v=addresses.astype(int).T
            z=np.where(use_far,upper[v,u],mask[v,u]).clip(min=-1.85)
            hit=np.column_stack([q-z[:,None]*lean,z])
            # Put the eye 1.75 m over each actual contact. Compare the instant of impact
            # with the same world line in the next camera band, including high bells.
            tier=np.maximum(0,np.rint((z+1.75-10.92)/3.))
            instant=np.mod((24.42-z)/27.,1.)
            def at(n):
                offset=3.*n[:,None]*np.array([-.045,.019,1.])
                age=np.mod(instant+n/9.,1.)
                return pos+[*cell,0]+offset+(age-phase)[:,None]*velocity
            predicted=at(tier)
            next_band=at(tier+1)
            transfers+=int(np.sum(tier>0))
            # A periodic sheet really does wrap by 27 m at the bottom of
            # its column. Both ends must be fully faded before a tier changes.
            seam=12.42+tier*3.
            delta_z=np.abs(predicted[:,2]-next_band[:,2])
            wrapped=delta_z>20.
            wraps+=int(wrapped.sum())
            for point in [predicted,next_band]:
                v=np.clip((np.abs(point[:,2]-seam)-9.)/2.6,0.,1.)
                alpha=1.-v*v*(3.-2.*v)
                max_wrap_alpha=max(max_wrap_alpha,float(alpha[wrapped].max(initial=0.)))
            assert np.allclose(delta_z[wrapped],27.)
            max_jump=max(max_jump,np.abs(predicted-next_band)[~wrapped].max(initial=0.))
            height.append(z)
            residuals.append(np.linalg.norm(hit-predicted,axis=1))
            # Simulate centimetre vertex rounding on all four contact corners
            # at this height, including the phase-preserving wind translation.
            offset=np.column_stack([cell[0]-tier*.135,cell[1]+tier*.057,tier*3.])
            verts=(points[:count]*100+np.float32(offset[:,None,:]*100))*.01
            start=verts[:,:,:2]-delta[:count]+verts[:,:,2,None]*np.float32(lean)
            lookup=np.where(use_far[:,None,None],(start+256.)*8.,(start+np.float32([96.,128.]))*16.).astype(int)
            tears+=int(np.any(lookup!=addresses[:,None,:].astype(int),axis=(1,2)).sum())
            original=(rain[::4,:,2]*100+np.float32(offset[:,2,None]*100))*.01
            tier_errors+=int(np.sum(np.rint((original-24.42+27.*phase[:,None])/3.)!=tier[:,None]))
    h=np.concatenate(height)
    rate=(.478+.163*np.mod(phase*149.193,1.))*8./9.
    report=dict(contacts_per_cell=count,quads=len(points),max_anchor_mm=float(err*1e3),receiver_tests=len(h),
        max_offset_mm=float(max(u.max() for u in residuals)*1e3),ground=int(np.sum(abs(h)<.07)),canal=int(np.sum(h<-1.84)),
        elevated=int(np.sum(h>1.)),above_sheet=int(np.sum(h>24.42)),above_bell=int(np.sum(h>57.)),transfers=transfers,
        max_jump_mm=float(max_jump*1000),wraps=wraps,max_wrap_alpha=max_wrap_alpha,tier_errors=tier_errors,grid_tears=tears,events_per_m2_s=float(rate.sum()/324.))
    print(report)
    assert report['max_offset_mm']<.002 and not tears and not tier_errors and max_jump<.000002
    assert wraps>0 and max_wrap_alpha==0.
    assert report['above_bell']>50 and report['above_sheet']>1000 and transfers>3000
    (ROOT/'QA/RainContacts.json').write_text(json.dumps(report,indent=2))
if __name__=='__main__':audit()
