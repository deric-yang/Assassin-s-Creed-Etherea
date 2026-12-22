"""Spring grain, ruffled reed beds, cut straw and wet field margins.
Animate the stem and its ear from the same position. Vertex masks use
world height so that the many cut-out seed heads cannot detach.
"""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from surface_lib import *

def field_motion():
    path=BASE+'/MPC_Furrow'
    if E.does_asset_exist(path):return u.load_asset(path)
    factory=next(getattr(u,x) for x in dir(u) if x in ['MaterialParameterCollectionFactoryNew','MaterialParameterCollectionFactory'])
    a=T.create_asset('MPC_Furrow',BASE,u.MaterialParameterCollection,factory())
    params=[]
    for key in ('Foot','Follow','Trail','Step'):
        p=u.CollectionVectorParameter()
        p.set_editor_property('parameter_name',key)
        p.set_editor_property('default_value',u.LinearColor(0.,0.,-9912.,0.))
        params.append(p)
    a.set_editor_property('vector_parameters',params)
    assert E.save_loaded_asset(a,False)
    return a

def stem(collection,name,hue,height=.96,reeds=False):
    g=Graph('Fen'+name,two=True)
    g.m.set_editor_property('shading_model',next(getattr(u.MaterialShadingModel,x) for x in dir(u.MaterialShadingModel) if x.replace('_','')=='MSMTWOSIDEDFOLIAGE'))
    args=dict(P=g.get('WorldPosition'),U=g.get('TextureCoordinate'),Dye=g.color(hue),Size=g.scalar(height),
              Offset=g.scalar(-171. if reeds else 6.))
    # These are UVs of individual flowers, not a camera-facing sprite.
    # The silhouettes survive to the last few pixels before the mask is
    # averaged back to the apparent area of a distant cluster.
    blossom=name in ('Flower','Flax','Pollen')
    pigment="return raw;"
    if blossom:
        args['Sides']=g.scalar(5. if name=='Flax' else 4.)
        args['Pollen']=g.color((.96,.401,.017) if name=='Flower' else (.974,.704,.179))
        shape="""
float2 o=U.xy*2.-1.;
float d=length(o);
float a=atan2(o.y,o.x)+.411;
float petal=.5+.5*cos(a*Sides);
float flat=saturate(7.*max(fwidth(o.x),fwidth(o.y)));
float lobe=.316+.644*pow(petal,.24)-.094*smoothstep(.816,.991,petal);
"""
        g.m.set_editor_property('blend_mode',u.BlendMode.BLEND_MASKED)
        g.m.set_editor_property('opacity_mask_clip_value',.402)
        g.result('OPACITY_MASK',1,shape+"""
return saturate(.41+6.*(lerp(lobe,.787,flat)-d));
""",'Separate petals',U=args['U'],Sides=args['Sides'])
        pigment=shape+"""
float vein=cos(23.*a+.41*d)*.083*(1.-flat);
float centre=1.-smoothstep(.106,.313,d);
float3 flower=raw*(.767+.328*petal+.146*d+vein);
float fringe=smoothstep(.469,.981,d);
return lerp(lerp(flower,raw*float3(1.27,1.19,1.67),fringe),Pollen,centre);
"""
    elif name in ('Heads','Fluff'):
        # Successive pairs of awns taper into a shallow notch. Fine
        # serration and sparse filaments on the two intersecting blades.
        args['Feather']=g.scalar(1. if name=='Fluff' else 0.)
        shape="""
float x=U.x*2.-1.,y=U.y;
float taper=min(1.,min(1.72*y+.272,(1.-y)*1.87+.04));
float fin=y*(7.+Feather*7.)-.71*abs(x)+.29*sign(x);
float barbs=.5+.5*sin(6.28318*fin);
float flat=saturate(4.9*max(fwidth(x),fwidth(y)));
"""
        g.m.set_editor_property('blend_mode',u.BlendMode.BLEND_MASKED)
        g.m.set_editor_property('opacity_mask_clip_value',.445)
        g.result('OPACITY_MASK',1,shape+"""
float fringe=.459-.311*Feather+(.66+.461*Feather)*smoothstep(.09,.921,barbs);
float edge=taper*lerp(fringe,.801,flat);
return saturate(.446+6.*(edge-abs(x)));
""",'Whiskers on the ears',U=args['U'],Feather=args['Feather'])
        pigment=shape+"""
float groove=lerp(.579+.471*barbs,1.,flat);
return raw*groove*(.76+.33*abs(x)+.174*y);
"""
    g.result('BASE_COLOR',3,"""
float v=saturate((P.z-Offset)/(Size*100.));
float t=.5+.5*sin(P.x*.049+P.y*.023)*cos(P.y*.083+.713);
float fibre=1.-saturate(fwidth(U.x)*5.);
float crease=1.-smoothstep(.005,.11,abs(U.x-.5));
float speckle=sin(U.x*36.+U.y*2.3)*fibre;
float band=.48+.276*sin(P.y*.0054-P.x*.0041+.71*t)+.179*cos(P.x*.015+P.y*.0035-.311*t);
float3 tip=Dye*float3(1.268,1.14,.978);
float3 raw=lerp(Dye*float3(.408,.523,.447),tip,v)*(.723+.334*band+.26*t+fibre*crease*.187+.095*speckle);
"""+pigment,'Shaded stalks and gold tips',**args)
    g.result('SUBSURFACE_COLOR',3,"return Dye*float3(.782,.846,.376);",'Thin ears',Dye=args['Dye'])
    g.output('ROUGHNESS',.679)
    g.output('SPECULAR',.213)
    disp={k:g.make('CollectionParameter',collection=collection,parameter_name=k) for k in ('Foot','Follow','Trail','Step')}
    g.result('WORLD_POSITION_OFFSET',3,"""
float h=saturate((World.z-Offset)/(Size*100.));
float gust=sin(World.x*.00621+World.y*.00271-TimeIn*2.42);
float ruffle=sin(World.y*.0191-TimeIn*2.74+1.31*gust);
float push=smoothstep(-.84,.91,gust);
float2 lean=float2(3.61+9.32*push+2.57*ruffle,3.1*sin(TimeIn+World.y*.0084)+.812*ruffle);
float2 v=World.xy-Foot.xy;
float2 n=World.xy-Follow.xy;
float2 t=World.xy-Trail.xy;
float now=Foot.w*(1.-smoothstep(27.,86.,length(v)));
float then=Follow.w*(1.-smoothstep(32.,92.,length(n)));
float late=Trail.w*(1.-smoothstep(29.,91.,length(t)));
float area=max(max(now,.831*then),.581*late);
float2 spread=now*v+.731*then*n+.479*late*t-Step.xy*.012*area;
float2 shift=spread*rsqrt(9.+dot(spread,spread))*area*41.;
float2 bend=lean*Size+shift;
return float3(bend,-.0047*dot(bend,bend)-8.5*area)*h*h;
""",'Trailing footfalls in a crosswind',World=args['P'],Offset=args['Offset'],Size=args['Size'],TimeIn=g.get('Time'),**disp)
    g.finish()

