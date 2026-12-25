"""Shading for the Song market after rain. All texture sources and hashes are in surfaces.json."""
from surface_lib import *
tones,glow=materials()
def binds(g,asset,name):
    d,n,r=mapset(g,asset)
    return {name:d,name+'N':n,name+'R':r}
def paving():
    import rain_cover
    g=Graph('Street',normal_world=True)
    pos=g.get('WorldPosition')
    norm=g.get('VertexNormalWS')
    eye=g.get('CameraPositionWS')
    ticks=g.get('Time')
    stone=mapset(g,'rock_tile_floor')
    leaves=mapset(g,'mud_forest')
    depth=g.tex(texture_name('rock_tile_floor','disp'),'MASKS')
    cover=rain_cover.tex(g)
    import river_fields
    routes=river_fields.road_distance(g)
    # A local bed tied to the same seed positions as each grass blade.
    # The sampler is wrapped by default. Pad its border and reject the
    # other tiles to avoid a repeating stripe in the neighbouring streets.
    river_fields.prepare('T_RootBed')
    roots=g.custom(3,"""
float2 q=(P.xy-float2(1100.,8000.))/float2(1600.,6400.);
float2 du=ddx(q),dv=ddy(q);
[branch] if(any(q<=0.) || any(q>=1.) || abs(P.z)>6.)return float3(0.,0.,0.);
float edge=min(min(q.x,q.y),min(1.-q.x,1.-q.y));
return Texture2DSampleGrad(Mat,MatSampler,q,du,dv).rgb*smoothstep(.006,.028,edge);
""",'Leaf litter below the two willows',P=pos,Mat=g.tex(BASE+'/Textures/T_RootBed','MASKS'))
    earthwork=g.custom(4,"""
float2 xy=P.xy*.01;
float2 tile=xy*float2(.3981,-.4673);
float layer=Texture2DSampleLevel(Bed,BedSampler,xy/float2(384.,320.)+.5,0.).r;
float h=Texture2DSample(Mud,MudSampler,tile).r;
float grit=Texture2DSample(Mud,MudSampler,tile.yx*3.428).r;
float noise=Texture2DSample(Mud,MudSampler,float2(.13*xy.x+.029*xy.y,.123*xy.y-.029*xy.x)).r;
float lane=smoothstep(.236,.778,layer+.86*(h-.492)+.56*(grit-.514)+.32*(noise-.49));
lane*=smoothstep(.79,.963,N.z)*(1.-smoothstep(4.7,9.8,abs(P.z)));
// A shallow paired wheel rut meanders between the revetment and shopfronts.
// Shake the torn outer ridges, leaving the compressed middle comparatively flat.
float side=abs(xy.x)-16.847-.286*sin(xy.y*.32)-.267*sin(xy.y*.14+xy.x*.061);
float run=abs(side)-.747-.017*cos(xy.y*2.781)+.091*(h-.52)+.057*(grit-.43);
float cover=smoothstep(.156,.788,noise+.286*cos(.637*xy.y)+.207*sin(xy.y*1.273));
float wheel=exp(-83.*run*run)*(.214+.786*cover);
float d=sign(xy.x*side)*run*wheel*3.9;
// The 4 outer paths cross the main rut, then turn across broken ground.
// Both kinds of trail are soft loam. Their width, compacted centre and
// vegetation setback all follow the same sampled centre line.
float offRoad=smoothstep(153.,174.,abs(xy.y))*smoothstep(17.41,19.7,abs(xy.x));
float dip=abs(RoadGap-.695+.112*(grit-.44)+.081*(h-.536)+.031*sin(xy.x*3.14+xy.y*.673));
float outside=exp(-84.*dip*dip)*offRoad*(.187+.637*cover);
wheel=max(wheel,outside);

float churn=.64*h+.29*noise+.07*grit;
float pool=smoothstep(.018,.115,.559-churn+.117*wheel+.055*sin(.914*xy.y+xy.x)+.043*cos(xy.x*1.87-xy.y*1.387));
return float4(lane,wheel,d,pool);
""",'Clay, worn cart tracks and standing water',Bed=river_fields.clay(g),RoadGap=routes,P=pos,N=norm,
        Mud=g.tex(texture_name('mud_forest','disp'),'MASKS'))
    # Compute the stone contact and water coverage once. Reuse in the colour,
    # roughness and normal branches to keep mortar and pools registered.
    hit=g.custom(4,"""
float3 p=P*.01;
float3 v=normalize(Eye-P);
float3 n=abs(N);
float top=smoothstep(.75,.98,N.z);
float2 uv=n.z>.57 ? p.xy*float2(.347,-.427) : float2(n.x>n.y?p.y:p.x,-p.z)*float2(.396,.453);
float fade=top*(1.-Clay.x)*(1.-smoothstep(3.12,14.85,distance(Eye,P)*.01));
float2 inc=float2(v.x,-v.y)*float2(.0123,.015)*fade/max(.227,abs(v.z));
float2 du=ddx(uv);
float2 dv=ddy(uv);
float h=Texture2DSampleGrad(Relief,ReliefSampler,uv,du,dv).r;

[branch] if(fade>.02)
{
    // Ray enters at the crests and steps to the first wet stone.
    float start=.864;
    float last=.88;
    float reach=h;
    float picked=0.;
    [unroll] for(int j=0;j<7;j++)
    {
        float t=start-.117*j;
        float texel=Texture2DSampleGrad(Relief,ReliefSampler,uv+inc*(t-.48),du,dv).r;
        float d=t-texel;
        if(d<=0. && picked==0.)
        {
            reach=t+.117*saturate(-d/max(.00001,last-d));
            picked=1.;
        }
        last=d;
    }
    uv+=inc*(reach-.48);
    h=Texture2DSampleGrad(Relief,ReliefSampler,uv,du,dv).r;
}
float2 lev=p.xy*.066+float2(.318,.291);
float2 macro=Texture2DSample(Soil,SoilSampler,lev).rg;
float broad=.37*sin(p.x*.538+sin(.773*p.y))+.29*cos(p.y*1.771-p.x*1.243)+.226*sin(p.y*3.4+p.x*.35);
float wear=Texture2DSample(Relief,ReliefSampler,lev*.762+.031).r;
float rim=1.-smoothstep(.219,.59,h);
float gravel=Texture2DSample(Grains,GrainsSampler,uv*.634+float2(.944,.173)).r;
float2 pixel=(p.xy+p.z*float2(.045,-.019)+float2(96.,128.))/256.;
float2 u=float2(.508,.0)/256., w=u.yx;
float4 filterHeight=float4(
Texture2DSampleLevel(Cover,CoverSampler,pixel+u,0).r,
Texture2DSampleLevel(Cover,CoverSampler,pixel-u,0).r,
Texture2DSampleLevel(Cover,CoverSampler,pixel+w,0).r,
Texture2DSampleLevel(Cover,CoverSampler,pixel-w,0).r)*32.-4.;
float zone=dot(float4(.25,.25,.25,.25),smoothstep(.74,1.53,filterHeight-p.z));
float self=smoothstep(.64,1.622,Texture2DSampleLevel(Cover,CoverSampler,pixel,0).r*32.-4.-p.z);
float dry=smoothstep(.16,.94,zone*.613+self*.387);
float eave=4.*zone*(1.-zone);
float gutter=max(eave*.812,(1.-smoothstep(.0,.89,abs(abs(p.x)-13.43)))*smoothstep(4.6,7.12,abs(p.y)));
float loose=saturate(.446+broad*.386+(wear-.55)*1.078+5.14*(macro.x-.06));
float mulch=saturate((loose+gutter*.794+.487*rim-.563)*1.47)*top;
mulch=max(mulch,(1.-smoothstep(-1.72,-.456,p.z))*.832);
float fill=.237*broad+.394*wear+1.15*macro.y-(h-.44)*.639+.138*eave+(gravel-.55)*.257;
float wet=smoothstep(.104,.248,fill)*top*(1.-dry*.928);
wet*=1.-.397*smoothstep(.37,.832,mulch);
wet=lerp(wet,Clay.w*(1.-.812*dry),Clay.x);
return float4(lerp(uv,p.xy*float2(.3981,-.4673)/1.271-float2(.136,.873)/1.271,Clay.x),wet,max(mulch,Clay.x));
""",'Top-down rain, worn joints and capillary water',Clay=earthwork,P=pos,N=norm,Eye=eye,Relief=depth,Cover=cover,Soil=leaves[0],
             Grains=g.tex(texture_name('mud_forest','disp'),'MASKS'))
    common="""
float2 uv=Hit.xy;
float wet=Hit.z, mulch=Hit.w;
float2 over=uv*1.271+float2(.136,.873);
"""
    g.result('BASE_COLOR',3,common+"""
float3 al=Texture2DSample(Stone,StoneSampler,uv).rgb;
float3 earth=Texture2DSample(Soil,SoilSampler,over).rgb;
float s=dot(al,float3(.23,.67,.1));
float grit=Texture2DSample(Soil,SoilSampler,uv*4.42+float2(.29,.81)).g;
float rise=Texture2DSample(Depth,DepthSampler,uv).r;
float rim=1.-smoothstep(.231,.62,rise);
float scale=Texture2DSample(Depth,DepthSampler,P.xy*.000616).r;
float3 clay=lerp(al,s.xxx,.578)*float3(.248,.27,.283);
clay*=.824+.457*scale+.631*(saturate(grit*8.)-.193);
float3 gley=lerp(earth,float3(.017,.028,.019),.181)*float3(.743,1.003,1.186);
float3 ans=lerp(clay,gley,mulch);
ans*=lerp(1.,.47,rim)*(1.-wet*.214);
// Break up repeating leaf clusters with rotated grains, warm trampled
// earth and cooler wet growth at the flood line.
float2 twin=float2(.835*over.y+.427*over.x,.427*over.y-.835*over.x);
float3 sub=Texture2DSample(Soil,SoilSampler,twin*.712).rgb;
float2 plain=P.xy*.01;
float moss=smoothstep(.33,.795,scale+.183*cos(plain.x*1.08+plain.y*1.346));
float verge=1.-smoothstep(13.81,15.891,abs(plain.x));
float track=Clay.y;
float3 brown=lerp(earth,sub,.158+.365*moss);
float tone=dot(brown,float3(.31,.624,.066));
brown=lerp(brown,tone.xxx,.332);
brown*=lerp(float3(1.984,1.676,1.392),float3(1.124,1.572,1.116),moss*verge);
brown*=.751+.611*scale+.451*(saturate(grit*8.)-.31);
float packed=smoothstep(.335,.728,scale+.11*sin(1.291*plain.y+plain.x*.841));
brown=lerp(brown,float3(.103,.066,.04),.17+.17*track+.33*packed);
brown*=float3(1.158,1.003,.93);
brown*=(1.-wet*.314)*(1.-track*.236);
// Frayed grassy shoulders beyond the two tow gates. The road between
// them remains compacted and light. The wet alluvial soil, headlands and
// tracks into each yard catch rain differently, even when leaf height is 0.
float approach=smoothstep(84.,94.,abs(plain.y))*(1.-smoothstep(40.,67.,abs(plain.x)));
float2 warp=plain+float2(.512*sin(plain.y*.475)+.225*sin(plain.y*1.062+plain.x*.713),
                         .192*sin(plain.x*.712+plain.y*.42));
float meadow=dot(Texture2DSample(Soil,SoilSampler,warp*.0634).rgb,float3(2.6,4.57,2.16));
float loose=smoothstep(.071,.83,.91*meadow+.54*scale-.24+.244*sin(warp.y*1.114-warp.x*.84));
float head=smoothstep(1.27,3.4,abs(abs(warp.x)-16.681)+loose*.84-.32*track+.25*cos(plain.y*1.629));
float seam=1.-smoothstep(17.75,24.,abs(plain.x));
float path=(head*seam+.64*(1.-seam)*loose)*(1.-.69*track);
float3 growth=lerp(float3(.59,.667,.392),float3(.974,1.126,.714),loose);
float3 aged=lerp(brown, brown*growth+float3(.003,.01,.001),.85*path);
float drift=.5+.283*sin(plain.y*.293+plain.x*.814)+.217*cos(plain.y*1.667+meadow*1.7);
float earthShade=lerp(.653,1.09,smoothstep(.124,.542,drift+.321*scale-.179*head));
aged*=earthShade;
aged=lerp(aged,sub*float3(1.46,1.74,1.06),approach*head*loose*.27);
brown=lerp(brown,aged,approach);
// The tilled margins are green and wet, the cart lane brightens where
// feet and wheels have broken the crust. Modulate the width with real grit.
float border=smoothstep(158.,173.,abs(plain.y))*smoothstep(17.61,23.,abs(plain.x));
float cut=Lane+.193*sin(plain.x*1.42+plain.y*.428)+.226*(meadow-.48)+.658*(scale-.52);
float lawn=smoothstep(.947,1.978,cut);
float wheelpath=(1.-lawn)*(.83-.473*track);
float3 brass=brown*float3(1.178,1.071,.927)+float3(.019,.009,.004);
float3 dampGrass=lerp(brown*float3(.692,.796,.474),sub*float3(.8,1.294,.584),loose*.531);
float sward=smoothstep(.988,6.16,cut)*smoothstep(.93,2.,Lane);
dampGrass*=.791+.218*scale+.216*drift;
float3 outer=lerp(brown,dampGrass,.507*lawn+.431*sward);
outer=lerp(outer,brass,wheelpath)*(.94+.159*scale);
brown=lerp(brown,outer,border);
// Underbrush cuts the dry straw tone without tinting the ruts or stones.
float mat=saturate(Roots.r*.66+Roots.g*.66);
float grass=smoothstep(.16,.89,mat+.418*(scale-.52)+.194*(saturate(grit*8.)-.391));
float3 mossy=brown*float3(.32,.562,.169)+float3(.0034,.0058,.0015);
float3 bed=lerp(brown*float3(.66,.58,.548),mossy,.913*grass);
brown=lerp(brown,bed,mat*(1.-.756*track))*(1.-.24*Roots.b);

return max(.0029,lerp(ans,brown,Clay.x));
""",'Stone, soil and dark joints',Roots=roots,Lane=routes,Clay=earthwork,Hit=hit,P=pos,Stone=stone[0],Soil=leaves[0],Depth=depth)
    g.result('ROUGHNESS',1,common+"""
float r=Texture2DSample(StoneR,StoneRSampler,uv).r;
float leaf=Texture2DSample(LitterR,LitterRSampler,over).r;
float grain=Texture2DSample(Depth,DepthSampler,over*4.811).r;
float matte=lerp(.364+.93*(r-.731)+.438*(grain-.572),.471+.46*(leaf-.851),mulch);
matte=lerp(matte,.627+.42*(leaf-.851)-.173*Clay.y,Clay.x);
float result=lerp(matte,.108+.067*grain,wet);
result=lerp(result,.537+.182*grain,Clay.x*saturate(.73*Roots.r+.26*Roots.g));
return clamp(result,.096,.794);
""",'Damp stone and shallow puddles',Roots=roots,Clay=earthwork,Hit=hit,StoneR=stone[2],LitterR=leaves[2],Depth=depth)
    g.result('NORMAL',3,common+"""
float2 a=Texture2DSample(StoneN,StoneNSampler,uv).rg*2.-1.;
float2 b=Texture2DSample(LitterN,LitterNSampler,over).rg*2.-1.;
float2 m=Texture2DSample(Detail,DetailSampler,uv*3.723).rg*2.-1.;
float2 bumps=(lerp(a*.975,b*.865,mulch)+m*.113)*(1.-.927*wet);
bumps+=(float2(-Clay.z,.054*Clay.z)+.321*b)*Clay.x*(1.-wet*.98);
float2 plane=P.xy*.01;
float fade=1.-smoothstep(734.,1873.,distance(Eye,P));
float2 n=abs(N.xy);
[branch] if(fade>.011 && wet>.09)
{
    [unroll] for(int j=0;j<2;j++)
    {
        float2 cell=plane*(2.312+j*.863)+j*.4411;
        float2 id=floor(cell);
        float seed=frac(52.9821*frac(dot(id,float2(.06711,.00583))));
        float2 off=frac(cell)-.5+.214*float2(frac(seed*31)-.5,frac(seed*67)-.5);
        float rad=length(off)+.0001;
        float age=frac(Clock*(1.312+.624*seed)+seed*9.);
        float delta=rad-age*.394;
        float ripple=(sin(delta*107.)*exp(-346.*delta*delta))*smoothstep(.0,.11,age)*(1.-age);
        bumps+=off/rad*ripple*wet*.107*fade;
    }
}
float3 addition=abs(N.z)>.57?float3(bumps.x,-bumps.y,0.):(n.x>n.y?float3(0,bumps.x,-bumps.y):float3(bumps.x,0,-bumps.y));
return normalize(N+addition);
""",'Rough faces and ring interference',Clay=earthwork,Hit=hit,StoneN=stone[1],LitterN=leaves[1],Detail=mapset(g,'rock_face')[1],
             P=pos,N=norm,Eye=eye,Clock=ticks)
    g.output('SPECULAR',.528)
    g.finish()

