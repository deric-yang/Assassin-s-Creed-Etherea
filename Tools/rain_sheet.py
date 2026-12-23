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
    float2 q=p.xy+p.z*float2(.045,-.019);
    float2 coord=(q+float2(96.,128.))/256.;
    float2 large=(q+float2(256.,256.))/512.;
    bool deep=(q.x< -69. || q.x>156. || abs(q.y)>94.);
    float roof=deep ? Texture2DSampleLevel(HighCover,HighCoverSampler,saturate(large),0).r*72.-4.
                    : Texture2DSampleLevel(RainCover,RainCoverSampler,saturate(coord),0).r*32.-4.;
    if((all(large>=0.) && all(large<=1.) && p.z<roof-(deep?.087:.026)) || p.z< -1.87)return 0.;
    '''
    fx('Rain','''
// Original vertex height is 24.42-27*phase m plus an offset of at
    // most 15 cm. Recover the CPU's three-metre lift, not the tip height.
    float tier=round((Origin.z*.01-24.42+27.*phase)/3.);
    float age=frac(frac(phase+Clock*(.478+.163*randomA)*(8./9.))+tier/9.);
    return float3(121.5,-51.3,-2700.)*(age-phase);''',shelter+'''
    float w=saturate(dist*.06);
    float streak=1.-smoothstep(.037,.672+w*.251,abs(uv.x)*(.98-.125*uv.y));
    float tail=smoothstep(.01,.513,uv.y*.5+.5)*(1.-smoothstep(.771,.993,uv.y*.5+.5));
    float tip=smoothstep(.013,.497,uv.y)*(1.-smoothstep(.508,.912,uv.y));
    float sparkle=.72+.28*tip+.146*sin(p.z*4.81+randomB*36.19);
    float layer=1.-smoothstep(4.7,12.4,dist);
    float alpha=(.122+.224*randomB)*(.924+.371*layer);
    float band=1.-smoothstep(9.,11.6,abs((P.z-EyePos.z)*.01));
    return band*alpha*sparkle*streak*tail*smoothstep(.913,2.17,dist)*(1.-smoothstep(9.2,17.4,dist));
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

if __name__ in ('__main__','__builtin__') or 'rain_sheet.py' in rain_cover.u.SystemLibrary.get_command_line():
    prepare()
    from afterdrop import make
    make()