def silt(collection):
    g=Graph('Furrow')
    step=g.make('CollectionParameter',collection=collection,parameter_name='Step')
    f=mapset(g,'mud_forest')[0]
    # Perpendicular projection on eroded faces. Never add height to both
    # ground coordinates: on the west bank it cancels the X gradient.
    damp="""
float2 bed=float2((-P.x-1923.)/594.,(P.y+18109.)/1132.);
float wetpath=.308*max(bed.x,0.)+.632*max(bed.y,0.)+.027*sin(P.x*.096)+.031*cos(P.y*.081);
float waterX=smoothstep(.825,1.,Step.z);
float range=smoothstep(-.165,.087,bed.x)*(1.-smoothstep(.91,1.28,bed.x));
range*=smoothstep(-.09,.034,bed.y)*(1.-smoothstep(.88,1.19,bed.y));
float soaking=range*(1.-smoothstep(waterX-.097,waterX+.022,wetpath))*smoothstep(0.,.142,waterX);
float tide=1.-smoothstep(-186.,-96.,P.z+2.91*sin(P.x*.122+P.y*.157)+4.748*sin(P.y*.101));
float water=max(tide,soaking);
"""
    g.result('BASE_COLOR',3,damp+"""
float2 q=P.xy*.0031;
float3 nrm=abs(normalize(cross(ddy(P),ddx(P))));
float3 amount=pow(nrm,3.);
amount/=max(.001,amount.x+amount.y+amount.z);
float3 tc=amount.z*Texture2DSample(S,SSampler,q).rgb+
          amount.x*Texture2DSample(S,SSampler,P.zy*.0031).rgb+
          amount.y*Texture2DSample(S,SSampler,P.xz*.0031).rgb;
float pebbles=Texture2DSample(S,SSampler,-q.yx*3.21).r;
float p=.5+.5*sin(P.x*.0278+.46*cos(P.z*.19))*sin(P.y*.0164-1.37*q.x);
float3 a=(.706*tc+.434*pebbles)*lerp(float3(.811,.689,.543),float3(1.48,1.081,.731),p);
float lichen=saturate((.46-p+sin(P.y*.117)*.076)*2.4)*smoothstep(-130.,-36.,P.z);
a=lerp(a,a*float3(.581,.893,.551),lichen*.64);
return lerp(a,a*float3(.29,.469,.526),water)+float3(.011,.009,.008);
""",'Wet silt, exposed roots',P=g.get('WorldPosition'),S=f,Step=step)
    g.result('ROUGHNESS',1,damp+'return lerp(.769,.217,water);','Softening field margins',P=g.get('WorldPosition'),Step=step)
    g.output('SPECULAR',.356)
    g.finish()

