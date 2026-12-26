"""Displaced Bian surface. Derive height and slope from the same wave packets."""
import sys,math
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from surface_lib import *

# Wavelength in metres, heading in the horizontal plane, steepness, initial phase.
# The first eight components fit the 20 cm Blender lattice. Short waves live in the normal.
PACKETS=[(4.192,104,.0161,4.1),(2.014,53,.019,2.7),(1.571,81,.022,.337),(1.34,39,.018,5.3),
         (1.174,118,.0127,2.3),(.991,74,.017,5.99),(.928,-74,.015,2.8),(.849,-149,.019,1.3),
         (.632,-122,.016,4.3),(.618,88,.024,4.7),(.514,65,.021,1.49),(.389,32,.019,3.11),
         (.324,119,.0131,4.6),(.292,48,.015,.5),(.242,91,.013,2.21),(.223,-61,.012,2.89),
         (.177,-142,.0168,3.141),(.151,7,.011,2.81),(.127,97,.011,3.18),(.108,60,.009,4.39),
         (.092,32,.0081,.177),(.081,-80,.0079,5.19),(.066,-137,.006,2.3),(.059,70,.006,4.47)]
def field(g):
    # The neutral default is disabled until URiverCurrent assigns its live
    # uncompressed linear field. Reuse a mask as a sampler-type placeholder.
    return dict(WashField=g.make('TextureObjectParameter',texture=u.load_asset(texture_name('rock_pitted_mossy','disp')),
                 sampler_type=u.MaterialSamplerType.SAMPLERTYPE_MASKS,parameter_name='WashField'),
        WashFrame=g.make('VectorParameter',parameter_name='WashFrame',default_value=u.LinearColor(0.,0.,0.,0.)))
