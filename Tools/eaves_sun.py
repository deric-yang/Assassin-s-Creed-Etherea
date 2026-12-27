"""Night Heron. Shade the hair separately from the hood, add healed wounds.
The two small pigment layers are switched at the polished bronze stall."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))

def raven(g,bind,source,zone):
    return g.custom(1,r"""
// The crown is almost colourless in the original atlas and would otherwise
// pick up metallic wear from the collar, even with a dark diffuse value.
float2 q=Chart*256.+float2(162.,180.);
float edge=abs(q.x-153.);
float light=dot(Swatch.rgb,float3(.29,.58,.13));
float neutral=1.-smoothstep(.066,.146,Swatch.r-Swatch.b);
float side=smoothstep(53.,65.,edge)*neutral;
float top=1.-smoothstep(133.,158.,q.y);
float part=1.-smoothstep(141.,159.,q.y-.48*min(edge,40.));
float high=smoothstep(157.,163.,P.z)*(1.-smoothstep(180.9,182.4,P.z));
float within=(1.-smoothstep(7.34,9.6,abs(P.x)))*smoothstep(2.1,5.4,P.y);
// The forelock is part of the sculpt. Its outer sweep shares UV2 with
// the eye on the face behind it. Use its forward depth as well as its
// silhouette so that the lid, gaze and eye paint can never light the hair.
float t=(q.y-220.);
float ridge=6.91-.023*clamp(t,-28.,33.);
float forward=smoothstep(ridge-.27,ridge+.061,P.y);
float edgeX=q.x<153.?44.27+min(5.,.012*t*t*.317)+.322*sin(.227*t):50.78-.177*sin(.274*t);
float darkEdge=smoothstep(edgeX-.82,edgeX+.81,edge);
float front=forward*darkEdge*smoothstep(173.,194.,q.y)*(1.-smoothstep(249.,274.,q.y));
float nativeMask=max(top,max(side,part*neutral))*smoothstep(.008,.036,light);
return high*within*max(front,nativeMask);
""",'Black hair, separate from the hood',P=bind,Swatch=source,Chart=g.make('TextureCoordinate',coordinate_index=2))

def wayfarer(g, zone, bind, eye, coord=None):
    if coord is None:coord=g.make('TextureCoordinate',coordinate_index=2)
    choice=g.make('ScalarParameter',parameter_name='Pigment',default_value=0.,
                  use_custom_primitive_data=True,primitive_data_index=9)
    return g.custom(4,r"""
float3 C=Eyes.rgb;
// Keep the skin and cornea masks separate. Black bangs pass across the
// temples, but an iris and the cool side of the sclera can be just as grey.
float2 p=FaceCoord*256.+float2(162.,180.);
float face=saturate(-Zone.x);
float side=p.x<153.?-1.:1.;
float2 e=float2((p.x-152.75)*side-36.25,p.y-222.);
float orbital=face*(1.-smoothstep(16.4,20.6,abs(e.x)))*(1.-smoothstep(8.,13.,abs(e.y)));
float sun=1.-smoothstep(.036,.53,Eyes.w);
float l=dot(C,float3(.29,.58,.13));
float hairWindow=smoothstep(151.,159.,Pos.z)*(1.-smoothstep(180.,182.,Pos.z))
    *smoothstep(.45,4.16,Pos.y)*(1.-smoothstep(7.9,11.,abs(Pos.x)));
