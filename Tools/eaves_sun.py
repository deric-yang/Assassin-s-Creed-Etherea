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
float side=smoothstep(50.,64.,edge)*neutral;
float top=1.-smoothstep(133.,158.,q.y);
float part=1.-smoothstep(141.,159.,q.y-.48*min(edge,40.));
float high=smoothstep(157.,163.,P.z)*(1.-smoothstep(180.9,182.4,P.z));
float within=(1.-smoothstep(7.34,9.6,abs(P.x)))*smoothstep(2.1,5.4,P.y);
return high*within*max(top,max(side,part*neutral))*smoothstep(.008,.036,light);
""",'Black hair, separate from the hood',P=bind,Swatch=source,Chart=g.make('TextureCoordinate',coordinate_index=2))

def wayfarer(g, zone, bind, eye):
    coord=g.make('TextureCoordinate',coordinate_index=2)
    choice=g.make('ScalarParameter',parameter_name='Pigment',default_value=0.,
                  use_custom_primitive_data=True,primitive_data_index=8)
    return g.custom(3,r"""
float3 C=Eyes.rgb;
float2 p=FaceCoord*256.+float2(162.,180.);
float face=saturate(-Zone.x);
float sun=max(.0,1.-smoothstep(.081,.49,Eyes.w));
float l=dot(C,float3(.29,.58,.13));
float hairWindow=smoothstep(151.,159.,Pos.z)*(1.-smoothstep(180.,182.,Pos.z))
    *smoothstep(.45,4.16,Pos.y)*(1.-smoothstep(7.9,11.,abs(Pos.x)));
float strand=hairWindow*(1.-smoothstep(.039,.146,C.r-C.b))*smoothstep(.018,.086,l);
float lock=hairWindow*smoothstep(3.9,5.58,abs(Pos.x-.13))*(1.-smoothstep(.059,.19,C.r-C.b));
strand=max(lock,strand);
float3 hair=C*float3(.013,.016,.019)+float3(.0016,.002,.0024);
C=lerp(C,hair,strand);
if(face<.01) return C;
// Sunburnt cheeks, broken capillaries, pepper stubble along jaw and upper lip.
float2 uv=floor(p*2.5);
float pore=frac(52.982*frac(dot(uv,float2(.06711,.00583715))));
float beard=smoothstep(272.,316.,p.y+.63*abs(p.x-153.));
float lip=1.-smoothstep(6.,13.,abs(p.y-292.));
float jaw=saturate(beard*.82+lip*(1.-smoothstep(15.,45.,abs(p.x-153.))));
float2 tile=floor(p*.967);
float dust=frac(52.982*frac(dot(tile,float2(.06711056,.00583715))));
float warmth=sin(p.x*.091+sin(p.y*.105))*.279+.113*cos(p.y*.374+p.x*.261);
float exposure=smoothstep(152.,186.,p.y)*(1.-smoothstep(203.,232.,p.y));
float arch=p.y-.0032*(p.x-151.)*(p.x-151.)-.531*sin(.139*p.x)-.174*sin(.34*p.x);
float age=min(abs(arch-183.42),abs(arch-190.15));
float crow=1.-smoothstep(.51,1.29,age);
float lateral=1.-smoothstep(17.,42.,abs(p.x-154.));
float freckles=smoothstep(.928,.992,dust)*smoothstep(19.,39.,abs(p.x-154.));
float sunspots=.189*freckles*(.69+.31*warmth);
float3 bronze=C*float3(.379,.276,.218)*(.902+.19*pore);
bronze*=1.-sunspots-.13*crow*lateral*exposure+.064*warmth;
bronze*=lerp(float3(.98,.968,.951),float3(1.12,.972,.924),smoothstep(201.,263.,p.y));
bronze*=1.-jaw*(.31+.46*smoothstep(.69,.91,pore));
float temple=min(abs(p.x-116.),abs(p.x-189.));
float furrow=smoothstep(13.,18.,temple)*(1.-smoothstep(31.,45.,temple))*
    (1.-smoothstep(3.,19.,abs(p.y-231.)));
float fold=pow(abs(cos(p.y*.55+abs(p.x-153.)*.151)),14.);
bronze*=1.-.258*furrow*fold;
// A healed diagonal cut, interrupted at the brow. Its raised rim is lighter.
float z=p.y-219.;
float x=p.x-(192.-.518*z+.54*sin(z*.27)+.71*sin(z*.126));
float longCut=smoothstep(182.,193.,p.y)*(1.-smoothstep(244.,258.,p.y));
longCut*=.23+.77*smoothstep(6.5,10.8,abs(p.y-222.));
float cut=(1.-smoothstep(.5,1.66,abs(x)))*longCut;
float ridge=(1.-smoothstep(.12,.91,abs(x-1.54)))*longCut;
bronze=lerp(bronze,bronze*float3(.47,.31,.26),cut);
bronze+=float3(.078,.041,.031)*ridge;
// Two deliberately small decorations. A cinnabar plum or an indigo eye stroke.
if(Pigment>.5 && Pigment<1.5){
    float2 k=p-float2(154.,173.);
    float petals=5.4+1.42*cos(5.*atan2(k.y,k.x));
    float dotMark=1.-smoothstep(petals-.57,petals+.21,length(k));
    bronze=lerp(bronze,float3(.49,.012,.004),dotMark);
    bronze+=float3(.32,.143,.028)*(1.-smoothstep(.39,1.19,length(k)));
} else if(Pigment>1.5){
    float2 k=float2(abs(p.x-153.),p.y-220.);
    float e=abs(k.y-1.+.437*(k.x-48.)+.012*pow(abs(k.x-46.),2.));
    float liner=smoothstep(36.,46.,k.x)*(1.-smoothstep(60.,70.,k.x))*(1.-smoothstep(1.8,4.48,e));
    liner=max(liner,(1.-smoothstep(.99,2.77,abs(k.y-15.+.18*(k.x-35.))))*
                    smoothstep(23.,34.,k.x)*(1.-smoothstep(41.,51.,k.x)));
    bronze=lerp(bronze,float3(.004,.009,.023),liner);
}
return lerp(C,bronze,sun*face*(1.-strand));
""",'Old wound, beard and kohl',FaceCoord=coord,Zone=zone,Pos=bind,Eyes=eye,Pigment=choice)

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
    heron_import.doublet(json.loads((heron_import.SOURCE/'body.json').read_text()))
    covering()
    u.EditorLoadingAndSavingUtils.save_dirty_packages(True,True)
