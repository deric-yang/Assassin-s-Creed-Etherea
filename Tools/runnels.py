"""Carry the same age through bead release, contact, expanding surface and paired spray."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from particle_lib import fx
from surface_lib import u

life="""
float idx=fmod(index,128.);
float H=max(.61,floor(St.y)*.05);
float s=(idx+.5)/256.;
float t0=s*2.;
float alpha=frac(s*149.193);
float beta=frac(s*318.537);
float rate=sqrt(4.905/H)*(.956+.097*alpha);
float age=frac(t0+Clock*rate);
float elapsed=age/rate;
float side=floor(index/128.);
float y=(frac(St.y)-.5)/.375;
"""
vis="""
float2 st=float2(uv.x,y);
float visible=(.84+.16*beta)*(1.-smoothstep(7.78,23.3,dist))*smoothstep(.21,.672,dist);
"""
fx('Runnel',life+"""
return float3(2.+12.2*alpha,-4.+5.2*beta,-H*100.)*(age*age-t0*t0);
""",life+vis+"""
float head=1.-smoothstep(.06,.914,abs(st.x)*(1.11+.447*(1.-st.y)));
float bead=1.-smoothstep(.221,.916,length(float2(st.x,(st.y-.576)*3.776)));
float fil=smoothstep(-.981,.457,st.y)*(1.-smoothstep(.58,.91,st.y));
return visible*(.452+.417*alpha)*max(bead,fil*head)*smoothstep(.0,.083,age)*(1.-smoothstep(.99,1.,age));
""",(1.923,2.148,2.396))
fx('Beading','',life+vis+"""
float r=length(st);
float t=elapsed/(.228+.12*beta);
float ring=abs(r-.899*sqrt(t));
float foam=1.-smoothstep(.018,.169,ring);
float trailing=1.-smoothstep(.013,.103,abs(r-.589*sqrt(t)));
float tear=.691+.309*sin(atan2(st.y,st.x+.0001)*4.+t+alpha*77.);
return (foam+trailing*.634)*(.204+.123*beta)*tear*visible*(1.-smoothstep(.011,1.,t))*smoothstep(0.,.019,t);
""",(.82,1.05,1.19))
fx('Crown',life+"""
float duration=.179+beta*.095-side*.039;
float t=saturate(elapsed/duration);
float a=alpha*6.28318+side*2.726;
return float3(9.21*t*cos(a),9.21*t*sin(a),490.5*duration*duration*t*(1.-t));
""",life+vis+"""
float duration=.179+beta*.095-side*.039;
float t=saturate(elapsed/duration);
float spot=1.-smoothstep(.161,.939,length(st));
return visible*spot*(.416+.183*alpha)*smoothstep(0.,.041,t)*(1.-smoothstep(.16,.991,t));
""",(1.368,1.67,1.793))
u.EditorLoadingAndSavingUtils.save_dirty_packages(True,True)
u.log('BIAN gravity, rings and crown splashes')
