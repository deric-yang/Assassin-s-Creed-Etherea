"""Export in skeletal component space. No run-time hand or cloth solves.
Each costume is an independent, bounded, compressed neighbourhood asset.
Frame k wraps directly into frame zero. Separate 60 Hz face/prop timing.
"""
import struct,zlib,hashlib,json,sys
from pathlib import Path
from silk_proof import build,PARTS,OUT,ROOT
from silk_drape import Tailor
from silk_score import *
STACK=ROOT/'Content/River/Data/Chamber'
MAGIC=0x534c4b31
OBJECTS=['','SilkEwer','SilkKettle','SilkFan','BowerHarp','SilkFlute','HalfScull','ColdShackle','SecretHatch','SpringBaton','SpringFolio','SpringTowel']
SWAP=np.eye(3)[[0,2,1]]
B=np.array([[0.,-1,0],[0,0,1],[1,0,0]])
def join(parts,n,layer,clip):
    verts=0
    nodes=[];indices=[];uv=[];shades=[];stitches=[];peaks=[]
    for kind,v,tex,f,rgb,closed in parts:
        if kind!=layer:continue
        n,h,w,_=v.shape
        nodes.append(v.reshape(n,-1,3))
        indices.append(f+verts)
        uv.append(tex.reshape(-1,2))
        shades.append(rgb.reshape(-1,3))
        if closed:
            for k in range(h):stitches.append([verts+k*w,verts+(k+1)*w-1])
        verts+=h*w
        delta=mag(v-np.roll(v,1,axis=0))
        peak=int(np.unravel_index(np.argmax(delta),delta.shape)[0])
        peaks.append([h,w,round(float(delta.max()),5),peak])
    ps=np.concatenate(nodes,axis=1)
    uv=np.concatenate(uv)
    c=np.concatenate(shades)
    tri=np.concatenate(indices)
    if layer==0 and clip in ('SilkWine','SilkTea','RougeWine'):
        c[-70:]=[.82,.648,.302] if clip=='SilkTea' else [.986,.836,.584]
    assert np.isfinite(ps).all() and np.isfinite(c).all()
    assert ps[:,:,1].min()>-.041
    # Millimetre quarters. Quantise and difference adjacent frames before
    # compression to keep a small disk footprint at full choreography rate.
    a=np.rint(ps[:,:,[0,2,1]]*4000.).astype('<i2')
    a[1:]=a[1:]-a[:-1]
    raw=struct.pack('<3I',verts,tri.size,len(stitches))
    raw+=tri.astype('<u2').tobytes()
    raw+=np.array(stitches,dtype='<u2').tobytes()
    raw+=uv.astype('<f4').tobytes()
    raw+=np.rint(np.power(np.clip(c,0.,1.),2.19)*255.).astype('u1').tobytes()
    raw+=a.tobytes()
    assert mag(np.cumsum(a,axis=0)/4000.-ps[:,:,[0,2,1]]).max()<.00022
    info=dict(vertices=verts,triangles=tri.size//3,panels=peaks,bottom=float(ps[:,:,1].min()))
    return raw,info
def encode(name,actor=None):
    s=build(name) if actor is None else actor
    m=s.finish()
    finish=getattr(s.spec,'dress','') if hasattr(s,'spec') else ''
    layers=1 if finish=='stream' else 2 if finish or (actor is None and name!='SilkPatron') else 0
    data=Tailor(s,m) if layers else None
    step=data.step if layers else 1
    n=(s.frames-1)//step
    array=np.zeros((s.frames-1,9),dtype='<f4')
    array[:,0]=s.fingers('l')[:-1]
    array[:,1]=s.fingers('r')[:-1]
    scale=1.
    prop=''
    if s.props:
        (prop,(p,q,scale)),=[(k,v)for k,v in s.props.items() if k!='SpringTwin']
        array[:,2:5]=p[:-1]@SWAP.T*100.
        array[:,5:]=R.from_matrix(SWAP@q[:-1]@B).as_quat()
        assert np.max(mag(p[1:]-p[:-1]))<.052
    else:array[:,-1]=1.
    raw=array.tobytes()
    if prop=='SpringBaton':
        p,q,size=s.props['SpringTwin']
        assert size==scale and np.max(mag(p[1:]-p[:-1]))<.052
        raw+=np.column_stack((p[:-1]@SWAP.T*100.,R.from_matrix(SWAP@q[:-1]@B).as_quat())).astype('<f4').tobytes()
    details=[]
    for ix in range(layers):
        content,row=join(data.parts,n,ix,name)
        raw+=content
        details.append(row)
    # Validate the actor order and CRC on each lazy load.
    body=zlib.compress(raw,7)
    stamp=zlib.crc32(name.encode('ascii'))
    h=struct.pack('<8If',MAGIC,stamp,n,step,layers,OBJECTS.index(prop),len(raw),zlib.crc32(raw),scale)
    rawfile=h+body
    assert zlib.decompress(body)==raw and len(raw)<32*1024*1024
    path=STACK/(name+'.bin')
    path.parent.mkdir(exist_ok=True,parents=True)
    path.write_bytes(rawfile)
    info=dict(seconds=(s.frames-1)/60. if actor is not None else TIME[name],item=prop,scale=scale,step=step,frames=n,sections=details,
              sha256=hashlib.sha256(rawfile).hexdigest(),raw=len(raw),size=len(rawfile))
    dest=OUT/('Roll'+name+'.json')
    dest.write_text(json.dumps(info,indent=2))
    print(name,n,len(raw),len(rawfile),[max((x[2:] for x in v['panels']))for v in details],flush=True)
if __name__=='__main__':
    for name in sys.argv[1:] or PARTS:encode(name)
