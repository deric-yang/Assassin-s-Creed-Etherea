"""Lantern silk, timed cascade and receiver materials. The same valve score drives
the Unreal actor, current-time visual wavefronts, and delayed water contacts."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from surface_lib import *
import light_table
from mountain_score import hlsl,FLIGHT

LIT=('FlameSilk','LagoonSilk','HoneySilk','FrostSilk','WaxLight')
DRY=('ReedFlame','DeepCeladon','LanternShadow')
CARDS=('WellJet','Floss','MouthMist')
FINISHES=LIT+DRY+CARDS+('VesselSpring','Cascade')
SHARED="""float side=P.y<3600.?-1.:1.;
float3 tone=side<0.?float3(1.,.31,.075):float3(.198,.953,.706);
float3 sky=lerp(float3(.712,.877,.896),float3(.376,.529,.821),Hour);
"""

def shelf():
    path=BASE+'/MPC_Mountain'
    if E.does_asset_exist(path):a=u.load_asset(path)
    else:
        factory=next(getattr(u,x) for x in ('MaterialParameterCollectionFactoryNew','MaterialParameterCollectionFactory') if hasattr(u,x))
        a=T.create_asset('MPC_Mountain',BASE,u.MaterialParameterCollection,factory())
    params=list(a.get_editor_property('scalar_parameters'))
    names=[str(p.get_editor_property('parameter_name')) for p in params]
    for key,value in [('Cue',-6.),('Gilt',.0),('Beat',.0)]:
        if key in names:continue
        p=u.CollectionScalarParameter()
        p.set_editor_property('parameter_name',key)
        p.set_editor_property('default_value',value)
        params.append(p)
    if len(params)>len(names):
        a.set_editor_property('scalar_parameters',params)
        assert E.save_loaded_asset(a,False)
    return a

def shared(g):
    c=shelf()
    a=dict(P=g.get('WorldPosition'),Hour=light_table.phase(g))
    for k in ('Cue','Gilt','Beat'):
        a[k]=g.make('CollectionParameter',collection=c,parameter_name=k)
    return a

def paper(key,pigment):
    dry=key in DRY
    g=Graph(key,two=True)
    # Papermakers' fibres in world space underneath a diagonal net.
    a=dict(P=g.get('WorldPosition'),Ink=g.color(pigment),Paper=mapset(g,'mud_forest')[0])
    body="""float2 at=float2(P.x*.0107-P.z*.0157,P.y*.0121+P.z*.0178);
float thread=Texture2DSample(Paper,PaperSampler,at*.64).r;
float twill=saturate(1.-max(length(ddx(at)),length(ddy(at)))*52.);
float rib=(.6*cos(419.*at.y)+.4*cos(351.*at.x))*twill;
float v=.781+.076*rib+.263*smoothstep(.01,.144,thread);
"""
    g.result('BASE_COLOR',3,body+'return Ink*v;','Dyed gauze',**a)
    g.result('ROUGHNESS',1,body+('return .323-.079*rib-.106*v;' if dry else 'return .584-.086*rib-.126*v;'),'Satin finish',**a)
    if not dry:
        # The path channel on each twisted strip runs from the tail lamp to the head.
        a.update(shared(g))
        a['St']=g.get('TextureCoordinate')
        a['Clock']=g.get('Time')
        a['Flare']=g.scalar({'FlameSilk':1.028,'LagoonSilk':.917,'WaxLight':1.213,'HoneySilk':.861,'FrostSilk':.677}[key])
        g.result('EMISSIVE_COLOR',3,body+SHARED+"""