def straw():
    g=Graph('RushMat',two=True)
    g.result('BASE_COLOR',3,"""
float2 q=float2(P.x+.34*P.z,P.y);
float strand=sin(P.y*2.49+.36*sin(q.x*.24)+P.z*.16);
float micro=1.-smoothstep(.3,3.,fwidth(q.y));
float fine=.107*micro*(strand+.567*sin(P.y*6.4+q.x*.1));
float longpatch=.5+.5*sin(q.y*.044+P.x*.0132)*sin(P.z*.062-.691+q.x*.0171);
float straw=Texture2DSample(S,SSampler,q*.0021).r;
float moss=saturate((straw-.112)*5.2+(longpatch-.61)*2.45);
float3 dyed=lerp(float3(.27,.169,.083),float3(.111,.119,.049),moss);
return dyed*(.812+fine+.085*sin(U.y*14.84)+1.73*straw+.105*longpatch);
""",'Old thatch with damp moss',P=g.get('WorldPosition'),U=g.get('TextureCoordinate'),S=mapset(g,'mud_forest')[0])
    g.output('ROUGHNESS',.789)
    g.output('SPECULAR',.244)
    g.finish()

def author():
    field=field_motion()
    stem(field,'Corn',(.197,.226,.054))
    stem(field,'Heads',(.614,.437,.134))
    stem(field,'Flower',(.937,.653,.041),1.18)
    stem(field,'Flax',(.366,.495,.759),.83)
    stem(field,'Oil',(.132,.207,.054),1.18)
    stem(field,'Deep',(.118,.201,.088),.83)
    stem(field,'Moss',(.099,.167,.046),.395)
    stem(field,'Pollen',(.749,.716,.529),.395)
    stem(field,'Rush',(.18,.207,.082),1.64,True)
    stem(field,'Fluff',(.628,.555,.394),1.64,True)
    silt(field)
    straw()

if __name__=='__main__':author()
