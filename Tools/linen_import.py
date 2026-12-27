"""Install the bath keeper's loan and the courier's seated gesture."""
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from surface_lib import Graph,E,u,ROOT
from mien_eye import focus,ARCH
from willow_textiles import extract
import flow_import as flow

NAME='LotusHeron'
DIR='/Game/River/People/'+NAME
ROOTS=ROOT/'SourceAssets/Characters'
SOURCE=ROOTS/NAME/'Prepared'
MOTION=ROOTS/'FerryRunner/Prepared'/NAME
OUT=ROOT/'QA'/NAME

def towel(fit,measure):
    normal,colour,orm=extract(SOURCE/'Stand'/(NAME+'.glb'),
        dict(source=NAME,fitted=dict(sha256=fit['stand_sha256'])),DIR+'/Textile')
    g=Graph('BathLinen',folder=DIR,skinned=True)
    g.m.set_editor_property('used_with_morph_targets',True)
    relief=g.tex(normal,'NORMAL',False)
    source=g.tex(colour,'COLOR',False)
    spec=g.tex(orm,'MASKS',False)
    zone=g.make('TextureCoordinate',coordinate_index=1)
    eye=focus(g,measure['landmarks'],zone,source)
    # Keep the traveller's complexion, beard, old scar and the colour
    # selected in the mirror. The wet top knot has no hood to occlude it.
    from eaves_sun import wayfarer
    bind=g.make('VertexInterpolator')
    g.link(g.make('PreSkinnedPosition'),bind)
    facecoord=g.make('TextureCoordinate',coordinate_index=2)
    corrected=g.custom(2,"""
float2 q=Chart*256.+float2(162.,180.);
float2 match=(q-float2(156.95,182.45))*float2(.948,1.023)+float2(152.75,222.);
return (match-float2(162.,180.))/256.;
""",'Transfer cheek and brow',Chart=facecoord)
    face=wayfarer(g,zone,bind,eye,corrected)
    hair=g.custom(1,"""
float2 q=Chart*256.+float2(162.,180.);
float neutral=1.-smoothstep(.080,.142,max(Tone.r-Tone.b,Tone.r-Tone.g));
float side=abs(P.x);
float crown=smoothstep(174.9,176.1,P.z);
float occiput=1.-smoothstep(-.73,.43,P.y);
float window=smoothstep(153.6,156.7,P.z)*(1.-smoothstep(8.17,10.,side));
float temple=smoothstep(4.87,6.03,side)*(1.-smoothstep(148.,169.,q.y));
float locks=smoothstep(4.47,5.09,side)*smoothstep(.31,2.75,P.y);
float top=1.-smoothstep(99.,123.,q.y);
float scalp=max(occiput,max(crown,max(temple,max(top,locks))));
// The two painted wisps share warm colour with the cheeks. Their
// cross section stands proud of the brow, then sweeps in below the ear.
float bend=4.52-.43*(1.-smoothstep(160.2,163.9,P.z))
           -1.32*smoothstep(168.35,171.61,P.z);
float profile=5.452+.812*smoothstep(158.4,161.,P.z)+.57*smoothstep(162.52,165.44,P.z);
float fore=smoothstep(bend-.17,bend+.08,side)*smoothstep(profile-.38,profile+.06,P.y);
fore*=1.-smoothstep(.173,.224,Tone.r-Tone.b);
float arch=smoothstep(171.64,172.73,P.z)*(1.-smoothstep(.121,.221,Tone.r-Tone.b));
float wick=smoothstep(4.71,5.62,side)*smoothstep(.84,4.18,P.y)
           *(1.-smoothstep(.170,.221,Tone.r-Tone.b));
float hairline=max(fore,max(arch,wick));
return saturate(max(crown,window*max(scalp*neutral,hairline)));
""",'Wet black hair',Tone=source,P=bind,Chart=facecoord)
    # Bound by the two cedar rims. Wet a small strip of fabric above
    # the water and keep the body material opaque throughout.
    wet=g.custom(1,"""float2 d=abs(P.xy-float2(10421.1,-13460.))-float2(100.,389.);
float2 a=abs(P.xy-float2(9884.3,-12511.))-float2(210.,133.);
float gap=min(max(d.x,d.y),max(a.x,a.y));
float band=1.-smoothstep(2137.,2152.,P.z);
return (1.-smoothstep(-2.,7.,gap))*band;""",'Water on the linen',P=g.make('WorldPosition'))
    g.result('BASE_COLOR',3,ARCH.replace('modulus','fmod')+"""
float g=saturate(Zone.x+1.);
// The dye ends at the embroidered wrist bands, even in the shade.
// Use the unposed hand span so a folded sleeve stays the same colour.
float wrist=smoothstep(69.67,74.30,abs(Rest.x));
float throat=smoothstep(149.,152.8,Rest.z)*(1.-smoothstep(4.47,5.87,abs(Rest.x)));
float ears=smoothstep(154.7,156.9,Rest.z)*(1.-smoothstep(8.89,10.2,abs(Rest.x)));
float neck=max(throat,ears);
float trim=smoothstep(.012,.065,Source.b-Source.r);
float3 dye=lerp(float3(.365,.793,.966),float3(.728,.872,.919),trim);
float3 flesh=lerp(float3(1.114,.969,.876),float3(.486,.397,.317),g);
flesh=lerp(flesh,float3(.329,.229,.167),neck*g);
float bare=max(max(neck,wrist),1.-g);
float3 linen=Eye.rgb*lerp(dye,flesh,bare);
float3 raven=float3(.0017,.0023,.0031)+Source.rgb*float3(.012,.015,.019);
return lerp(linen,raven,Locks)*lerp(float3(1.,1.,1.),float3(.506,.642,.674),Wet*(.25+.75*g));""",
             'Woven ramie',Eye=face,Zone=zone,Wet=wet,Locks=hair,Source=source,Rest=bind)
    g.result('NORMAL',3,
        'float mask=Zone.x>1.5?1.:saturate(-Zone.x*.79+Eye.w*.22);return normalize(lerp(Relief,float3(0,0,1),mask));',
        'Surface relief',Zone=zone,Relief=relief,Eye=eye)
    g.result('ROUGHNESS',1,
        'if(Zone.x>1.5)return .383;float r=lerp(clamp(Spec.g*.93,.51,.895),.534,saturate(-Zone.x*.744));return lerp(r*(1.-.432*Wet),.263,Eye.w);',
        'Wet hems and cornea',Zone=zone,Spec=spec,Eye=eye,Wet=wet)
    g.result('METALLIC',1,
        'return (Zone.x>1.5?0.:Spec.b*.107*saturate(1.+Zone.x));',
        'Hair pin',Zone=zone,Spec=spec)
    g.result('SPECULAR',1,'return lerp(lerp(.335,.478,Eye.w),.157,Locks);','Cornea',Eye=eye,Locks=hair)
    return g.finish()