def lamps(key):
    g=Graph(key,two=True)
    args=dict(P=g.get('WorldPosition'),N=g.get('VertexNormalWS'),U=g.get('TextureCoordinate'),Clock=g.get('Time'))
    # Emit from the chamber, lose transmission through the hoops and at its smoky shoulders.
    common="""
float2 st=U*float2(91.,136.);
float grain=.42+.29*sin(st.x*1.26+sin(st.y))+.29*sin(st.y*.83+cos(st.x*1.61));
float age=.619+.216*sin(U.y*14.42+cos(U.x*17.81))+.163*cos(U.x*18.74-U.y*15.1);
float3 position=P*.01;
float embers=.895+.047*sin(Clock*6.382+position.x*1.26+position.y)+.038*sin(Clock*4.621+position.z*1.036);
float hoop=1.-smoothstep(.65,.992,cos(U.y*191.));
float fiber=.762+.159*grain+.104*hoop;
float lamp=pow(1.-saturate(abs(N.z)*.903),1.33);
float flame=smoothstep(.17,.963,lamp)*(.293+.707*age)*fiber;
float shine=saturate(.375+lamp*1.21);
"""
    if key=='Lamp':
        source='return (float3(.159,.0014,.0028)+float3(3.619,.09,.014)*flame)*embers*shine;'
        base=(.197,.009,.004)
    elif key=='Amber':
        source='return (float3(.166,.025,.006)+float3(2.073,.693,.137)*flame)*embers*shine;'
        base=(.305,.093,.023)
    elif key=='Wick':
        source='return float3(6.42,2.29,.361)*embers;'
        base=(.608,.164,.019)
    else:
        source='return float3(.293,.161,.063)*fiber*(.313+.727*age)*embers;'
        base=(.214,.147,.081)
    g.output('BASE_COLOR',base)
    g.result('EMISSIVE_COLOR',3,common+source,'Bamboo-ribbed lamp paper',**args)
    g.output('SPECULAR',.237);g.output('ROUGHNESS',.733)
    g.finish()

