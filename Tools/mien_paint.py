"""Palette choices keyed by person. No UE imports so the studio can use them.

Values live in the material instance. No per-frame updates or texture swaps.
The court-inspired adornments are theatrical devices restricted to the cast.
"""
from pathlib import Path
import json
import random
ROOT=Path(__file__).resolve().parents[1]
DRESS={
    30:1,48:2,81:1,107:2,139:2,142:3,143:3,166:1,192:1,207:1,220:2
}
SILVER={'Matron','RiverElder','Merchant'}
DARK={'Embroiderer','Musician','Hostess','Traveller','ReedGirl','Runner','Herbalist','Fisher','InkMaster','GateClerk','Woodworker'}
WRAPPED={'Baker','Potter','Hauler','SilkDyer'}
BLUSH={'Embroiderer','Musician','Hostess','Traveller','ReedGirl','SilkDyer'}
SUN='boat barge grain porter hawker road poleman fisherman fisher puller mule guard boatman dealer caller carter rope dyer seller washer watch runner horse keeper porter river reed wheel stern shore mast'.split()
def assign():
    residents=json.loads((ROOT/'Content/River/Data/Riverfolk.json').read_text(encoding='utf-8'))['residents']
    # Work from the stable casting ledger irrespective of UI locale. Each
    # new arrival uses an independent seed, preserving the existing colours.
    import csv
    with (ROOT/'Design/cast.tsv').open(encoding='utf8') as file:
        ledger={r['Id']:r for r in csv.DictReader(file,delimiter='|')}
    for r in residents:
        m=ledger[r['id']]
        r.update(trade=m['Trade'],name=m['Name'])
    book={}
    groups={}
    for t in residents:
        batch='' if int(t['id'][1:])<=222 else t['id']
        groups.setdefault((t['skin'],batch),[]).append(t)
    for (base,batch),cast in sorted(groups.items()):
        gen=random.Random('West market '+base+batch)
        def shades():
            values=[2*(j+gen.uniform(.26,.74))/len(cast)-1 for j in range(len(cast))]
            gen.shuffle(values)
            return values
        for t,sun,warm,hue,speck in zip(cast,shades(),shades(),shades(),shades()):
            number=int(t['id'][1:])
            outside=any(w in t['trade'].lower() for w in SUN)
            paint=DRESS.get(number,0)
            # Give the people who work outside slightly more weathering.
            value=.87*sun+(.146 if outside else -.092)
            pink=.81*warm+(.21 if base in BLUSH else -.04)
            if paint:pink=max(.35,pink)
            if base in SILVER:
                # Between pewter and softened charcoal. Keep the white hairs.
                hair=hue*.87-.136
            elif base in WRAPPED:
                hair=hue*.9
            else:
                hair=.95*hue
            if 'Old ' in t['name'] and base in DARK:hair=.861
            if base in {'ReedGirl','Runner'}:hair=min(hair,.194)
            if number in (138,139,140,142,143,217,218):hair=min(.097,hair)
            if t.get('child'):
                value=value*.66-.18
                pink=min(.97,.36+.66*pink)
                hair=min(hair,-.337) if base in DARK else hair
                speck=0.
            if not paint and abs(speck)>.54:paint=-(.201+(.797 if speck>0 else 0)+gen.uniform(.04,.733))
            book[t['id']]=[round(q,5) for q in [value,pink,hair,float(paint)]]
    assert len(book)==len(residents)==len(set(tuple(x) for x in book.values()))
    assert set(t['skin'] for t in residents)==SILVER|DARK|WRAPPED
    return book

def save():
    book=assign()
    (ROOT/'Design/paint.json').write_text(json.dumps(dict(controls=['Exposure','Flush','Thread','Decoration'],cast=book),indent=2)+'\n',encoding='utf-8')
    print('Cast',len(book),'marks',sum(t[3]<0 for t in book.values()),'rouge',sum(t[3]>0 for t in book.values()))
if __name__=='__main__':save()

# Work in the same two-dimensional fitting chart as the eye and lip solver.
# The chart rides the skinned surface and morph targets, even in profile.
LIVERY=r"""
float2 fit=FaceCoord*256.+float2(162.,180.);
float2 mid=float2(@MIDPOINT);
float2 rel=fit-mid;
float2 delta=rel/float2(@SPAN);
float2 dis=abs(delta);
float faceZone=saturate(-Zone.x);
float litFace=dot(Source,float3(.30,.57,.13));
float warm=smoothstep(.095,.334,(Source.r-Source.b)/max(.014,Source.r));
float tone=warm*smoothstep(.015,.072,Source.r);
float bandHead=1.-smoothstep(1.26,1.74,dis.x);
bandHead*=1.-smoothstep(1.41,2.17,delta.y);
float fieldFace=bandHead*saturate(.47*tone+.53*faceZone);
float2 cheekVec=float2((dis.x-.626)*2.054,(delta.y-.397)*2.361);
float blush=1.-smoothstep(.0,1.,dot(cheekVec,cheekVec));
float depth=Weather.x;
float red=Weather.y;
float silver=Weather.z;
float3 tintSkin=float3(1.,1.,1.)-depth*float3(.259,.361,.407)+red*float3(.071,-.079,-.028);
tintSkin+=blush*(.54+red*.69)*float3(.086,-.079,-.092);
float3 originalFace=complexion;
complexion*=lerp(float3(1.,1.,1.),tintSkin,fieldFace*(.27+.73*tone));
@HAIR
"""

