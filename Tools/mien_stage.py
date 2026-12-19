"""Prepare a portable, editable rehearsal using the in-game 60 Hz samples.
Keep the game mesh and the library untouched. Put interchange files in QA.
"""
import csv,json,sys,hashlib,struct,pathlib,argparse,math,copy
import numpy as np
from mien_lens import PIX,gl,Image,GLB,ROOT,ROOTS
import mien_eye
from weave_motion import serialize
STAGE=ROOT/'QA/Mien/Stage'
VO=ROOT/'SourceAssets/Audio/Prepared'
ORDER=['B221','B217','B218','B222','B219','B220']
def tables():
    residents=json.loads((ROOT/'Content/River/Data/Riverfolk.json').read_text())['residents']
    people={r['id']:r for r in residents}
    owner={k:k for k in people}
    captions={k:r['line'] for k,r in people.items()}
    with (ROOT/'Design/encounters.tsv').open(encoding='utf-8-sig') as f:
        for r in csv.DictReader(f,delimiter='|'):
            owner[r['Id']]=r['Owner']
            captions[r['Id']]=r['Subtitle']
    return people,owner,captions
def archive():
    data=(ROOT/'Content/River/Data/Mien.bin').read_bytes()
    receipt=json.loads((ROOT/'QA/Mien/Cues.json').read_text(encoding='utf8'))
    assert hashlib.sha256(data).hexdigest()==receipt['sha256']
    magic,hz,count=struct.unpack_from('<4sHH',data)
    assert magic==b'VIS1' and hz==60
    i=8
    def name():
        nonlocal i
        n=data[i]
        i+=n+1
        return data[i-n:i].decode('ascii')
    actors=[name() for _ in range(count)]
    num=struct.unpack_from('<H',data,i)[0];i+=2
    scores={}
    for _ in range(num):
        key=name()
        frames=struct.unpack_from('<H',data,i)[0];i+=2
        assert key not in scores
        a=np.frombuffer(data,dtype=np.uint8,count=frames*4,offset=i).reshape(-1,4)
        i+=frames*4
        q=receipt['cues'][key]
        assert frames==q['frames'] and a[-1].max()==0
        assert hashlib.sha256((VO/('VO_'+key+'.wav')).read_bytes()).hexdigest()==q['sha256']
        scores[key]=a
    assert i==len(data) and len(actors)==len(set(actors))
    assert sorted(actors)==sorted(tables()[0]) and sorted(scores)==sorted(tables()[1])
    return scores,receipt
def combine(name,alias,child=False,legacy=False):
    plain=GLB(ROOTS/name/('Prepared/r01' if legacy else 'Prepared/Flow')/(name+'.glb'))
    if child:
        # The child has her own bone lengths, expression deltas and gesture
        # bank. Only the three source PBR maps come from the adult rig.
        small=GLB(ROOTS/name/'Prepared/SmallFlow'/(name+'.glb'))
        doc=copy.deepcopy(small.doc)
        data=bytearray(small.binary)
        for key in ('materials','images','textures','samplers'):
            doc[key]=copy.deepcopy(plain.doc[key])
        for image in doc['images']:
            source=plain.doc['bufferViews'][image['bufferView']]
            start=source.get('byteOffset',0)
            n=source['byteLength']
            data.extend(b'\0'*(-len(data)%4))
            image['bufferView']=len(doc['bufferViews'])
            doc['bufferViews'].append(dict(buffer=0,byteOffset=len(data),byteLength=n))
            data.extend(plain.binary[start:start+n])
        doc['animations']=[a for a in doc['animations'] if a['name'] in ('Talk','Rest','Call')]
        assert len(doc['animations'])==3 and len(doc['meshes'][0]['weights'])==9
        return serialize(doc,data,STAGE/(alias+'.glb'))
    mien=GLB(ROOTS/name/'Prepared/Mien'/(name+'.glb'))
    doc=copy.deepcopy(plain.doc)
    assert doc['nodes']==mien.doc['nodes']
    data=bytearray(plain.binary)
    data.extend(b'\0'*((-len(data))%4))
    offset=len(data)
    data.extend(mien.binary)
    shift=len(doc['bufferViews'])
    for view in copy.deepcopy(mien.doc['bufferViews']):
        view['byteOffset']=view.get('byteOffset',0)+offset
        doc['bufferViews'].append(view)
    more=len(doc['accessors'])
    for attr in copy.deepcopy(mien.doc['accessors']):
        attr['bufferView']+=shift
        doc['accessors'].append(attr)
    mesh=copy.deepcopy(mien.doc['meshes'][0])
    prim=mesh['primitives'][0]
    for attr in [prim['attributes'],*prim['targets']]:
        for key in attr:attr[key]+=more
    prim['indices']+=more
    doc['meshes']=[mesh]
    doc['animations']=[a for a in doc['animations'] if a['name'] in ('Talk','Rest','Call')]
    assert len(doc['animations'])==3
    return serialize(doc,data,STAGE/(alias+'.glb'))