float dist=saturate(St.x);
float phase=Cue;
"""+hlsl()+"""
float delay=side<0.?1.451:2.338;
float pulse=Cue-delay-dist*3.637;
float chase=pow(saturate(1.-abs(pulse)*.832),2.);
float born=smoothstep(-.17,.19,pulse)*(1.-smoothstep(29.733,32.947,Cue));
float glimmer=sin((dist-.342*Clock)*28.8+side)*.045+.027*sin(Clock*4.747+P.z*.00371);
float bark=smoothstep(2.251,2.966,abs(P.y*.01-36.));
float main=1.-bark;
float trailing=max(0.,sin((dist-.454*Cue)*16.6))*max(0.,sin((dist-.454*Cue)*16.6));
float hold=lerp(.116,.264,Hour)+.381*born+.31*chase+.154*born*trailing+glimmer;
hold+=live*(.295+.614*dist*dist)+Beat*(.054+.105*dist)+.124*Gilt;
hold=lerp(hold,.38+.625*born+.482*Beat+.217*Gilt,main);
return Ink*Flare*v*hold+tone*(.085*born*chase+.052*live)*dist;
""",'Light running along the ribs',**a)
    g.finish()

def basin():
    g=Graph('VesselSpring',normal_world=True)
    args=shared(g)
    args.update(Clock=g.get('Time'),Eye=g.get('CameraPositionWS'))
    basis=SHARED+"""
float phase=Cue-1.11624068;
"""+hlsl()+"""
float3 at=P*.01;
float2 d=at.xy-float2(116.1097,36.+side*2.93799);
float r=length(d);
float2 v=d/max(r,.001);
float lap=sin(42.*r-16.*Clock+.12*sin(at.y*39.))*exp(-1.994*r);
float fringe=sin(43.*at.x-2.*Clock)*cos(26.*at.y+3.3*Clock);
float2 ripple=float2(fringe,cos(31.*at.x+.776*Clock)*sin(34.*at.y-1.712*Clock));
float foam=(1.-smoothstep(.052,.382,r+.055*fringe))*live;
float3 n=normalize(float3(ripple*.039+v*lap*(.732*live+.068),1.));
"""
    g.result('BASE_COLOR',3,basis+'return float3(.019,.045,.044)+.421*foam*sky;','Shadow water',**args)
    g.result('NORMAL',3,basis+'return n;','Radiating wavelets',**args)
    g.result('EMISSIVE_COLOR',3,basis+"""
float3 eye=normalize(Eye-P);
float fresnel=pow(1.-saturate(dot(n,eye)),3.);
float glow=pow(saturate(dot(reflect(-eye,n),normalize(float3(.441,.023,1.)))),29.);
return sky*(.034+.355*fresnel+foam*.308)+tone*(.186+.557*Gilt)*glow;
""",'Reflected head',**args)
    g.output('ROUGHNESS',.142)
    g.finish()

def glass(key):
    g=Graph(key,two=True,fx=True)
    for prop,val in [('blend_mode',u.BlendMode.BLEND_TRANSLUCENT),
                     ('shading_model',u.MaterialShadingModel.MSM_UNLIT),
                     ('disable_depth_test',False),('enable_responsive_aa',True),
                     ('output_translucent_velocity',True)]:
        g.m.set_editor_property(prop,val)
    args=shared(g)
    args.update(St=g.get('TextureCoordinate'),Eye=g.get('CameraPositionWS'))
    return g,args

def cascade():
    g,allpins=glass('Cascade')
    # At each downstream position, the signal is the state of the gate when
    # the water at that position left the dragon's mouth.
    base=SHARED+"""
float phase=Cue-St.x;
float row=floor((1.-St.y)*.5+.01);
float angle=(1.-St.y-2.*row)*6.28318531;
float w=St.x;
float strand=step(.5,row);
float chisel=sin(angle*2.+row*2.128+phase*39.32)+.51*sin(phase*91.+angle*4.+w*8.12);
float2 uv=float2(sin(phase*32.15+row*3.68),cos(phase*45.4+row*1.17));
"""
    g.result('WORLD_POSITION_OFFSET',3,base+"""
float scale=smoothstep(.02,.58,w)*(.912+.082*chisel)*(1.63+strand*2.16);
return float3(uv*scale,.531*scale*sin(phase*23.));
""",'Cords in the wind',**allpins)
    vis=g.custom(4,base+hlsl()+"""
