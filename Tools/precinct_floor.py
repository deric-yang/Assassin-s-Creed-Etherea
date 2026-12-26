"""Weathered flagstones under the cloisters and the exposed western saddle.
Run in the UE editor before the dressed map pass. All texture scans are
already used by the town. Projection is in metres, independent of box UVs.
"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from spring import Graph,binds
import rain_cover

def court():
    g=Graph('PilgrimStone',normal_world=True)
    args=dict(P=g.get('WorldPosition'),N=g.get('VertexNormalWS'),Eye=g.get('CameraPositionWS'),
              TimeNow=g.get('Time'),Cover=rain_cover.tex(g,True))
    args.update(binds(g,'rock_face','Stone'))
    args.update(binds(g,'lichen_rock','Lichen'))
    args.update(binds(g,'mud_forest','Silt'))
    shared="""
float3 p=P*.01;
float3 a=abs(N);
bool flat=a.z>.67;
bool along=a.x>a.y;
float2 xy=flat?p.xy:float2(along?p.y:p.x,-p.z);
float2 uv=xy*float2(.57,-.716);
float2 site=xy*float2(.133,-.185);
float pebbles=Texture2DSample(Stone,StoneSampler,uv*2.71).r;
float tone=Texture2DSample(Stone,StoneSampler,site).g;
float sand=Texture2DSample(Silt,SiltSampler,site*.812).r;
float2 cell=flat?float2(.921,.513):float2(.77,.29);
float2 q=(xy+.019*(pebbles-.08)+.046*(tone-.1))/cell;
q.x+=frac(floor(q.y)*.5);
float2 id=floor(q);
float2 st=frac(q);
float hash=frac(52.982*frac(dot(id,float2(.06711056,.00583715))));
float2 cm=(.5-abs(st-.5))*cell;
float dist=min(cm.x,cm.y);
float footprint=max(length(fwidth(xy))*.34,.0007);
float frequency=1.-smoothstep(.049,.241,footprint);
float gap=(1.-smoothstep(.002,.011+min(.042,footprint),dist))*frequency;
float rim=(1.-smoothstep(.002,.029+min(.035,footprint),dist))*frequency;
float2 off=hash*float2(.667,.819);
float2 shelter=(p.xy+p.z*float2(.045,-.019)+float2(192.,160.))/352.;
float high=Texture2DSampleLevel(Cover,CoverSampler,saturate(shelter),0).r*72.-4.;
float wet=1.-smoothstep(.33,1.48,high-p.z);
float patina=smoothstep(.135,.311,tone+.53*sand+.18*pebbles);
float moss=saturate(patina*(.27+.43*rim)+.112*gap)*(.26+.74*wet);
float puddle=wet*smoothstep(.91,.998,N.z)*smoothstep(.119,.254,.81*tone+.66*sand+.2*pebbles+.047*hash);
"""
    g.result('BASE_COLOR',3,shared+"""
float3 s=Texture2DSample(Stone,StoneSampler,uv+off).rgb;
float3 l=Texture2DSample(Lichen,LichenSampler,uv*.72+off).rgb;
float grain=smoothstep(.028,.243,dot(s,float3(.31,.57,.12))+.27*pebbles);
float3 hue=lerp(float3(.062,.069,.071),float3(.227,.247,.253),grain);
hue*=float3(.75,.76,.77)+float3(.54,.43,.32)*hash;
hue=lerp(hue, .29*l+float3(.032,.052,.017),moss);
hue*=1.+.29*(rim-gap)-.65*gap;
return hue*(1.-.201*wet-.129*puddle)*lerp(float3(1.05,.99,.941),float3(.951,.99,1.02),wet);
""",'Mixed granite and old lime joints',**args)
    g.result('ROUGHNESS',1,shared+"""
float rock=Texture2DSample(StoneR,StoneRSampler,uv+off).r;
return clamp(.581+.154*rock+.17*moss+.14*gap-.286*wet-.211*puddle+.09*(hash-.5),.129,.836);
""",'Dry bays and exposed flagstones',**args)
    g.result('NORMAL',3,shared+"""