def install():
    OUT.mkdir(exist_ok=True,parents=True)
    rig=flow.load('/Game/River/People/FerryRunner/Flow/SK_Wanderer').skeleton
    asset=DIR+'/SK_'+NAME
    d=flow.read(SOURCE/'Portrait/measurements.json')
    fitting=json.loads((SOURCE/'Portrait/fitting.json').read_bytes())
    f=SOURCE/'Portrait'/(NAME+'.glb')
    receipt=OUT/'import.json'
    if flow.changed(receipt,d,f,[asset]):flow.pull(f,DIR,'SK_'+NAME,rig)
    mesh=flow.load(asset)
    assert mesh.skeleton==rig
    shapes=sorted(t.get_name() for t in mesh.get_editor_property('morph_targets'))
    assert shapes==sorted(d['targets']),shapes
    material=towel(fitting['fit'],d)
    slots=mesh.get_editor_property('materials')
    assert len(slots)==1
    slot=slots[0]
    slot.set_editor_property('material_interface',material)
    mesh.set_editor_property('materials',[slot])
    E.save_loaded_asset(mesh,False)
    u.EditorLoadingAndSavingUtils.save_dirty_packages(True,True)
    receipt.write_text(json.dumps(dict(asset=asset,sha256=d['sha256'],skeleton=rig.get_path_name(),
        morphs=shapes,bounds=str(mesh.get_bounds().box_extent),material=material.get_path_name()),indent=2))
    record=OUT/'wash.json'
    src=MOTION/'FerryRunner.glb'
    specs=flow.read(MOTION/'motion.json')
    assert specs==fitting['motion']
    seq=DIR+'/'+NAME+'Wash'
    if flow.changed(record,specs,src,[seq]):
        flow.pull(src,DIR,NAME+'Wash',rig,True)
    a=flow.load(seq)
    assert a.get_editor_property('skeleton')==rig
    spec=specs['animations']['Wash']
    keys=a.get_number_of_sampled_keys() if hasattr(a,'get_number_of_sampled_keys') else None
    assert (keys is None or keys==spec['frames']) and abs(a.get_play_length()-spec['seconds'])<.0045
    record.write_text(json.dumps(dict(sha256=specs['sha256'],source=src.relative_to(ROOT).as_posix(),
            skeleton=rig.get_path_name(),asset=seq,seconds=a.get_play_length(),keys=keys),indent=2))
    u.log('BIAN_LINEN '+asset+' '+str(shapes)+' '+str((keys,a.get_play_length())))
if __name__=='__main__':install()
