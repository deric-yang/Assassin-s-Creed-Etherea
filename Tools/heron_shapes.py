"""Speech, blinks, grip and the original PBR set. Rebuild after heron_bind."""
from heron_bind import *
import mien_shapes as ms
from stride_handle import drum,evaluate,mallet
from stride_palm import close_hand,pinch
from stride_grasp import curve
from press_grip import hold,corner

def build():
    ms.POSES[HERO]=ms.Features((152.6,306.82,25.2,-.4,.49),
        (116.5,222.,15.7,9.,1.6,1.1),(189.,222.,15.6,9.,-1.8,.95),.905)
    rec=ms.write(HERO,'Tailored','Mien',reference='Tailored')
    base=Rig(HERO,'Tailored')
    r=Rig(HERO,'MienTailored')
    doc=deepcopy(r.g.doc);buf=bytearray(r.g.binary)
    mesh=doc['meshes'][0];face=mesh['primitives'][0]
    N=normals(r.v,r.tri)
    output=FOLDER/'Flow'
    output.mkdir(exist_ok=True)
    for s in SIDES:
        for mode in ['Relax','Close','Mallet','Corner']+(['Pinch','Block','Jian'] if s=='r' else []):
            key=mode+s.upper()
            if mode in ('Mallet','Jian'):
                delta=drum(r,s)
                if mode=='Jian':
                    # A tied grip is thinner than the drumstick. Close the
                    # inner surfaces radially without moving the wrist.
                    origin=r.P['hand_'+s]+mallet(s)
                    local=r.v+delta-origin
                    radius=mag(local[:,:2])
                    taper=.00265*smooth(.056,.032,radius)*smooth(.38,.94,r.weight(['hand_'+s]))
                    delta[:,:2]-=unit(local[:,:2])*taper[:,None]
                lo,inside=evaluate(r,s,delta)
                print('contact',key,round(inside,4))
            elif mode=='Close':delta=close_hand(r,s)
            elif mode=='Pinch':delta,_=pinch(r,'r',(9.33,-5.61,5.052),1)
            elif mode=='Corner':
                delta,pad,width=corner(r,s)
                print('index and thumb',s,pad*100,width)
            elif mode=='Block':delta=hold(r)
            else:delta=curve(r,s,False)
            change=normals(r.v+delta,r.tri)-N
            mask=smooth(.000021,.00107,mag(delta))
            dn=unit(r.n+change*mask[:,None])-r.n
            assert np.isfinite(delta).all() and np.isfinite(dn).all()
            face['targets'].append(dict(POSITION=add(doc,buf,delta),NORMAL=add(doc,buf,dn)))
            mesh['extras']['targetNames'].append(key)
            mesh['weights'].append(0.)
    digest=serialize(doc,buf,output/(HERO+'.glb'))
    materials=[]
    for im,key,suffix in zip(base.g.doc['images'],['Normal','Colour','ORM'],['png','jpg','jpg']):
        view=base.g.doc['bufferViews'][im['bufferView']]
        start=view['byteOffset']
        raw=base.g.binary[start:start+view['byteLength']]
        path=output/('T_Heron'+key+'.'+suffix)
        path.write_bytes(raw)
        materials.append(dict(name=path.stem,path=path.name,sha256=hashlib.sha256(raw).hexdigest()))
    manifest=dict(sha256=digest,targets=mesh['extras']['targetNames'],landmarks=rec['landmarks'],
        height_cm=r.h*100,bones=len(r.names),vertices=len(r.v),triangles=len(r.tri),textures=materials)
    (output/'body.json').write_text(json.dumps(manifest,indent=2))
    print('Saved',HERO,digest,len(manifest['targets']))
if __name__=='__main__':build()