float2 cuts=Texture2DSample(StoneN,StoneNSampler,uv+off).rg*2.-1.;
float2 wear=Texture2DSample(StoneN,StoneNSampler,uv*3.431).rg*2.-1.;
float2 bevel=cm.x<cm.y?float2(sign(st.x-.5),0.):float2(0.,sign(st.y-.5));
float2 slope=(.412*cuts+.198*wear)*(1.-.68*puddle);
float2 t=slope*float2(1.,-1.)+.24*bevel*(rim-gap);
float nearview=1.-smoothstep(6.,14.,length(P-Eye)*.01);
[branch] if(puddle*nearview>.019)
{
    float2 g=p.xy*1.873;
    float2 r=floor(g);
    float a0=frac(52.981*frac(dot(r,float2(.1237,.00937))));
    float t0=frac(TimeNow*1.93+a0*6.9);
    float2 delta=frac(g)-.29-.416*frac(a0*float2(1.863,7.427));
    float d=length(delta);float pulse=d-.268*t0;
    float amp=(1.-smoothstep(.0,.048,abs(pulse)))*sin(83.*pulse)*(1.-t0);
    t+=nearview*.126*puddle*amp*delta/max(.001,d);
}
float3 bump=flat?float3(t,0.):(along?float3(0.,t.x,-t.y):float3(t.x,0.,-t.y));
return normalize(N+bump);
""",'Shallow arris bevel and raindrop normals',**args)
    g.finish()

def western_flank():
    import raincuts
    g=Graph('WesternFlank',normal_world=True)
    args=dict(P=g.get('WorldPosition'),N=g.get('VertexNormalWS'))
    args.update(binds(g,'rock_pitted_mossy','Rock'))
    args.update(binds(g,'mud_forest','Silt'))
    args.update(binds(g,'lichen_rock','Lichen'))
    shared="""
float3 p=P*.01;
float3 w=pow(abs(N),4.);
w/=max(.01,w.x+w.y+w.z);
float2 xy=p.xy*float2(.31,-.37);
float2 xz=float2(p.x,-p.z+sin(p.x*.38)*.331)*float2(.37,.47);
float2 yz=float2(p.y,-p.z+cos(p.y*.49)*.24)*float2(.34,.47);
float2 u=xy+p.z*float2(-.034,-.037);
float d=Texture2DSample(Rock,RockSampler,u*.29).r;
float b=Texture2DSample(Silt,SiltSampler,u*.417).r;
float active=saturate((.913-N.z)*1.41);
float growth=smoothstep(.571,.967,N.z+clamp(.33*b+.63*d,.0,.25)-.092);
growth*=1.-smoothstep(.43,.72,active);
"""+raincuts.beds('Rock')
    g.result('BASE_COLOR',3,shared+"""
float3 crag=Texture2DSample(Rock,RockSampler,xy).rgb*w.z+
            Texture2DSample(Rock,RockSampler,xz).rgb*w.y+
            Texture2DSample(Rock,RockSampler,yz).rgb*w.x;
float3 earth=Texture2DSample(Silt,SiltSampler,u).rgb;
float3 green=Texture2DSample(Lichen,LichenSampler,u*1.6).rgb;
float2 fall=float2(p.x*.071+p.y*.067,p.z*-.108+p.x*.014);
float dust=Texture2DSample(Rock,RockSampler,fall+float2(.473,.122)).g;
float3 scree=lerp(float3(.023,.029,.031),float3(.215,.224,.211),saturate(crag*1.32+.17*d));
scree*=lerp(float3(.703,.742,.79),float3(1.17,1.051,.964),smoothstep(.163,.567,dust+b*.74));
scree*=.74+.514*d+.381*b;
float3 canopy=lerp(.571*earth+float3(.034,.028,.018),green*float3(.41,.54,.207)+float3(.047,.077,.021),smoothstep(.046,.178,d+.718*b));
"""+raincuts.tint('scree','Lichen')+"""
float soil=saturate(growth+.284*drag*down-.248*(rockDye-.3)*growth);
float3 outcrop=lerp(scree,granite*(.61+.82*crag.r),.84);
return lerp(outcrop,canopy*(.64+.7*drip),soil)*(.716+.378*N.z+.653*b);
""",'Mottled rock and mossy summit',**args)
    g.result('ROUGHNESS',1,shared+"""
