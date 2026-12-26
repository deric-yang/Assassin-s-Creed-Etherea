"""Bake top height along the falling rain vector from the actual Blender triangles.
Run in Local/py, not in Unreal's interpreter. Writes a 16-bit, linear height field.
A world point travelling (+.045, -.019, -1) maps to a stationary texel.
"""
from pathlib import Path
from collections import defaultdict
import math,struct,json,hashlib
from placement import Layout,Scheme,EFFECTS,ROOT
from math import sin,cos,radians
import numpy as np
import moderngl as gl
from PIL import Image

KIT=ROOT/'SourceAssets/Architecture'
SIZE=4096
EXTENT=256.
LEFT=-96.
NORTH=-128.
MINZ=-4.
HEIGHT=32.
LEAN=(.045,-.019)
# Transparent trees should drip. The distant hills, runoff and lights do not shelter a walker.
IGNORE={'setts','garden','botany','weather','raincraft','eaves','horizon','ridge','reach','pool','courier'}
VERTEX="""#version 330
in vec3 pos;
uniform mat4 place;
uniform vec2 shear;
out float roof;
void main(){
    vec3 p=(place*vec4(pos,1)).xyz;
    vec2 n=(p.xy+p.z*shear-vec2(-96,-128))/256.;
    roof=(p.z+4.)/32.;
    gl_Position=vec4(n*2.-1.,1.-2.*roof,1.);
}"""
FRAGMENT="""#version 330
in float roof;
out float coverage;
void main(){coverage=roof;}"""

def pose(p,yaw=0.,pitch=0.,roll=0.,scale=(1.,1.,1.),**ignore):
    # Matches Tools/city.py after reflecting the local and world Y axes.
    a,b,c=map(radians,(yaw,-pitch,-roll))
    rz=np.array(((cos(a),-sin(a),0),(sin(a),cos(a),0),(0,0,1)))
    ry=np.array(((cos(b),0,sin(b)),(0,1,0),(-sin(b),0,cos(b))))
    rx=np.array(((1,0,0),(0,cos(c),-sin(c)),(0,sin(c),cos(c))))
    tr=np.eye(4,dtype='f4')
    tr[:3,:3]=rz@ry@rx@np.diag(scale)
    tr[:3,3]=p
    return tr.T.copy().tobytes()