float strand=hairWindow*(1.-smoothstep(.039,.146,C.r-C.b))*smoothstep(.018,.086,l);
float lock=hairWindow*smoothstep(3.9,5.58,abs(Pos.x-.13))*(1.-smoothstep(.059,.19,C.r-C.b));
strand=max(lock,strand)*(1.-max(orbital,Eyes.w));
float3 hair=C*float3(.013,.016,.019)+float3(.0016,.002,.0024);
C=lerp(C,hair,strand);
float blink=saturate(1.-sun);
// The glaze responds to the warm arcade only through reflected light.
// Slightly occlude the sclera under the upper lid and at the corners.
float corner=smoothstep(4.7,14.4,abs(e.x));
float lidShade=1.-smoothstep(-3.1,1.2,e.y+.102*e.x);
float3 clearTint=float3(.964,.935,.892)*(1.-.181*corner-.139*lidShade);
float3 glint=float3(1.13,1.12,1.09);
C*=lerp(float3(1.,1.,1.),lerp(clearTint,glint,smoothstep(.197,.33,l)),blink);
float2 span=fwidth(p);
float pixel=max(.012,max(span.x,span.y));
float nearby=1.-smoothstep(.71,2.12,pixel);
float2 chart=p*.0031+float2(.064,.341);
float2 grainUV=p*.00961+float2(.323,.223);
float4 low=Texture2DSample(Patina,PatinaSampler,chart);
float4 hi=Texture2DSample(Patina,PatinaSampler,grainUV);
if(face<.005) return float4(C,0.);
float skin=saturate(face*sun*(1.-strand));
float mottled=.61*(low.r-.47)+.39*(low.g-.43);
float oil=smoothstep(.52,.86,low.a*.54+hi.r*.2+low.g*.26);
float2 uv=floor(p*1.93);
float pore=frac(52.982*frac(dot(uv,float2(.06711,.00583715))));
float2 tile=floor(p*.862);
float dust=frac(52.982*frac(dot(tile,float2(.06711056,.00583715))));
float fleck=smoothstep(.931,.994,dust)*smoothstep(18.,47.,abs(p.x-154.));
float tint=sin(p.x*.109+sin(p.y*.128))*.279+.113*cos(p.y*.352+p.x*.248);
float temple=smoothstep(12.,21.,e.x)*(1.-smoothstep(27.,42.,e.x));
float jaw=saturate(.8*smoothstep(272.,316.,p.y+.63*abs(p.x-153.))+
    (1.-smoothstep(5.,13.,abs(p.y-292.)))*(1.-smoothstep(15.,45.,abs(p.x-153.))));
float beard=jaw*smoothstep(.63,.89,pore);
float warm=smoothstep(198.,245.,p.y);
float relief=(hi.g-.5)*.0063+(pore-.5)*.0041*nearby-.008*beard;
float3 bronze=C*float3(.296,.201,.154);
bronze*=float3(.94,.90,.894)+mottled*float3(.26,.30,.378)+.115*(hi.r-.44)+.071*tint;
bronze*=1.+(.14*(pore-.5)-.264*fleck)*nearby;
bronze*=lerp(float3(.978,.946,.926),float3(1.086,.949,.898),warm);
bronze*=1.-jaw*.246-.42*beard;
bronze*=1.-.14*oil;
// Short, offset forehead creases. The paired lines above the inner brow
// break up near the bridge. They do not continue over the nose or lids.
float hx=p.x-152.75;
float skew=.37*side+.71*sin(.139*p.x)+.228*sin(.341*p.x);
float arch=p.y-.0042*hx*hx-skew;
float fade=1.-smoothstep(21.,46.,abs(hx-2.1));
float wave=sin(.179*p.x+.42);
float etch=min(abs(arch-182.63+.79*wave),abs(arch-190.18+.25*sin(.41*p.x)));
float broad=(1.-smoothstep(.07,.89,etch))*fade*(.41+.48*low.g);
broad+=.53*(1.-smoothstep(.09,.81,abs(arch-176.8-.91*wave)))*(1.-smoothstep(9.,26.,abs(hx+3.7)));
float bridge=abs(abs(hx+.78)-3.9+.567*side+.2*(p.y-205.)+sin(p.y*.387+side*1.15)*.56);
float worry=(1.-smoothstep(.15,1.283,bridge))*smoothstep(187.,196.,p.y)*(1.-smoothstep(205.,215.,p.y));
float crease=.65*broad+.416*worry*(.87-.21*side);
float outer=e.x-15.8;
float bow=e.y+1.08-.38*side+.227*sin(e.x*.758);
float crimp=min(abs(bow-.174*outer),abs(bow+.316*outer+.38));
crimp=min(crimp,abs(bow-1.32-.52*outer));
crease+=.66*temple*(1.-smoothstep(.13,.836,crimp));
float dist=abs(e.x*.068);
float tired=e.y+.112*e.x+.0153*e.x*e.x+.27*cos(.54*e.x);
float bag=smoothstep(5.,7.9,tired)*(1.-smoothstep(9.,14.2,tired))*(1.-smoothstep(.81,1.43,dist));
float trough=(1.-smoothstep(.17,1.19,abs(tired-11.4-skew*.56)))*(1.-smoothstep(.72,1.39,dist));
crease+=.39*trough;
bronze*=lerp(float3(1.,1.,1.),float3(.78,.762,.816),bag);
bronze*=1.-(.17+.16*nearby)*crease;
relief+=.009*bag-.022*crease;
// A few fine hairs that break up the upper brow and point towards the temples.
float curve=207.68-.388*e.x+.0021*e.x*e.x-.961*side;
float outerWing=p.y-curve;
float filament=.213*(sin(e.x*2.533+outerWing*3.43)+.41*sin(.964*e.x+outerWing*1.08));
float brushed=smoothstep(-22.,-13.9,e.x)*(1.-smoothstep(4.7,17.32,e.x))
                    *(1.-smoothstep(1.9,6.43,abs(outerWing+.331))) * nearby;
