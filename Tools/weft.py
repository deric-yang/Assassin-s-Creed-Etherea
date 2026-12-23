"""Bound bookcloth and looped curtains share the same thread, not the
free flags' vertex phase. Inputs are from our existing CC0 surfaces."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from surface_lib import Graph,materials,u
from spring import binds

FIXED=('MountedHemp','MountedMadder','MountedWoad')
TIED=('TiedMadder','TiedWoad','TiedJade','TiedDrySilk')
NAMES=FIXED+TIED

def loom(key):
    tones,_=materials()
    hanging=key in TIED
    g=Graph(key,two=True)
    st=g.get('TextureCoordinate')
    point=g.get('WorldPosition')
    args=dict(U=st,P=point,Hue=g.color(tones[key]))
    args.update(binds(g,'fine_grained_wood','Weft'))
    args.update(binds(g,'mud_forest','Stain'))
    # A book's UV can already be several metres from the pivot. The
    # entire gathered fall, including its selvage, uses 0..1 on each axis.
    common=('float2 loom=U*float2(1.77,3.15);' if hanging else 'float2 loom=U*1.839;')+"""
float thread=Texture2DSample(Weft,WeftSampler,loom).r;
float dye=smoothstep(.013,.128,thread);
float weather=Texture2DSample(Stain,StainSampler,.0077*(P.xy+P.z*float2(.372,.813))).r;
float fade=smoothstep(.015,.178,weather);
float grain=1.-smoothstep(.0003,.002,max(fwidth(loom.x),fwidth(loom.y)));
float weft=.024*sin(2652.*loom.x)+.018*sin(1882.*loom.y+1.166*sin(387.*loom.x));
float3 cloth=Hue*(.674+.319*dye+.123*fade+weft*grain);
"""
    if hanging:
        common+="""
float w=U.x;
float spread=clamp(.65*fwidth(w),.0003,.041);
float binding=smoothstep(.764-spread,.764+spread,w)-smoothstep(.976-spread,.976+spread,w);
float3 dark=float3(.012,.026,.032)*(.624+.842*dye);
cloth=lerp(cloth,dark,.677*binding);
float mark=min(min(abs(w-.789),abs(w-.954)),min(abs(w-.041),abs(w-.099)));
float2 motif=frac(float2((w-.872)*4.969+.5,U.y*15.))-.5;
float cloud=abs(.274-abs(motif.x)-abs(motif.y));
float warp=1.-smoothstep(.021,.049+spread*2.,cloud);
float edge=(1.-smoothstep(.006-spread,.006+spread,mark))+.531*binding*warp;
float trim=saturate(edge)*(1.-smoothstep(.008,.049,spread));
float distanceFromHem=min(1.-U.y,U.y);
float band=1.-smoothstep(.024,.026+.76*fwidth(U.y),distanceFromHem);
float3 gilt=float3(.423,.25,.103)*(.477+.657*dye);
cloth=lerp(cloth,gilt,.808*trim+.173*band);
cloth*=.97-.295*smoothstep(.77,1.,U.y)*fade;
"""
        # Attach the upper rings and the cinch. WPO is continuous for both
        # sides of the cloth and doesn't disturb the embroidery.
        g.result('WORLD_POSITION_OFFSET',3,"""
float fall=saturate(U.y);
float grip=smoothstep(.054,.321,abs(fall-.611));
float weight=grip*smoothstep(.011,.226,fall)*(.129+.871*fall);
float t=Clock*1.126-.0161*P.x+.0123*P.y;
float eddy=.727*sin(t-P.z*.0113)+.273*sin(4.73*t+.0177*P.z);
float billow=sin(.789*t+.0173*P.z);
return weight*float3(1.74*eddy,1.991*billow+.486*eddy,.372*billow*eddy);
""","Hold the tie and header",U=st,P=point,Clock=g.get('Time'))
        g.result('METALLIC',1,common+'return trim*.381;','Couched gilt thread',**args)
    g.result('BASE_COLOR',3,common+'return cloth;','Glazed warp',**args)
    g.result('NORMAL',3,"""
float2 loom=U*"""+('float2(1.77,3.15);' if hanging else '1.839;')+"""
float2 n=Texture2DSample(WeftN,WeftNSampler,loom).rg*2.-1.;
return normalize(float3(.465*n,1.));
""","Spun fibre",U=st,WeftN=args['WeftN'])
    g.result('ROUGHNESS',1,common+('return .499+fade*.19-.237*trim;' if hanging else 'return .517+.153*fade;'),
             'Burnished stitching' if hanging else 'Cloth on wood',**args)
    g.output('SPECULAR',.297)
    g.finish()

def make():
    for key in NAMES:loom(key)

if __name__=='__main__':make()
