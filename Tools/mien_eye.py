"""Shared wardrobe and look-development shader fragments.

FaceCoord is the bind-space fitting chart in UV2. The independent facial
weight in UV1 selects the front of the head, leaving hands, cuffs, hair and
ears on the original PBR maps. Numbers here are in local fitting units.
"""
def balance(cfg):
    # The fitting chart records both cheek medians with 54% pooling.
    # Reconstruct the low-frequency directional response in linear light.
    # Cap it, preserve small asymmetries and never mirror the eyes or scars.
    from math import log
    a,b=cfg['eyes']
    mean=(sum(a)+sum(b))*.5
    contrast=min(.57,max(-.57,(sum(a)-sum(b))/(.92*max(.005,mean))))
    ev=.45*log((1.+contrast)/(1.-contrast),2)
    lids=[[.87*(v+w)*.5+.13*v for v,w in zip(p,q)] for p,q in [(a,b),(b,a)]]
    return ev,lids

def style(cfg):
    stop,lids=balance(cfg)
    left,right=cfg['left'],cfg['right']
    eye_code=r"""
float3 complexion=Source;
if(Zone.x>-.001)return float4(complexion,0.);
float skin=saturate(-Zone.x);
float2 local=FaceCoord*256.+float2(162.,180.);
float lateral=clamp((local.x-@MID)/@WIDTH,-1.,1.);
float exposure=lerp(lateral,sin(1.570796*lateral),.57);
complexion*=exp2(@EV*exposure*saturate(1.32*skin));
bool L=local.x<@MID;
float4 m=L?float4(@L):float4(@R);
float2 arc=L?float2(@LA):float2(@RA);
float u=(local.x-m.x)/m.z;
float v=local.y-m.y-arc.x*u-arc.y*min(1.41,u*u);
float gap=clamp(m.w*.329+1.39,3.69,6.19);
float offset=clamp(.06*m.w,.51,1.07);
float y=(v-offset)/gap;
float band=saturate(1.-pow(abs(u),1.89));
float aperture=pow(band,.827);
float edge=aperture-abs(y);
float lens=(1.-smoothstep(1.,1.095,abs(u)))*smoothstep(-.17,.074,edge);
float upper=aperture+y;
float lower=aperture-y;
float broad=1.-smoothstep(.86,1.28,abs(u));
float gloss=0.;
if(abs(u)<1.41 && abs(y)<3.86) {
    float side=L?1.:-1.;
    float2 uv=float2(u*m.z-.76*side-GazeH*4.34,v+arc.x*u*.67+arc.y*min(u*u,1.)+.15-GazeV*2.9);
    float2 pupil=uv/7.76;
    float r=length(pupil);
    float stroke=sin(pupil.x*37.+pupil.y*53.)*sin(pupil.x*17.-pupil.y*19.);
    float vein=1.-smoothstep(.66,.994,abs(u));
    float3 sclera=lerp(float3(.114,.047,.043),float3(.212,.171,.162),vein);
    sclera*=.68+.17*aperture;
    float rim=smoothstep(.14,.375,r)*(1.-smoothstep(.71,.983,r));
    float3 iris=float3(.0093,.0051,.0042)+rim*(1.+.293*stroke)*float3(.036,.016,.007);
    iris*=.90+.42*clamp(pupil.y,-1.,1.);
    iris=lerp(float3(.003,.0018,.0012),iris,smoothstep(.37,.492,r));
    float3 eye=lerp(iris,sclera,smoothstep(.917,1.014,r));
    // Shade down under the upper lid. Keep a small sky return on the
    // cornea so that the iris remains readable in the timber arcades.
    eye*=.21+.79*smoothstep(-.04,1.04,upper);
    float high=length(pupil+float2(.279,.305));
    float catchLight=exp(-57.*high*high);
    float bounce=exp(-9.*(r-.812)*(r-.812))*smoothstep(.34,.754,pupil.y);
    eye+=float3(.326,.347,.396)*(catchLight+.037*bounce);
    float thickness=1.-smoothstep(.921,1.19,abs(u));
    float underline=broad*(1.-smoothstep(.0,.257,abs(lower)));
    float fold=broad*(1.-smoothstep(.03,.278,abs(upper+.587)));
    float lash=thickness*(1.-smoothstep(.077,.402,abs(upper+.009)));
    float outer=smoothstep(.38,1.19,-side*u);
    float jet=lerp(.726,.967,outer);
    float3 glow=float3(.136,.047,.024)*underline;
    float3 lid=L?float3(@CHEEK):float3(@OTHER);
    float ridge=broad*(1.-smoothstep(.006,.79,abs(upper+.52)));
    float lashShade=broad*(1.-smoothstep(.0,1.16,abs(upper+.28)));
    float wrinkle=broad*(1.-smoothstep(.011,.46,abs(upper+1.164)));
    float lining=1.-smoothstep(.5,1.48,abs(y)-aperture);
    lid*=lerp(.65,.92,smoothstep(.13,1.88,y));
    lid*=1.-.48*lashShade+.39*ridge-.26*wrinkle;
    float3 paintedEye=lerp(complexion,lid,lining*broad);
    paintedEye+=glow*(1.-smoothstep(.18,.63,max(0.,lower)))*.46;
    paintedEye*=1.-.173*fold;
    paintedEye=lerp(paintedEye,eye,lens);
    paintedEye=lerp(paintedEye,float3(.010,.004,.0027),jet*lash);
    complexion=lerp(complexion,paintedEye,skin);
    gloss=skin*saturate(lens*(1.-.88*lash)+underline*.41);
}
return float4(complexion,gloss);"""
    if cfg.get('laugh'):
        # Two scans contain bright, baked-in teeth on the lower lip.
        # Reconstruct the lip pigment only on the corresponding patch.
        # Leave the actual enamel to the articulated inner mouth.
        skin=[.79*(a+b)/2 for a,b in zip(*cfg['eyes'])]
        eye_code=eye_code.replace('return float4(complexion,gloss);',r"""
float4 lip=float4(@MOUTH);
float curl=(local.x-lip.x)/lip.z;
float d=local.y-lip.y-lip.w*curl*curl-curl*@SLOPE;
float relief=pow(saturate(1.-curl*curl),.671);
float extent=@SMILE*relief;
float t=d/max(1.,extent);
float alpha=(1.-smoothstep(.633,.954,abs(curl)))*(1.-smoothstep(1.026,1.68,abs(t+.034)));
float3 skinLip=float3(@TONE);
float3 vermilion=skinLip*float3(.768,.43,.459);
float foldShade=.142+.858*smoothstep(0.,.572,abs(t));
float wetLip=exp(-26.*(t-.624)*(t-.624)-4.87*curl*curl);
float3 flush=lerp(vermilion,skinLip,smoothstep(.72,1.62,abs(t)));
float3 valueLip=flush*foldShade*lerp(.438,.904,smoothstep(-.12,.14,t))+float3(.059,.032,.027)*wetLip;
complexion=lerp(complexion,valueLip,saturate(alpha*skin));
return float4(complexion,gloss);""")
        for key,t in [('MOUTH',cfg['mouth'][:4]),('SLOPE',[cfg['mouth'][4]]),('SMILE',[max(7.65,cfg['laugh'])]),('TONE',skin)]:
            eye_code=eye_code.replace('@'+key,','.join('%.5f'%x for x in t))
    def values(t):return ','.join('%.5f'%x for x in t)
    for key,t in [('EV',[stop]),('WIDTH',[.462*(right[0]-left[0])]),('CHEEK',lids[0]),('OTHER',lids[1]),('MID',[(left[0]+right[0])*.5]),('LA',left[4:]),('RA',right[4:]),('L',left[:4]),('R',right[:4])]:
        eye_code=eye_code.replace('@'+key,values(t))
    return eye_code

