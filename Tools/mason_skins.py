"""Dressed stone for the defences and the piers. Share one world-aligned
surface across sections. Joints and arrises come from the geometry itself.
"""
from surface_lib import *

COLOURS={
    'Stone':(1.,.02,.11), 'Grey':(1.109,-.04,.51),
    'Gritstone':(.938,.03,.83), 'Rill':(.83,.085,1.47),
    'KilnMoss':(.881,.196,.28), 'RiverFlag':(1.052,-.03,2.5),
    'Brick':(.464,.032,.33)
}

def stonework(k):
    return k.startswith(('Embank','Cartway','QuayBlocks','PuntWalk','InletPath','WharfParapet','ReturnLeaves','StormDoors','Song','Dusk','Pale','Silent','SedgePier','Ember','Fete','Wake','Blaze')) or k in ('GateSpan','OilSpan','Merlon','Rise')

def bind(k,slot):
    if stonework(k) and slot in COLOURS:return 'MI_Hewn'+slot
    return slot

def stones():
    g=Graph('Hewn',normal_world=True)
    rock,cuts,rough=mapset(g,'rock_pitted_mossy')
    lichen,nat,_=mapset(g,'lichen_rock')
    moss,_,_=mapset(g,'moss_wood')
    def param(n,v):
        return g.make('ScalarParameter',parameter_name=n,default_value=v)
    pins=dict(P=g.get('WorldPosition'),N=g.get('VertexNormalWS'),
              Shift=param('Shift',.11))
    field="""
float3 p=P*.01;
float3 axis=abs(N);
float lid=step(.702,axis.z);
float3 u=lid>0.?float3(1.,0.,0.):(axis.x>=axis.y?float3(0.,1.,0.):float3(1.,0.,0.));
float3 v=lid>0.?float3(0.,1.,0.):float3(0.,0.,-1.);
float2 wall=float2(dot(u,p),dot(v,p));
float2 slab=wall*float2(.592,.793)+float2(-.56,.79)*Shift;
float2 grain=float2(.944*slab.x+.33*slab.y,.33*slab.x-.944*slab.y)*2.176;
"""
    wet="""
float2 flow=wall*float2(.325,lerp(.107,.215,lid)) + p.yz*.029;
float3 runs=Texture2DSample(Moss,MossSampler,flow).rgb;
float q=Texture2DSample(Fault,FaultSampler,wall*.213+flow*.435).r;
float speck=Texture2DSample(Fault,FaultSampler,grain).g;
float pit=Texture2DSample(Pock,PockSampler,slab).g;
float tide=1.-smoothstep(-1.61,-.976,p.z+.442*q-.472*runs.g);
float footing=1.-smoothstep(-.029,.78,p.z+.351*pit-.836*runs.g);
float drip=1.-smoothstep(.001,.098,abs(frac((p.y+3.)/6.+q*.135+.01*pit)-.5));
drip*=smoothstep(6.248,10.443,p.z+.877*runs.g)*(1.-lid);
float damp=saturate(footing*.431+drip*.627+.131*q+.65*tide+Soil);
float green=smoothstep(.517,.781,runs.g+.147*speck+.214*saturate(q*3.)+.374*damp+.412*Soil);
"""
    mask=dict(Soil=param('Soil',.02),Pock=rock,Fault=lichen,Moss=moss,**pins)
    g.result('BASE_COLOR',3,field+wet+"""
float mottle=.043+.214*pit+.187*speck+.082*q;
float3 body=float3(.935,.976,1.)*mottle*Value;
body+=float3(.018,.009,.002)*saturate(2.21*runs.r);
body*=1.-damp*.473;
body+=float3(.028,.028,.023)*smoothstep(.268,.347,speck);
return lerp(body,runs*float3(.338,.279,.431)+.008,green*.782);
""",'Slate, salt blooms and seepage',Value=param('Value',1.),**mask)
    g.result('ROUGHNESS',1,field+wet+"""
float r=Texture2DSample(Rough,RoughSampler,slab).r;
return clamp(.607+.521*(r-.674)+.079*green-.109*lid-.266*damp+.071*speck,.209,.866);
""",'Foot polish and rain streaks',Rough=rough,**mask)
    g.result('NORMAL',3,field+"""
float2 face=Texture2DSample(Cuts,CutsSampler,slab).rg*2.-1.;
float2 erosion=Texture2DSample(Chip,ChipSampler,grain).rg*2.-1.;
float2 scuff=(face*.556+.254*float2(dot(erosion,float2(.944,.33)),dot(erosion,float2(.33,-.944))))*(1.-.432*lid);
float3 slope=scuff.x*u+scuff.y*v;
return normalize(N+slope-N*dot(N,slope));
""",'Dressed and weathered faces',Cuts=cuts,Chip=nat,**pins)
    g.output('SPECULAR',.337)
    parent=g.finish()
    for k,values in COLOURS.items():
        name='MI_Hewn'+k
        path=BASE+'/'+name
        inst=u.load_asset(path) if E.does_asset_exist(path) else T.create_asset(name,BASE,u.MaterialInstanceConstant,u.MaterialInstanceConstantFactoryNew())
        M.set_material_instance_parent(inst,parent)
        for n,x in zip(('Value','Soil','Shift'),values):
            M.set_material_instance_scalar_parameter_value(inst,n,x)
        M.update_material_instance(inst)
        assert E.save_loaded_asset(inst,False),name