signature="""
float2 wetUV=(P.xy-WashFrame.xy)/float2(2880.,3840.)+.5;
float2 pad=min(wetUV,1.-wetUV)*float2(240.,320.);
float present=WashFrame.z*smoothstep(1.,8.,min(pad.x,pad.y));
float4 wash=Texture2DSampleLevel(WashField,WashFieldSampler,saturate(wetUV),0.);
float3 contact=(wash.rgb*255.-128.)*float3(.157480315,.005291005,.005291005)*present;
float bubbles=wash.a*present;
"""
def waves(height=False,live=False):
    src="""
float2 q=P.xy*.01;
float t=Clock;
// Beyond this reach of the eastern towpath, the two distributaries
// carry deep water again. Fade out the original bank mask at their mouth.
float branchWeight=smoothstep(12.86,16.67,q.x)*smoothstep(129.,134.,q.y);
float bank=smoothstep(7.3,13.,abs(q.x))*(1.-.849*branchWeight);
float current=.093+.152*(1.-bank);
float2 shear=float2(.098*sin(.78*q.y-.422*t+q.x*.31)+.071*cos(.793*q.x-1.14*q.y+.37*t),
                   .087*sin(.52*q.x+.321*t-.19*q.y)+.06*cos(.398*q.x-.44*t+1.16*q.y));
float2 warped=q+shear+branchWeight*float2(-.184,.091)*sin(.29*t);
"""
    if live:src+=signature
    src+=('float lift=0.;\n' if height else 'float2 slope=0.;\nfloat pixel=length(fwidth(q));\n')
    for j,(L,angle,steep,phase) in enumerate(PACKETS[:8] if height else PACKETS):
        # Longer crests break up the mirror before fine, distance-filtered
        # waves supply the narrow highlights. A river has a short fetch.
        steep*=1.682 if j<4 else 1.46 if j<8 else 1.163
        k=2*math.pi/L
        x=math.cos(math.radians(angle))
        y=math.sin(math.radians(angle))
        drift=math.sqrt(9.81*k)+.24*k*y
        a=f'(dot(warped,float2({x*k:.6f},{y*k:.6f}))-{drift:.6f}*t+{phase:.5f})'
        if height:
            src+=f'lift+=sin({a})*{100*steep/k:.6f};\n'
        else:
            attenuation=f'*(1.-smoothstep({L*.139:.6f},{L*.57:.6f},pixel))' if j>7 else ''
            src+=f'slope+=cos({a})*float2({x*steep:.6f},{y*steep:.6f}){attenuation};\n'
    if height:
        return src+'return float3(0.,0.,lift*(1.-.54*bank)'+('+contact.x' if live else '')+');'
    src+="""
slope*=.952-.373*bank;
float foil=.54+.23*sin(warped.y*3.3-warped.x*1.1-t*1.31)+.19*cos(q.x*4.21+t*.868+.763*q.y);
slope*=.718+.59*foil;

"""
    # Separate drop fields with rotated, unequal spacing and a double wave front.
    for rate,x,y,s in ((1.16,.776,.631,1.67),(.713,.996,-.087,2.947)):
        src+=f"""
{{
 float2 grid=float2({x}*q.x+({y})*q.y,{x}*q.y-({y})*q.x)*{s};
 float2 cell=floor(grid);
 float2 coord=frac(grid)-.5;
 float3 h=frac(float3(cell.xyx)*float3(.1031,.103,.0973));
 h+=dot(h,h.yzx+33.31);
 float3 R=frac((h.xxy+h.yzz)*h.zyx);
 coord+=.211*(R.xy-.5);
 float age=frac(t*({rate}+.28*R.x)+R.z*23.);
 float r=length(coord)+.0001;
 float offset=r-.366*pow(age,.749);
 float rip=sin(offset*119.)*exp(-449.*offset*offset)*smoothstep(0.,.082,age)*(1.-age);
 float2 outward=coord/r;
 slope+=float2({x}*outward.x-({y})*outward.y,{x}*outward.y+({y})*outward.x)*
          rip*(.116+.141*R.y)*(1.-smoothstep(.004,.019,pixel));
}}
"""
    if live:
        src+="""
float2 furrow=float2(q.x*5.41+q.y*1.729-t*.351,q.y*6.09-q.x*1.37-t*1.587);
float2 lace=float2(sin(furrow.x*2.31+furrow.y),cos(furrow.y*2.019-furrow.x*.86));
float agitation=smoothstep(.012,.112,length(contact.yz));
slope+=contact.yz*1.187+(bubbles+.436*agitation)*lace*.053;
"""
    return src+'return normalize(float3(-slope,1.));'
