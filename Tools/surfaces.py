"""Bian look development. Use metre-scaled UVs on carvings, world units on long walls and paving."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from surface_lib import *
from spring import all_rain
import weft
import rain_cover
rain_cover.prepare()
colors,glow=materials()
import_tex()
def masonry(key,tile,scale,tint,amount,rough,shiny=False):
    g=Graph(key,normal_world=True)
    base,bump,grit=mapset(g,tile)
    args=dict(P=g.get('WorldPosition'),N=g.get('VertexNormalWS'))
    # Use the dominant axis. Paving changes from dark wet mortar to mirror-like patches on top faces.
    coord='''float3 q=P/'''+str(float(scale))+''';
float3 a=abs(N);
float2 uv=a.z>.57 ? float2(q.x,-q.y) : (a.x>a.y ? float2(q.y,-q.z) : float2(q.x,-q.z));
'''
    wet='''float2 p=P.xy*.0083;
float broad=sin(dot(p,float2(.82,.306))+.615*sin(p.y*2.51))+cos(dot(p,float2(-.72,.97))+.523*cos(p.x*2.71));
float fine=.337*sin(p.y*5.1+cos(5.79*p.x))+.148*cos(p.x*7.32+sin(4.6*p.y));
float local=Texture2DSample(Rough,RoughSampler,uv*.283+float2(.27,.68)).r;
float wet=smoothstep(.17,1.27,broad*.66+fine+2.26*(local-.51))*saturate(N.z*4-2.68);
''' if shiny else 'float wet=.21*saturate(N.z);'
    raw='''float3 al=Texture2DSample(Albedo,AlbedoSampler,uv).rgb;
float light=0.82+.09*cos(P.z*.006+P.x*.005)+.08*sin(P.y*.012+P.z*.012);
float variance=Texture2DSample(Albedo,AlbedoSampler,uv*.166+float2(.15,.42)).g;
float rivulet=Texture2DSample(Albedo,AlbedoSampler,uv*float2(6.17,.36)).r;
float salt=smoothstep(.079,.234,rivulet+.723*variance);
light*=.79+.19*salt+.147*sin(uv.y*6.737+variance*11.43);
float baseShade=smoothstep(-45,116,P.z+49*variance-62*salt);
float3 damp=lerp(float3(.64,.734,.63),float3(1,1,1),baseShade);
return al*'''+fmt(tint)+'''*light*damp*(.78+.61*saturate(variance*2.3))*(1-.23*wet);'''
    g.result('BASE_COLOR',3,coord+wet+raw,'Weathered surface',**args,Albedo=base,**({'Rough':grit} if shiny else {}))
    roughness='''float r=Texture2DSample(Rough,RoughSampler,uv).r;
return clamp(lerp('''+str(rough)+'''+.35*(r-.49),.079+.064*r,wet),.068,.89);'''
    g.result('ROUGHNESS',1,coord+wet+roughness,'Damp to standing water',**args,Rough=grit)
    normal='''float2 f=(Texture2DSample(NormalMap,NormalMapSampler,uv).rg*2-1)*'''+str(amount)+'''*(1-.96*wet);
float3 perturb=a.z>.57?float3(f.x,-f.y,0):(a.x>a.y?float3(0,f.x,-f.y):float3(f.x,0,-f.y));
return normalize(N+perturb);'''
    g.result('NORMAL',3,coord+wet+normal,'Cut joints',**args,NormalMap=bump,**({'Rough':grit} if shiny else {}))
    g.output('SPECULAR',.53)
    g.finish()
def ceramic(key):
    g=Graph(key,two=True)
    tex=mapset(g,'rock_face')
    args={'P':g.get('WorldPosition')}
    source=tex[0]
    coord='float2 uv=float2(P.x+P.z*.91,P.y+P.z*.72)*.00581;'
    g.result('BASE_COLOR',3,coord+'''float v=Texture2DSample(Source,SourceSampler,uv).g;
float spot=Texture2DSample(Source,SourceSampler,uv*3.7).r;
float pool=pow(saturate(v*4.3+spot*2.3),1.22);
float3 slip='''+fmt(colors[key])+''';
float wash=.91+.137*sin(.428*P.z+2.6*spot);
return slip*(.211+1.811*v+.472*spot+.347*pool)*wash;''','Slip and glaze',Source=source,**args)
    g.result('ROUGHNESS',1,coord+'return clamp(.079+.594*Texture2DSample(Source,SourceSampler,uv*1.81).g,.08,.423);','Rain sheen',Source=source,**args)
    g.result('NORMAL',3,coord+'float2 bump=Texture2DSample(Source,SourceSampler,uv*1.732).rg*2-1;return normalize(float3(bump*.086,1));','Fine relief',Source=tex[1],**args)
    g.output('SPECULAR',.565)
    g.finish()
from current import water
def accent(key):
    if key in ('Willow','Moss','Bud','Laurel','Reed','Green'):
        from canopy import leaf
        leaf(key)
        return leaf(key,near=True)
    if key in ('Iron','Brass'):
        from metalwork import cast
        return cast(key)
    else:
        g=Graph(key,two=True)
        al=g.color(colors[key])
        g.result('BASE_COLOR',3,'''float warp=.021*cos(U.x*1438.)+.025*sin(U.y*1722.);
float attenuation=1.-saturate(length(float2(ddx(U.x),ddy(U.y)))*181);
float w=Texture2DSample(Fine,FineSampler,U*.811).r;
float grime=Texture2DSample(Fibre,FibreSampler,P.xy*.00731+P.z*.012).r;
return Hue*(.493+warp*attenuation+.096*sin(U.x*.78+U.y*3.19)+.351*smoothstep(.006,.077,w)+.237*smoothstep(.012,.137,grime));''','Slub weave',U=g.get('TextureCoordinate'),P=g.get('WorldPosition'),Hue=al,Fine=mapset(g,'fine_grained_wood')[0],Fibre=mapset(g,'mud_forest')[0])
        g.output('ROUGHNESS',.487)
    g.finish()
all_rain()
weft.make()
from tea_surfaces import make as small_wares
small_wares()
masonry('Lime','rock_face',319,(1.649,2.441,3.377),.273,.685)
masonry('DeckWorld','weathered_brown_planks',194,(.974,.758,.716),.361,.455,True)
masonry('TimberWorld','weathered_brown_planks',189,(.63,.686,.755),.293,.45)
water()
import peony_finish,kiln,feast_finish,two_kilns
feast_finish.make()
peony_finish.make()
kiln.make()
two_kilns.make()
for key in colors:
    if key in weft.NAMES:continue
    if key in peony_finish.FINISHES or key in feast_finish.FINISHES or key in ('FiredClay','KilnMoss','RustTower','ChalkTower'):continue
    if key in ('LotusLeaf','Pond','Hare','Whisk','Porcelain','Lotus','FreshWater','Street','Brick','Stone','Lime','SwiftLoom','Tideskin','WetFeathers','Water','Rain','Foam','Mist','Ash','Runoff','Spout','Pearl','Afterdrop','Breeze','RiverVeil','Disturbance','Petition'):continue
    if key in glow or key in ('Timber','Charred','Vermilion','Cinnabar','Oak','Bamboo','Straw','Bark','Deck','Tile','Glaze','Grey',
                              'Sedge','Cord','ReedOil','Tabard','SealingWax','Madder','Woad','Hemp'):continue
    if key in ('Celadon','Tea'):ceramic(key)
    else:accent(key)
u.EditorLoadingAndSavingUtils.save_dirty_packages(True,True)
(ROOT/'QA/surfaces.json').write_text(json.dumps(sorted(E.list_assets(BASE,True,False)),indent=1))
u.log('BIAN surface assets '+str(len(E.list_assets(BASE,True,False))))
