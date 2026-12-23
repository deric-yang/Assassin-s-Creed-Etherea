"""Handscroll surfaces, a cool weathered ridge and its soot-stained interior.
Reuses only the local CC0 scanned materials and our own original paintings.
"""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from surface_lib import *
from spring import binds

def mural(stem):
    src=ROOT/'SourceAssets/Prints/Chambers'/(stem+'.png')
    key=BASE+'/Textures/T_'+stem
    sig=hashlib.sha256(src.read_bytes()).hexdigest()
    t=u.load_asset(key) if E.does_asset_exist(key) else None
    if not t or E.get_metadata_tag(t,'Bian.Paint')!=sig:
        job=u.AssetImportTask()
        job.filename=str(src)
        job.destination_path=BASE+'/Textures'
        job.destination_name='T_'+stem
        job.automated=True
        job.replace_existing=True
        job.replace_existing_settings=True
        T.import_asset_tasks([job])
        t=u.load_asset(key)
        assert t,job.imported_object_paths
    # Mipmaps matter at oblique angles. Let UE pad/resample at build time,
    # keeping the full original untouched in source control.
    for k,v in dict(srgb=True,lod_group=u.TextureGroup.TEXTUREGROUP_WORLD,
                    compression_settings=u.TextureCompressionSettings.TC_BC7,
                    mip_gen_settings=u.TextureMipGenSettings.TMGS_SHARPEN1,
                    power_of_two_mode=u.TexturePowerOfTwoSetting.STRETCH_TO_POWER_OF_TWO,
                    address_x=u.TextureAddress.TA_CLAMP,address_y=u.TextureAddress.TA_CLAMP).items():
        t.set_editor_property(k,v)
    E.set_metadata_tag(t,'Bian.Paint',sig)
    assert E.save_loaded_asset(t,False)
    g=Graph(stem)
    body=g.tex(key,'COLOR',False)
    g.output('BASE_COLOR',body)
    silk=stem in ('SnowInSummer','StudySheets','Egrets')
    g.result('ROUGHNESS',1,'return .73+.18*Pg.r;','Powdered pigment',Pg=body)
    g.output('SPECULAR',.13)
    g.result('EMISSIVE_COLOR',3,'return Pigment*'+('.061;' if silk else '.133;'),
             'Ambient scatter',Pigment=body)
    if not silk:
        g.result('NORMAL',3,'float2 d=Texture2DSample(Grain,GrainSampler,Tc*float2(3.7,2.4)).rg*2.-1.;return normalize(float3(.34*d,1.));',
                 'Plaster cracks',Tc=g.get('TextureCoordinate'),Grain=g.tex(texture_name('rock_pitted_mossy','nor_dx'),'NORMAL'))
    g.finish()
    u.log(f'BIAN painting {stem} {t.blueprint_get_size_x()} x {t.blueprint_get_size_y()} {sig}')

