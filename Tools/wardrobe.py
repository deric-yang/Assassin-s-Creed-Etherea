"""Use the undeformed reference pose to distinguish jackets and sashes from uncovered skin."""
import sys,re
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from surface_lib import *
from dyes import PALETTE
people=json.loads((ROOT/'Design/import_people.json').read_text())
roster=json.loads((ROOT/'Content/River/Data/Riverfolk.json').read_text())['residents']
mien=json.loads((ROOT/'Design/mien.json').read_text())['imports']
palette=json.loads((ROOT/'Design/paint.json').read_text())['cast']
rolls=json.loads((ROOT/'Design/rolled_cuffs.json').read_text())
ledger=ROOT/'Design/Willow.json'
willow=json.loads(ledger.read_text(encoding='utf8')) if ledger.exists() else {}
portraits=ROOT/'Design/Silhouettes.json'
listings=json.loads(portraits.read_bytes()) if portraits.exists() else {}
younger={fit['role']:key for key,fit in listings.items() if fit['small']}
portrait_pass='-Portraits' in u.SystemLibrary.get_command_line()
filtering=re.search(r'-Willow=([a-zA-Z0-9,]+)',u.SystemLibrary.get_command_line())
selected=set(filtering[1].split(',')) if filtering else set()
target=re.search(r'-Faces=([a-zA-Z0-9,]+)',u.SystemLibrary.get_command_line()) if portrait_pass else None
faces=set(target[1].split(',')) if target else set()
pilot=portrait_pass or '-MienOnly' in u.SystemLibrary.get_command_line() or bool(selected)
out=json.loads((ROOT/'QA/livery.json').read_text()) if pilot else {}
# Stage and cuju groups read as ensembles. The original skin and uncovered
# fabric areas remain on the imported colour map.
small=json.loads((ROOT/'Design/small_coats.json').read_text())
TEAMS={224:(.861,.271,.172),226:(.084,.537,.539),228:(.144,.325,.704),230:(.766,.474,.102),
       231:(.926,.158,.082),232:(.704,.085,.022),233:(.141,.55,.526),234:(.102,.283,.492),
       237:(.874,.511,.195),238:(.149,.421,.361),239:(.192,.414,.808),240:(.721,.173,.216),
       217:(1.,.268,.062),218:(.028,.63,.678),219:(.664,.096,.071),220:(.115,.322,.612),
       221:(.686,.526,.197),222:(.244,.376,.321),138:(.87,.139,.057),139:(.196,.638,.61),140:(.792,.361,.06),141:(.674,.188,.11),
       142:(.713,.224,.247),143:(.93,.346,.353),173:(.85,.138,.059),175:(.77,.139,.07),
       178:(.902,.157,.09),174:(.119,.382,.733),176:(.085,.341,.807),177:(.151,.465,.74)}

def tex(g,path):
    orig=u.load_asset(path)
    assert orig,path
    fmt=str(orig.get_editor_property('compression_settings'))
    srgb=orig.get_editor_property('srgb')
    kind='COLOR' if srgb else ('NORMAL' if 'NORMALMAP' in fmt else 'MASKS' if 'MASKS' in fmt else 'LINEAR_COLOR')
    if kind not in ('NORMAL','COLOR','MASKS','LINEAR_COLOR'):raise ValueError(fmt)
    return g.tex(path,kind,False),kind
