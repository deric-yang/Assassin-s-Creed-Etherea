"""Indigo-woven overskirt. Cloth strain and wetness are supplied by the solver."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from surface_lib import *
from heron_import import DIR

def loom(src):
    path=DIR+'/'+src.stem
    if not E.does_asset_exist(path):
        image=u.AssetImportTask()
        image.filename=str(src);image.destination_path=DIR
        image.automated=True;image.save=True
        T.import_asset_tasks([image])
    cloth=u.load_asset(path)
    assert cloth
    cloth.set_editor_property('power_of_two_mode',u.TexturePowerOfTwoSetting.STRETCH_TO_POWER_OF_TWO)
    cloth.set_editor_property('address_x',u.TextureAddress.TA_CLAMP)
    cloth.set_editor_property('address_y',u.TextureAddress.TA_CLAMP)
    E.save_loaded_asset(cloth,False)
    return path

# A separate cabinet material leaves small metalwork and world props on
# their original shader. The second UV set of a marked quad carries its
# local swatch coordinates plus 4+2*k, with k the zero-based design.
def sampler(stitch_path):
    g=Graph('ThreadSample',DIR,two=False,fx=True)
    detail=g.make('TextureCoordinate',coordinate_index=1)
    from heron_age import textile_data
    sample=g.custom(4,"""
bool marked=Detail.x>3.;
float index=clamp(floor((Detail.x-3.5)*.5),0.,3.);
float2 p=float2(Detail.x-4.-index*2.,Detail.y);
float2 origin=float2(fmod(index,2.),floor(index*.5));
float2 q=(p-float2(.5,.446))/float2(.963-.174*p.y,.782)+.5;
float3 floss=Texture2DSampleGrad(Sewn,SewnSampler,(origin+clamp(q,.006,.994))*.5,ddx(q)*.5,ddy(q)*.5).rgb;
float2 edges=min(q,1.-q);
float sew=smoothstep(.004,.096,max(floss.r,max(floss.g,floss.b)))*smoothstep(.002,.035,min(edges.x,edges.y));
float3 ink=lerp(float3(.061,.024,.011),float3(.01,.031,.062),saturate(.23+4.*floss.b));
float3 design=index==1.?ink+.068*floss:floss*1.29+float3(.042,.026,.004);
float3 dye=lerp(Tint.rgb,design,marked?sew:0.);
float2 uv=marked?p:Detail;
float4 s=Texture2DSample(Scour,ScourSampler,uv);
float4 h=Texture2DSample(Scour,ScourSampler,uv*.413+float2(.372,.612));
float weather=smoothstep(.46,.93,s.b*.6+s.a*.28+h.r*.27);
float bloom=.694+.31*s.r+.17*s.g+.15*h.r+.09*s.a;
float3 brass=lerp(dye*1.1+float3(.008,.005,.002),dye*1.42+.126,saturate(Param.x));
return float4(dye*bloom+weather*brass*lerp(.373,.19,saturate(Param.x)),saturate(Param.y+(s.r-.5)*.24-weather*.13));
""","Scale embroidery",Param=g.get('TextureCoordinate'),Detail=detail,
        Tint=g.get('VertexColor'),Scour=g.tex(textile_data('Scour'),'MASKS'),Sewn=g.tex(stitch_path,'COLOR'))
    g.result('BASE_COLOR',3,'return Paint.rgb;','Silk',Paint=sample)
    g.result('ROUGHNESS',1,'return Paint.w;','Threads',Paint=sample)
    g.result('METALLIC',1,'return saturate(Param.x);','Buttons',Param=g.get('TextureCoordinate'))
    g.output('SPECULAR',.432)
    g.finish()

def robe():
    path=loom(ROOT/'SourceAssets/Characters/NightHeron/T_Brocade.png')
    stitch_path=loom(ROOT/'SourceAssets/Prints/ThreadBook.png')
    sampler(stitch_path)
    g=Graph('HeronSilk',DIR,two=True,fx=True)
    g.m.set_editor_property('blend_mode',u.BlendMode.BLEND_MASKED)
    g.m.set_editor_property('opacity_mask_clip_value',.443)
    from heron_age import textile_data,soil_channel,kicked_clay
    scheme=soil_channel(g,'Tailor',8)
    tatters=g.custom(4,"""
