"""Eight moving umbrellas nearest to the view. Positions and radii in metres."""
from surface_lib import *
def canopy(g):
    path=BASE+'/MPC_Umbrellas'
    if E.does_asset_exist(path):a=u.load_asset(path)
    else:
        factory=next(getattr(u,x) for x in dir(u) if x in ['MaterialParameterCollectionFactoryNew','MaterialParameterCollectionFactory'])
        a=T.create_asset('MPC_Umbrellas',BASE,u.MaterialParameterCollection,factory())
    params=list(a.get_editor_property('vector_parameters'))
    names=[str(p.get_editor_property('parameter_name')) for p in params]
    targets=['Top%d'%i for i in range(8)]+['Slant%d'%i for i in range(8)]
    for key in targets:
        if key in names:continue
        p=u.CollectionVectorParameter()
        p.set_editor_property('parameter_name',key)
        p.set_editor_property('default_value',u.LinearColor(0.,0.,-6.,0.))
        params.append(p)
    if len(params)!=len(names):
        a.set_editor_property('vector_parameters',params)
        assert E.save_loaded_asset(a,False)
    params={k:g.make('CollectionParameter',collection=a,parameter_name=k) for k in targets}
    code="""
float4 roofs[8]={Top0,Top1,Top2,Top3,Top4,Top5,Top6,Top7};
float4 shafts[8]={Slant0,Slant1,Slant2,Slant3,Slant4,Slant5,Slant6,Slant7};
[unroll] for (int k=0;k<8;k++)
{
    float3 d=p-roofs[k].xyz;
    float2 off=d.xy+d.z*float2(.045,-.019);
    float dist2=dot(off,off);
    float r=roofs[k].w;
    if(d.z<.055 && d.z> -2.68 && dist2<r*r){
        float t=sqrt(dist2)/max(r,.01);
        float sag=shafts[k].w*t*(.593+.407*t);
        if(dot(shafts[k].xyz,d)<-sag+.011)return 0.0;
    }
}
"""
    return params,code
