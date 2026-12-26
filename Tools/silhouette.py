"""Alternate adult bodies and genuine child bodies on the existing animation rigs.

Read-only access to each actor's Tripo originals and the existing animation bank.
The compressed geometry, tasks and original licensed outputs remain in the
source tree. Only the new surface, material and expression targets enter UE.
"""
import json
from pathlib import Path
import sys
import numpy as np
from stride_rig import Rig,CAST,ROOT,mag
from foundry import history
import willow
import weave_motion as wm

ACTORS={
    'PlumSlipper':('Musician',False),
    'AmberPerfume':('Musician',False),
    'WispSwallow':('Musician',False),
    'PoolReed':('Baker',False),
    'CinnabarBloom':('Musician',False),
    'NightPear':('Musician',False),
    'LakeMatron':('Musician',False),
    'PearlGuest':('Baker',False),
    'PearlSinger':('Musician',False),
    'BirdDancer':('Musician',False),
    'TeaDrummer':('Baker',False),
    'OrchidKeeper':('Musician',False),
    'CypressMist':('Musician',False),
    'RestingJun':('Baker',False),
    'TeaBath':('Musician',False),
    'NightScholar':('Baker',False),
    'WineGuest':('Baker',False),
    'CourtHost':('Musician',False),
    'SnowWidow':('Musician',False),
    'OchreHand':('Baker',False),
    'CypressMan':('GateClerk',False),
    'JackalHelm':('GateClerk',False),
    'SaffronPour':('Musician',False),
    'IndigoFan':('Musician',False),
    'LotusDancer':('Musician',False),
    'RubyDancer':('Musician',False),
    'HeronLute':('Musician',False),
    'JadeTea':('Musician',False),
    'PearlSongstress':('Musician',False),
    'PlumHost':('Musician',False),
    'ReedPipes':('Musician',False),
    'NightWarden':('GateClerk',False),
    'EbonBlade':('GateClerk',False),
    'IronOrchid':('GateClerk',False),
    'ShieldFoot':('GateClerk',False),
    'Sparrow':('Traveller',True),
    'Swallow':('SilkDyer',True),
    'Meadow':('ReedGirl',True),
    'Thistle':('Musician',True)
}
TWINS={'Swallow':'Sparrow','Thistle':'Meadow'}
LEDGER=ROOT/'Design/Silhouettes.json'
def review(name):
    import loom_review as film
    role,child=ACTORS[name]
    base=Rig(role,'SmallFlow' if child else 'Flow')
    h=round(base.h*100)
    source=TWINS.get(name,name)
    # A raw derivative for the first fit only. Sharing textures between
    # siblings avoids two extra copies of their original maps in UE.
    rev='Frame'+str(h)
    wm.bake(source,h,False,rev,{'BindOnly'})
    body=Rig(source,rev)
    dest=CAST/name/'Prepared/Stand'/(name+'.glb')
    digest=willow.pack(body,base,dest)
    new=Rig(name,'Stand')
    assert max(mag(new.P[k]-base.P[k]) for k in base.names)<.000001
    assert 'Rest' in new.tracks
    info=dict(source=source,role=role,small=child,height_cm=h,
              jobs={key:history(source,key) for key in ('model','check','rig')},fitted=digest)
    print(name,source,willow.study(name,'Stand'),digest)
    (willow.TRIAL/('Fit'+name+'.json')).write_text(json.dumps(info,indent=2))
    film.review([name],'Refit'+name,'Stand','Stand',('Walk','Talk','Rest' if child else 'Carry'))

def plate(name,stamp,trial):
    """Retain the rigid mask, helm and original UVs. No painted jaw or
    animated slit in bronze. The material still follows the common rig."""
    from copy import deepcopy
    source=CAST/name/'Prepared/Stand'/(name+'.glb')
    root=source.parent.parent/('TrialPortrait' if trial else 'Portrait')
    root.mkdir(parents=True,exist_ok=True)
    mesh=wm.GLB(source)
    doc=deepcopy(mesh.doc)
    doc['buffers']=[{}]
    for k in ('animations','images','textures','samplers'):
        doc.pop(k,None)
    doc['materials']=[dict(name='OriginalLacquer')]
    doc['accessors']=[]
    doc['bufferViews']=[]
    buf=bytearray()
    def keep(i):
        a=deepcopy(mesh.doc['accessors'][i])
        v=deepcopy(mesh.doc['bufferViews'][a['bufferView']])
        src=v.get('byteOffset',0)
        n=v['byteLength']
        buf.extend(bytes((-len(buf))%4))
        v['byteOffset']=len(buf)
        buf.extend(mesh.binary[src:src+n])
        a['bufferView']=len(doc['bufferViews'])
        doc['bufferViews'].append(v)
        doc['accessors'].append(a)
        return len(doc['accessors'])-1
    assert len(doc['skins'])==len(doc['meshes'])==1
    skin=doc['skins'][0]
    skin['inverseBindMatrices']=keep(skin['inverseBindMatrices'])
    m=doc['meshes'][0]
    m['name']=name
    for node in doc['nodes']:
        if 'mesh' in node:node['name']=name
    for prim in m['primitives']:
        prim['indices']=keep(prim['indices'])
        prim['attributes']={k:keep(v) for k,v in prim['attributes'].items()}
    output=root/(name+'.glb')
    digest=wm.serialize(doc,buf,output)
    test=wm.GLB(output)
    for k,v in prim['attributes'].items():
        assert np.array_equal(test.accessor(v),mesh.accessor(mesh.doc['meshes'][0]['primitives'][0]['attributes'][k]))
    meta=dict(model=name,variant='Stand',sha256=digest,source_sha256=stamp['sha256'],
              vertices=stamp['vertices'],triangles=stamp['triangles'],targets={},seam=0,bones=len(skin['joints']))
    (root/'measurements.json').write_bytes(json.dumps(meta,indent=2,sort_keys=True).encode())
    return meta

def publish(name,pins,trial=True):
    import mien_shapes
    p=willow.TRIAL/('Fit'+name+'.json')
    d=json.loads(p.read_text())
    if pins.get('masked'):
        m=plate(name,d['fitted'],trial)
    else:
        mien_shapes.POSES[name]=mien_shapes.Features(**pins)
        m=mien_shapes.write(name,'Stand',reference='Stand',out_name='TrialPortrait' if trial else 'Portrait')
    if not trial:
        import silk_hands
        if name in silk_hands.HANDS:m=silk_hands.publish(name)
    d.update(face=pins,portrait={k:m[k] for k in ('sha256','vertices','triangles','seam')})
    if not trial:
        if d['small']:
            # Keep the four established child skeletons and movement paths.
            # The alternate full portrait is needed by the family grip baker.
            slot=CAST/d['role']/'Prepared/Sapling'
            slot.mkdir(exist_ok=True)
            src=CAST/name/'Prepared/Portrait'
            (slot/(d['role']+'.glb')).write_bytes((src/(name+'.glb')).read_bytes())
            (slot/'measurements.json').write_bytes((src/'measurements.json').read_bytes())
        entries=json.loads(LEDGER.read_bytes()) if LEDGER.exists() else {}
        entries[name]=d
        LEDGER.write_bytes((json.dumps(entries,indent=2,sort_keys=True)+'\n').encode())
    return d
if __name__=='__main__':
    for who in sys.argv[1:]:
        review(who)
        if LEDGER.exists() and (raw:=json.loads(LEDGER.read_bytes()).get(who)):
            publish(who,raw['face'],False)