# Strong colour contrast keys out gold fittings and exposed skin. Local
# envelopes keep regalia out of the beard and the hat out of the forehead.
HEAD=r"""
float hairTop=1.-smoothstep(-.84,-.27,delta.y);
hairTop=max(hairTop,smoothstep(.65,1.2,dis.x)*(1.-smoothstep(-.27,.51,delta.y)));
float2 sideWhisker=float2((dis.x-.42)*1.33,(delta.y-.987)*4.4);
float jawHair=1.-smoothstep(.29,1.,dot(sideWhisker,sideWhisker));
float beard=max(jawHair,(smoothstep(.85,1.26,delta.y)*(1.-smoothstep(1.77,2.39,delta.y))*(1.-smoothstep(.34,.766,dis.x))));
float roots=@MASK;
float hair=roots*(1.-smoothstep(.18,.58,abs(Source.r-Source.b)/max(.013,litFace)));
@RESPONSE
"""
SMOKE=r"""
hair*=1.-smoothstep(.056,.117,litFace);
float streak=1.31-.995*smoothstep(.78,1.34,-delta.y)+.51*smoothstep(.65,1.16,dis.x);
float3 coal=float3(.004,.0037,.0036)+litFace*float3(1.21,1.31,1.5);
float3 ash=lerp(coal,coal*2.5+sqrt(max(.0,litFace))*float3(.93,1.,1.12),saturate(silver*silver*streak*.54));
float3 iron=lerp(coal,originalFace*float3(.53,.43,.38),saturate(-silver));
complexion=lerp(complexion,silver>0.?ash:iron,hair);
"""
GREY=r"""
float amount=lerp(.194,1.14,saturate(.6+.568*silver));
float3 pewter=lerp(float3(.86,.812,.761),float3(.978,1.,1.095),amount);
complexion=lerp(complexion,originalFace*pewter*amount,hair);
"""
CLOTH=r"""
float cap=(1.-smoothstep(-.733,-.24,delta.y))*(1.-tone);
float3 wrap=lerp(float3(.491,.309,.226),float3(.323,.621,.82),.5+.5*silver);
complexion=lerp(complexion,wrap*originalFace,cap*abs(silver));
"""
DECOR=r"""
float dusk=(.52+.48*faceZone)*(1.-gloss);
if(Inlay<-.1){
    float sideSpot=Inlay< -1.?1.:-1.;
    float place=abs(Inlay)-(sideSpot>0.?1.:0.);
    float2 centreSpot=float2(sideSpot*lerp(.56,.86,place),1.05-place*.97);
    float mole=length((delta-centreSpot)*float2(81.,83.));
    complexion*=1.-.681*dusk*(1.-smoothstep(.516,2.31,mole));
}
if(Inlay>.5){
    // Discrete circles and petals are authored in the frontal fitting chart.
    float2 stamp=delta*float2(81.,80.)+float2(0.,36.);
    float2 curve=stamp*float2(.71,.56);
    float leaf=min(length(curve+float2(2.49,-.49)),length(curve-float2(2.49,.49)));
    float form=min(length(stamp*float2(1.21,.55)+float2(0.,2.23)),leaf*1.64);
    float redClay=1.-smoothstep(1.48,2.64,form);
    float liquid=1.-smoothstep(5.33,11.6,length(stamp));
    float3 crest=lerp(float3(.388,.029,.025),float3(.879,.507,.132),Inlay>1.5?.64:.0);
    complexion=lerp(complexion,crest*.74*(.771+.329*liquid),dusk*redClay*.90);
    float rouge=dusk*blush*saturate((.096+.051*Inlay)*smoothstep(.151,.274,delta.y));
    complexion=lerp(complexion,complexion*float3(1.112,.315,.399),rouge);
    if(Inlay>2.5){
        float2 oval=stamp*.925;
        float ax=oval.x>0.?1.:-1.;
        float ay=oval.y>0.?1.:-1.;
        float2 bead=oval-(abs(oval.x)>abs(oval.y)?float2(ax*4.2,0.):float2(0.,ay*4.2));
        float pearl=length(bead);
        float shadowDot=1.-smoothstep(1.61,4.42,length(bead-float2(.12,.957)));
        float rimDot=1.-smoothstep(1.82,2.97,pearl);
        float irisDot=1.-smoothstep(.611,3.46,length(bead+float2(.659,1.)));
        float3 shell=lerp(float3(.216,.159,.094),float3(.986,.859,.734),irisDot);
        complexion*=1.-shadowDot*.62;
        complexion=lerp(complexion,shell,rimDot*dusk);
        gloss=max(gloss,rimDot*dusk);
    }
}
"""

def surface(base,cfg,code):
    if base=='FerryRunner':return code
    x=(cfg['left'][0]+cfg['right'][0])*.5
    y=(cfg['left'][1]+cfg['right'][1])*.5
    w=cfg['right'][0]-cfg['left'][0]
    h=max(71.,cfg['mouth'][1]-y)
    if base in WRAPPED:
        thread=CLOTH
    else:
        roots='hairTop'
        if base in ('GateClerk','InkMaster','Merchant','RiverElder','Woodworker'):roots='beard'
        if base=='Fisher':roots='max(hairTop,beard)'
        thread=HEAD.replace('@MASK',roots).replace('@RESPONSE',GREY if base in SILVER else SMOKE)
    primer=LIVERY.replace('@HAIR',thread)
    primer=primer.replace('@MIDPOINT','%.4f,%.4f'%(x,y)).replace('@SPAN','%.4f,%.4f'%(w,h))
    src=code.replace('float3 complexion=Source;','float3 complexion=Source;\n'+primer)
    idx=src.rindex('return float4(complexion,gloss);')
    return src[:idx]+DECOR+'\n'+src[idx:]