float tag=round(Kind.r*8.);
float j=min(tag,3.);
float2 uv=float2(tag==6.?1.-UV.x:UV.x,UV.y);
float2 t=(uv*.992+.004+float2(fmod(j,2.),floor(j*.5)))*.5;
float4 sampleA=Texture2DSample(Cut,CutSampler,t);
// Each previous owner darned a different tear. Preserve the physical
// ragged edge and the hand-made running stitches on the chosen patch.
if(Tailor>.5 && tag<3.)
{
    float2 corner=Tailor<1.5?float2(.851,.628):Tailor<2.5?float2(.222,.796):
        Tailor<3.5?float2(.876,.492):float2(.173,.717);
    float rad=Tailor<1.5?.48:Tailor<2.5?-.39:Tailor<3.5?.31:-.22;
    if(tag==1.){corner=float2(1.-corner.x,.54+.22*corner.y);rad=-rad;}
    if(tag==2.){corner=float2(.21+.48*corner.x,.742);rad+=1.12;}
    float2 d=(uv-corner)*float2(1.,1.37);
    float2 patchUV=float2(cos(rad)*d.x-sin(rad)*d.y,sin(rad)*d.x+cos(rad)*d.y);
    patchUV*=float2(1.16,.94)*(Tailor>3.5?1.32:1.05);
    float2 pick=(clamp(patchUV,float2(-.095,-.116),float2(.095,.116))+float2(.302,.696))*.496+.002;
    float4 sampleB=Texture2DSampleGrad(Cut,CutSampler,pick,ddx(patchUV)*.496,ddy(patchUV)*.496);
    float live=((tag==0. && Tailor!=2.) || (tag==1. && Tailor>=2.) || (tag==2. && Tailor==2.))?1.:0.;
    sampleA.a=live*sampleB.a*(1.-smoothstep(.88,1.,max(abs(patchUV.x)*10.52,abs(patchUV.y)*8.62)));
}
return sampleA;
""","Cut pattern and darns",Cut=g.tex(textile_data("Selvedge"),"MASKS"),UV=g.get("TextureCoordinate"),Kind=g.get("VertexColor"),Tailor=scheme)
    earth=kicked_clay(g)
    shade=g.custom(4,"""
float2 p=UV;
float tag=round(Kind.r*8.);
// One atlas of full designs in four colours of thread. The wide train
// crosses a long, curved piece. Compensate for the flare near the heels.
// The front fall is narrower, bearing a shorter copy of the same badge.
float piece=clamp(round(Tailor)-1.,0.,3.);
float2 origin=float2(fmod(piece,2.),floor(piece*.5));
float2 printUV=tag==3.?(p-float2(.5,.517))/float2(.913,.466):
    (p-float2(.5,.432))/float2(.904-.174*p.y,.744);