def planks(key):
    g=Graph(key,two=True)
    bark=key=='Bark'
    gilded=key in ('Vermilion','Cinnabar','Charred')
    thatch=key in ('Bamboo','Straw','Sedge','ReedOil','Cord')
    deck=key=='Deck'
    asset='bark_willow' if bark else 'worn_planks' if not thatch else 'fine_grained_wood'
    t=1.68 if deck else 1.795 if bark else .47 if thatch else 2.217
    args=dict(P=g.get('WorldPosition'),U=g.get('TextureCoordinate'),N=g.get('VertexNormalWS'))
    args.update(binds(g,asset,'Wood'))
    args.update(binds(g,'fine_grained_wood','Detail'))
    args['Tone']=g.color(tones[key])
    common="""
float2 uv=U/"""+str(t)+""";
float2 grain=U*float2(2.631,1.171);
float3 a=Texture2DSample(Wood,WoodSampler,uv).rgb;
float3 b=Texture2DSample(Detail,DetailSampler,grain).rgb;
float bleach=smoothstep(.023,.078,b.r);
float weather=saturate((a.g-.04)*4.21+(b.g-.021)*9.23);
float3 pos=P*.01;
float age=.316+.253*sin(pos.x*1.183+pos.y*1.328)*cos(pos.z*2.41+pos.y*1.52)+b.g*4.;
float damp=1.-smoothstep(.061,.91,pos.z+weather*.396-.12);
float worn=smoothstep(.21,.796,weather*age+bleach*.314);
float wet=saturate(.21+.446*N.z+.292*worn+.147*bleach+.123*age);
"""
    if deck:body="""
float ridged=saturate((b.r-.016)*22.1);
float wash=.74+.246*sin(.973*pos.x+.37*pos.z)*cos(.912*pos.y)+.314*ridged;
float3 wood=pow(a+.004,1.049)*float3(.735,.899,.911)*wash;
float patina=smoothstep(.066,.196,b.r+.217*a.r+.024*cos(22.*U.x));
return wood*(.68+.536*patina)*lerp(float3(1.,1.,1.),float3(.638,.823,.729),.39*damp);
"""
    elif bark:body="""
return a*float3(.683,.836,.916)*(.632+.619*bleach)*lerp(float3(1,1,1),float3(.576,.736,.523),damp);
"""
    elif thatch:body="""
float v=saturate((b.r-.024)*17.);
float ridge=sin(419.*U.x+.894*sin(126*U.y)+.16*cos(338.*U.y));
return Tone*(.651+.512*v+.136*ridge)*(.679+.223*age);
"""
    else:body="""
float brightness=clamp(dot(a,float3(.23,.732,.038))*7.54,.151,1.91);
float3 pigment=Tone*float3(.868,.886,1.01)*(.316+.719*brightness);
float3 honey=lerp(a,b,.32)*float3(.588,.607,.607);
float3 wood=lerp(pigment,honey,worn*"""+('.78' if gilded else '.32')+""");
wood*=.61+.33*bleach+.36*(age-.43);
return lerp(wood,wood*float3(.34,.568,.431),damp*.836);
"""
    g.result('BASE_COLOR',3,common+body,'Weathered heartwood',**args)
    g.result('NORMAL',3,common+"""
float2 relief=(Texture2DSample(WoodN,WoodNSampler,uv).rg*2.-1.)*"""+('.918' if bark or deck else '.567')+""";
float2 detail=(Texture2DSample(DetailN,DetailNSampler,grain).rg*2.-1.)*.317;
return normalize(float3((relief+detail)*(1.127-.419*wet),1.));
""",'Striations and splitting',**args)
    g.result('ROUGHNESS',1,common+"""
float v=Texture2DSample(WoodR,WoodRSampler,uv).r;
float b2=Texture2DSample(DetailR,DetailRSampler,grain).r;
return clamp("""+('.694' if bark or thatch else '.632' if deck else '.538')+"""+(v-.664)*.591+(b2-.79)*.459-.238*wet-.042*damp,.16,.798);
""",'Resin and rain',**args)
    g.output('SPECULAR',.494)
    g.finish()