return clamp(.413+.312*growth+.173*d-.135*drag*sheer+.068*fracture,.345,.879);
""",'Forest duff and exposed ledge',**args)
    g.result('NORMAL',3,shared+"""
float2 a=(Texture2DSample(RockN,RockNSampler,xy).xy*2.-1.)*w.z;
float2 b0=(Texture2DSample(RockN,RockNSampler,xz).xy*2.-1.)*w.y;
float2 c=(Texture2DSample(RockN,RockNSampler,yz).xy*2.-1.)*w.x;
float2 s=Texture2DSample(SiltN,SiltNSampler,u*2.7).xy*2.-1.;
float3 rock=float3(a.x+b0.x,-a.y+c.x,-c.y-b0.y);
float3 bump=.941*rock+.513*growth*float3(s.x,-s.y,0.);
return normalize(N+wallGroove+bump-dot(bump,N)*N);
""",'Pitted sandstone and leaf litter',**args)
    g.finish()

def mountains():
    g=Graph('RiverHills',two=True,normal_world=True)
    args=dict(P=g.get('WorldPosition'),N=g.get('VertexNormalWS'),U=g.get('TextureCoordinate'))
    args.update(binds(g,'rock_pitted_mossy','Rock'))
    args.update(binds(g,'mud_forest','Leaf'))
    from river_fields import road_distance
    args['Lane']=road_distance(g)
    g.result('BASE_COLOR',3,"""
float3 p=P*.01;
float3 w=pow(abs(N),4.);
w/=max(.001,w.x+w.y+w.z);
float2 large=float2(p.x*1.117+p.y*.63,-p.z-p.x*.29+p.y*.351)*.026;
float wind=Texture2DSample(Leaf,LeafSampler,large).r;
float2 u=p.xy*.071+p.z*float2(-.049,.076);
float2 bank=u*.26+float2(.346,.774);
float cloud=Texture2DSample(Rock,RockSampler,bank).r;
float2 offset=float2(.11*cloud,.27*wind);
float3 rake=Texture2DSample(Rock,RockSampler,p.xy*.063+offset).rgb*w.z+
  Texture2DSample(Rock,RockSampler,p.xz*float2(.056,-.078)+offset).rgb*w.y+
  Texture2DSample(Rock,RockSampler,p.yz*float2(.084,-.071)+offset).rgb*w.x;
float stone=saturate(.42*cloud+.936*rake.r);
float3 face=lerp(float3(.026,.034,.031),float3(.246,.273,.263),stone);
float3 leaf=lerp(float3(.016,.033,.022),float3(.109,.123,.052),saturate(.95*cloud+1.3*wind));
float slope=abs(N.z)*.829+.253*cloud+1.33*wind;
float woods=smoothstep(.502,.917,slope)*(1.-smoothstep(51.,123.,p.z));
float2 warmUV=p.xy*float2(.285,-.313);
float2 splitXZ=float2(p.x+.08*p.y,-p.z)*.388;
float2 splitYZ=float2(p.y-.063*p.x,-p.z)*.342;
float3 hand=Texture2DSample(Rock,RockSampler,warmUV).rgb*w.z+
            Texture2DSample(Rock,RockSampler,splitXZ).rgb*w.y+
            Texture2DSample(Rock,RockSampler,splitYZ).rgb*w.x;