printUV+=.5;
float2 field=min(printUV,1.-printUV);
float stop=smoothstep(.001,.031,min(field.x,field.y));
float2 at=(origin+clamp(printUV,.006,.994))*.5;
float3 floss=Texture2DSampleGrad(Sewn,SewnSampler,at,ddx(printUV)*.5,ddy(printUV)*.5).rgb;
float value=max(floss.r,max(floss.g,floss.b));
float silkInk=smoothstep(.004,.096,value)*stop;
float ribbon=step(3.5,tag);
float side=saturate(1.-abs(tag-1.))+saturate(1.-abs(tag-2.));
float2 q=lerp(p,float2(p.x*.91+.045,p.y*.65+.35),side);
if(tag==2.)q.x=1.-q.x;
if(tag==3.)q=float2(.235+.5*p.x,p.y);
if(tag>3.)q=float2(.64+.22*p.x,p.y);
float3 map=Texture2DSample(Brocade,BrocadeSampler,q).rgb;
float gold=smoothstep(.0007,.052,map.r-map.b*.62);
float w=min(p.x,1.-p.x);
float edge=1.-smoothstep(.004,.012,w);
float border=(1.-smoothstep(.002,.012,abs(w-.042)))+.65*(1.-smoothstep(.0,.0042,abs(w-.065)));
border=max(border,edge)*saturate(.17+side*.87+.8*step(2.9,tag));
float weave=.064*sin(q.y*2640.+sin(q.x*520.));
float lustre=pow(1.-saturate(abs(dot(normalize(N),View))),3.);
float3 black=map*float3(1.27,1.49,1.61)+float3(.0035,.0044,.0059);
float3 scarlet=float3(.154,.027,.023)*(.68+map.g*17.);
if(tag>=6.)scarlet*=float3(.62,.51,.54);
float3 surface=lerp(black,scarlet,ribbon);
if(tag==3.)surface=black*1.37;
float3 stitch=float3(.411,.235,.098)*(.91+map.r*2.04);
float metal=saturate(max(border*.88,gold));
metal*=1.-smoothstep(.17,.88,Wear.b)*.87;
if(tag>=6.)metal*=.22;
// Tailor is a per-wearer swatch. Retain the original weave, silvered
// edges, turned lining, fraying and dampness across colour changes.
if(Tailor>.5)
{
    float3 swatch=Tailor<1.5?float3(.042,.134,.076):
        Tailor<2.5?float3(.58,.517,.402):Tailor<3.5?float3(.149,.031,.092):float3(.363,.049,.027);
    float textureValue=clamp(dot(black,float3(.27,.52,.21))*9.18+.36,.35,1.68);
    float3 band=Tailor<1.5?float3(.197,.147,.063):Tailor<2.5?float3(.021,.031,.048):
        Tailor<3.5?float3(.009,.013,.027):float3(.252,.128,.072);
    surface=lerp(swatch*textureValue,band*(.9+weave+map.r*8.),saturate(max(ribbon,.92*step(w,.035))));
    if(Tailor>1.5 && Tailor<2.5)stitch=float3(.48,.51,.571)*(.72+map.r*1.9);
    if(tag==0. || tag==3.)metal*=1.-smoothstep(.071,.165,w);
    float festoon=Tailor<1.5?.021*cos(25.133*p.x):Tailor<2.5?.04*pow(abs(2.*p.x-1.),2.):
        Tailor<3.5?.054*abs(2.*p.x-1.):.033*cos(31.416*p.x);
    float turn=p.y+.5*festoon;
    if(tag<=3.)
    {
        float hemLine=1.-smoothstep(.003,.008,min(abs(turn-.837),abs(turn-.892)));
        surface=lerp(surface,band*(.74+.43*weave),.79*smoothstep(.842,.856,turn)*(1.-smoothstep(.881,.896,turn)));
        metal=max(metal,hemLine*.86);
    }
    scarlet=band;
}
surface=lerp(surface,stitch,metal*.95);
if(Tailor>.5 && (tag==0. || tag==3.))
{
    bool snow=Tailor>1.5 && Tailor<2.5;
    float3 darkBlue=lerp(float3(.061,.024,.011),float3(.01,.031,.062),saturate(.23+4.*floss.b));
    float3 filamentTint=snow?darkBlue+.08*floss:floss*1.07+float3(.018,.011,.004);
    surface=lerp(surface,filamentTint,silkInk*.976);
    metal=lerp(metal,snow?.14:.648,silkInk);
}
surface*=1.+weave+.18*Kind.g;
surface+=float3(.024,.029,.042)*lustre*(1.-gold);
float lining=step(0.,-Facing);
surface=lerp(surface,scarlet*.69,lining*(.88-.74*border));
float hem=smoothstep(.43,.96,UV.y);
float3 tan=lerp(float3(.085,.078,.066),float3(.154,.095,.064),ribbon);
float3 dust=lerp(float3(.077,.086,.091),float3(.105,.079,.052),hem);
float fade=saturate(Wear.b*1.28);
float3 patina=lerp(surface*.57+tan*.65,dust,hem*.7);
surface=lerp(surface,patina,fade*(.716+.24*hem));
float patch=smoothstep(.04,.24,Wear.a);
float repair=smoothstep(.48,.71,Wear.a);
float3 dark=lerp(float3(.013,.009,.012),float3(.067,.034,.022),Wear.a*1.23)*(.85+weave+.43*Wear.b);
surface=lerp(surface,dark,patch*.92);
surface=lerp(surface,lerp(float3(.033,.021,.019),float3(.295,.155,.067),saturate(Wear.a*1.33)),repair);
float fray=saturate(Wear.g*1.08);
surface=lerp(surface,tan*(.72+.86*Wear.g),fray*(1.-patch*.61));
if(tag>=6.)
{
    float fold=sin(17.41*UV.x-1.16*UV.y+tag+1.81);
    float4 grain=Texture2DSampleGrad(Grain,GrainSampler,float2(UV.x*.93,UV.y*.53),ddx(UV)*.8,ddy(UV)*.8);
    float old=saturate(Wear.b*.92+.32*grain.r+.12*grain.g);
    float dusted=smoothstep(.48,.89,old);
    float3 cloth=lerp(float3(.047,.0047,.0053),float3(.201,.043,.035),saturate(.14+old+.31*fold+.1*grain.a));
    if(Tailor>.5)
    {
        float3 cuff=Tailor<1.5?float3(.147,.126,.051):Tailor<2.5?float3(.396,.412,.423):
            Tailor<3.5?float3(.052,.026,.073):float3(.306,.052,.039);
        float chevron=1.-smoothstep(.009,.024,abs(p.y+.14*abs(p.x-.5)-.682));
        cloth=lerp(cuff*(.51+.41*old+.181*fold),stitch,.89*chevron);
    }
    cloth*=.47+.33*grain.r+.33*grain.a+.24*grain.g;
    cloth*=.48+.52*smoothstep(.1,.62,UV.y);
    cloth=lerp(cloth,float3(.165,.11,.087)*(.64+grain.a),max(fray,dusted*.8));
    surface=cloth*(.89+.3*fold+.21*grain.b);
}
metal*=1.-saturate(fray+patch+.34*fade);
float3 clay=lerp(float3(.081,.043,.020),float3(.231,.153,.086),Earth.y);
surface=lerp(surface,clay,.864*Earth.x);
return float4(surface*(1.-.415*Kind.b),metal*(1.-.6*lining)*(1.-Earth.x));
""",'Heron, fire-gilt borders and madder lining',Brocade=g.tex(path,'COLOR'),Sewn=g.tex(stitch_path,'COLOR'),Grain=g.tex(textile_data('Scour'),'MASKS'),Wear=tatters,UV=g.get('TextureCoordinate'),
        Kind=g.get('VertexColor'),Facing=g.make('TwoSidedSign'),N=g.make('PixelNormalWS'),View=g.make('CameraVectorWS'),Earth=earth,Tailor=scheme)
    g.result('BASE_COLOR',3,'return Cloth.rgb;','Indigo',Cloth=shade)
    g.result('ROUGHNESS',1,'return lerp(.592-.19*Cloth.w+.12*Wear.b+.1*Wear.g,.387+.513*Earth.y,Earth.x)-.263*Kind.b;','Wet silk',Earth=earth,Cloth=shade,Wear=tatters,Kind=g.get('VertexColor'))
    g.result('METALLIC',1,'return Cloth.w*.54;','Couched thread',Cloth=shade)
    g.output('SPECULAR',.387)
    g.result('OPACITY_MASK',1,"return Wear.r;",'Worn ends',Wear=tatters)
    g.finish()
if __name__=='__main__':robe()