def slate(key):
    g=Graph(key,two=True)
    args=dict(P=g.get('WorldPosition'),U=g.get('TextureCoordinate'),N=g.get('VertexNormalWS'))
    args.update(binds(g,'rock_face','Stone'))
    args.update(binds(g,'mud_forest','Lichen'))
    args['Tone']=g.color(tones[key])
    common="""
float3 p=P*.01;
float2 uv=float2(p.x+p.z*.618,p.y+p.z*.713)*.691;
float2 broad=uv*.341;
// Each ceramic cover in bian_roofs has a short local UV strip. Keep its
// lip and core distinct while the rain and lichens cross the joints.
float2 fine=float2(U.x*.81+U.y*.394,U.y*1.44-U.x*.386)+uv*.875;
float cap=saturate(1.-abs(U.x-.077)/.082);
float outer=smoothstep(.0,.054,abs(U.x-.083));
float strip=1.-U.y;
float trim=smoothstep(.006,.024,strip)*(1.-smoothstep(.252,.364,strip));
float kiln=Texture2DSample(Stone,StoneSampler,float2(uv.y-uv.x*.327,uv.x+uv.y*.492)*.412).r;
float glaze=Texture2DSample(Lichen,LichenSampler,uv*.896+U*float2(.22,.061)).g;
float d=Texture2DSample(Stone,StoneSampler,uv).g;
float3 plant=Texture2DSample(Lichen,LichenSampler,broad).rgb;
float e=Texture2DSample(Stone,StoneSampler,fine).r;
float speckle=Texture2DSample(Lichen,LichenSampler,uv*1.84).r;
float damp=1.-smoothstep(.071,.224,d*.432+.219*plant.g+.213*e+.613*glaze+.372*kiln);
float patina=smoothstep(.054,.184,plant.r*.94+.55*speckle-.036+.032*outer);
// Rounded cover tiles carry an almost continuous film. More porous pan tiles
// retain high roughness in the shadows of moss and along the overlap.
float upright=smoothstep(.481,.933,abs(N.z));
float ridge=1.-smoothstep(.011,.092,abs(U.x-.098));
float fused=smoothstep(.043,.131,glaze+.513*d+.174*e);
float sheet=saturate(.738*upright+.281*ridge+.337*fused-.553*patina);
float water=saturate(.297*damp+.952*sheet+.116*cap-.193*patina);
float bloom=smoothstep(.149,.242,e+.27*speckle);
float stain=saturate(plant.r*4.581+e*.691);
"""
    if key in ('Tile','Glaze'):
        # A second scale of growth follows the joints and damp sides.
        # The silhouettes use the project's existing Poly Haven rock scan.
        args['Crust']=g.tex(texture_name('lichen_rock','diff'),'COLOR')
        common+="""
float2 face=p.xy+float2(.16,-.094)*p.z;
float2 bank=float2(.926*face.x+.38*face.y,-.38*face.x+.926*face.y);
float3 colony=Texture2DSample(Crust,CrustSampler,bank*.281+float2(.058,.345)).rgb;
float reach=sin(.67*bank.x+.34*sin(bank.y*2.26)+.538*p.z)
    +.67*cos(bank.y*1.42-bank.x*.42-.61*p.z)+.4*sin(3.688*bank.x+2.371*bank.y);
float wall=smoothstep(.288,.579,abs(N.z))*smoothstep(1.67,3.51,p.z);
float speck=saturate((colony.g-.011)*6.591);
float nodule=saturate((plant.r-.011)*7.34+.824*d+.697*e);
float silt=saturate(2.48*speckle+.64*nodule+1.63*glaze);
float gap=1.-smoothstep(.0,.85,ridge);
float scatter=sin(bank.x*7.972+sin(bank.y*16.319)+.944*speck)+.39*sin(bank.x*29.6-bank.y*14.878);
float jostle=cos(12.726*bank.y-5.439*bank.x+.315*scatter);
float growth=reach*.213+.547*speck+.242*silt+.137*gap+.138*scatter+.107*jostle;
float pale=smoothstep(.661,.961,growth)*wall;
float cushion=smoothstep(.811,1.167,growth)*wall;
float3 leaf=lerp(float3(.025,.038,.014),float3(.089,.102,.034),saturate(nodule*.628+.321*speck+.11*outer));
leaf*=.54+.53*silt+2.1*speckle+.36*speck;
float3 dust=lerp(float3(.063,.078,.049),float3(.147,.142,.081),speck);
float veil=saturate(pale*.431+.793*cushion);
water*=1.-.874*veil;
// Pan tiles use metre-long spans; isolated half-rounds have short UVs.
// Keep courses legible on simplified gables when the covers thin out.
float2 blocks=float2(U.x/.206,(1.-U.y)/.317);
float2 fragment=frac(blocks);
float2 dd=fwidth(blocks);
float tray=wall*smoothstep(.174,.265,abs(U.x))*(1.-smoothstep(.36,.683,max(dd.x,dd.y)));
float bevel=1.-smoothstep(.052,.153+.36*dd.x,abs(fragment.x-.5));
float overlap=1.-smoothstep(.013,.071+.46*dd.y,abs(fragment.y-.239));
float channel=cos(6.283*blocks.x);
float rows=1.-(.262*bevel+.347*overlap-.089*channel)*tray;
"""
    else:
        common+="float3 leaf=0., dust=0.;float pale=0.,cushion=0.,veil=0.,rows=1.;"
    g.result('BASE_COLOR',3,common+"""
float3 grey=Tone*(.175+4.39*d+1.92*e+.753*bloom)*(.676+.527*stain);
grey*=lerp(float3(.692,.753,.86),float3(1.316,1.141,1.058),smoothstep(.053,.19,kiln));
grey=lerp(grey,dot(grey,float3(.299,.587,.114))*float3(.981,1.,1.062),.394);
float3 lichen=float3(.046,.052,.03)*(.268+e*1.582+5.11*plant.g);
float wear=lerp(.48,1.,smoothstep(.002,.029,abs(strip)));
float3 ground=lerp(grey,lichen,patina*.447);
float3 blanket=lerp(ground,dust,pale*.44);
return lerp(blanket,leaf,cushion*.923)*(1.-water*.39)*wear*rows;
""",'Oxidised grey tile',**args)
    g.result('NORMAL',3,common+"""
float2 n=Texture2DSample(StoneN,StoneNSampler,fine).rg*2.-1.;
float2 b=Texture2DSample(LichenN,LichenNSampler,uv*1.81).rg*2.-1.;
float2 detail=Texture2DSample(StoneN,StoneNSampler,uv*6.31).rg*2.-1.;
float2 grain=n*(.526-.412*water)+b*(.047+.538*patina)+detail*(.147-.132*water+.359*veil)+.379*b*cushion;
return normalize(float3(grain,1.));
""",'Chips and colonies',**args)
    g.result('ROUGHNESS',1,common+"""
return clamp(.334+.214*patina+.068*bloom+.033*outer-.302*water-.027*stain+.444*veil,.062,.686+.21*veil);
""",'Roof runoff',**args)
    # Analytic reflection of the open silver strip of sky. This fills in
    # the grazing sky missed by short screen traces on individual curved tiles.
    from light_table import phase
    g.result('EMISSIVE_COLOR',3,common+"""
float3 up=normalize(N);
float3 V=normalize(Eye-P);
float C=dot(up,V);
float3 R=2.*C*up-V;
float lit=smoothstep(.13,.46,up.z)*smoothstep(.016,.21,C)*smoothstep(-.036,.19,R.z);
float f=.029+.971*pow(1.-saturate(C),4.32);
float band=exp(-15.41*(R.z-.37)*(R.z-.37));
float pearl=smoothstep(.051,.197,e+.317*speckle-.019);
float height=smoothstep(.716,2.92,p.z);
float ripple=saturate(.24+.68*pearl+.54*ridge+.37*trim-.69*patina);
float glint=lit*height*(.058+.651*band)*f*water*ripple;
return glint*lerp(float3(.984,1.201,1.352),float3(.167,.183,.321),Hour);
""",'Cloud gap on wet pottery',Eye=g.get('CameraPositionWS'),Hour=phase(g),**args)
    g.output('SPECULAR',.534)
    g.finish()

