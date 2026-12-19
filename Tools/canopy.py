"""Wet spring foliage with leaf translucency and locally curled edges."""
from spring import *
FOLIAGE={'Willow0','Willow1','Rushes','Plantain','Thicket',
         'Osier','Sophora','WhitePlum','ApricotTree','GreyPine','MarshClub','SweetFlag','Berm'}
LEAVES=('Willow','Moss','Bud','Laurel','Reed','Green','Lotus','Peach','Rag','Cloud')
def leaf(key,near=False):
    g=Graph(('Veil' if near else '')+key,two=True)
    if near:
        # Only for plants on the walkable bank. The same greens also occur
        # in food, costumes, toys and distant hills. Keep the cast shadow.
        g.m.set_editor_property('blend_mode',u.BlendMode.BLEND_MASKED)
        g.m.set_editor_property('dither_opacity_mask',True)
        see=g.custom(1,"""
float2 delta=(Screen.xy-float2(.50,.52))*float2(1.62,.97);
float centre=1.-smoothstep(.205,.559,length(delta));
float edge=lerp(72.,223.,centre);
return smoothstep(edge,edge+73.,length(P-Eye));
""",'Open between the branches',P=g.get('WorldPosition'),Eye=g.get('CameraPositionWS'),Screen=g.get('ScreenPosition'))
        g.output('OPACITY_MASK',g.node('ShadowReplace',Default=see,Shadow=g.scalar(1)))
    g.m.set_editor_property('shading_model',next(getattr(u.MaterialShadingModel,x) for x in dir(u.MaterialShadingModel) if x.replace('_','')=='MSMTWOSIDEDFOLIAGE'))
    args=dict(Hue=g.color(tones[key]),P=g.get('WorldPosition'),U=g.get('TextureCoordinate'),Fibre=mapset(g,'mud_forest')[0])
    g.result('BASE_COLOR',3,"""
float vein=abs(U.y-.5);
float along=saturate(U.x);
float stem=1.-smoothstep(.006,.038,vein);
float ribs=pow(.5+.5*cos((along-vein*.182)*52.44),6.)*smoothstep(.04,.172,vein);
float mask=1.-saturate(length(fwidth(U)) * 8.);
float d=Texture2DSample(Fibre,FibreSampler,P.xy*.00614+P.z*.0017).g;
float freckle=Texture2DSample(Fibre,FibreSampler,U*float2(.24,.095)+P.xy*.00089).r;
float hue=.59+.271*sin(P.x*.071+P.z*.043)+.164*sin(P.y*.082+P.z*.14)+.217*along+2.19*d;
float3 base=Hue*hue*lerp(float3(.672,.832,.768),float3(1.178,1.14,.731),saturate(freckle*6.32));
return base+mask*((stem*.32+ribs*.081)*Hue);
""",'Leaf veins and bronze tips',**args)
    g.result('SUBSURFACE_COLOR',3,"""return Hue*float3(.73,.79,.58);""",'Light through the blade',Hue=args['Hue'])
    g.output('ROUGHNESS',.426)
    g.output('SPECULAR',.301)
    if key not in ('Moss','Green'):
        g.result('WORLD_POSITION_OFFSET',3,"""
float weight=saturate(P.z*.0036+.19);
float gust=.878+.47*sin(P.x*.00231+Clock*.838);
return float3(sin(P.z*.021+Clock*1.73)*1.84+.65,cos(P.y*.017+P.z*.019+Clock*1.02)*2.53,.38*sin(Clock*3.1+P.x*.023))*weight*gust;
""",'Light crosswind',P=g.get('WorldPosition'),Clock=g.get('Time'))
    g.finish()
