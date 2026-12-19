"""Wind-borne spray and the short rising sheet ejected on entry."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from surface_lib import *
import light_table

def cut():
    g=Graph('LiftedWater',two=True,fx=True)
    g.m.set_editor_property('blend_mode',u.BlendMode.BLEND_TRANSLUCENT)
    g.m.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT)
    g.m.set_editor_property('enable_responsive_aa',True)
    g.m.set_editor_property('disable_depth_test',False)
    args=dict(St=g.get('TextureCoordinate'),Meta=g.make('TextureCoordinate',coordinate_index=1))
    shape="""
float2 d=St*2.-1.;
float radius=dot(d,d);
float phase=Meta.y+St.x*21.4;
float filaments=.5+.217*sin(phase+St.y*3.164)+.119*cos(phase*3.63-11.6*St.y)+.13*cos(7.86*phase+14.3*St.y);
float rim=smoothstep(.729,.957,St.y+.192*filaments);
"""
    import river_fields
    alpha=g.custom(1,shape+"""
float2 coord=float2(St.x*.541+Meta.y*.694,St.y*.474-.038*filaments);
float3 shell=Texture2DSample(Spume,SpumeSampler,coord).rgb;
if(St.x<1.23)
    return (.442+.27*smoothstep(.036,.944,radius)+.322*exp(-8.*dot(d-.246,d-.246)))*
           (1.-smoothstep(.31,1.,radius));
float holes=smoothstep(.299,.819,.648*filaments+.21*shell.g+.648*shell.r+.15*sin(phase*1.77+St.y*8.026));
float lip=St.y+.283*(.69-shell.r)-.082*shell.g-.072*filaments;
float mask=1.-smoothstep(.786,.992,lip);
float glint=smoothstep(.451,.832,shell.b+.426*shell.g);
return Meta.x*smoothstep(.031,.19,St.y)*(.311+rim*.516+.282*glint)*holes*mask;
""",'Air between falling veils',Spume=river_fields.air(g),**args)
    fade=g.make('DepthFade',fade_distance_default=1.456)
    g.output('OPACITY',g.node('Multiply',A=alpha,B=fade))
    g.result('EMISSIVE_COLOR',3,shape+"""
float3 sky=lerp(float3(.461,.627,.727),float3(.172,.241,.378),Night);
if(St.x<1.23) {
 float spot=exp(-15.*dot(d-.264,d-.264));
 return sky*Tint.r*(.961+.454*radius+1.995*spot);
}
return sky*(.236+.793*rim+.318*filaments)*Tint.r;
""",'A bead of sky',Night=light_table.phase(g),Tint=g.get('VertexColor'),**args)
    g.finish()
if __name__=='__main__':cut()