def glb(key,rec):
    f=(KIT/('SM_'+key+'.glb')).read_bytes()
    assert hashlib.sha256(f).hexdigest()==rec['sha256'],key
    block=struct.unpack_from('<I',f,12)[0]
    doc=json.loads(f[20:20+block])
    assert len(doc['nodes'])==1 and not (set(doc['nodes'][0])&{'rotation','translation','matrix','scale'}),key
    def field(n):
        acc=doc['accessors'][n]
        view=doc['bufferViews'][acc['bufferView']]
        assert not view.get('byteStride')
        cols={'SCALAR':1,'VEC3':3}[acc['type']]
        code={5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[acc['componentType']]
        off=28+block+acc.get('byteOffset',0)+view.get('byteOffset',0)
        return np.frombuffer(f,dtype=code,count=acc['count']*cols,offset=off).reshape(-1,cols)
    v=[];indices=[];base=0
    for g in doc['meshes'][0]['primitives']:
        assert g.get('mode',4)==4
        pts=field(g['attributes']['POSITION'])[:,[0,2,1]]
        idx=field(g['indices']).reshape(-1).astype('u4')
        assert idx.max()<len(pts)
        v.append(pts);indices.append(idx+base);base+=len(pts)
    return np.ascontiguousarray(np.concatenate(v)),np.concatenate(indices)

def cube():
    pts=[(i*.5,j*.5,k*.5) for i in (-1,1) for j in (-1,1) for k in (-1,1)]
    return np.array(pts,dtype='f4'),np.array([1,5,7,1,7,3],dtype='u4')

def tap(mask,x,y,z=0):
    i=int(SIZE*(x+z*LEAN[0]-LEFT)/EXTENT)
    j=int(SIZE*(y+z*LEAN[1]-NORTH)/EXTENT)
    return int(mask[j,i])*HEIGHT/65535.+MINZ
def checks(mask):
    from dye_yard import steps
    tread=next(z for x,y,z,w,run,h in steps('Rack') if abs(20.827-y)<run/2)
    samples={
        'festival crown':(120.34,36.,12.,14.982,15.734),
        'festival rear deck':(124.963,36.,5.,4.88,4.986),
        'festival arch':(120.392,31.,6.,10.51,11.119),
        'festival west basin':(116.105,33.06,.7,.59,.652),
        'festival east basin':(116.109,38.937,.7,.59,.652),
        'festival open apron':(116.546,36.,1.738,-.071,.137),
        'festival dragon shelter':(117.523,44.09,1.1,9.51,10.51),
        'festival stair edge':(121.16,27.91,3.736,9.457,10.718),
        'watch hall':(39.92,-29.5,15.36,18.45,19.953),
        # The upper eave overhangs the steps and the inner half of
        # the water shed in the tilted rain projection.
        'watch climb':(45.36,-26.87,4.86,17.28,18.012),
        'watch tread':(46.227,-26.87,4.86,2.46,3.67),
        'watch bucket yard':(37.23,-32.13,1.31,17.26,18.39),
        'watch bucket shade':(37.23,-32.814,1.31,2.914,3.688),
        'west racks':(21.142,-12.713,2.01,5.14,5.36),
        'watch yard':(45.36,-33.818,1.82,-.126,.16),
        'paper screen':(35.478,-40.473,1.1,4.,6.58),
        'shade tea':(26.611,-40.631,1.7,2.69,3.6),
        'hide stall':(43.428,-40.628,1.7,2.65,3.65),
        'shadow path':(35.478,-43.961,1.7,-.051,.185),
        'peony roof':(35.8,-78.,3.2,10.21,14.18),
        'peony gallery':(35.8,-64.82,6.1,8.213,10.43),
        'peony stalls':(30.78,-69.5,1.8,.36,.826),
        'peony open aisle':(35.83,-71.42,1.8,-.061,.18),
        'cuju':(28.08,-51.95,1.8,.055,.074),
        'dye gallery':(-47.5,7.42,1.96,7.73,10.8),'dye stair':(-43.681,20.827,4.2,tread-.039,tread+.039),
        'light well':(-47.5,10.912,1.89,.25,.81),'dye arch':(-47.5,41.,2.58,.997,1.292),
        'dye hall':(-47.5,15.14,1.85,8.1,11.0),'dyers yard':(-47.57,22.,1.775,.265,.688),
        'mill leat':(-55.04,31.32,-.617,-4.1,-1.65),'dye underpass':(-51.09,21.94,2.703,7.11,9.9),
        'tea table':(-23.48,12.527,1.7,7.,11.),'pond':(-24.95,17.477,.49,.245,.61),
        'open street':(-31.,-1.5,1.7,-.05,.05),'market threshold':(-24.9,6.7,2.,7.,11.),
        'outer gate':(57.5,0,2,14.,26.),'wall':(57.48,36.,2.,10.5,13.),
        'mid bridge':(0,0,4.55,4.35,5.05),'upstream':(0,-45.,-1.85,-4.1,-1.8),
        'upstream bridge':(0,-62.,3.5,3.31,3.87),'canal side':(8.6,13.1,.2,-4.1,-1.8),
        'east quay':(15.8,11.,1.5,-.09,.13),
        'paper bridge lower':(-40.11,-33.24,4.95,9.85,11.92),
        'paper bridge upper':(-40.11,-33.24,8.51,9.85,11.92),
        'paper below':(-32.96,-33.23,2.81,1.42,1.86),
        'paper court':(-49.61,-33.26,6.62,5.17,5.74),
        'paper return':(-55.512,-47.82,3.29,1.63,2.28),
    }
    actual={}
    for name,(x,y,z,low,high) in samples.items():
        true=round(tap(mask,x,y,z),4)
        actual[name]=dict(xyz=[x,y,z],height=true,allowed=[low,high],ok=low<=true<=high)
    return actual
def blockers():
    catalog=json.loads((KIT/'kit.json').read_text())
    town=Layout()
    world=Scheme(town)
    shapes=defaultdict(list)
    for b in town.boxes:
        if b['dress'] and b['block']:
            shapes['Slab'].append(pose(scale=b['size'],**b))
    for o in world.things:
        key=o['mesh']
        if key in ('CornWheel','Sill','GateTies','Hoist','Toll'):continue
        if key in EFFECTS or catalog[key]['category'] in IGNORE or o['folder'].startswith('Fen/'):continue
        shapes[key].append(pose(**o))
    # The cook-time neighbourhoods are not actors in L_Bian. Rasterise
    # the same pitched skins the renderer streams above the river. Do not
    # include contact meshes, ornaments or the rooms below the street.
    ledger=(ROOT/'Content/River/Data/Quarters.txt').read_text('ascii').splitlines()
    pitches={line.split()[1].removesuffix('Walk') for line in ledger if line.startswith('lid ')}
    for line in ledger:
        if not line.startswith('bay '):continue
        _,key,*fields=line.split()
        x,y,z,a,b,c,sx,sy,sz,fit,reach,zone,shadow=map(float,fields)
        if zone or fit:continue
        if key in pitches or key in ('SongBrow','SongString','SongSuite','WakeLink','WakeLadder','WakeDown','WakePiles','BlazeBower','BlazeDrum','BlazeArch','BlazePlinth') or key.startswith(('SongPlatform','SongQuay','SongOrchardRoof','SongInland','SongSky','SongCottage','BlazeField','BlazeLane','BlazeAxis','BlazeStreet','BlazeBalcony','WakeEaves','WakeWorkshop','WakeFestival','WakePierced','WakeCornice')):
            shapes[key].append(pose((x,y,z),a,b,c,(sx,sy,sz)))
    return catalog,shapes

def source_id(catalog,shapes):
    # Only include meshes actually taking part in this bake. Sort so reorganising
    # the level with unchanged transforms does not invalidate the two atlases.
    h=hashlib.sha256(str((SIZE,MINZ,LEAN,VERTEX,FRAGMENT)).encode())
    for k in sorted(shapes):
        h.update(k.encode()+b'\0')
        if k!='Slab':h.update(catalog[k]['sha256'].encode())
        for m in sorted(shapes[k]):h.update(m)
    return h.hexdigest()

def products(wide):
    return (ROOT/'Design'/('T_HighCover.png' if wide else 'T_RainCover.png'),
            ROOT/'Content/River/Data'/('HighRain.bin' if wide else 'RainHeight.bin'))

def verify():
    index=json.loads((ROOT/'Design/RainIndex.json').read_text())
    assert source_id(*blockers())==index['blockers'],'Changed scenery. Run shelter.py --both, then rain_sheet.py in Unreal.'
    for wide in (False,True):
        for p in products(wide):
            assert index[p.name]==hashlib.sha256(p.read_bytes()).hexdigest(),p
    print('Shelter and sound agree with the current level',index['blockers'][:20])

def bake(wide=False):
    # The former high-detail city sheet is still used by the pavement shaders.
    # An independent, taller sheet supplies airborne rain and the listener.
    global LEFT,NORTH,EXTENT,HEIGHT
    LEFT,NORTH,EXTENT,HEIGHT=(-256.,-256.,512.,72.) if wide else (-96.,-128.,256.,32.)
    ctx=gl.create_standalone_context(require=330)
    vertex=VERTEX.replace('vec2(-96,-128))/256.',f'vec2({LEFT},{NORTH}))/{EXTENT}').replace('/32.;',f'/{HEIGHT};')
    prog=ctx.program(vertex_shader=vertex,fragment_shader=FRAGMENT)
    prog['shear'].value=LEAN
    texture=ctx.texture((SIZE,SIZE),1,dtype='f4')
    depth=ctx.depth_renderbuffer((SIZE,SIZE))
    fbo=ctx.framebuffer([texture],depth)
    fbo.use()
    ctx.enable_only(gl.DEPTH_TEST)
    fbo.clear(0,0,0,0,depth=1)
    catalog,shapes=blockers()
    total=0
    for key,places in shapes.items():
        pos,idx=cube() if key=='Slab' else glb(key,catalog[key])
        verts=ctx.buffer(pos);indices=ctx.buffer(idx)
        vao=ctx.vertex_array(prog,[(verts,'3f','pos')],indices)
        for tr in places:
            prog['place'].write(tr)
            vao.render(gl.TRIANGLES)
        total+=len(places)*len(idx)//3
        vao.release();verts.release();indices.release()
    pixels=np.frombuffer(texture.read(),dtype='f4').reshape((SIZE,SIZE))
    result=np.round(pixels.clip(0,1)*65535).astype('<u2')
    print('Rasterized',total,'triangles',len(shapes),'modules',sum(map(len,shapes.values())),'instances')
    assert np.isfinite(pixels).all()
    if wide:
        from precincts import HALLS
        samples={}
        for k,(x,y,z,w,d,h) in HALLS.items():
            # Centre and four diagonal under-eave locations, well away from
            # seam taps. A miss means an awning is absent from this bake.
            for i,j in [(0,0),(1,1),(1,-1),(-1,1),(-1,-1)]:
                v=tap(result,x+i*.26*w,y+j*.26*d,z+1.62)
                samples[k+'_%d_%d'%(i,j)]=dict(height=round(v,2),ok=bool(v>=z+h-.8))
        from cornlands import HUTS
        import bow_quay
        for n,(x,y,_) in enumerate(HUTS):
            if bow_quay.action('FenCottage',x,y)=='take':continue
            if (x,y)==(24.,133.):
                # The hut here was replaced by the fishmongers' market.
                for i in (-1,0,1):
                    v=tap(result,25.66+i*2.28,132.7+.86,1.71)
                    samples['fishmonger_%d'%i]=dict(height=round(v,2),ok=bool(3.71<=v<=6.56))
                continue
            for i in (-1,0,1):
                v=tap(result,x+i*2.77,y+1.65,1.71)
                samples['farm_%02d_%d'%(n,i)]=dict(height=round(v,2),ok=bool(3.09<=v<=5.52))
        for k,x,y,z,lo,hi in [('banquet ceiling',89.,-134.6,10.45,30.,33.),
            ('west suite',68.,-154.85,13.3,22.,25.),
            ('flute room',68.,-114.61,10.34,17.5,20.5),
            ('north gallery',87.,-154.33,13.7,16.,18.7),
            ('rear stage',101.,-134.03,10.22,28.,33.),
            ('wine house steps',47.,-134.6,7.3,4.88,5.14),
            ('north walk',-16.38,-190.,1.62,.135,.221),
            ('lower pier',10.13,170.8,-.3,-1.7,-.59),('watch',28.73,180.5,9.,7.397,7.61),
            ('stupa',-163,-133,24.,56.,68.),('third court',-163,-90.,16.7,21.,31.),
            ('high link',-143.,-92.,13.62,15.,23.),('garden',-80.,-101.,2.,-4.,1.07),
            ('lamp chamber',-180.21,-93.69,16.51,23.,39.),
            ('upper curtain',-180.48,-97.,17.,23.,39.),
            ('moon dais',-180.49,-87.74,18.32,25.,40.),
            ('open cliff path',-174.,-98.,16.94,14.,16.),
            ('cup stream',-64.3,-110.,1.71,-.1,1.1),
            ('ink screen',-77.25,-94.74,1.22,3.,5.),
            ('bell crown',-163.,-133.,57.61,57.7,68.),
            ('sky above quay',-31.,-1.5,1.7,-.21,.21),('ferry',0.,0.,4.55,4.34,5.13)]:
            h=tap(result,x,y,z)
            samples[k]=dict(height=round(h,2),ok=lo<=h<=hi)
    else:samples=checks(result)
    for k,v in samples.items():print(k,v['height'],v['ok'])
    target,out=products(wide)
    if all(v['ok'] for v in samples.values()):
        Image.fromarray(result).save(target)
        assert np.array_equal(np.array(Image.open(target)),result)
        # Quantise into 256 bins for the full sheet. Average the middle
        # two of sixteen samples to reject single twigs and narrow finials.
        quadrant=result.reshape(1024,4,1024,4).transpose(0,2,1,3).reshape(1024,1024,16)
        median=np.median(quadrant,axis=2)
        audio=np.round(median/65535.*256.).clip(0,255).astype('u1')
        out.write_bytes(audio.tobytes())
    record=dict(backend=ctx.info['GL_RENDERER'],size=SIZE,extent=EXTENT,north=NORTH,left=LEFT,minz=MINZ,height=HEIGHT,
                wind=LEAN,triangles=total,samples=samples,passAll=all(v['ok'] for v in samples.values()))
    if record['passAll']:
        record['sha256']=hashlib.sha256(target.read_bytes()).hexdigest()
        record['audio']=dict(size=1024,taps=16,sha256=hashlib.sha256(out.read_bytes()).hexdigest())
    (ROOT/'QA'/('highcover.json' if wide else 'shelter.json')).write_text(json.dumps(record,indent=2))
    assert record['passAll'],'Revisit the failed height samples before committing the bake'
    print('Coverage check passed',record['sha256'][:18])
    return {'blockers':source_id(catalog,shapes),target.name:record['sha256'],out.name:record['audio']['sha256']}
if __name__=='__main__':
    import sys
    if '--verify' in sys.argv:verify()
    elif '--both' in sys.argv:
        near=bake()
        far=bake(True)
        assert near['blockers']==far['blockers']
        (ROOT/'Design/RainIndex.json').write_text(json.dumps({**near,**far},indent=2)+'\n')
        verify()
    else:bake('--high' in sys.argv)