def water():
    g=Graph('Water',normal_world=True)
    common=dict(P=g.get('WorldPosition'),Clock=g.get('Time'),**field(g))
    g.result('WORLD_POSITION_OFFSET',3,waves(True,True),'Long wave displacement in centimetres',**common)
    normal=g.custom(3,waves(False,True),'Cross swell, capillaries, superposed wakes and falling rain',**common)
    g.output('NORMAL',normal)
    import river_fields
    river_fields.prepare('T_LanternReach',size=(2048,1024))
    # Slipping layers of torn-up whitewater. The density and illuminated
    # areas share one band-limited field to avoid crosshatching the wake.
    air=g.custom(3,signature+"""
float2 q=P.xy*.01;
float2 adv=q-float2(.031,.223)*Clock;
float2 skew=float2(adv.x*.436+adv.y*.337,adv.y*.508-adv.x*.276);
float2 bend=.026*float2(cos(adv.x*2.32+adv.y*3.64-Clock*1.461),sin(adv.y*3.07-adv.x*1.81+Clock*.63));
float3 clots=Texture2DSample(Spume,SpumeSampler,skew+bend+contact.yz*.39).rgb;
float3 lace=Texture2DSample(Spume,SpumeSampler,float2(-adv.y,adv.x)*.363-.029*Clock+.041*clots.r+bend).rgb;
float3 dust=Texture2DSample(Spume,SpumeSampler,(skew*1.831-.042*Clock-bend)*1.14).rgb;
float broken=.74*clots.r+.42*lace.r+.46*dust.r-.756;
float steepness=length(contact.yz);
float fill=smoothstep(.081,.913,bubbles*(.454+1.84*broken+clots.g*.514+dust.b*.751));
float curl=smoothstep(.043,.146,steepness)*smoothstep(-1.12,1.311,contact.x);
float rim=curl*smoothstep(.148,.81,broken+lace.b*.68);
float spindrift=saturate(fill*.827+.71*rim+.386*bubbles*(dust.b+lace.g));
return float3(spindrift,clots.g+lace.b,broken);
""",'Rafts of torn spindrift',Spume=river_fields.air(g),**common)
    g.result('BASE_COLOR',3,signature+"""
float2 q=P.xy*.01;
float t=Clock;
float v=.57+.113*cos(.49*q.y+.621*q.x-.164*t)+.162*sin(q.y*.632-q.x*.41-.31*t);
float bar=.67*cos(q.y*.81+q.x*.461)+.312*sin(q.y*2.36-q.x*1.01);
float branchWeight=smoothstep(12.86,16.67,q.x)*smoothstep(129.,134.,q.y);
float bank=smoothstep(8.16,12.99,abs(q.x)+bar)*(1.-.928*branchWeight);
float3 deep=lerp(float3(.023,.052,.049),float3(.076,.133,.121),v);
float3 shallow=lerp(float3(.039,.051,.029),float3(.081,.129,.057),saturate(v+bar*.281));
float2 s=q+float2(.143*sin(q.y*3.11-q.x*.832-t*.623),-t*(.23-.093*bank));
float sandy=smoothstep(-.17,.821,.534*cos(s.x*2.11+.675*s.y-.66*t)+.362*sin(1.61*s.x-1.017*s.y+.62*t));
float3 turbid=lerp(deep,shallow,bank*.871);
turbid=lerp(turbid,float3(.124,.137,.076),.27*sandy+.117*bank);
float3 foam=float3(.411,.527,.465)*(.711+.319*Froth.y+.324*Froth.z);
return lerp(turbid*(1.-.72*smoothstep(11.62,13.,abs(q.x))*(1.-branchWeight)),foam,Froth.x);
""",'Silt and drowned river weed',Froth=air,**common)
    g.result('ROUGHNESS',1,signature+"""
float2 p=P.xy*.01;
float a=.5+.214*sin(p.x*1.469+p.y*1.83-Clock*.67)+.23*sin(p.y*2.13-.94*p.x+Clock*.63);
return .109+.047*a+.045*smoothstep(9.,12.9,abs(p.x))*(1.-smoothstep(12.86,16.67,p.x)*smoothstep(129.,134.,p.y))+.064*smoothstep(.013,.071,length(fwidth(p)))+.269*bubbles;
""",'Wind ripple roughness',**common)
    # Broken lines of reflected overcast sky remain legible under the bridge.
    import light_table
    floats=g.make('TextureObjectParameter',texture=u.load_asset(texture_name('rock_pitted_mossy','disp')),
        sampler_type=u.MaterialSamplerType.SAMPLERTYPE_MASKS,parameter_name='WickTable')
    g.result('EMISSIVE_COLOR',3,signature+"""
float3 v=normalize(Eye-P);
float3 ray=reflect(-v,Bend);
float gate=min(abs(P.y),abs(P.y+6200.));
float shine=.034+.15*pow(1.-saturate(dot(v,Bend)),3.221);
float airy=Froth.x*(.482+.251*Froth.y+.139*Froth.z)+.061*bubbles;
airy+=smoothstep(.038,.132,length(contact.yz))*(.026+.081*Froth.y);
float horizon=pow(1.-saturate(abs(ray.z-.244)*4.519),2.);
float3 sky=lerp(float3(.137,.189,.211),float3(.036,.057,.119),Night);
// A long silver edge in the shaded cut catches the moving normal.
float cut=smoothstep(12800.,13600.,P.y)*smoothstep(1286.,1667.,P.x);
airy+=cut*(.113+.223*horizon+.093*smoothstep(.02,.23,length(Bend.xy)));
float3 waterSky=sky*(airy+smoothstep(108.,566.,gate)*shine*(.472+1.32*horizon));
// Static lamp islands at their surveyed XY, grouped by height. A new
// reflected ray on each fragment breaks the light below the lanterns.
// No scene capture, no scan through the district's light pool.
float3 metre=P*.01;
float extent=length(Eye-P)*.01;
float limit=(1.-smoothstep(48.,87.,extent))*(1.-smoothstep(16.,23.,abs(metre.x)));
float pixel=length(fwidth(metre.xy));
float3 candle=0.;
[branch] if(Night*limit>.001 && metre.z>-3.1 && metre.z<-.27 && v.z>0.)
{
    float2 heading=v.xy*rsqrt(max(.01,dot(v.xy,v.xy)));
    float2 crosswind=Bend.xy;
    float2 slope=.331*crosswind+.438*heading*dot(heading,crosswind);
    float3 r=reflect(-v,normalize(float3(slope,1.)));
    float climb=rcp(max(.028,r.z));
    float horizonGate=smoothstep(.019,.113,r.z);
    float level=clamp(log2(max(.1,pixel*5.21))+.17,0.,3.15);
    float4 shelves=float4(-.23,2.38,5.98,9.69);
    [unroll] for(int band=0;band<4;band++)
    {
        float crossing=(shelves[band]-metre.z)*climb;
        float2 hit=metre.xy+r.xy*crossing;
        float2 uv=float2(hit.y/512.,hit.x/64.)+.5;
        float inside=1.-smoothstep(.426,.499,max(abs(uv.x-.5),abs(uv.y-.5)));
        float2 lookup=float2(uv.x,(band+clamp(uv.y,.01,.99))*.25);
        float3 paper=Texture2DSampleLevel(Reach,ReachSampler,lookup,level).rgb;
        float dim=1.-smoothstep(24.,56.,crossing);
        candle+=paper*paper*(inside*dim);
    }
    if(WashFrame.z*WickReady>.5)
    {
        // The same atlas origin follows the camera-side tile as the
        // waves. R follows floating wicks. G follows the cabin roofs.
        // A grazing ray sees the candle well ahead of the paper cup.
        float2 invSize=1./float2(46.08,53.76);
        float2 centre=(metre.xy-WashFrame.xy*.01)*invSize+.5;
        float2 seek=r.xy*climb*invSize;
        float2 baseUV=centre+seek*.221;
        float2 boatUV=centre+seek*1.432;
        float2 rimA=abs(baseUV-.5),rimB=abs(boatUV-.5);
        float cups=Texture2DSampleLevel(WickTable,WickTableSampler,baseUV,0.).r;
        float hulls=Texture2DSampleLevel(WickTable,WickTableSampler,boatUV,0.).g;
        cups*=1.-smoothstep(.421,.493,max(rimA.x,rimA.y));
        hulls*=1.-smoothstep(.397,.489,max(rimB.x,rimB.y));
        candle+=float3(1.,.447,.142)*(.486*cups+.717*hulls);
    }
    float glint=.264+.831*pow(1.-saturate(v.z),2.1);
    candle*=glint*Night*limit*horizonGate*(1.-.83*Froth.x);
}
return waterSky+candle;
""",'Wind silver, lantern silk and foam',WickTable=floats,
        WickReady=g.make('ScalarParameter',parameter_name='WickReady',default_value=0.),Reach=g.tex(BASE+'/Textures/T_LanternReach','MASKS'),Froth=air,Eye=g.get('CameraPositionWS'),Bend=normal,Night=light_table.phase(g),**common)
    g.output('SPECULAR',.586)
    g.output('METALLIC',.133)
    g.finish()
if __name__=='__main__':
    water()
    u.EditorLoadingAndSavingUtils.save_dirty_packages(True,True)
    u.log('BIAN reach '+str(len(PACKETS))+' wave packets')