float3 soil=Texture2DSample(Leaf,LeafSampler,warmUV*.791).rgb;
float seam=smoothstep(.186,.591,.394*hand.r+.872*cloud+.736*wind+.041*cos(p.y*2.91+p.z));
float terrace=smoothstep(.526,.922,abs(N.z)+.142*seam);
float3 cut=lerp(float3(.028,.023,.021),hand*float3(.868,.802,.747),.71)+.112*rake;
float3 meadow=soil*lerp(float3(.77,.61,.427),float3(.494,.736,.349),seam)+float3(.012,.021,.012);
float3 exposed=lerp(cut,meadow,terrace);
exposed=lerp(exposed,face,.129*(1.-seam));
float path=1.-smoothstep(1.05,2.21,Lane+.136*cos(p.y*2.5)+.523*(wind-.143)+.362*soil.r);
float tracks=exp(-102.*pow(abs(Lane-.71),2.));
float3 pebble=soil*float3(1.489,1.166,.853)+float3(.021,.011,.007);
float FarLine=smoothstep(178.,284.,abs(p.y));
float nearTrail=(1.-smoothstep(245.,285.,abs(p.y)))*smoothstep(159.,172.,abs(p.y));
exposed=lerp(exposed,pebble*(1.-.189*tracks),path*nearTrail);
float3 distanceColour=lerp(face,leaf,woods)*(.72+.279*stone+.632*wind);
// Soft alluvial strata and steep, coarse brushwork. Project in two
// tilted planes and warp both by the other. Avoid stretching single
// projected texels into long silver lines down a whole valley.
float2 a0=float2(dot(p.xy,float2(.799,.602))-.174*p.z,
                  .772*p.z+dot(p.xy,float2(-.289,.383)));
float2 b0=float2(p.y-.414*p.x+.143*p.z,p.z*.821-.399*p.x-.158*p.y);
float2 wash=a0+1.64*sin(.073*b0+.924)+.617*cos(.333*b0-.036*a0);
float2 slide=b0+.996*cos(.109*a0-.714)+.46*sin(a0*.461+b0*.218);
float scratch=Texture2DSample(Rock,RockSampler,wash*float2(.039,.031)+float2(.117,.344)).r;
float facet=Texture2DSample(Rock,RockSampler,slide*float2(.049,.027)+float2(.124,.835)).r;
float outer=smoothstep(248.,299.,length(p.xy-float2(31.,0.)));
float broad=saturate(.487+.211*cos(.047*slide.x-.123*wash.y+.813*scratch)
      +.169*cos(.084*wash.x+.132*slide.y+4.71*facet)
      +.174*sin(.118*wash.x-.046*slide.y-2.14*scratch)
      +.153*cos(.307*slide.x+.146*wash.y+1.46*facet));
