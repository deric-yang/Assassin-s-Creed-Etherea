"""Indigo-woven overskirt. Cloth strain and wetness are supplied by the solver."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from surface_lib import *
from heron_import import DIR

def robe():
    src=ROOT/'SourceAssets/Characters/NightHeron/T_Brocade.png'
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
    g=Graph('HeronSilk',DIR,two=True,fx=True)
    g.m.set_editor_property('blend_mode',u.BlendMode.BLEND_MASKED)
    g.m.set_editor_property('opacity_mask_clip_value',.443)
    from heron_age import textile_data
    tatters=g.custom(4,"""
float tag=round(Kind.r*8.);
float j=min(tag,3.);
float2 uv=float2(tag==6.?1.-UV.x:UV.x,UV.y);
float2 t=(uv*.992+.004+float2(fmod(j,2.),floor(j*.5)))*.5;
float4 sampleA=Texture2DSample(Cut,CutSampler,t);
return sampleA;
""","Cut pattern and darns",Cut=g.tex(textile_data("Selvedge"),"MASKS"),UV=g.get("TextureCoordinate"),Kind=g.get("VertexColor"))
    from heron_age import kicked_clay,soil_channel
    earth=kicked_clay(g)
    shade=g.custom(4,"""
float2 p=UV;
float tag=round(Kind.r*8.);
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
    scarlet=band;
}
surface=lerp(surface,stitch,metal*.95);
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
    cloth*=.47+.33*grain.r+.33*grain.a+.24*grain.g;
    cloth*=.48+.52*smoothstep(.1,.62,UV.y);
    cloth=lerp(cloth,float3(.165,.11,.087)*(.64+grain.a),max(fray,dusted*.8));
    surface=cloth*(.89+.3*fold+.21*grain.b);
}
metal*=1.-saturate(fray+patch+.34*fade);
float3 clay=lerp(float3(.081,.043,.020),float3(.231,.153,.086),Earth.y);
surface=lerp(surface,clay,.864*Earth.x);
return float4(surface*(1.-.415*Kind.b),metal*(1.-.6*lining)*(1.-Earth.x));
""",'Heron, fire-gilt borders and madder lining',Brocade=g.tex(path,'COLOR'),Grain=g.tex(textile_data('Scour'),'MASKS'),Wear=tatters,UV=g.get('TextureCoordinate'),
        Kind=g.get('VertexColor'),Facing=g.make('TwoSidedSign'),N=g.make('PixelNormalWS'),View=g.make('CameraVectorWS'),Earth=earth,Tailor=soil_channel(g,'Tailor',8))
    g.result('BASE_COLOR',3,'return Cloth.rgb;','Indigo',Cloth=shade)
    g.result('ROUGHNESS',1,'return lerp(.592-.19*Cloth.w+.12*Wear.b+.1*Wear.g,.387+.513*Earth.y,Earth.x)-.263*Kind.b;','Wet silk',Earth=earth,Cloth=shade,Wear=tatters,Kind=g.get('VertexColor'))
    g.result('METALLIC',1,'return Cloth.w*.54;','Couched thread',Cloth=shade)
    g.output('SPECULAR',.387)
    g.result('OPACITY_MASK',1,"return Wear.r;",'Worn ends',Wear=tatters)
    g.finish()
if __name__=='__main__':robe()