bronze*=1.-brushed*(.28+.74*filament);
bronze+=float3(.009,.006,.005)*brushed*smoothstep(.11,.26,filament);
relief+=.011*brushed*filament;
float2 hollow=float2((e.x+2.64)*.069,(e.y-12.-e.x*.117)*.207);
float vein=1.-smoothstep(.147,1.,length(hollow));
bronze*=1.-float3(.086,.165,.108)*vein;
// A healed cut with an uneven rim, and a narrow break in the outer brow.
float z=p.y-219.;
float x=p.x-(192.-.518*z+.54*sin(z*.27)+.71*sin(z*.126));
float longCut=smoothstep(182.,193.,p.y)*(1.-smoothstep(244.,258.,p.y));
longCut*=.19+.81*smoothstep(6.5,10.8,abs(p.y-222.));
float thickness=.78+.48*low.r+.125*cos(p.y*.382);
float cut=(1.-smoothstep(.33,1.53,abs(x)/thickness))*longCut;
float ridge=(1.-smoothstep(.18,.97,abs(x-1.23*thickness)))*longCut;
float seam=(1.-smoothstep(.08,.42,abs(x+.31)))*longCut;
float slit=smoothstep(197.,202.,p.y)*(1.-smoothstep(210.,214.,p.y))*cut;
bronze=lerp(bronze,bronze*float3(.681,.411,.345),cut);
bronze+=float3(.047,.023,.014)*ridge+float3(.076,.037,.019)*slit;
bronze*=1.-.31*seam;
relief+=.021*ridge-.014*cut-.012*seam;
// Dark stubble, a faded scar and a slightly broken brow do not touch the paint.
// Two deliberately small decorations. A cinnabar plum or an indigo eye stroke.
if(Pigment>.5 && Pigment<1.5){
    float2 k=p-float2(154.,173.);
    float petals=5.4+1.42*cos(5.*atan2(k.y,k.x));
    float dotMark=1.-smoothstep(petals-.57,petals+.21,length(k));
    bronze=lerp(bronze,float3(.389,.005,.002),dotMark);
    bronze+=float3(.32,.143,.028)*(1.-smoothstep(.39,1.19,length(k)));
} else if(Pigment>1.5){
    float2 k=float2(abs(p.x-153.),p.y-220.);
    float e=abs(k.y-1.+.437*(k.x-48.)+.012*pow(abs(k.x-46.),2.));
    float liner=smoothstep(36.,46.,k.x)*(1.-smoothstep(60.,70.,k.x))*(1.-smoothstep(1.8,4.48,e));
    liner=max(liner,(1.-smoothstep(.99,2.77,abs(k.y-15.+.18*(k.x-35.))))*
                    smoothstep(23.,34.,k.x)*(1.-smoothstep(41.,51.,k.x)));
    bronze=lerp(bronze,float3(.004,.009,.023),liner);
}
return float4(lerp(C,bronze,skin),relief*skin*nearby);
""",'Old wound, beard and kohl',FaceCoord=coord,Zone=zone,Pos=bind,Eyes=eye,Pigment=choice,
        Patina=g.tex('/Game/River/People/NightHeron/T_Scour','MASKS'))

def covering():
    # This material can be read in both the face camera and the mirror.
    # UV0 is bound to fabric nodes, so folds carry the weave and stitches.
    from surface_lib import Graph
    g=Graph('Crossgrain',two=True,fx=True)
    uv=g.get('TextureCoordinate')
    tex=g.tex('/Game/River/People/NightHeron/T_Scour','MASKS')
    field=g.custom(4,r"""
