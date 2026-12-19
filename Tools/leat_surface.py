"""The mill's narrow shaded return channel. Wave phase coincides with the Bian
at the outlet. A separate collection changes the foam and disturbance under the wheel.
"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from surface_lib import *
import current,light_table

def speed(g):
    path=BASE+'/MPC_Leat'
    if E.does_asset_exist(path):a=u.load_asset(path)
    else:
        factory=next(getattr(u,x) for x in dir(u) if x in ['MaterialParameterCollectionFactoryNew','MaterialParameterCollectionFactory'])
        a=T.create_asset('MPC_Leat',BASE,u.MaterialParameterCollection,factory())
    params=list(a.get_editor_property('scalar_parameters'))
    names=[str(p.get_editor_property('parameter_name')) for p in params]
    for key,v in (('Flow',.75),('Orbit',0.)):
        if key in names:continue
        p=u.CollectionScalarParameter()
        p.set_editor_property('parameter_name',key)
        p.set_editor_property('default_value',v)
        params.append(p)
    if len(params)!=len(names):
        a.set_editor_property('scalar_parameters',params)
        assert E.save_loaded_asset(a,False)
    return g.make('CollectionParameter',collection=a,parameter_name='Flow')

def orbit(g):
    a=u.load_asset(BASE+'/MPC_Leat')
    return g.make('CollectionParameter',collection=a,parameter_name='Orbit')

def canal():
    g=Graph('MillGlass',normal_world=True,two=True,fx=True)
    sky=light_table.phase(g)
    strength=speed(g)
    fields=dict(P=g.get('WorldPosition'),Clock=g.get('Time'),Flow=strength,**current.field(g))
    stroke="""
float nearBank=smoothstep(13.06,21.7,-q.x);
float2 push=(q-float2(-57.211,27.433))*float2(1.14,.79);
float r0=length(push)+.011;
float decay=Flow*exp(-r0*.797);
float beat=9.367*r0-5.27*Clock+.67*sin(q.x*6.788-1.71*Clock);
"""
    lift=current.waves(True,True).split('return float3(0.,0.,lift')[0]
    g.result('WORLD_POSITION_OFFSET',3,lift+stroke+"""
float wave=1.451*decay*sin(beat)+.231*sin(5.81*q.x+7.91*q.y-5.6*Clock);
return float3(0.,0.,lift*(1.-.54*bank)+contact.x+wave*nearBank);
""",'Wheel displacement and reflections',**fields)
    slope=current.waves(False,True).split('return normalize(float3(-slope')[0]
    bumps=mapset(g,'rock_face')[1]
    N=g.custom(3,slope+stroke+"""
float2 d=Texture2DSample(Fine,FineSampler,q*.718+float2(-.0151,.0165)*t).rg-.5;
float wake=(.117*sin(beat)+.076*sin(beat*2.741))*decay;
slope+=nearBank*(wake*push/r0+d*(.052+.115*decay)+slope*.54);
return normalize(float3(-slope,1.));
""",'Rain rings and an ebb from the wheels',Fine=bumps,**fields)
    g.output('NORMAL',N)
    shade=dict(**fields,Eye=g.get('CameraPositionWS'),Ripple=N)
    shadeBase=current.signature+"""
float3 p=P*.01;
float2 q=p.xy;
float t=Clock;
float2 grit=Texture2DSample(Moss,MossSampler,q*.183+Ripple.xy*.581+float2(.0121,-.0313)*t).rg;
float2 silt=Texture2DSample(Moss,MossSampler,q*.743-float2(.0023,.0219)*t).rg;
float feeder=smoothstep(16.,26.,-q.x);
float broken=.24*sin(.44*q.y+.372*q.x-.228*t)+1.12*grit.r+.532*silt.g;
float pale=saturate(.347+broken);
float3 eye=normalize(Eye-P);
float grazing=pow(1.-saturate(dot(eye,Ripple)),3.9);
float3 ray=reflect(-eye,Ripple);
float2 offset=ray.xy/(.214+abs(ray.z));
float access=smoothstep(.157,.873,ray.z);
float openWater=min(min(-q.x-13.,q.x+58.12),min(q.y-14.83,43.35-q.y));
float depth=min(openWater,max(-52.61-q.x,q.y-38.65));
float moss=1.-smoothstep(.015,.86,depth+.24*broken);
float2 wake=q-float2(-57.224,27.492);
float foam=Flow*exp(-.765*length(wake*float2(1.271,.677)));
"""
    shade['Moss']=mapset(g,'mud_forest')[0]
    import river_fields
    g.result('BASE_COLOR',3,shadeBase+"""
float3 skin=Texture2DSample(Spume,SpumeSampler,q*.47+Ripple.xy*.27+float2(.037,-.126)*t).rgb;
float froth=smoothstep(.08,.921,bubbles*(.065+1.17*skin.r+.684*skin.b+.435*skin.g));
float3 slurry=lerp(float3(.012,.024,.023),float3(.042,.084,.089),pale);
float3 ballast=lerp(slurry,float3(.027,.039,.018),moss);
return lerp(lerp(float3(.008,.019,.011),ballast,feeder)+foam*smoothstep(.041,.129,grit.r+2.*silt.g)*float3(.071,.104,.088),float3(.301,.387,.363),froth);
""",'Depth and suspended pigment',Spume=river_fields.air(g),**shade)
    g.result('ROUGHNESS',1,shadeBase+"""
return clamp(.084+.038*pale+.161*foam+.037*moss+.413*silt.g,.083,.493);
""",'Eddies under the race',**shade)
    g.result('EMISSIVE_COLOR',3,shadeBase+"""
float2 look=q+offset*3.675;
float leave=1.-smoothstep(.64,2.364,abs(look.x+54.845));
float skyway=1.-smoothstep(.97,2.986,abs(look.y-40.64));
float under=1.-smoothstep(1.66,2.49,abs(q.x+47.5));
float skyLight=lerp(.154,1.,max(leave,skyway))*(1.-under*.88)*(.353+.677*access);
float3 silver=lerp(float3(.146,.203,.213),float3(.029,.039,.074),Night);
float2 lamp=look-float2(-57.626,32.431);
float2 wick=look-float2(-57.653,37.648);
float glint=1./(1.+dot(lamp,lamp)*7.23)+.644/(1.+dot(wick,wick)*6.24);
float3 reflection=silver*skyLight+.364*float3(1.,.428,.178)*glint;
return reflection*(.227+.71*grazing)*feeder;
""",'Canal aperture and two mooring lamps',Night=sky,**shade)
    g.output('SPECULAR',.594)
    g.output('METALLIC',.175)
    g.finish()
if __name__=='__main__':
    canal()
    u.EditorLoadingAndSavingUtils.save_dirty_packages(True,True)
    u.log('BIAN return water with controlled turbulence')
