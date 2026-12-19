"""Hydraulic particle layers. Orbit is measured in 15-degree vane spacings.
The rotating edges carry water up from the race, with speeds in m/s.
"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from particle_lib import fx
from surface_lib import u

fall="""
float a=-.87266+.487*phase;
float omega=.414*max(Flow,.054);
float turns=frac(Orbit-a*3.8197186-.279+randomB*.042);
float elapsed=turns*.261799/omega;
float vz=omega*2.363*cos(a);
float vy=-omega*2.363*sin(a);
float h=1.91+2.364*sin(a);
float duration=(vz+sqrt(vz*vz+19.62*h))/9.81;
float t=min(elapsed,duration);
"""
drop="""
float maskRange=smoothstep(.07,.49,dist)*(1.-smoothstep(13.72,34.18,dist));
float edge=1.-smoothstep(.037,.91,abs(uv.x));
float rim=1.-smoothstep(.451,1.,abs(uv.y));
"""
fx('WheelDrip',fall+"""
return float3((randomB-.5)*.32*t,vy*t,t*(vz-4.905*t))*100.;
""",fall+drop+"""
return maskRange*edge*rim*smoothstep(0.,.043,elapsed)*(1.-smoothstep(.743,1.,t/duration))*(.429+.318*Flow);
""",(.34,.461,.561))

burst="""
float signY=index>=128.?1.:-1.;
float omega=.414*max(Flow,.054);
float turn=frac(Orbit+signY*.431-.277-randomA*.324);
float duration=(.221+randomB*.372)*sqrt(Flow);
float age=saturate(turn*.261799/(omega*duration));
float flight=age*duration;
"""
fx('WheelSpray',burst+"""
float a=randomA*6.2831853;
return 100.*flight*float3(.938*cos(a),.387+signY*.366+.483*sin(a),4.905*duration*(1.-age));
""",burst+drop+"""
float bead=1.-smoothstep(.117,.925,length(uv));
return maskRange*bead*smoothstep(.0,.104,age)*(1.-smoothstep(.541,.997,age))*(.208+.619*Flow);
""",(.491,.607,.68))

fx('WheelFrill',burst+"""
return float3(12.*(randomA-.5)*age,51.*flight*Flow,1.1*sin(Clock*6.+randomB*12.));
""",burst+drop+"""
float r=length(uv);
float2 q=uv*float2(1.3,1.)+float2(.04,age*.327);
float2 skew=q+float2(.106*sin(7.78*q.y+randomB*5.933),.166*cos(q.x*4.884+age*.38));
float2 plane=skew*3.971;
float2 xy=floor(plane);
float2 local=frac(plane)-.5;
float2 jitter=frac(sin(float2(dot(xy,float2(127.1,311.7)),dot(xy,float2(269.5,183.3)))+randomA*2.)*937.157);
float2 tuft=local-(jitter-.5)*.348;
float d=length(tuft);
float shape=abs(d-.277*.5*(jitter.y+1.));
float bubble=1.-smoothstep(.022,.182,shape);
float front=length(skew)-(.18+.614*sqrt(age));
float belt=1.-smoothstep(.037,.417,abs(front));
float fleck=saturate(.236+.381*bubble+.58*jitter.x);
float mist=1.-smoothstep(.36,.951,r);
return maskRange*(.264+.736*bubble)*belt*mist*fleck*smoothstep(.0,.037,age)*(1.-smoothstep(.472,.997,age))*(.123+.331*Flow);
""",(.228,.309,.337))

mist="""
float stage=frac((.364+randomA*.211)*Clock+phase);
"""
fx('WheelBreath',mist+"""
return float3(15.*sin(2.3*Clock+phase),41.*stage,69.*stage*Flow);
""",mist+drop+"""
float wisps=length(uv*(1.+.093*sin(uv.yx*8.+randomB*4.+Clock)));
return maskRange*(1.-smoothstep(.114,.964,wisps))*sin(stage*3.14159)*(.012+.055*Flow);
""",(.373,.542,.603))
u.EditorLoadingAndSavingUtils.save_dirty_packages(True,True)
u.log('BIAN turning race effects')
