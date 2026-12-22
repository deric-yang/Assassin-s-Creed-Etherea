"""Regenerate only the effects that depend on the two cover atlases."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import rain_cover
from particle_lib import fx

def prepare():
    rain_cover.prepare()
    rain_cover.prepare(True)
    shelter='''// Projection is constant along a falling trajectory. See Tools/shelter.py.
    float2 coord=(p.xy+p.z*float2(.045,-.019)+float2(96.,128.))/256.;
    float roof=Texture2DSampleLevel(RainCover,RainCoverSampler,saturate(coord),0).r*32.-4.;
    float2 large=(p.xy+p.z*float2(.045,-.019)+float2(256.,256.))/512.;
    float high=Texture2DSampleLevel(HighCover,HighCoverSampler,saturate(large),0).r*72.-4.;
    bool deep=(p.x< -69. || p.x>156. || abs(p.y)>94. || p.z>26.);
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

if __name__=='__main__':
    prepare()