def strata(interior=False):
    g=Graph('IncenseStone' if interior else 'CliffBand',normal_world=True)
    args=dict(P=g.get('WorldPosition'),N=g.get('VertexNormalWS'))
    args.update(binds(g,'rock_face','Slab'))
    args.update(binds(g,'rock_pitted_mossy','Flake'))
    args.update(binds(g,'lichen_rock','Liver'))
    common="""
float3 p=P*.01;
float3 w=pow(abs(N),3.26);
w/=max(.01,w.x+w.y+w.z);
float2 sheet=p.xy*float2(.17,-.219)+float2(p.z*.021,p.x*.056);
float2 lobe=float2(p.x*.137+p.y*.079,p.z*-.144+p.y*.037);
float age=Texture2DSample(Flake,FlakeSampler,lobe*.53).r;
float layer=p.z+.167*p.x-.117*p.y+.25*sin(p.x*.72+p.y*.56)+.08*age;
float2 xy=sheet*1.41;
float2 xz=float2(p.x*.237,-layer*.396);
float2 yz=float2(p.y*-.291,-layer*.364);
float2 joint=float2((p.x+p.y+.183*p.z)*-.63,layer*-.576+.123*age);
float scar=Texture2DSample(Flake,FlakeSampler,joint).r;
float nest=Texture2DSample(Liver,LiverSampler,lobe*2.03+.15*sheet).g;
float growth=smoothstep(.18,.68,N.z*.83+nest+age*.49-.069);
float soot=1.-saturate(N.z*.5+.5);
"""
    finish="""
float3 warm=lerp(float3(.051,.033,.022),mineral*float3(.954,.809,.733),.917);
return warm*(1.06-.41*soot)*(1.-.38*smoothstep(3.8,6.3,p.z-15.2));
""" if interior else """
// Damp moss collects in seams and on upward-facing terraces. Project
// it against the cliff as well as the shelf. XY on its own leaves long
// straight bands down the vertical sides of a waterfall.
float3 tuft=Texture2DSample(Liver,LiverSampler,sheet*3.94).rgb*w.z+
            Texture2DSample(Liver,LiverSampler,xz*2.239).rgb*w.y+
            Texture2DSample(Liver,LiverSampler,yz*2.478).rgb*w.x;
float2 toe=float2(.107*p.y+.022*p.x,-.139*layer);
float grove=Texture2DSample(Liver,LiverSampler,toe+.076*joint).g;
float damp=saturate(.31+1.26*grove+.56*age+.289*N.z-.318*scar);
growth=smoothstep(.31,.819,N.z*.708+.305*nest+.544*grove+.427*damp+.29*age);
float gate=(1.-smoothstep(-183.,-179.,p.x))*smoothstep(-118.,-103.,p.y)*(1.-smoothstep(-64.,-39.,p.y));
float2 gull=float2(p.x*.258+p.y*.208,-layer*.131+age*.365);
float ink=Texture2DSample(Flake,FlakeSampler,gull).r;
mineral*=lerp(1.,.66+1.21*ink+.71*grove,gate);
mineral*=lerp(float3(1.,.873,.794),float3(.758,.98,1.026),saturate(.318+.687*grove+.198*N.z));
float3 earth=lerp(float3(.027,.041,.019),tuft*float3(.51,.65,.231),.45+.38*saturate(age*3.49));
return lerp(mineral,earth,growth*.956)*(.789+.292*N.z+.381*nest);
"""
    g.result('BASE_COLOR',3,common+"""
float3 vein=Texture2DSample(Slab,SlabSampler,xy).rgb*w.z+
            Texture2DSample(Slab,SlabSampler,xz).rgb*w.y+
            Texture2DSample(Slab,SlabSampler,yz).rgb*w.x;
float dip=saturate(.72*scar+1.04*age);
float3 ochre=lerp(float3(.587,.69,.72),float3(1.43,1.261,1.11),dip);
float band=1.-.277*pow(saturate(.5+.5*sin(layer*16.+scar*2.82)),6.);
float3 mineral=(.014+vein*.889)*ochre*(.729+1.28*scar)*band;
"""+finish,'Irregular sedimentary bedding',**args)
    g.result('ROUGHNESS',1,common+"""
return clamp(.403+.287*growth+.477*scar+.103*soot,.418,.972);
""",'Waterline',**args)
    g.result('NORMAL',3,common+"""
float2 a=(Texture2DSample(SlabN,SlabNSampler,xy).xy*2.-1.)*w.z;
float2 b=(Texture2DSample(SlabN,SlabNSampler,xz).xy*2.-1.)*w.y;
float2 c=(Texture2DSample(SlabN,SlabNSampler,yz).xy*2.-1.)*w.x;
float2 s=Texture2DSample(FlakeN,FlakeNSampler,joint).xy*2.-1.;
float3 stone=float3(a.x+b.x,-a.y-c.x,-c.y-b.y);
float3 v=stone+.452*float3(-s.x,-s.x,-s.y);
return normalize(N+.941*(v-dot(v,N)*N));
""",'Spalling face',**args)
    g.finish()

