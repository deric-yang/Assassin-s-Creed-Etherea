"""Local material response for the travelling coat."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from surface_lib import *
DIR='/Game/River/People/NightHeron'
def textile_data(key):
    src=ROOT/'SourceAssets/Characters/NightHeron'/('T_'+key+'.png')
    path=DIR+'/'+src.stem
    if not E.does_asset_exist(path) or '-NewStitches' in u.SystemLibrary.get_command_line():
        image=u.AssetImportTask()
        image.filename=str(src);image.destination_path=DIR
        image.automated=True;image.save=True;image.replace_existing=True
        T.import_asset_tasks([image])
    a=u.load_asset(path)
    assert a
    if '-Complexion' in u.SystemLibrary.get_command_line():return path
    a.set_editor_property('srgb',False)
    a.set_editor_property('compression_settings',u.TextureCompressionSettings.TC_MASKS)
    a.set_editor_property('lod_group',u.TextureGroup.TEXTUREGROUP_CHARACTER)
    E.save_loaded_asset(a,False)
    return path
def travel(g,P,zone,normal,orm):
    return g.custom(4,"""
// The weave and nicks follow the original garment's grain even as it turns.
// The smooth mask is evaluated in bind space and never painted on eyes.
float2 uv=Pos.xy*float2(.0207,.027)+Pos.z*float2(.007,.0281);
float4 n=Texture2DSample(Dust,DustSampler,uv);
float4 n2=Texture2DSample(Dust,DustSampler,uv*2.346+float2(.413,.38));
float4 n3=Texture2DSample(Dust,DustSampler,Pos.xz*.0092+Pos.y*.0121);
float height=Pos.z;
float cuff=smoothstep(40.,62.,abs(Pos.x));
float boot=1.-smoothstep(24.,58.,height);
float outside=smoothstep(5.,16.,abs(Pos.x));
float knee=1.-smoothstep(1.,13.,abs(height-50.));
float hood=smoothstep(153.,161.,height);
float collar=(1.-smoothstep(1.,15.,abs(height-147.)));
float noFace=(1.-smoothstep(150.,156.,height))+
    smoothstep(150.,156.,height)*max(1.-smoothstep(-4.,.7,Pos.y),smoothstep(8.,11.8,abs(Pos.x)));
float garment=saturate(1.+Zone.x)*saturate(noFace)*step(Zone.x,1.5);
float streaks=smoothstep(.525,.74,n.r*.32+n2.a*.32+n3.r*.36-.005+n2.b*.088);
float slope=saturate(length(Relief.xy)*3.6);
float scratch=saturate((n.b*1.5+n2.b)*(.32+.89*slope));
float contact=saturate(.16+cuff*.68+boot*.8+knee*.4+.24*outside*collar+.22*hood);
float feather=streaks*(.32+contact*.8)+n.g*.12;
float edge=smoothstep(.13,.49,length(Relief.xy))*(.06+.24*n.r+.22*streaks);
float grit=saturate(.038+.36*contact+.25*n3.r+.47*feather+.53*edge-.258*n.g);
float dirt=boot*smoothstep(.18,.69,n3.g*.48+n.r*.52+(.37-height*.013))*.61+contact*feather*.24;
return saturate(float4(grit,edge+.47*scratch*contact,dirt,clamp(.44+contact*.2+n.g*.32,.35,.93))*garment);
""",'Weathering follows the bind pose',Dust=g.tex(textile_data('Scour'),'MASKS'),Zone=zone,Pos=P,Relief=normal)
def repairs(g,P):
    return g.custom(4,"""
