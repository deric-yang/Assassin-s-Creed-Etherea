"""An original reed mantle, oiled hat and post ribbon from Blender. Preserve the Tripo atlas."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from spring import *
from mien_eye import focus,ARCH
import json

def cloth():
    base='/Game/River/People/FerryRunner'
    g=Graph('PostCoat',folder=base,skinned=True)
    raw=base+'/FerryRunnerSurface'
    textures=[]
    for i in range(3):
        path=raw+str(i)
        original=u.load_asset(path)
        fmt=str(original.get_editor_property('compression_settings'))
        kind='COLOR' if original.get_editor_property('srgb') else ('NORMAL' if 'NORMALMAP' in fmt else 'MASKS' if 'MASKS' in fmt else 'LINEAR_COLOR')
        textures.append((g.tex(path,kind,False),kind))
    assert [p[1] for p in textures[:2]]==['NORMAL','COLOR'],[p[1] for p in textures]
    bump,albedo,gloss=[p[0] for p in textures]
    g.m.set_editor_property('used_with_morph_targets',True)
    zone=g.make('TextureCoordinate',coordinate_index=1)
    cfg=json.loads((Path(__file__).resolve().parents[1]/'SourceAssets/Characters/FerryRunner/Prepared/Mien/measurements.json').read_text())['landmarks']
    iris=focus(g,cfg,zone,albedo)
    pins=dict(Source=albedo,Bind=None,Zone=zone,Eye=iris)
    bind=g.make('VertexInterpolator')
    g.link(g.get('PreSkinnedPosition'),bind)
    pins['Bind']=bind
    common="""
float v=dot(Source,float3(.217,.687,.096));
float navy=smoothstep(.004,.017,(Source.b-Source.r))*smoothstep(46.,62.,Bind.z);
float belt=smoothstep(.008,.035,Source.r-Source.g)*(1.-smoothstep(113.,126.,Bind.z));
float dark=1.-smoothstep(.02,.25,v);
float warp=sin(Bind.y*8.37+Bind.x*19.43+Bind.z*13.72);
float weave=cos(-Bind.y*8.43-Bind.x*19.51+Bind.z*13.68);
float attenuation=1.-saturate((length(ddx(Bind))+length(ddy(Bind)))*3.);
float light=1.+.111*warp*weave*attenuation;
"""
    g.result('BASE_COLOR',3,ARCH.replace('modulus','fmod')+common+"""
float3 dye=pow(max(.002,Source),.816);
dye=lerp(dye,dye*float3(1.601,1.615,1.07)+float3(.004,.01,.012),navy);
dye*=1.+float3(.187,.148,.112)*dark;
dye*=lerp(float3(1,1,1),float3(1.86,.961,.72),belt);
return lerp(saturate(dye*light),Eye.rgb,saturate(-Zone.x*1.07));
""",'Rain on indigo and scarlet',**pins)
    g.result('NORMAL',3,common+"""
float mask=Zone.x>1.5?1.:saturate(-Zone.x*.79+Eye.w*.22);
return normalize(lerp(Bump+float3(weave*.074,warp*.074,0.)*navy*attenuation,float3(0,0,1),mask));
""",'Fine thread',Bump=bump,**pins)
    g.result('ROUGHNESS',1,common+"""
float r=lerp(.513,.297,navy*.751+dark*.238);
if(Zone.x>1.5)return .383;
float body=clamp(r+.27*(Spec.g-.711)+.093*attenuation*warp-.05*belt,.183,.723);
return lerp(lerp(body,.516,saturate(-Zone.x)),.263,Eye.w);
""",'Oiled cloth',Spec=gloss,**pins)
    g.result('METALLIC',1,'return Zone.x>1.5?0.:Spec.b*.61*saturate(1.+Zone.x);','Belt fasteners',Spec=gloss,Zone=zone)
    g.result('SPECULAR',1,'return lerp(.45,.478,Eye.w);','Thread and cornea',Eye=iris)
    g.finish()

def lacquer(key):
    g=Graph(key,two=True)
    args=dict(U=g.get('TextureCoordinate'),Hue=g.color(tones[key]))
    g.result('BASE_COLOR',3,"""
float x=.7+.112*sin(U.x*39.1+U.y*19.1)+.101*sin(U.y*187.73)*sin(U.x*218.);
return Hue*1.27*x;
""",'Cinnabar thread',**args)
    g.output('SPECULAR',.48)
    g.output('ROUGHNESS',.304 if key=='SealingWax' else .416)
    if key=='Tabard':
        g.result('WORLD_POSITION_OFFSET',3,"""
float f=saturate((1.-U.y)*1.62);
float t=Clock*4.02-f*6.576;
float3 waft=float3(4.11*sin(t*.617),4.69*cos(t)+1.96*sin(t*1.47),2.32+1.88*cos(t*1.38));
return (waft+Trail*(.72+.153*sin(t*1.51)))*f*f*(1.-saturate(Pinned));
""",'Wind on the post ribbon',U=g.get('TextureCoordinate'),Clock=g.get('Time'),
                 Pinned=g.make('ScalarParameter',parameter_name='Pinned',default_value=0.),
                 Trail=g.make('VectorParameter',parameter_name='Trail',default_value=u.LinearColor(0.,0.,0.,1.)))
    g.finish()
for key in ('Sedge','ReedOil','Cord'):planks(key)
for key in ('SealingWax','Tabard'):lacquer(key)
cloth()
u.EditorLoadingAndSavingUtils.save_dirty_packages(True,True)
u.log('BIAN sealed dispatch, coat and woven rain gear')