float2 q=U*float2(23.24,12.33);
float4 grit=Texture2DSample(Pattern,PatternSampler,q*.187);
float4 wash=Texture2DSample(Pattern,PatternSampler,q*.043+float2(.317,.05));
float y=q.y+.043*(grit.g-.5);
float roll=min(y,12.33-y);
float d=roll-.431;
float2 pick=q*float2(9.3,8.2);
float show=1.-smoothstep(.34,1.31,length(fwidth(pick)));
float nap=cos(pick.x*6.283)*cos(pick.y*6.283)*show;
float braid=1.-smoothstep(.012,.148,abs(d));
float lead=q.x*1.938+(.15+.12*wash.a)*q.y;
float stalk=length(float2((frac(lead)-.5)*.162,d));
float stitch=(1.-smoothstep(.031,.061,stalk))*(.673+.327*sin(lead*3.142));
float hole=(1.-smoothstep(.015,.077,length(float2((frac(lead+.5)-.5)*.36,d))));
float pressed=1.-smoothstep(.041,.153,abs(roll-.151));
float edging=(1.-smoothstep(.119,.217,roll));
float grain=.64+.39*grit.r+.275*grit.a+.274*wash.g+.12*nap;
float fade=smoothstep(.378,.894,.71*wash.b+.243*grit.g+.27*pressed);
float3 base=lerp(float3(.009,.014,.023),float3(.044,.046,.057),fade);
float3 lint=lerp(base,base*1.896,edging);
lint*=grain*(1.-.389*braid-.39*hole);
lint=lerp(lint,float3(.187,.119,.049)*grain,stitch*(.401+.391*grit.a));
return float4(lint,clamp(.731+.183*grit.g-.23*stitch-.069*nap,.54,.964));
""",'Indigo flax, turned edge and hand-sewn ochre thread',U=uv,Pattern=tex)
    g.result('BASE_COLOR',3,'return Surface.rgb;','Weathered cloth',Surface=field)
    g.result('ROUGHNESS',1,'return Surface.a;','Dry nap',Surface=field)
    g.output('SPECULAR',.297)
    g.result('NORMAL',3,r"""
float2 q=U*float2(23.24,12.33);
float2 pick=q*float2(9.3,8.2);
float f=1.-smoothstep(.33,.883,length(fwidth(pick)));
float2 warp=sin(pick*6.283)*.153*f;
float2 chafe=Texture2DSample(Pattern,PatternSampler,q*.31).rg-.5;
float dy=min(q.y,12.33-q.y);
float p=(dy-.178)*13.;
float edge=.34*sin(p)*exp(-p*p*.276);
float gather=sin(13.*q.y+q.x*.971+sin(.629*q.x)*2.)*.051;
return normalize(float3(warp+.169*chafe+float2(0.,gather+edge*sign(6.165-q.y)),1.));
""",'Loom relief and rolled edge',U=uv,Pattern=tex)
    g.finish()


if __name__=='__main__':
    import heron_import,json,unreal as u
    if '-Complexion' in u.SystemLibrary.get_command_line():
        path=Path(__file__).resolve().parents[1]/'Design/HeronEyes.json'
        heron_import.doublet(json.loads(path.read_text(encoding='utf8')),installed=True)
    else:
        heron_import.doublet(json.loads((heron_import.SOURCE/'body.json').read_text()))
        covering()
    u.EditorLoadingAndSavingUtils.save_dirty_packages(True,True)