def spring():
    # Flow time along each curved sheet is stored in V (metres would give
    # a constant velocity). WPO and opacity advance the same noise field.
    for mist in (False,True):
        g=Graph('FallSpray' if mist else 'SilkFall',two=True,fx=True)
        for prop,val in [('blend_mode',u.BlendMode.BLEND_TRANSLUCENT),
                         ('shading_model',u.MaterialShadingModel.MSM_UNLIT),
                         ('enable_responsive_aa',True),('output_translucent_velocity',True)]:
            g.m.set_editor_property(prop,val)
        args=dict(ST=g.get('TextureCoordinate'),Now=g.get('Time'),P=g.get('WorldPosition'))
        if mist:
            phase="""
float seed=floor(ST.x+.001);
float plume=step(45.,seed);
float grain=frac((seed+.717)*.6180339);
float distanceFactor=frac((seed+3.5374)*.734137);
float a=seed*2.39996;
float period=.287+.444*grain+plume*1.86;
float life=frac(Now/period+distanceFactor);
float t=life*period;
float2 q=float2(frac(ST.x)-.5,ST.y-.5)*2.543;
"""
            movement="""
float2 flow=float2(cos(a),sin(a));
float3 flight=float3(flow*t*(112.+234.*distanceFactor),490.*t*(period-t));
float3 drift=float3(flow*t*(26.+24.*distanceFactor)+float2(27.*t,0.),t*(49.+19.*grain));
return lerp(flight,drift,plume);
"""
            color="""
float halo=1.-smoothstep(.018,.814,dot(q,q));
float fade=sin(life*3.14159);
float2 w=q+float2(.097*cos(q.y*9.+t*3.217+seed),.241*sin(q.x*2.33+seed+t*4.31));
float eddy=.66+.29*sin(7.72*w.x+6.739*w.y+a-t*4.031)+.12*cos(18.35*w.x+t*2.92);
float cloud=halo*(1.-smoothstep(.071,.83,dot(w,w)))*eddy;
return float4(float3(.486,.64,.672)*(.484+.529*grain),lerp(.913*halo,.189*cloud,plume)*fade*fade);
"""
        else:
            phase="""
float t=1.-ST.y;
float seed=floor(ST.x);
float x=frac(ST.x);
float wisp=step(4.79,seed);
float q=t-Now+frac(seed*.612931)*2.73;
float flutter=sin(6.51*q+seed*2.875)+.62*cos(q*13.267-seed*1.24);
float curl=sin(20.61*q+x*1.358)+.652*sin(31.27*q+x*1.4745);
float trail=cos(x*27.196+.62*curl)+.553*sin(71.252*x+.996*curl);
float noise=sin(q*93.+x*7.1+trail)*.331+.361*sin(41.189*q-x*3.19)+.416*curl;
float foam=saturate(.251+.347*noise+.178*trail+.359*t+.144*wisp);
"""
            movement="""
if(seed>28.5)
    return float3(0.,0.,1.61*curl+sin(4.721*q+seed));
float k=saturate(t+.028);
float wid=(x-.5)*(.679-.479*wisp)*cos(q*14.56+seed*1.896);
return float3(3.12*curl+2.16*flutter,4.71*flutter+2.16*curl+9.74*wid,noise*1.651)*k;
"""
            color="""
if(seed>28.5)
{
    float2 basin=float2((x-.5)*1.843,t-.491);
    float spread=length(basin);
    float ripple=sin(41.3*spread-7.47*Now+.61*trail)*.425+.52;
    float bearing=atan2(basin.x,basin.y);
    float sun=.461+.147*sin(P.y*.328+Now*1.786)+.429*ripple;
    float head=seed<29.5?0.:1.-smoothstep(.06,.546,spread+.082*noise+.073*cos(17.*bearing-Now*.129));
    float3 flow=lerp(float3(.044,.095,.107),float3(.213,.321,.342),sun);
    float3 boil=lerp(float3(.249,.341,.347),float3(.831,.913,.912),saturate(foam*sun+.294));
    float edge=1.-smoothstep(.348,.429,abs(x-.5)+.021*noise);
    if(seed>31.5)edge*=1.-smoothstep(.782,.971,t+.043*trail);
    return float4(lerp(flow,boil,head),edge*.992);
}
float3 stone=float3(.085,.156,.192);
float3 white=float3(.744,.861,.873);
float3 layer=lerp(stone,white,saturate(foam*.846+.052*trail));
float edge=1.-smoothstep(.16,.451,abs(x-.498+.039*curl+.037*noise));
float tear=smoothstep(-.78,.513,.589*flutter+noise+.39*trail+.652-.251*wisp);
float appear=smoothstep(-.182,-.012,t);
float ripple=.847+.124*sin(P.z*.011+q*14.441)+.039*trail;
return float4(layer*ripple,(.224+.518*foam)*edge*tear*appear);
"""
        g.result('WORLD_POSITION_OFFSET',3,phase+movement,'Spray' if mist else 'Dropping veil',ST=args['ST'],Now=args['Now'])
        rgba=g.custom(4,phase+color,'Silk stream',**args)
        g.result('OPACITY',1,'return saturate(Hue.w);','Edges',Hue=rgba)
        g.result('EMISSIVE_COLOR',3,'return Hue.xyz;','Cold light',Hue=rgba)
        g.finish()