float pit=Texture2DSample(Leaf,LeafSampler,.157*wash+.14*float2(scratch,facet)).r;
float chip=Texture2DSample(Rock,RockSampler,.214*slide+.149*float2(facet,wind)).g;
// A shared scalar channel ties shaded terrain to the individual boughs.
// U is positive on paths and the inner hills. The apron is below water.
float stand=smoothstep(-5.71,-5.26,U.x)*(1.-smoothstep(-3.98,-3.83,U.x));
float needle=saturate(-U.x-4.);
float fin=step(-13.02,U.x)*(1.-step(-11.98,U.x));
float daylight=saturate(-12.-U.x);
float contact=U.x<-7.98?saturate(-8.02-U.x):0.;
float shadow=smoothstep(.027,.867,contact);
float mass=saturate(.21+.747*broad+.312*(facet-.413)+.561*(cloud-.47)+.341*(chip-.47));
float breakout=saturate(.132+.61*(1.-abs(N.z))+.524*mass+.326*(rake.r-.4)-.84*wind-.29*(1.-broad));
float lead=clamp(.319+.515*mass+.181*(facet-.428)+.541*(chip-.448),.081,.921);
float3 cliff=lerp(float3(.036,.046,.043),float3(.212,.194,.163),lead*lead);
float glen=Texture2DSample(Leaf,LeafSampler,.077*wash+.156*float2(scratch,facet)).r;
float firShade=saturate((glen-.026)*4.31+1.42*wind+.376*mass+1.56*pit);
float3 grove=lerp(float3(.013,.026,.022),float3(.072,.107,.061),firShade*firShade);
float3 brokenRidge=lerp(grove,cliff,smoothstep(.462,.867,breakout))*(.727+.381*lead+.39*(scratch-.42));
float3 rootColour=float3(.008,.016,.013)+.291*grove;
float3 canopyColour=lerp(rootColour,grove*.741+float3(.002,.005,.002),smoothstep(.12,.961,needle));
brokenRidge=lerp(brokenRidge,rootColour,.956*shadow);
brokenRidge=lerp(brokenRidge,canopyColour,stand);
// A curled brow reads through the mist. Keep the crevices cool and
// let the rock between them open towards the sky. Extra grit breaks
// the long, vertical facets when seen almost head on from the bell.
float brow=smoothstep(.476,.86,abs(N.z)+.116*mass);
float sameSide=dot(float2(.794,-.608),N.xy);
// Warp between strata to avoid parallel streaks on steep slopes.
struct FBianStone
{
    float pool(float2 q)
    {
        float2 cell=floor(q),f=frac(q);
        float4 e=frac((cell.x+float4(0,1,0,1))*.107817);
        float4 k=frac((cell.y+float4(0,0,1,1))*.276769);
        float4 v=(e*41.39+k*53.71+1.138);
        v=frac((e+v)*(k+v)*(e+k+.418));
        f=f*f*(3.-2.*f);
        return lerp(lerp(v.x,v.y,f.x),lerp(v.z,v.w,f.x),f.y);
    }
};
FBianStone strataInk;
float grain0=strataInk.pool(.071*slide+.038*wash);
float grain1=strataInk.pool(.132*wash+.15*grain0);
float cutLine=p.z*.926+.072*p.x-.153*p.y+2.221*grain0+1.243*grain1;
float splitLayer=strataInk.pool(float2(.294*wash.x,.746*cutLine))-.5;
float slip=strataInk.pool(float2(.536*slide.x,.268*slide.y)+.27*splitLayer)-.5;
float veins=saturate(.461+.641*splitLayer+.51*slip+.31*(grain0-.5)+.431*(grain1-.5)+.543*(chip-.41));
float crease=smoothstep(.253,.947,veins+.493*(rake.r-.531));
float3 rib=lerp(float3(.028,.036,.033),float3(.251,.237,.192),
                 saturate(.246+.371*lead+.211*sameSide+.183*(crease-.491)));
rib=lerp(rib,grove,.683*brow);
rib*=(.41+.36*mass+.426*daylight)*(.644+.738*veins);
float bareRib=smoothstep(.197,.772,breakout+.381*splitLayer+.242*slip+.461*(grain0-.5));
brokenRidge*=.598+.426*veins+.409*grain0;
brokenRidge=lerp(brokenRidge,rib,lerp(.357*bareRib,.573,fin));
float climb=max(outer*smoothstep(1.,13.,p.z),
                max(stand,fin)*step(1.,p.z));
climb=max(climb,smoothstep(0.,.36,contact)*smoothstep(1.,8.,p.z)*outer);
float inner=smoothstep(214.,259.,length(p.xy-float2(31.,0.)))*smoothstep(5.,16.,p.z);
float3 hills=lerp(distanceColour,exposed,min(1.,.837+FarLine*.173)*(1.-smoothstep(22.,44.,p.z))*(1.-inner));
return lerp(hills,brokenRidge,climb);

""",'Mist behind the western peaks',**args)
    g.output('SPECULAR',.11)
    g.result('NORMAL',3,"""
