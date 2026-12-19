"""Three moving layers in the basins under the paired paper fish.
Particle positions are in metres. Shader offsets are world centimetres.
"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from particle_lib import fx

tint="""
float t=Clock*3.27+p.z*17.27;
float height=saturate((4.8-p.z)*.26);
float3 pale=lerp(float3(.533,.536,.393),float3(.392,.47,.527),height);
return pale*(.646+.259*sin(1.359*t+.36*cos(t))+.091*cos(t*3.5));
"""
fade="""
float rangeMask=smoothstep(.084,.42,dist)*(1.-smoothstep(16.,48.,dist));
"""
fx('LadleGlass',None,fade+"""
float f=56.*sqrt(max(.001,4.59-p.z))-Clock*31.;
float b=cos(4.63*p.y+47.*p.x+f*2.76);
return (.32+.137*cos(f+.382*b)+.097*b)*rangeMask;
""",tint)

spill="""
float dir=floor(index/80.)-1.;
float speedY=dir*1.208;
float speedZ=abs(dir)<.5?-.31:-.269;
float span=(speedZ+sqrt(speedZ*speedZ+19.62*.954))/9.81;
float u=frac(.184+randomA+Clock*(1.+.051*randomB)/span);
float t=u*span;
"""
fx('LadleDrop',spill+"""
return 100.*float3((randomB-.5)*.127*t,t*(speedY+(randomA-.5)*.142),t*(speedZ-4.905*t));
""",spill+fade+"""
float a=(1.-smoothstep(.09,1.,abs(uv.x)))*(1.-smoothstep(.43,1.,abs(uv.y)));
return a*rangeMask*smoothstep(.0,.035,u)*(1.-smoothstep(.912,1.,u))*(.69+.18*randomA);
""",tint+"")

scatter="""
float a=6.2831853*randomA;
float speed=.19+.683*randomB;
float z=.671+1.074*frac(phase*77.991);
float u=frac(phase+Clock*4.905/z);
float t=u*z/4.905;
"""
fx('LadleBead',scatter+"""
return float3(cos(a)*speed*.73,sin(a)*speed,z-4.905*t)*t*100.;
""",scatter+fade+"""
return (1.-smoothstep(.11,1.,length(uv)))*(1.-smoothstep(.58,.94,u))*.83*rangeMask;
""",(.549,.629,.684))