def brickwork(key):
    g=Graph(key,normal_world=True)
    brick=key=='Brick'
    asset='stone_tile_wall' if brick else 'medieval_blocks_03'
    args=dict(P=g.get('WorldPosition'),N=g.get('VertexNormalWS'))
    args.update(binds(g,asset,'Block'))
    args.update(binds(g,'brick_moss_001','Moss'))
    args.update(binds(g,'rock_face','Chip'))
    args['Tone']=g.color((.136,.152,.164) if brick else (.387,.452,.583))
    common="""
float3 p=P*.01;
float3 a=abs(N);
float2 e=a.z>.57?float2(p.x,-p.y):(a.x>a.y?float2(p.y,-p.z):float2(p.x,-p.z));
float2 uv=e*"""+('float2(.444,.547)' if brick else 'float2(.313,.374)')+""";
float2 m=uv*.479+float2(.29,.17);
float2 d=e*float2(.911,.841);
float3 moss=Texture2DSample(Moss,MossSampler,m).rgb;
float stain=Texture2DSample(Chip,ChipSampler,d*.16).r;
float groove=Texture2DSample(Chip,ChipSampler,d).r;
float salt=Texture2DSample(Chip,ChipSampler,d*float2(1.2,.231)).g;
float base=1.-smoothstep(.0,1.113,p.z+stain*2.1-.527);
float edge=smoothstep(.079,.219,stain+.374*salt+.093*base-.047);
float wet=saturate(base*.613+N.z*.256+salt*1.18+edge*.53);
float growth=smoothstep(.31,.73,edge+base*.139-1.2*moss.r);
"""
    g.result('BASE_COLOR',3,common+"""
float3 brick=Texture2DSample(Block,BlockSampler,uv).rgb*Tone;
float3 dark=lerp(brick,brick*float3(.622,.725,.673),wet);
float3 dirty=lerp(dark,moss*float3(.218,.316,.321),growth*.729);
return dirty*clamp(.316+groove*2.294+stain*1.671+.62*salt,.26,1.32)*(1.-base*.173);
""",'River wall deposits',**args)
    g.result('NORMAL',3,common+"""
float2 chisel=Texture2DSample(BlockN,BlockNSampler,uv).rg*2.-1.;
float2 film=Texture2DSample(MossN,MossNSampler,m).rg*2.-1.;
float2 chips=Texture2DSample(ChipN,ChipNSampler,d).rg*2.-1.;
float2 bump=chisel*.923+film*.336*growth+chips*.543;
float3 warp=a.z>.57 ? float3(bump.x,-bump.y,0.) : (a.x>a.y?float3(0,bump.x,-bump.y):float3(bump.x,0,-bump.y));
return normalize(N+warp*(1.-wet*.265));
""",'Cut stones and weep holes',**args)
    g.result('ROUGHNESS',1,common+"""
float r=Texture2DSample(BlockR,BlockRSampler,uv).r;
return clamp(.621-.379*wet+growth*.113+.48*(r-.93),.17,.73);
""",'Runout',**args)
    g.output('SPECULAR',.47)
    g.finish()

