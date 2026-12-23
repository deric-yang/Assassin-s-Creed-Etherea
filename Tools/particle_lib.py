"""Shared translucent particle graph, does not rebuild unrelated materials on import."""
from surface_lib import *
import rain_cover
def fx(key,move,mask,colour,plus=False):
    g=Graph(key,two=True,fx=True)
    g.m.set_editor_property('blend_mode',u.BlendMode.BLEND_ADDITIVE if plus else u.BlendMode.BLEND_TRANSLUCENT)
    g.m.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT)
    g.m.set_editor_property('disable_depth_test',False)
    g.m.set_editor_property('enable_responsive_aa',True)
    inputs={'St':g.get('TextureCoordinate'),'Clock':g.get('Time')}
    seed='''float index=floor(St.x);
float phase=(index+.5)/256.;
float randomA=frac(phase*149.193);
float randomB=frac(phase*318.537);
'''
    if key.startswith('Wheel'):
        import leat_surface
        inputs.update(Flow=leat_surface.speed(g),Orbit=leat_surface.orbit(g))
    if move:
        motion=inputs.copy()
        if key=='Rain':motion['Origin']=g.get('WorldPosition')
        g.result('WORLD_POSITION_OFFSET',3,seed+move,key+' motion',**motion)
    maskdata={**inputs,'P':g.get('WorldPosition'),'EyePos':g.get('CameraPositionWS')}
    box='''float2 uv=float2((frac(St.x)-.5)/.375,2*St.y-1.);
float3 p=P*.01;
float dist=length(P-EyePos)*.01;
'''
    if 'HighCover' in mask:maskdata['HighCover']=rain_cover.tex(g,True)
    if 'RainCover' in mask:maskdata['RainCover']=rain_cover.tex(g)
    if key in ('Rain','Foam'):
        import brollies
        anchors,under=brollies.canopy(g)
        maskdata.update(anchors)
        mask=under+mask
    if key=='Rain':
        maskdata['RainInspection']=g.make('ScalarParameter',parameter_name='RainInspection',default_value=0.)
        mask='if(RainInspection>1.5)return 1.;\n'+mask.replace('return 0.;','return 0.;\nif(RainInspection>.5)return 1.;',1)
        colour='if(RainInspection>.5)return float3(0.,12.,0.);\n'+colour
    opacity=g.custom(1,seed+box+mask,key+' veil',**maskdata)
    soft={'LadleDrop':3.,'LadleBead':1.7,'RiverVeil':145.,'Mist':46.,'Rain':8.,'WheelBreath':39.,'WheelSpray':4.,'WheelDrip':8.,'WheelFrill':2.}
    if key in soft:
        fade=g.make('DepthFade',fade_distance_default=soft[key])
        opacity=g.node('Multiply',A=opacity,B=fade)
    g.output('OPACITY',opacity)
    if isinstance(colour,str):g.result('EMISSIVE_COLOR',3,seed+box+colour,key+' tint',**maskdata)
    else:g.output('EMISSIVE_COLOR',colour)
    g.finish()