float3 p=P*.01;
float3 w=pow(abs(N),3.2);w/=max(.002,w.x+w.y+w.z);
float2 a=Texture2DSample(R,RSampler,p.xy*float2(.285,-.313)).rg*2.-1.;
float2 b=Texture2DSample(R,RSampler,float2(p.x+.08*p.y,-p.z)*.388).rg*2.-1.;
float2 c=Texture2DSample(R,RSampler,float2(p.y-.063*p.x,-p.z)*.342).rg*2.-1.;
float2 g=Texture2DSample(M,MSampler,p.xy*.488).rg*2.-1.;
float3 ridge=float3(a.x*w.z+b.x*w.y,-a.y*w.z+c.x*w.x,-b.y*w.y-c.y*w.x);
float3 detail=lerp(ridge,float3(g.x,-g.y,0.),.65*smoothstep(.64,.886,abs(N.z)));
float farGround=smoothstep(247.,312.,length(p.xy-float2(31.,0.)))*smoothstep(4.,32.,p.z);
float2 strata=Texture2DSample(R,RSampler,p.xy*.053+p.z*float2(.013,-.024)).rg*2.-1.;
float2 boulder=Texture2DSample(R,RSampler,
 float2(dot(p.xy,float2(.811,.51))-.32*p.z,.693*p.z+dot(p.xy,float2(-.214,.457)))*float2(.083,.065)).rg*2.-1.;
float3 split=float3(.71*boulder.x,.17*boulder.x,.884*boulder.y);
float3 ridgeBump=.371*split+.481*float3(strata,0.);
ridgeBump-=N*dot(N,ridgeBump);
return normalize(N+.45*detail*(1.-smoothstep(22000.,39000.,distance(P,Eye)))+farGround*ridgeBump);
""",'Eroded hillside stone and softened mud',P=args['P'],N=args['N'],Eye=g.get('CameraPositionWS'),R=args['RockN'],M=args['LeafN'])
    g.result('ROUGHNESS',1,'return lerp(.521,.881,smoothstep(.47,2.4,Lane));','Damp by the forest paths',Lane=args['Lane'])
    g.finish()


def sprays(name,fir=False):
    if fir:
        from pine_spray import needles
        return needles()
    import unreal as u
    # Each UV island is a thin twig bearing two ranks of tapered leaves.
    # Cut the spaces out between leaflets, retaining the rachis, nearest
    # veins and taper. Blend small projected serrations at a distance.
    g=Graph(name,two=True)
    g.m.set_editor_property('blend_mode',u.BlendMode.BLEND_MASKED)
    g.m.set_editor_property('shading_model',next(getattr(u.MaterialShadingModel,x) for x in dir(u.MaterialShadingModel) if x.replace('_','')=='MSMTWOSIDEDFOLIAGE'))
    from spring import tones
    pins=dict(U=g.get('TextureCoordinate'),P=g.get('WorldPosition'),Hue=g.color(tones[name]))
    sprig="""
float u=U.x;
float y=U.y-.5;
y+=sin(u*5.1)*.041-.017;
float v=abs(y);
float sense=sign(y);
float arch=.145+.24*u;
float whorl=(u-.052-v*arch)*PAIR-(sense*.13);
float rank=floor(whorl)+.5;
float at=rank/PAIR;
float tipfrac=saturate(1.-abs(.5-at)*1.48);
float span=lerp(.171,.432,tipfrac)*(.935+.086*cos(13.734*rank+sense*12.));
float dist=v/span;
float flute=frac(whorl)-.5;
float wing=.395*sqrt(saturate(1.-(2.*dist-1.)*(2.*dist-1.)))+.097*(1.-saturate(dist));
float notch=.022*sin(67.*dist+rank);
float serration=wing-abs(flute)+notch;
float blade=min(serration,(span-v)*PAIR);
blade=min(blade,min(whorl,PAIR-whorl-.616));
float terminal=.102*sqrt(saturate(1.-(2.*(u-.672)/.321-1.)*(2.*(u-.672)/.321-1.)));
float shape=max(blade,max((terminal-v)*PAIR,(.019-.012*u-v)*PAIR));
""".replace('PAIR','4.7')
    g.result('OPACITY_MASK',1,sprig+"""
float small=smoothstep(.033,.196,length(fwidth(U)));
return saturate(.334+shape*4.+small*.25);
""",'Pairs of overlapping leaflets',U=pins['U'])
    g.result('BASE_COLOR',3,sprig+"""