// Back of the doublet, in centimetres. A slanted gusset at a worn
// shoulder, secured with flax. The upper end disappears under the cowl.
float x=Pos.x, h=Pos.z;
float use= (1.-smoothstep(-5.,-.75,Pos.y))*smoothstep(108.,112.,h)*(1.-smoothstep(144.,151.,h));
float2 pc=Pos.xz-float2(8.25,133.75);
float2 p=float2(.949*pc.x-.315*pc.y,.315*pc.x+.949*pc.y);
float4 n=Texture2DSample(Cloth,ClothSampler,Pos.xz*float2(.037,.025)+.15);
float4 n2=Texture2DSample(Cloth,ClothSampler,Pos.xz*float2(.0166,.103));
p+=.313*(n.ra-.5)+.119*(n2.gr-.5);
p.x+=.29*cos(p.y*1.117)+.19*sin(p.y*1.97);
float2 rect=abs(p)-float2(2.94,5.116);
float d=length(max(rect,0.))+min(max(rect.x,rect.y),0.)-.74+(n2.g-.5)*.185;
float aa=clamp(length(fwidth(pc))*.44,.044,.78);
float mask=1.-smoothstep(-aa,aa,d);
float selvage=1.-smoothstep(.016,.111+aa,abs(d-.071));
float hem=1.-smoothstep(.0,.081+aa,abs(d+.491));
float stitch=hem*smoothstep(-.46,.34,cos(rect.x>rect.y?p.y*5.83:p.x*5.866));
float bias=.25*p.y+.087*sin(p.y*1.53)+.18*p.x;
float slit=(1.-smoothstep(.049,.139+aa,abs(p.x+bias)))*(1.-smoothstep(2.981,3.61,abs(p.y)));
float lacing=(1.-smoothstep(.55,.93+aa,abs(p.x+bias)))*(1.-smoothstep(2.78,3.53,abs(p.y)));
float warp=1.-smoothstep(.071,.177+aa,abs(frac((p.y+.357*p.x+.116*n.b)*.927)-.5));
float darn=warp*lacing*(.6+.47*n.g);
float bridle=abs(x+(h-129.1)*.451-1.34+n.r*.54);
float rub=1.-smoothstep(1.54,5.37,bridle);
float fade=saturate(n.r*.59+n.a*.2+.21*n2.r-.27+n.b*.41);
float dust=rub*(.047+.47*fade)+.185*selvage;
return saturate(use*float4(mask,slit+selvage,stitch*.77+darn,dust));
""",'Sash burnish and shoulder gusset',Pos=P,Cloth=g.tex(textile_data('Scour'),'MASKS'))

def soil_channel(g,label,slot):
    return g.make('ScalarParameter',parameter_name=label,default_value=0.,
                  use_custom_primitive_data=True,primitive_data_index=slot)

def kicked_clay(g,P=None):
    """Bind the splash to the leather or cloth grain so it never swims as the leg turns."""
    if P is not None:
        basis="""
float amount=lerp(RightBoot,LeftBoot,step(0.,Pos.x));
float height=Pos.z;
float2 uv=float2(.027*Pos.x+.0197*Pos.y,.0284*Pos.z-.0112*Pos.y);
"""
        keys=dict(LeftBoot=soil_channel(g,'LeftBoot',5),RightBoot=soil_channel(g,'RightBoot',6),Pos=P)
    else:
        basis="""
float side=round(Kind.r*8.);
float amount=side==0.?lerp(RightPanel,LeftPanel,smoothstep(.28,.72,Tex.x)):
    side==1.?LeftPanel:side==2.?RightPanel:0.;
float height=(1.-Tex.y)*(side<.5?85.:69.)+(side>.5?11.:2.);
float2 uv=Tex*float2(side<.5?1.85:1.34,2.1)+float2(.184,.287)*side;
"""
        keys=dict(Kind=g.get('VertexColor'),Tex=g.get('TextureCoordinate'),
                  LeftPanel=soil_channel(g,'LeftPanel',5),RightPanel=soil_channel(g,'RightPanel',6))
    return g.custom(2,basis+"""
float4 tide=Texture2DSample(Scour,ScourSampler,uv*.74);
float4 fleck=Texture2DSample(Scour,ScourSampler,uv*1.51);
float high=height-6.*tide.r+1.91*fleck.a;
float dry=saturate(1.-Fresh);
float caked=(1.-smoothstep(2.,9.+6.*amount,high))*(.24+.76*tide.r);
float rise=1.-smoothstep(10.,31.+16.*amount,high);
float grain=.67*fleck.r+.33*fleck.g;
float spots=smoothstep(.607,.795,grain+.13*tide.r-.094*(1.-rise));
// Throw from the heel leaves a few larger beads followed by finer specks.
// The jittered pattern stays in the bind coordinates as the fabric folds.
float2 field=mul(float2x2(.94,.342,-.342,.94),uv*float2(16.7,14.9));
float2 cell=floor(field);
float3 hash3=frac(cell.xyx*float3(.1031,.1030,.0973));
hash3+=dot(hash3,hash3.yzx+33.33);
float3 rnd=frac((hash3.xxy+hash3.yzz)*hash3.zyx);
float2 dp=frac(field)-(.23+.54*rnd.xy);
dp.x+=dp.y*(.33-.61*rnd.x);
float rad=.025+.154*rnd.z*rnd.z;
float blur=clamp(.54*length(fwidth(field)),.016,.32);
float bead=(1.-smoothstep(rad-blur,rad+blur,length(dp*float2(1.16,.86))))*
    smoothstep(.31,.89,rnd.x+amount-.74)*rise*saturate(2.8*rad/blur);
float trace=amount*saturate(.87*caked+.94*rise*spots+.1*rise*tide.g);
return float2(max(trace,bead*.94),saturate(dry*.78+.17*fleck.g+.05*tide.r+.34*bead));
""",'Clay load and drying',Scour=g.tex(DIR+'/T_Scour','MASKS'),Fresh=soil_channel(g,'FreshEarth',7),**keys)

def refit():
    import heron_import,heron_fabric
    heron_import.doublet(json.loads((heron_import.SOURCE/'body.json').read_text()))
    heron_fabric.robe()
    u.EditorLoadingAndSavingUtils.save_dirty_packages(True,True)
if __name__=='__main__':refit()
