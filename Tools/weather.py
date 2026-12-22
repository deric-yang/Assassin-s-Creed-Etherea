"""Wet weather. Vertex-offset rain sheets, ground rings, lit sparks and drifting steam."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from surface_lib import *
import rain_cover
rain_cover.prepare()
rain_cover.prepare(True)
from particle_lib import fx
from afterdrop import make as paired_contacts
paired_contacts()
shelter='''// Projection is constant along a falling trajectory. See Tools/shelter.py.
float2 coord=(p.xy+p.z*float2(.045,-.019)+float2(96.,128.))/256.;
float roof=Texture2DSampleLevel(RainCover,RainCoverSampler,saturate(coord),0).r*32.-4.;
float2 large=(p.xy+p.z*float2(.045,-.019)+float2(192.,160.))/352.;
float high=Texture2DSampleLevel(HighCover,HighCoverSampler,saturate(large),0).r*72.-4.;
bool deep=(p.x< -69. || p.y< -94. || p.z>26.);
if((all(large>=0.) && all(large<=1.) && deep && p.z<high-.087) ||
   (all(coord>=0.) && all(coord<=1.) && p.z<roof-.026) || p.z< -1.87)return 0.;
if(p.z<38.012)
{
  float2 axis=p.xy+(p.z-38.012)*float2(.045,-.019);
  float2 a=abs(axis-float2(-37.11,-121.73));
  float2 b=abs(axis-float2(104.653,103.783));
  float2 c=abs(axis-float2(-153.36,-8.966));
  if((max(a.x,a.y)<7.93 && a.x+a.y<11.215) ||
     (max(b.x,b.y)<7.93 && b.x+b.y<11.215) ||
     (max(c.x,c.y)<7.93 && c.x+c.y<11.215))return 0.;
}
'''
fx('Rain','''float age=frac(phase+Clock*(.478+.163*randomA)*(8./9.));
return float3(121.5,-51.3,-2700.)*(age-phase);''',shelter+'''
float w=saturate(dist*.06);
float streak=1.-smoothstep(.037,.672+w*.251,abs(uv.x)*(.98-.125*uv.y));
float tail=smoothstep(.01,.513,uv.y*.5+.5)*(1.-smoothstep(.771,.993,uv.y*.5+.5));
float tip=smoothstep(.013,.497,uv.y)*(1.-smoothstep(.508,.912,uv.y));
float sparkle=.72+.28*tip+.146*sin(p.z*4.81+randomB*36.19);
float layer=1.-smoothstep(4.7,12.4,dist);
float alpha=(.122+.224*randomB)*(.924+.371*layer);
return alpha*sparkle*streak*tail*smoothstep(.913,2.17,dist)*(1.-smoothstep(9.2,17.4,dist));
''','''float v=sin(p.x*.89-p.z*.66)+sin(p.y*.86+p.z*.15);
float glow=smoothstep(.72,1.95,v);
return lerp(float3(.823,1.017,1.099),float3(1.176,.942,.713),glow);''')
fx('Foam','',shelter+'''
float a=frac(phase+Clock*(.841+randomA*.633));
float rad=length(uv);
float wave=1.-smoothstep(.035,.137,abs(rad-a*.911));
float dither=1.-smoothstep(.017,.115,abs(rad-.604*a));
float flecks=step(.71,sin(uv.x*24.81+randomA*37.+uv.y*6.724));
return min(1.,(p.z< -1.4?.623:.472)*(wave*(.66+.45*flecks)+dither*.53)*smoothstep(.019,.112,a)*(1.-a)*(1.-smoothstep(7.,24.,dist)));
''',(.459,.646,.786))
fx('Mist','''float a=frac(phase+Clock*(.395+.17*randomA));
return float3((a-phase)*39.+11.*sin(a*8+randomB*19.),(phase-a)*12.+12.*cos(a*5+randomA*37.),(a-phase)*172.);''','''
float a=frac(phase+Clock*(.395+.17*randomA));
float x=uv.x+.23*sin(4.7*uv.y+a*6.1+phase*7.7);
float shape=length(float2(x,uv.y));
float detail=.641+.207*sin(7.31*x+uv.y*5.+phase*9.)+.134*cos(13.*uv.y-x*3.);
return .209*detail*(1-smoothstep(.011,.936,shape))*smoothstep(.02,.37,a)*(1-smoothstep(.469,.985,a))*(1-smoothstep(19.,46.,dist));
''',(.594,.696,.785))
fx('Ash','''float a=frac(phase+Clock*(.478+.372*randomA));
return float3((a-phase)*39.+17.*sin(a*8+randomB*19.),32.*sin(a*6+randomA*25.),(a-phase)*173.);''','''
float a=frac(phase+Clock*(.478+.372*randomA));
return .7*(1.-smoothstep(.21,.98,length(uv)))*(1.-a)*smoothstep(0.,.09,a)*(1-smoothstep(9.,23.,dist))*(.83+.17*sin(Clock*31+phase*14));
''',(4.65,1.25,.213),True)
u.log('BIAN rain, spatter, steam and cinders')

fall='''float band=floor(index/64.);
float H=band<1.?3.146:(band<2.?2.583:(band<3.?3.768:7.369));
float t0=(fmod(index,64.)+.5)/64.;
float rate=sqrt(4.905/H)*(.965+.09*randomA);
float a=frac(t0+Clock*rate);
'''
fx('Runoff',fall+'''
return float3(2.41+randomA*8.8,-3.1+randomB*3.,-H*100.)*(a*a-t0*t0);
''',fall+'''
float head=1.-smoothstep(.031,.86,abs(uv.x)*(.96+.42*(1-uv.y)));
float filament=smoothstep(-1.,.29,uv.y)*(1.-smoothstep(.61,1.,uv.y));
float bead=1.-smoothstep(.05,.98,length(float2(uv.x,(uv.y-.52)*3.36)));
return (.42+.176*randomA)*max(head*filament,bead)*smoothstep(.0,.069,a)*(1-smoothstep(.977,1.,a))*(1-smoothstep(6.89,18.32,dist));''',(.563,.772,.914))
fx('Spout','''float k=Clock*9.+phase*44.;
return float3(1.22*sin(k),.77*sin(k*.831),-3.23*sin(k*1.61))*St.y;
''','''float y=uv.y*.5+.5;
float width=.72+.19*sin(y*22.-Clock*12.33+phase*18.)-.28*y;
float edge=abs(uv.x+.116*sin(y*11.-Clock*7.2+phase*29.));
float bright=.6+.26*sin(Clock*18.3-y*35.+phase*29.)+.136*cos(Clock*21.1-y*22.);
float tear=1.-smoothstep(.21+randomB*.19,.91,y);
float film=1.-smoothstep(.056,width,edge);
return film*bright*tear*(.228+.214*randomA)*(1-smoothstep(6.9,17.4,dist));''',(.573,.768,.867))
curve='''float a=frac(phase+Clock*(2.291+randomB*1.396));
float t=.241+.126*randomB;
'''
fx('Pearl',curve+'''
float v=randomA*6.2831853;
return float3(20.1*a*cos(v),20.1*a*sin(v),490.5*t*t*a*(1.-a));
''',curve+'''
return (.298+.225*randomB)*(1.-smoothstep(.18,.956,length(uv)))*(1.-smoothstep(.23,.951,a))*(1.-smoothstep(4.81,13.6,dist));
''',(.846,.947,1.16))
flutter="""float a=frac(phase+Clock*(.106+.124*randomA));
float theta=a*23.4+45.3*randomB;
float flutter=sin(theta*.423);
float amp=sin(theta*1.773);
"""
folded=flutter+"""
float yaw=(randomA*15.8+theta*.331)+.341*sin(theta*.778);
float pitch=theta*(.341+randomB*.121)+.846*sin(theta*.812);
float roll=phase*18.36+theta*(.166+randomA*.161);
float3 hinge=float3(cos(yaw),sin(yaw),0.);
float3 upright=float3(-sin(yaw)*sin(pitch),cos(yaw)*sin(pitch),cos(pitch));
float3 normal=cross(hinge,upright);
"""
fx('Petition',folded+"""
float2 s=float2((frac(St.x)-.5)/.375,2.*St.y-1.);
float2 q=float2(dot(s,float2(cos(roll),sin(roll))),dot(s,float2(-sin(roll),cos(roll))));
float crease=.171*abs(s.x+.38*s.y)+.043*sin(3.82*s.y+theta)*s.x;
float3 sheet=(6.4+3.1*randomA)*(q.x*hinge+q.y*upright+crease*normal);
float3 drift=float3(54.*a+47.*flutter,-36.*a+38.*cos(.691*theta),-600.*(a-phase)+18.61*sin(theta));
return drift+sheet-float3(s.x*8.,0.,s.y*8.);
""",flutter+"""
float r=length(uv);
float grain=frac(sin(dot(uv+randomA,float2(54.82,141.55)))*4719.);
float edge=smoothstep(.791,.97,r);
float plume=smoothstep(.041,.176,a)*(1.-smoothstep(.758,.992,a));
return (.924-.24*edge*grain)*plume*(1.-smoothstep(9.2,23.,dist))*smoothstep(.162,.87,dist);
""",folded+"""
float r=length(uv);
float w=smoothstep(.016,.061,abs(r-.586));
float chop=abs(uv.x+.38*uv.y);
float fibre=.851+.123*sin(uv.y*79.+.24*cos(uv.x*24.));
float edge=.16+.615*abs(dot(normal,float3(.14,-.444,.869)));
float3 dye=lerp(float3(.314,.275,.211),float3(.781,.838,.856),.316+.607*randomB);
return dye*fibre*edge*(.52+.48*w)*(.79+.21*step(.018,chop));
""")
fx('Breeze',flutter+"""
float2 bend=float2(2.*frac(St.x)-1.,St.y-.5);
float3 q=float3(141.*a+47.*flutter,-49.*a+39.*cos(theta*.691),-457.*(a-phase)+15.7*sin(theta));
q+=float3(9.*cos(theta)*bend.y,6.3*amp*bend.y,10.2*bend.x*sin(theta)+9.*bend.y*cos(theta*1.224));
return q;""",flutter+"""
float leaf=abs(uv.y+.28*sin(uv.x*3.37))+abs(uv.x)*.977;
return (1.-smoothstep(.62,1.,leaf))*smoothstep(.03,.19,a)*(1.-smoothstep(.827,.991,a))*(1.-smoothstep(7.86,18.7,dist));
""","""float rim=smoothstep(.12,.781,abs(uv.y));
return lerp(float3(.069,.114,.042),float3(.342,.289,.072),randomB)*(.74+rim*.42);""")
haze='''float a=frac(phase+Clock*(.046+.031*randomB));
'''
fx('RiverVeil',haze+'''
return float3(211.*(a-phase),-583.*(a-phase),11.6*sin(Clock*.43+phase*39.));
''',haze+'''
float2 v=uv;
v.y+=.201*sin(v.x*7.39+19.*phase+Clock*.33)+.091*sin(v.x*15.49+Clock*.431);
float f=.61+.17*cos(v.x*17.02+v.y*4.+Clock*.311)+.182*cos(v.y*6.86-7.72*v.x);
float veil=(1.-smoothstep(.08,.979,length(v)))*(1.-smoothstep(.676,1.,abs(uv.y)));
float bank=smoothstep(-1.827,-1.43,p.z)*(1.-smoothstep(10.73,12.71,abs(p.x)));
float puff=.811+.118*sin(v.x*24.-v.y*7.+phase*36.+Clock*.45)+.088*cos(v.y*17.+v.x*16.411);
return .086*f*veil*puff*bank*smoothstep(.007,.36,a)*(1.-smoothstep(.77,.999,a))*smoothstep(3.,11.,dist)*(1.-smoothstep(51.,79.,dist));
''',(.384,.492,.538))
u.log('BIAN eave streams, pearls, petitions, willow litter and drifting river mist')
