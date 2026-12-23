"""Install the two new fitted faces without rewriting market residents."""
import sys,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'Tools'))
from mien_import import add,load,u,E
from mien_eye import ARCH,inject
from surface_lib import Graph


def speaker(name):
    add(name,'Mien')
    folder='/Game/River/People/'+name
    body=load(folder+'/Mien/SK_'+name+'Mien')
    slots=body.get_editor_property('materials')
    assert len(slots)==1
    material=Graph(name+'Mien',folder=folder,skinned=True)
    material.m.set_editor_property('used_with_morph_targets',True)
    samples={}
    for n in range(3):
        path=f'{folder}/{name}Surface{n}'
        t=load(path)
        fmt=str(t.get_editor_property('compression_settings'))
        kind='COLOR' if t.get_editor_property('srgb') else ('NORMAL' if 'NORMALMAP' in fmt else 'MASKS' if 'MASKS' in fmt else 'LINEAR_COLOR')
        samples[kind]=material.tex(path,kind,False)
    zone=material.make('TextureCoordinate',coordinate_index=1)
    cfg=json.loads((ROOT/'SourceAssets/Characters'/name/'Prepared/Mien/measurements.json').read_text())['landmarks']
    # Keep the painted cassock and scholar's cap. Only shade the inset
    # arch, lids and cornea specially, as on the un-dyed courier.
    eyes=inject(material,cfg,zone,samples['COLOR'],samples['NORMAL'],samples.get('MASKS') or samples['LINEAR_COLOR'])
    material.result('BASE_COLOR',3,ARCH.replace('modulus','fmod')+'return Eye.rgb;','Recessed arch',Zone=zone,Eye=eyes)
    inst=material.finish()
    slot=slots[0]
    slot.set_editor_property('material_interface',inst)
    body.set_editor_property('materials',[slot])
    assert E.save_loaded_asset(body,False)
    link=body.get_editor_property('materials')[0].get_editor_property('material_interface')
    assert link and inst.get_path_name()==link.get_path_name(),(link,inst)
    u.log('BIAN reader installed '+name)

for speaker_name in ['Lecturer','Cantor']:
    speaker(speaker_name)