def devotional_light():
    g=Graph('WickWax')
    g.output('BASE_COLOR',(.324,.026,.011))
    g.output('ROUGHNESS',.262)
    g.output('SPECULAR',.516)
    g.finish()
    # Curl slowly with the draught. Use a faster, low-amplitude variation
    # to interrupt the sway, never to turn the whole candle on or off.
    g=Graph('OilTip')
    args=dict(ST=g.get('TextureCoordinate'),Now=g.get('Time'))
    basis="""
float x=ST.x;
float y=saturate(ST.y);
float t=6.283185*x;
float push=sin(3.17*Now+t+sin(Now*.764+.1))+ .296*cos(8.041*Now+1.971*t);
float flutter=sin(Now*17.9+13.*t)*.22+cos(Now*11.3-3.4*t)*.21;
float bend=push+flutter;
"""
    g.result('WORLD_POSITION_OFFSET',3,basis+"""
return y*y*float3(1.859*bend,1.236*cos(Now*4.7-t)+flutter*.181,
         .836*cos(Now*2.38-3.17*t)+.431*bend-.641*abs(push));
""",'Draft',**args)
    g.output('BASE_COLOR',(.292,.081,.01))
    g.result('EMISSIVE_COLOR',3,basis+"""
float d=abs(dot(normalize(N),normalize(Eye)));
float halo=saturate(d*.903+.08);
float iris=smoothstep(.062,.28,y)*smoothstep(.0,.681,1.-y)*halo;
float flame=smoothstep(.0,.241,y);
float3 mid=lerp(float3(.34,.143,.073),float3(2.72,.734,.129),flame);
mid=lerp(mid,float3(10.7,7.25,2.38),saturate(iris*1.135));
mid*=.898+.105*flutter-.048*bend;
return mid*(.269+.816*pow(halo,1.76))*(1.-.761*smoothstep(.753,.969,y));
""",'Oil and wick',N=g.get('PixelNormalWS'),Eye=g.get('CameraVectorWS'),**args)
    g.output('ROUGHNESS',.81)
    g.finish()

def pour():
    """Use the same falling filament at all hours, including in shadow.
    Standard opaque surfaces are supported by the Nanite rock module.
    Free beads code their flight number separately in the measured UVs.
    """
    g=Graph('CupPour')
    args=dict(ST=g.get('TextureCoordinate'),Now=g.get('Time'))
    phase="""
float seed=ST.x;
float stage=frac(seed);
float drift=frac(Now*(2.67-.43*frac(stage*11.38))+stage);
float gleam=3.5*ST.y-Now*4.71;
float chute=.5+.5*sin(6.28318*gleam+1.73*sin(gleam*3.11+ST.x*7.6));
"""
    g.result('WORLD_POSITION_OFFSET',3,phase+"""
if(seed>=2.){
    float a=stage*86.1;
    float vel=.64+.49*frac(51.8*stage);
    float2 d=float2(cos(a),sin(a))*(.32+drift)*9.*vel;
    return float3(d, -2.9+42.5*drift*(1.-drift)*vel*vel);
}
return float3(.32*chute,.21*cos(gleam*7.1),.0)*smoothstep(.01,1.,ST.y);
""","Falling veil and drops",**args)
    colour=g.custom(3,phase+"""
float a=atan2(P.y+11101.-12.8*ST.y,P.x+6061.7+15.1*ST.y);
float thread=.5+.5*cos(a*6.+2.87*ST.y+1.14*chute+1.51*cos(gleam));
float edge=pow(saturate(1.-abs(dot(normalize(Camera-P),normalize(N)))),2.22);
float rip=pow(chute,4.)*.55+.66*thread+.28*edge-.26;
float3 body=lerp(float3(.032,.107,.112),float3(.219,.394,.355),saturate(rip));
float light=pow(saturate(.48*chute+.42*thread+edge*.43),6.);
return seed>=2.?float3(.41,.617,.579):body+float3(.57,.68,.64)*light;
""","Foam streaks",P=g.get('WorldPosition'),Camera=g.get('CameraPositionWS'),
                     N=g.get('PixelNormalWS'),**args)
    g.output('BASE_COLOR',colour)
    g.result('EMISSIVE_COLOR',3,"return Shade*.31;","Under the screen",Shade=colour)
    g.output('ROUGHNESS',.184)
    g.output('SPECULAR',.546)
    g.finish()