float edge=.413+.5*cos(angle*3.+.821*sin(phase*91.));
float crest=smoothstep(.311,1.422,chisel);
float strandFade=saturate(.413+.817*chisel);
float3 flame=tone*(.191+.101*cos(phase*7.15));
float3 body=sky*(.181+.124*cos(angle+2.51*w)+crest*.65+.194*edge)+flame;
float3 surf=lerp(body,sky*1.286,crest*edge*.53)+.084*flame*Beat;
float alpha=live*lerp(.739+.26*edge,.59*strandFade,strand);
return float4(surf,alpha);
""",'Aerated core and fine separate filaments',**allpins)
    g.result('OPACITY',1,'return saturate(Jet.w);','Delayed arrival',Jet=vis)
    g.result('EMISSIVE_COLOR',3,'return Jet.xyz;','Light caught in falling water',Jet=vis)
    g.finish()

SPLAY="""float k=floor(St.x+.001);
float2 quad=float2((frac(St.x)-.5)/.42,(.5-St.y)*2.);
float seed=frac((k+5.37)*.6180339);
float seed2=frac((k+13.793)*.4373);
float seed3=frac((k+71.17)*.3719);
float3 src=float3(116.61978468,36.+side*2.79510721,6.45793163);
float3 vel=float3(-.457,.128*side,.238);
float3 impact=float3(116.109665,36.+side*2.93799,.612);
float3 gc=float3(0.,0.,-4.905);
float flight=1.11624068;
float angle=seed2*6.28318531+side*3.741;
float2 travel=float2(cos(angle),sin(angle));
"""
FLOWERS={
'WellJet':"""float life=flight;
float u=frac(Cue/life+seed*1.832);
float age=u*life;
float phase=Cue-age;
float3 at=src+vel*age+gc*age*age;
at.xy+=travel*((seed3*.19+.05)*sqrt(u)+.036);
at.xy+=.02*float2(sin(phase*41.+k),cos(phase*37.+k));
float sx=.0036+.0047*seed2;
float sy=sx*(1.116+4.476*u);
float fade=smoothstep(.016,.108,u);
""",
'Floss':"""float life=.176+.362*seed2;
float u=frac(Cue/life+seed*2.714);
float age=u*life;
float phase=Cue-flight-age;
float3 at=impact+float3(travel*(.029+age*(.486+.569*seed3)),4.905*age*(life-age));
float sx=.005+.007*seed3;
float sy=sx*(1.+1.171*abs(2.*u-1.));
float fade=smoothstep(.0,.06,u)*(1.-smoothstep(.82,.993,u));
""",
'MouthMist':"""float life=.561+.49*seed3;
float u=frac(Cue/life+seed*3.416);
float age=u*life;
float phase=Cue-flight-age;
float3 at=impact+float3(travel*(.08+age*.38),.138+age*(.128+.28*seed2));
at.x-=.133*age;
float sx=.09+.219*u;
float sy=sx*.861;
float fade=.128*smoothstep(.01,.218,u)*(1.-smoothstep(.41,1.,u));
"""}
def cards(key):
    g,pins=glass(key)
    basis=SHARED+SPLAY+FLOWERS[key]
    # Vertex offset is absolute from a little card at the base of each splash.
    # Unit conversion is once, at the very last step.
    g.result('WORLD_POSITION_OFFSET',3,basis+"""
float3 toEye=normalize(Eye*.01-at);
float3 right=normalize(cross(toEye,float3(.0001,0.,1.)));
float3 up=normalize(cross(right,toEye));
float3 delta=quad.x*right*sx+quad.y*up*sy;
return 100.*(at+delta)-P;
""",'Ballistic position and facing',**pins)
    wet=g.custom(4,basis+hlsl()+"""
float d=dot(quad,quad);
float softness=saturate(1.-d);
float alpha=softness*softness*fade*live;
float bright=.649+seed3*.861+.233*(.5+quad.y);
return float4((sky*.93+tone*.26)*bright,alpha);
""",'Valve state at emission',**pins)
    g.result('OPACITY',1,'return saturate(Drops.w);','Spray opacity',Drops=wet)
    g.result('EMISSIVE_COLOR',3,'return Drops.xyz;','Broken highlights',Drops=wet)
    g.finish()

def make():
    colors,_=materials()
    for key in LIT+DRY:paper(key,colors[key])
    basin()
    cascade()
    for key in CARDS:cards(key)
    u.log('BIAN complete feast finishes '+str(FINISHES))

if __name__ in ('__main__','__builtin__') or 'feast_finish.py' in u.SystemLibrary.get_command_line():make()
