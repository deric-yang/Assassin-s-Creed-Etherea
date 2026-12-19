"""Materials for the stone stair, timber footbridge and the paper-makers' stalls."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from spring import Graph,binds,mapset,texture_name
import rain_cover
from surface_lib import u

def flagstones():
    g=Graph('Gritstone',normal_world=True)
    args=dict(P=g.get('WorldPosition'),N=g.get('VertexNormalWS'),U=g.get('TextureCoordinate'),
              Eye=g.get('CameraPositionWS'),Clock=g.get('Time'),Cover=rain_cover.tex(g))
    args.update(binds(g,'rock_face','Cut'))
    args.update(binds(g,'brick_moss_001','Lichen'))
    args.update(binds(g,'mud_forest','Silt'))
    # U encodes block distance to the arris and random variation, independently of projection.
    contact=g.custom(4,"""
float3 p=P*.01;
float2 a=abs(N.xy);
float2 e=abs(N.z)>.626?p.xy*float2(1.,-1.):float2((a.x>a.y?p.y:p.x),-p.z);
float2 d=e*float2(.627,.79);
float2 m=p.xy*float2(.121,.137)+p.z*float2(.069,-.141);
float3 grain=Texture2DSample(Cut,CutSampler,d).rgb;
float stain=Texture2DSample(Cut,CutSampler,m).r;
float soil=Texture2DSample(Silt,SiltSampler,m*.584).g;
float3 green=Texture2DSample(Lichen,LichenSampler,d*.444).rgb;
float joint=1.-smoothstep(.018,.136,U.x+grain.b*.159);
float edge=1.-smoothstep(.003,.02,U.x);

float shoulder=smoothstep(1.31,3.03,abs(p.y+33.25))*smoothstep(-49.,-46.,p.x);
float mist=saturate(.48*soil+1.02*stain+1.008*green.g-.09);
float ends=smoothstep(.17,.67,.79*shoulder+.33*joint+.321*edge);
float roots=smoothstep(.183,.413,.231*mist+green.g+.077*joint+soil+.311*grain.r);
float growth=roots*lerp(.043,.782,ends)*saturate(1.27-1.03*edge);
float2 pixel=(p.xy+p.z*float2(.045,-.019)+float2(96.,128.))/256.;
float delta=Texture2DSampleLevel(Cover,CoverSampler,pixel,0).r*32.-4.-p.z;
float wet=1.-smoothstep(.14,1.31,delta);
float pool=smoothstep(.08,.21,grain.r+stain+soil*.4)*smoothstep(.951,.99,N.z);
return float4(wet,growth,joint,pool);
""",'Wear, runnels and shelter',**args)
    args['Hit']=contact
    core="""
float3 p=P*.01;
float2 a=abs(N.xy);
float2 e=abs(N.z)>.626?p.xy*float2(1.,-1.):float2((a.x>a.y?p.y:p.x),-p.z);
float2 d=e*float2(.627,.79);
float2 m=p.xy*float2(.121,.137)+p.z*float2(.069,-.141);
float rim=1.-smoothstep(.001,.024,U.x);
float wet=Hit.x;
float growth=Hit.y;
float joint=Hit.z;
float pool=Hit.w;
"""
    g.result('BASE_COLOR',3,core+"""
float3 stone=Texture2DSample(Cut,CutSampler,d).rgb;
float3 M=Texture2DSample(Lichen,LichenSampler,d*.444).rgb;
float k=Texture2DSample(Cut,CutSampler,d*2.041).g;
float h=Texture2DSample(Silt,SiltSampler,m).g;
float lumps=Texture2DSample(Cut,CutSampler,d*4.731+12.711).r;
float worn=dot(stone,float3(.69,.441,.17));
float grain=clamp(.57+.91*U.y+1.31*h+1.7*k+.917*lumps,.6,1.56);
float3 base=lerp(float3(.020,.022,.024),float3(.162,.19,.192),smoothstep(.054,.254,worn))*grain;
base+=.012*smoothstep(.096,.165,lumps);
float3 algae=(M*float3(.431,.591,.224)+float3(.018,.024,.005))*(.425+1.9*k);
float3 block=lerp(base,algae,growth*.87)*(.746+.16*N.z+.221*rim-.32*joint);
return block*(1.-wet*(.188+.121*pool));
""",'Bruised blue stone and ochre deposits',**args)
    g.result('ROUGHNESS',1,core+"""
float r=Texture2DSample(CutR,CutRSampler,d).r;
float d0=Texture2DSample(Cut,CutSampler,d*4.1).g;
float water=saturate(.221+wet*(.281+.366*pool)+.131*rim);
return clamp(.377+.213*(r-.54)+.168*growth-.372*water+.362*d0,.081,.659);
""",'Open sky on the worn edge',**args)
    g.result('NORMAL',3,core+"""