def rill():
    # The V coordinate follows the measured course, independent of the
    # stone's planar UVs. Both eddies are in metres from the cup landings.
    g=Graph('CupRill')
    phase="""
float2 l=P.xy*.01;
float t=1.-ST.y;
float x=ST.x-.5;
float f=t*10.2-Now*.421;
float2 a=l-float2(-60.768,-110.90);
float2 b=l-float2(-68.892,-111.647);
float spring=length(a);
float head=1.-smoothstep(.01,.76,spring);
float end=length(b);
float jam=1.-smoothstep(.01,.87,end);
float curls=sin(18.2*f+2.5*cos(x*11.+Now*.894)+3.2*sin(f*4.97));
float fibre=sin(l.x*24.94-l.y*2.+Now*2.174+1.48*cos(l.y*4.1+Now*.717));
float trim=sin(l.x*8.+l.y*17.746+Now*2.81+fibre*.773);
float wake=sin(73.*spring-Now*11.31)*head+sin(52.*end-Now*4.83)*jam;
float ripples=.297*curls+.41*fibre+.29*trim+.693*wake;
float eddy=smoothstep(.218,.562,abs(x));
"""
    args=dict(ST=g.get('TextureCoordinate'),Now=g.get('Time'),P=g.get('WorldPosition'))
    colour=g.custom(3,phase+"""
float light=pow(saturate(ripples+.092),5.);
float dapple=.475+.235*cos(l.y*6.+l.x*4.+.241*Now)+.111*trim+.154*curls;
float3 low=float3(.013,.046,.052);
float3 high=float3(.076,.179,.154);
float3 jade=lerp(low,high,saturate(dapple-.334*eddy));
float3 duckweed=float3(.74,.767,.562);
return jade+.082*light*duckweed+.215*smoothstep(.816,1.138,ripples)*head;
""","Jade sand",**args)
    g.output('BASE_COLOR',colour)
    g.result('EMISSIVE_COLOR',3,'return Jade*.116;','Shallow fill',Jade=colour)
    g.result('NORMAL',3,phase+"""
float slope=cos(14.142*f+2.438*x+.771*fibre);
return normalize(float3(.052*ripples+.136*head*wake,.038*slope+.041*trim,1.));""","Lingering fronts",**args)
    g.output('ROUGHNESS',.249)
    g.output('SPECULAR',.366)
    g.finish()

if '-Lights' in u.SystemLibrary.get_command_line():
    devotional_light()
elif '-Verses' in u.SystemLibrary.get_command_line():
    mural('Egrets')
    rill()
    pour()
elif '-SheetsOnly' in u.SystemLibrary.get_command_line():
    mural('StudySheets')
elif '-WaterOnly' in u.SystemLibrary.get_command_line():
    spring()
elif '-Scarp' in u.SystemLibrary.get_command_line():
    strata(False)
    spring()
else:
    for name in ('SnowInSummer','TwoHawsers','HeavenlyMusicians','StudySheets','Egrets'):
        mural(name)
    for inner in (True,False):strata(inner)
    rill()
    pour()
    devotional_light()
    spring()