def banner(key):
    g=Graph(key,two=True)
    args=dict(U=g.get('TextureCoordinate'),P=g.get('WorldPosition'),Hue=g.color(tones[key]))
    args.update(binds(g,'fine_grained_wood','Weft'))
    args.update(binds(g,'mud_forest','Stain'))
    common="""
float2 c=saturate(U);
float2 weave=float2(c.x*2.1,c.y*.85);
float2 dist=min(c,1.-c);
float edge=min(dist.x*2.,dist.y);
float weather=Texture2DSample(Stain,StainSampler,.0056*(P.xy+P.z*float2(.32,.76))).r;
float thread=Texture2DSample(Weft,WeftSampler,weave).r;
float dyed=smoothstep(.012,.089,thread);
float fade=smoothstep(.024,.19,weather+.111*dyed);
"""
    g.result('BASE_COLOR',3,common+"""
float2 repeat=frac(c*float2(13.,4.))-.5;
float cloud=abs(abs(repeat.x)+abs(repeat.y)-.33);
float mask=1.-smoothstep(.032,.057,cloud);
float visible=saturate(1.-length(fwidth(c))*16.);
float border=1.-smoothstep(.005,.012,abs(edge-.053));
float fine=1.-smoothstep(.003,.007,abs(edge-.08));
float3 gold=lerp(Hue,float3(.35,.181,.067),.71)*(.57+.71*dyed);
float3 pigment=Hue*(.366+.513*dyed+.152*mask*visible);
pigment=lerp(pigment,gold,(border+.5*fine)*(.3+.69*visible));
float run=smoothstep(.57,.99,c.y);
return (pigment+.012*fade)*(.76+.32*fade-.37*run*fade);
""",'Madder and resist print',**args)
    g.result('NORMAL',3,common+"""
float2 n=Texture2DSample(WeftN,WeftNSampler,weave).rg*2.-1.;
return normalize(float3(.561*n,1.));
""",'Ramie slub',**args)
    g.result('ROUGHNESS',1,common+"""return .247+fade*.221+.043*dyed;""",'Drained hem',**args)
    g.result('WORLD_POSITION_OFFSET',3,"""
float wt=pow(saturate(U.y),1.71);
float g=sin(Clock*1.51-P.x*.029+P.y*.008);
float v=sin(Clock*4.2-P.z*.051+P.x*.032+P.y*.018);
return float3(2.18*g+1.41*v,3.61*g+.73*v,.677*g*v)*wt;
""",'Wind from the ford',U=g.get('TextureCoordinate'),P=g.get('WorldPosition'),Clock=g.get('Time'))
    g.output('SPECULAR',.32)
    g.finish()

def all_rain():
    for key in ('Madder','Woad','Hemp'):banner(key)
    paving()
    for key in glow:lamps(key)
    for key in ('Timber','Charred','Vermilion','Cinnabar','Oak','Bamboo','Straw','Bark','Deck'):planks(key)
    for key in ('Tile','Glaze','Grey'):slate(key)
    for key in ('Stone','Brick'):brickwork(key)