float2 n=Texture2DSample(CutN,CutNSampler,d).rg*2.-1.;
float2 micro=Texture2DSample(CutN,CutNSampler,d*5.891).rg*2.-1.;
float2 root=Texture2DSample(LichenN,LichenNSampler,d*2.41).rg*2.-1.;
float2 t=n*.725+micro*.29+root*(.5*growth+.13);
float3 b=abs(N.z)>.626?float3(t.x,-t.y,0.):(a.x>a.y?float3(0.,t.x,-t.y):float3(t.x,0.,-t.y));
float2 drip=float2(0.,0.);
float range=1.-smoothstep(6.,16.,distance(P,Eye)*.01);
[branch] if(range*pool*wet>.014)
{
    [unroll] for(int i=0;i<2;i++)
    {
        float2 g=p.xy*(2.33+i*.73)+float2(i*.6961,i*.313);
        float2 id=floor(g);
        float r=frac(sin(dot(id,float2(71.563,45.372)))*7463.434);
        float2 v=frac(g)-.5-.32*(frac(r*float2(81.954,24.113))-.5);
        float phase=frac(Clock*(.804+.632*r)+r*4.63+i*.571);
        float dist=length(v)+.0001;
        float band=dist-phase*.77;
        float rain=cos(76.*band)*exp(-278.*band*band)*max(0.,1.-phase*1.842);
        drip+=v/dist*rain*.127;
    }
}
return normalize(N+b*(1.-pool*wet*.648)+float3(drip*range*pool*wet,0.));
""",'Quarry scratches and expanding rain rings',**args)
    g.output('SPECULAR',.49)
    g.finish()

def fibrous():
    for key,shade in [('Rag',(.593,.514,.378)),('Sealed',(.209,.061,.032))]:
        g=Graph(key,two=True)
        args=dict(U=g.get('TextureCoordinate'),P=g.get('WorldPosition'),Hue=g.color(shade))
        args.update(binds(g,'fine_grained_wood','Fibre'))
        args.update(binds(g,'mud_forest','Dirt'))
        g.result('BASE_COLOR',3,"""
float2 p=U*float2(.615,1.847);
float k=Texture2DSample(Fibre,FibreSampler,p).g;
float w=Texture2DSample(Dirt,DirtSampler,.00912*(P.xy+P.z*float2(.142,.667))).r;
float3 old=Hue*(.66+1.27*k+.48*w);
return old*lerp(.743,1.,smoothstep(.017,.131,w));
""",'Mulberry pulp and water stains',**args)
        g.result('NORMAL',3,"""
float2 n=Texture2DSample(FibreN,FibreNSampler,U*float2(1.11,4.78)).rg*2.-1.;
return normalize(float3(n*.269,1.));
""",'Pressed fibres',**args)
        g.output('ROUGHNESS',.596 if key=='Rag' else .328)
        g.output('SPECULAR',.36)
        g.finish()
    g=Graph('WickRed',two=True)
    args=dict(U=g.get('TextureCoordinate'),P=g.get('WorldPosition'),N=g.get('VertexNormalWS'),T=g.get('Time'))
    args.update(binds(g,'fine_grained_wood','Fibre'))
    g.m.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT)
    g.result('EMISSIVE_COLOR',3,"""
float2 uv=P.xy*.003+P.z*float2(.0,.023);
float fleck=Texture2DSample(Fibre,FibreSampler,uv).r;
float t=1.+sin(T*3.04+P.y*.0113)*.061+sin(T*21.3+P.x*.0214)*.027;
float paper=1.-smoothstep(.11,1.,abs(N.z));
float3 ember=lerp(float3(.059,.00073,.00019),float3(1.31,.012,.0029),paper);
float3 core=float3(4.859,.317,.029)*smoothstep(.633,.981,paper)*(.834+.272*sin(P.z*.329));
float fiber=.754+.49*sin(P.y*.254+P.x*.251)*sin(P.z*.328);
float rib=1.-.21*pow(abs(cos(P.z*1.47)),8.);
return (ember+core)*rib*t*(.412+2.98*fleck)*(.88+fiber*.26);
""",'Crimson lantern paper',**args)
    g.finish()

def leaves():
    for key in ('Ivy','Verdure','Loquat'):
        g=Graph(key,two=True)
        args=dict(U=g.get('TextureCoordinate'),P=g.get('WorldPosition'),T=g.get('Time'),
            Base=g.color({'Ivy':(.021,.095,.025),'Verdure':(.061,.088,.014),'Loquat':(.142,.069,.019)}[key]))
        args.update(binds(g,'brick_moss_001','Moss'))
        g.result('BASE_COLOR',3,"""
float2 p=P.xy*.014+P.z*float2(.007,.019);
float grain=Texture2DSample(Moss,MossSampler,p).g;
float v=abs(U.x-.5);
float mid=1.-smoothstep(.001,.025,v);
float small=1.-smoothstep(.007,.043,abs(frac((U.y-.68*v)*7.47)-.5));
float shape=mid+.48*small*(1.-smoothstep(.11,.51,v));
float brightness=.643+grain*1.854+.353*U.y+.277*sin(P.x*.114+P.z*.081);
return (Base+float3(.074,.098,.018)*shape)*brightness;
""",'Vein forks and spores',**args)
        g.output('ROUGHNESS',.346 if key=='Ivy' else .521)
        g.output('SPECULAR',.44)
        if key=='Ivy':
            g.result('WORLD_POSITION_OFFSET',3,"""
float k=sin(T*2.116+P.z*.068)+.42*cos(T*.736+P.x*.042+P.y*.031);
return float3(1.,-.314,.059)*k*(.163+.711*U.y);
""",'Slow gust at the edge of the eave',**args)
        g.finish()
if 'paper_surface.py' in u.SystemLibrary.get_command_line():
    flagstones()
    fibrous()
    leaves()
