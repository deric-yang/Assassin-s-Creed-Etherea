"""Directional erosion for the exposed beds in Bianjing's northwestern hills.

Use absolute position for shared strata, but offset the vertical fractures
at each bedding plane. All colour, gloss and normal changes use the same
fields. The thickness of cracks depends on their projected size.
"""


def beds(rock):
    return ("""
float2 hill0=float2(.069*p.x+.052*p.y+.013*p.z,.079*p.z-.021*p.y);
float2 hill1=float2(.091*p.y-.066*p.x,.126*p.z-.036*p.x);
float3 freckle=Texture2DSample(@,@Sampler,hill0+float2(.173,.262)).rgb;
float drip=Texture2DSample(@,@Sampler,hill1+freckle.gb*.352).r;
float rockDye=saturate((freckle.r-.32)*1.937);
float seep=Texture2DSample(@,@Sampler,hill0*3.7+hill1*.93).g;
float2 gully=float2(p.x*.298+p.y*.383+p.z*.059,.141*p.z-.017*p.x+.02*p.y);
float chip=Texture2DSample(@,@Sampler,gully+float2(.067,.082)*seep).r;
float work=(p.x*.379+p.y*.334-.044*p.z+.263*chip+.135*seep+.103*sin(.637*p.z));
float course=.487*p.z+.056*p.x-.041*p.y+.403*drip+.167*sin(.913*p.y-.17*p.x+.12*p.z)+.142*seep;
float lip=course+.079*chip+.233*sin(work*.89+.46*p.z)+.084*freckle.r;
float seam=frac(lip)-.5;
float jointU=work+floor(lip)*.422+.083*sin(.824*p.y+.894*p.z)+.211*freckle.b;
float cleft=frac(jointU)-.5;
float span=saturate(.81*rockDye+.91*drip+.34*freckle.b-.37);
float score=smoothstep(.028,.58,freckle.g+.11*drip-.46*seep);
float sheer=1.-smoothstep(.577,.954,N.z);
float brook=(1.-smoothstep(.02,.214+.12*chip,abs(cleft)))*score;
float cutoff=saturate(1.42-9.41*fwidth(work));
float shadowLine=(1.-smoothstep(.002,.022+.047*chip,abs(seam)))*span;
float cleftMask=1.-smoothstep(.003,.027+.014*drip,abs(cleft));
float fracture=max(shadowLine,cleftMask*score)*sheer*(.48+cutoff*.52);
float salt=(1.-smoothstep(.012,.073,abs(seam-.086)))*span*(.16+.84*cutoff);
float down=smoothstep(.18,.679,.51*rockDye+.71*seep-.111*drip+.23*brook);
float drag=smoothstep(.115,.871,(drip-.362)*1.063+.331*seep+.74*brook);
float3 axis=float3(.29,.56,.044);
float ridgeBump=-.37*sign(seam)*shadowLine+.22*salt;
float notchBump=-.49*sign(cleft)*cleftMask*score;
float3 secondary=(float3(.17,-.101,1.)*ridgeBump+axis*notchBump)*sheer*(.47+cutoff*.53);
float3 wallGroove=secondary-N*dot(N,secondary);
""".replace('@', rock))


def tint(base, field):
    # Variations in bedding and direction of rain keep long faces from
    # reading as identical rings even when far from the crest.
    return ("""
float3 host=@;
float3 clay=lerp(float3(.723,.776,.837),float3(1.13,.946,.738),saturate(.377*rockDye+.973*seep));
float banding=.411+.571*down+.453*span+.21*drip;
float3 exposed=host*clay*banding;
float oxide=brook*saturate(.752+chip-.41*down);
exposed=lerp(exposed,exposed*float3(.783,.513,.373),oxide*.562);
float3 lace=Texture2DSample(&,&Sampler,
 float2(.566*p.x+.421*p.y-.14*p.z,.573*lip+.161*chip+.357*drip)).rgb;
float scale=saturate(.44+lace.r*.573+.51*seep-.35*chip);
float lichenM=smoothstep(.59,1.033,.319*chip+.54*drag+.346*rockDye+.267*salt+.38*lace.r+.432*N.z);
float3 wallGreen=lerp(float3(.019,.027,.011),lace*float3(.436,.79,.283),.373+.77*seep);
float3 granite=lerp(exposed*(.76+.388*scale),wallGreen,lichenM*.64);
granite=lerp(granite,float3(.253,.241,.209),(.13*salt+.117*smoothstep(.83,1.13,lace.r+.51*drip))*sheer);
granite*=1.-.711*fracture;
granite*=1.-.117*drag;
""".replace('@', base).replace('&', field))