ARCH=r"""if(Zone.x>1.5){
    float xx=abs((modulus(Zone.x,2.)-.5)/.46);
    float yy=saturate(Zone.y);
    float tongue=exp(-28.7*(yy-.743)*(yy-.743)-1.63*xx*xx);
    float fold=.79+.21*smoothstep(.0,.145,xx);
    float3 occluded=float3(.019,.0037,.0043)+float3(.15,.026,.028)*tongue*fold;
    occluded+=float3(.026,.004,.006)*smoothstep(.852,.993,yy);
    if(Zone.x<3.5)return occluded;
    float fade=pow(saturate(1.-xx*xx),1.46);
    float seam=pow(abs(sin(xx*10.14734)),.43);
    float glaze=(.68+.32*seam)*(.34+.66*yy)*fade;
    glaze*=Zone.x>5.6?.46:1.;
    return occluded*.31+glaze*float3(.462,.396,.321);
}
"""
def focus(g,cfg,zone,albedo,name='FerryRunner'):
    coord=g.make('TextureCoordinate',coordinate_index=2)
    def gaze(name,index):
        return g.make('ScalarParameter',parameter_name=name,default_value=0., use_custom_primitive_data=True,primitive_data_index=index)
    from mien_paint import surface
    spec={}
    if name!='FerryRunner':
        spec['Weather']=g.make('VectorParameter',parameter_name='Weather')
        spec['Inlay']=g.make('ScalarParameter',parameter_name='Inlay',default_value=0.)
    iris=style(cfg)
    if name in ('Thistle','Sparrow','Meadow','Swallow'):
        # These charts are drawn in the same units as the adults, but the
        # children have much shorter lid arcs. Preserve a visible sclera in
        # the half-light, including the dimmer side of a street.
        for a,b in [('uv/7.76','uv/5.77'),('1.39,3.69,6.19','1.63,4.21,5.64'),
                    ('.114,.047,.043','.153,.087,.082'),('.212,.171,.162','.279,.258,.236'),
                    ('.68+.17*aperture','.84+.13*aperture'),('.0093,.0051,.0042','.019,.011,.008'),
                    ('.036,.016,.007','.094,.048,.022'),('.21+.79*smoothstep','.51+.49*smoothstep'),
                    ('-57.*high','-26.*high'),('.326,.347,.396','.545,.568,.596'),
                    ('.726,.967','.581,.839'),('.077,.402','.065,.312'),('GazeH*4.34','GazeH*3.19')]:
            iris=iris.replace(a,b)
    if name=='Traveller':
        # The Willow face chart inclines inwards towards the bridge.
        # Displace the pupil one chart unit out, without moving the lids.
        iris=iris.replace('-.76*side-GazeH','+.39*side-GazeH')
    return g.custom(4,surface(name,cfg,iris),'Iris, sclera and eyelid',
                    Zone=zone,FaceCoord=coord,GazeH=gaze('GazeH',0),GazeV=gaze('GazeV',1),Source=albedo,**spec)
def inject(g,cfg,zone,albedo,relief,spec,name='FerryRunner'):
    eyes=focus(g,cfg,zone,albedo,name)
    g.result('NORMAL',3,
        'float mask=Zone.x>1.5?1.:saturate(-Zone.x*.79+Eye.w*.22);return normalize(lerp(Relief,float3(0,0,1),mask));',
        'Surface relief',Zone=zone,Relief=relief,Eye=eyes)
    g.result('ROUGHNESS',1,
        'if(Zone.x>1.5)return .383;float r=lerp(clamp(Spec.g*.918,.496,.895),.534,saturate(-Zone.x*.744));return lerp(r,.263,Eye.w);',
        'Skin and cornea',Zone=zone,Spec=spec,Eye=eyes)
    g.result('METALLIC',1,
        'return (Zone.x>1.5?0.:Spec.b*.164*saturate(1.+Zone.x));',
        'Small metal details',Zone=zone,Spec=spec)
    g.result('SPECULAR',1,'return lerp(.335,.478,Eye.w);','Cornea',Eye=eyes)
    return eyes