def shade(ctx,dims,key,cfg=None):
    # Bake the procedural eye or mouth colour layer from the same
    # equations as the material graph. The PBR texture stays separate.
    vertex="""#version 330
out vec2 uv;
void main(){
 vec2 p=vec2(float((gl_VertexID<<1)&2),float(gl_VertexID&2));
 gl_Position=vec4(p*2.-1.,0.,1.);
 uv=p;
}"""
    prefix=PIX[PIX.index('#define lerp'):PIX.index('void main()')]
    prefix=prefix.replace('@EYE',mien_eye.style(cfg) if cfg else 'return vec4(Source,0.);')
    prefix=prefix.replace('@ARCH',mien_eye.ARCH)
    fragment="""#version 330
in vec2 uv;
out vec4 Pixel;
const float GazeH=0.;
const float GazeV=0.;
"""+prefix
    if cfg:
        fragment+="""
void main(){
 vec2 coord=(uv*vec2(288.,360.)+vec2(18.,0.)-vec2(162.,180.))/256.;
 vec3 a=expression(vec2(-1.,0.),coord,vec3(0.)).rgb;
 vec3 b=expression(vec2(-1.,0.),coord,vec3(1.)).rgb;
 float k=clamp(1.-(b.r-a.r),0.,1.);
 Pixel=vec4(pow(max(a,vec3(.0))/max(.001,k),vec3(.4545454)),k);
}"""
    else:
        fragment+="""
void main(){
 vec3 c=colour(vec2(uv.x*8.,uv.y),vec3(0.));
 Pixel=vec4(pow(c,vec3(.4545454)),1.);
}"""
    with ctx.scope(framebuffer=(target:=ctx.simple_framebuffer(dims,components=4))):
        prog=ctx.program(vertex_shader=vertex,fragment_shader=fragment)
        vao=ctx.vertex_array(prog,[])
        target.use()
        target.clear()
        vao.render(vertices=3)
        img=Image.frombytes('RGBA',dims,target.read(components=4,alignment=1))
        img.save(STAGE/(key+'.png'))
        vao.release()
        prog.release()
    target.release()
def fnoise(serial,t):
    x=(serial*0x9e3779b1+t*0x85ebca6b)&0xffffffff
    x=((x^(x>>16))*0x7feb352d)&0xffffffff
    return ((x^(x>>15))&65535)/65535.
def blink(serial,n):
    t=np.arange(n)/60.
    def ease(a,b):
        x=np.clip((t-a)/(b-a),0.,1.)
        return x*x*(3.-2.*x)
    x=.7+.91*fnoise(serial,0)
    out=np.zeros_like(t)
    i=1
    while x<t[-1]:
        out+=ease(x,x+.065)*(1.-ease(x+.092,x+.213))
        gap=fnoise(serial,i)
        x+=.213+(.257 if gap<.059 else 1.997+3.713*gap)
        i+=1
    return np.minimum(255.,np.rint(out*255.)).astype('u1')
def prepare(order,legacy=False):
    STAGE.mkdir(exist_ok=True,parents=True)
    cast,owner,copy=tables()
    scores,receipt=archive()
    print('checked',len(cast),'people',len(scores),'scores and wave files')
    ctx=gl.create_standalone_context(require=330)
    shade(ctx,(768,128),'Arch')
    actors={}
    shots=[]
    pos=1
    for item in order:
        actor=cast[owner[item]]
        name=actor['skin']
        key=actor['id']
        base=ROOTS/name/'Prepared/Mien'
        small=actor.get('child',False)
        alias=name+('Child' if small else '')
        if alias not in actors:
            info=json.loads((base/'measurements.json').read_text(encoding='utf8'))
            digest=combine(name,alias,small,legacy)
            print(name,digest[:10],flush=True)
            source=base if not small else base.parent/'SmallFlow'
            rig='r01' if legacy else 'Flow'
            sequence=base.parent/('SmallFlow' if small else rig)/(name+'.glb')
            actors[alias]={'compiled':digest,'mesh':hashlib.sha256((source/(name+'.glb')).read_bytes()).hexdigest(),
                           'animations':hashlib.sha256(sequence.read_bytes()).hexdigest(),'skin':name,'small':small}
            shade(ctx,(768,960),name,info['landmarks'])
        data=scores[item]
        tail=38
        pre=25
        count=len(data)+tail+pre
        track=np.zeros((count,5),np.uint8)
        track[pre:pre+len(data),:4]=data
        track[:,4]=blink(int(key[1:]),count)
        # Include a one-frame de-click ramp before an abrupt vowel.
        if data[0].max()>0:
            track[pre-2,:4]=data[0]//4
            track[pre-1,:4]=data[0]*.587
        frames=receipt['cues'][item]
        shots.append(dict(entry=actor,key=item,alias=alias,start=pos,span=count,at=pos+pre,caption=copy[item],
                          voice=frames['sha256'],peaks=frames['syllables'],
                          tracks=track.tolist(),play=len(data)))
        pos+=count
    ctx.release()
    reel=dict(hz=60,frames=pos-1,actors=actors,shots=shots,source=receipt['sha256'],
              curves=receipt['channels']+['Blink'])
    (STAGE/'Read.json').write_text(json.dumps(reel,ensure_ascii=False,indent=1),encoding='utf-8')
    print(pos-1,'frames',len(actors),'models')
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('readers',nargs='*')
    parser.add_argument('--stage',default='Stage',type=lambda s:s if s.isalnum() else parser.error('Invalid directory'))
    parser.add_argument('--original',action='store_true')
    opts=parser.parse_args()
    STAGE=STAGE.parent/opts.stage
    prepare(opts.readers or ORDER,opts.original)