def number(bone,axis,info):return float(re.search(axis+r': ([-.0-9]+)',info['bones'][bone]).group(1))
def run(name,child=False,stand=None):
    alternate=stand or (younger.get(name) if child else None)
    base='/Game/River/People/'+name
    info=json.loads((ROOT/'QA'/name/'import.json').read_text())
    label=stand or (name+'Small' if child else name)
    group='/Game/River/People/'+stand if stand else base
    g=Graph(label,folder=group,skinned=True)
    silk=base+'/'+name+'Surface'
    if alternate:
        key=listings[alternate]['source']
        silk='/Game/River/People/'+key+'/Textile/'+key+'Surface'
    elif name in willow and not child:
        silk=base+'/Willow/'+willow[name]['source']+'Surface'
    t=[tex(g,silk+str(i)) for i in range(3)]
    n,albedo,mr=[o[0] for o in t]
    # Allow the authored colour chart to stream to full size in an
    # interview, without permanently pinning it for distant crowds.
    colour=u.load_asset(silk+'1')
    if name in mien and colour.get_editor_property('max_texture_size')==1024:
        colour.set_editor_property('max_texture_size',2048)
        E.save_loaded_asset(colour,False)
    assert t[0][1]=='NORMAL' and t[1][1]=='COLOR',(name,[o[1] for o in t])
    neck=number('neck_01','z',info)
    belt=number('pelvis','z',info)
    wrist=min(abs(number('hand_l','x',info)),abs(number('hand_r','x',info)))
    shoulder=number('upperarm_l','z',info)
    if child:neck,belt,wrist,shoulder=small[name]
    controls=[neck,belt,wrist,shoulder]
    r=g.make('PreSkinnedPosition')
    coords=g.make('VertexInterpolator')
    g.link(r,coords)
    pattern=g.make('ScalarParameter',parameter_name='Pattern',default_value=0.)
    dye=g.make('VectorParameter',parameter_name='Dye',default_value=u.LinearColor(*PALETTE[0],1.))
    formula='''float neck=%f;float waist=%f;float wrist=%f;float shoulder=%f;
float mid=smoothstep(waist*.37,waist*.545,Bind.z);
float sleeves=smoothstep(wrist*.21,wrist*.37,abs(Bind.x));
float hem=(1-smoothstep(wrist*.79,wrist*.952,abs(Bind.x)));
float upper=1-smoothstep(neck-1.7,neck+2.4,Bind.z);
upper=max(upper,sleeves*(1-smoothstep(shoulder+8.,shoulder+13.,Bind.z)));
float coat=hem*mid*upper;
float under=smoothstep(waist-4.,waist+5.,Bind.z);
float value=dot(Source,float3(.3,.541,.159));
float3 tint=lerp(Hue.bgr*.76,Hue,under);
float3 dyed=value*tint*2.17;
float woven=sin(dot(Bind.xz,float2(2.9,.73)))+sin(dot(Bind.xz,float2(2.9,-.73)));
float stripe=1.+.083*(smoothstep(1.33,1.82,woven)-.36)*step(1.1,Variant);
float edge=1-smoothstep(.5,1.9,abs(Bind.z-waist*1.032));
float3 colour=lerp(dyed*stripe,dyed.bgr*1.3,edge*.65);
if(Variant>=6.)
{
    float3 silk=(.074+.79*sqrt(max(.0,value)))*Hue;
    float flower=pow(saturate(woven*.334+.497),6.);
    float gold=smoothstep(1.37,1.83,abs(Bind.z-waist*1.011))*(1.-smoothstep(2.8,3.172,abs(Bind.z-waist*1.011)));
    float collar=abs(abs(Bind.x)*.811+Bind.z-neck+8.4);
    float band=max(gold,1.-smoothstep(.477,1.716,collar));
    float3 b=lerp(silk,float3(.39,.237,.089),.223*flower);
    float3 trim=float3(1.,.752,.352)*(.257+.464*value);
    colour=lerp(b,trim,band);
    colour=lerp(colour,Hue.bgr*(value+.127)*.372,1.-smoothstep(.8,2.17,abs(Bind.z-waist)));
}
return saturate(lerp(Source,colour,coat*min(.962,.487+.117*Variant)));'''%tuple(controls)
    if stand=='ShieldFoot':
        # The fitted contact and forearm guard use the original surface.
        # Shade only the under-sleeve between the plates and vambrace,
        # preserving folds in the normal, colour and occlusion maps.
        formula=formula.split('return saturate(lerp(Source,colour')[0]+"""
float m=abs(Bind.x);
float fabric=smoothstep(22.4,29.8,m)*(1.-smoothstep(44.15,47.75,m));
float red=Source.r-Source.b*.77;
fabric*=smoothstep(.086,.281,value)*smoothstep(.004,.075,red);
fabric*=smoothstep(117.,126.,Bind.z)*(1.-smoothstep(138.6,145.,Bind.z));
float rib=.93+.051*cos(Bind.x*2.1+Bind.y*3.9);
float3 cloth=lerp(float3(.257,.047,.038),float3(.297,.069,.041),rib)*value*stripe;
float3 wrapped=lerp(Source,cloth,fabric);
return saturate(wrapped);
"""
    if child and not alternate and name in rolls:
        # Local X > 0 is the left arm. Each sleeve was rolled to its
        # own length before binding. Keep its dye off the bare forearm.
        qa,qb=rolls[name]
        mask='float hem=smoothstep(Bind.x>0.?%f:%f,Bind.x>0.?%f:%f,wrist-abs(Bind.x));'%(qa[0],qb[0],qa[1],qb[1])
        formula=re.sub(r'float hem=[^;]+;',mask,formula)
    courier=name=='FerryRunner'
    # Bespoke outfits already have individual PBR textiles. Preserve the
    # original colour and only add dye for deliberate crowd variants.
    masked=stand and listings[stand]['face'].get('masked')
    if stand and stand not in ('ShieldFoot','WineGuest','CourtHost'):
        formula=formula.replace('min(.962,.487+.117*Variant)','saturate(.122*Variant)')
    if masked:
        form='Portrait'
        record=ROOT/'SourceAssets/Characters'/stand/'Prepared'/form/'measurements.json'
        if json.loads(record.read_bytes()).get('targets'):
            # Even a fixed mask can have a moving grip. Packaged builds
            # cannot generate a missing morph shader during play.
            g.m.set_editor_property('used_with_morph_targets',True)
        if stand in ('IronOrchid','NightWarden','EbonBlade'):
            # The officer at the pool is an impostor. He is the only one
            # with uncovered boatman's hands. Keep the cuff on the bind
            # pose so the leather cannot slide off a signalling hand.
            glove=f"""
float Span = abs(Bind.x) - {wrist:.3f};
float Edge = smoothstep(-4.95, -3.10, Span);
float Grain = dot(Ink.rgb, float3(.289,.559,.152));
float3 Hide = float3(.007,.009,.012) + float3(.063,.058,.055) * Grain;
float Thread = 1.-smoothstep(.10,.29,abs(Span+1.84));
float3 Braid = float3(.141,.082,.041) * Thread;
return lerp(Ink.rgb, Hide+Braid, Edge);
"""
            g.result('BASE_COLOR',3,glove,'Black leather gloves',Ink=albedo,Bind=coords)
        else:
            g.output('BASE_COLOR',albedo)
        g.output('NORMAL',n)
        g.result('ROUGHNESS',1,'return clamp(Spec.g*.923,.286,.914);','Black lacquer and silk',Spec=mr)
        g.result('METALLIC',1,'return Spec.b*.816;','Blackened fittings',Spec=mr)
        g.output('SPECULAR',.375)
    elif name in mien:
        g.m.set_editor_property('used_with_morph_targets',True)
        # Only the inset faces have UV1.x > 1.5. Existing garments, hands
        # and bodies sharing this material keep their base response.
        zone=g.make('TextureCoordinate',coordinate_index=1)
        from mien_eye import ARCH,inject
        form='Portrait' if stand else ('Sapling' if alternate else mien[name][0])
        cfg=json.loads((ROOT/'SourceAssets'/'Characters'/(stand or name)/'Prepared'/form/'measurements.json').read_text())['landmarks']
        eye=inject(g,cfg,zone,albedo,n,mr,alternate or name)
        formula=ARCH.replace('modulus','fmod')+'float3 Source=Eye.rgb;\n'+formula
        if courier:
            g.result('BASE_COLOR',3,ARCH.replace('modulus','fmod')+'return Eye.rgb;','Courier coat and fittings',Eye=eye,Zone=zone)
        else:
            g.result('BASE_COLOR',3,formula,'Linen, sash and recessed arch',Eye=eye,Bind=coords,Hue=dye,Variant=pattern,Zone=zone)
    else:
        g.result('BASE_COLOR',3,formula,'Dye and waist trim',Source=albedo,Bind=coords,Hue=dye,Variant=pattern)
        g.output('NORMAL',n)
        g.result('ROUGHNESS',1,'return clamp(Spec.g*.842,.314,.886);','Wet cloth',Spec=mr)
        g.result('METALLIC',1,'return Spec.b*.537;','Small metal details',Spec=mr)
        g.output('SPECULAR',.335)
    material=g.finish()
    if alternate:
        mesh=u.load_asset(group+'/'+form+'/SK_'+(stand or name)+form)
        slots=mesh.get_editor_property('materials')
        assert len(slots)==1
        slot=slots[0]
        slot.set_editor_property('material_interface',material)
        mesh.set_editor_property('materials',[slot])
        assert E.save_loaded_asset(mesh,False)
        if stand:return
    elif name in willow and not child:
        for form in willow[name]['variants']:
            mesh=u.load_asset(base+'/'+form+'/SK_'+name+form)
            assert mesh
            slots=mesh.get_editor_property('materials')
            assert len(slots)==1
            slot=slots[0]
            slot.set_editor_property('material_interface',material)
            mesh.set_editor_property('materials',[slot])
            assert E.save_loaded_asset(mesh,False)
    if courier:
        mesh=u.load_asset(base+'/Mien/SK_FerryRunnerMien')
        slots=mesh.get_editor_property('materials')
        assert len(slots)==1
        slot=slots[0]
        slot.set_editor_property('material_interface',material)
        mesh.set_editor_property('materials',[slot])
        assert E.save_loaded_asset(mesh,False)
        link=mesh.get_editor_property('materials')[0].get_editor_property('material_interface')
        assert link and link.get_path_name()==material.get_path_name(),(link,material)
        u.log('BIAN courier expression ready')
        return
    assignments=[]
    for row in roster:
        if row['skin']!=name or row.get('child',False)!=child:continue
        key=row['id']
        # Constant variants ensure the workshop and original code share the same texture set.
        folder='/Game/River/People/Livery'
        path=folder+'/MI_'+key
        inst=u.load_asset(path) if E.does_asset_exist(path) else T.create_asset('MI_'+key,folder,u.MaterialInstanceConstant,u.MaterialInstanceConstantFactoryNew())
        M.set_material_instance_parent(inst,material)
        C=TEAMS.get(int(key[1:]),PALETTE[row['dye']])
        # UE 5.8.4 editor vector setter unconditionally returns its initial false value.
        # Confirm the stored values through both getters before saving.
        variant=6. if int(key[1:]) in TEAMS else float(int(key[1:])%4)
        M.set_material_instance_vector_parameter_value(inst,'Dye',u.LinearColor(*C,1))
        M.set_material_instance_scalar_parameter_value(inst,'Pattern',variant)
        if name in mien:
            a,b,c,d=palette[key]
            M.set_material_instance_vector_parameter_value(inst,'Weather',u.LinearColor(a,b,c,1.))
            M.set_material_instance_scalar_parameter_value(inst,'Inlay',d)
        M.update_material_instance(inst)
        if name in mien:
            tone=M.get_material_instance_vector_parameter_value(inst,'Weather')
            decor=M.get_material_instance_scalar_parameter_value(inst,'Inlay')
            assert max(abs(i-k) for i,k in zip(palette[key],(tone.r,tone.g,tone.b,decor)))<1.e-5,(key,tone,decor)
        hue=M.get_material_instance_vector_parameter_value(inst,'Dye')
        rough=M.get_material_instance_scalar_parameter_value(inst,'Pattern')
        assert max(abs(a-b) for a,b in zip(C,[hue.r,hue.g,hue.b]))<1.e-5,(key,hue,C)
        assert abs(rough-variant)<1.e-5,(key,rough,variant)
        assert E.save_loaded_asset(inst,False)
        assignments.append(key)
    out[label]=dict(inputs=[o[1] for o in t],neck=neck,waist=belt,wrist=wrist,instances=assignments)
    (ROOT/'QA/livery.json').write_text(json.dumps(out,indent=2))
for name in people:
    if portrait_pass:break
    if name in ('Chestnut','Miller') or (name=='FerryRunner' and name not in mien):continue
    if selected and name not in selected:continue
    if not pilot or name in mien:run(name)
if not selected:
    for name in small:
        if not faces or younger.get(name) in faces:run(name,True)
    for key,fit in listings.items():
        if not fit['small'] and (not faces or key in faces):run(fit['role'],False,key)
assert sum(len(d['instances']) for d in out.values())==len(roster)
u.log('BIAN wardrobe ready')