float3 p=P*.01;
float damp=.55+.264*sin(p.x*2.32+p.z*3.21)+.173*cos(p.y*4.447-p.z*1.785);
float light=cos(7.772*rank+2.847*sense+dot(p,float3(1.21,.513,-1.79)));
float3 shade=Hue*float3(.436,.631,.698);
float3 tips=Hue*float3(1.64,1.28,.901);
float3 leaf=lerp(shade,tips,saturate(.65*damp+.33*u+.209*light-.061));
float vein=.166*(1.-smoothstep(.011,.054,abs(flute)))*(1.-saturate(dist));
return lerp(leaf*(1.+vein), Hue*float3(.805,.674,.503),1.-smoothstep(0.,.025,v));
""",'Young tips, cloud and shade',**pins)
    g.result('SUBSURFACE_COLOR',3,'return Hue*float3(.691,.691,.437);','Old leaves',Hue=pins['Hue'])
    g.output('ROUGHNESS',.571)
    g.output('SPECULAR',.208)
    g.result('WORLD_POSITION_OFFSET',3,"""
float3 p=P*.01;
float gust=1.25+.69*sin(2.19*p.x-.79*Now)+.57*cos(2.187*p.y-Now*1.219);
float ripple=sin(p.z*5.48+Now*3.69+p.x*3.29);
return gust*U.x*U.x*float3(1.56*cos(p.x*.75-Now*1.34),.78*ripple,.571*ripple);
""",'Leaf motion, stem anchored',P=pins['P'],U=pins['U'],Now=g.get('Time'))
    g.finish()


def sedge():
    import unreal as u
    # This grass is unrelated to the woven sedge in hats and rain capes.
    # Check before replacing a UE graph, since material names are global.
    from spring import tones
    if 'HermitageGrass' not in tones or tones['HermitageGrass']==tones['Sedge']:
        raise ValueError('Regenerate the garden foliage palette with kit.py first')
    g=Graph('HermitageGrass',two=True)
    g.m.set_editor_property('shading_model',next(getattr(u.MaterialShadingModel,x) for x in dir(u.MaterialShadingModel) if x.replace('_','')=='MSMTWOSIDEDFOLIAGE'))
    coords=dict(U=g.get('TextureCoordinate'),P=g.get('WorldPosition'))
    g.result('BASE_COLOR',3,"""
float2 p=P.xy*.01;
float spot=.44+.256*sin(3.221*p.x-9.23*p.y)+.29*cos(5.841*p.x+3.317*p.y);
float tip=saturate(.42*spot+.81*U.x);
float vein=.22*(1.-smoothstep(.022,.11,abs(U.y-.5)))+.063*cos(27.4*U.y);
float3 root=float3(.009,.016,.008);
float3 leaf=lerp(float3(.026,.057,.018),float3(.138,.186,.059),tip*tip);
return lerp(root,leaf*(1.+vein),smoothstep(.05,.73,U.x));
""",'Folded blades',**coords)
    g.result('SUBSURFACE_COLOR',3,'return float3(.034,.044,.013)*U.x;','Pale tips',U=coords['U'])
    g.output('ROUGHNESS',.729)
    g.output('SPECULAR',.182)
    g.result('WORLD_POSITION_OFFSET',3,"""
float3 p=P*.01;
float motion=sin(p.x*3.1+p.y*1.253-Now*1.84)+.365*sin(dot(p,float3(3.79,4.21,.61))-Now*3.81);
return U.x*U.x*float3(.783,.426,-.132)*motion;
""",'Shade wind',Now=g.get('Time'),**coords)
    g.finish()


if __name__=='__main__':
    import unreal as u
    if '-DistantOnly' in u.SystemLibrary.get_command_line():
        mountains()
    else:
        rain_cover.prepare()
        rain_cover.prepare(True)
        court()
        western_flank()
        mountains()
        sedge()
        for material in ('ElmSpray','Kerria','FirSpray'):
            sprays(material, material=='FirSpray')
