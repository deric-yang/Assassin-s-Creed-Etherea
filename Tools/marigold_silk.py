"""Layered cloud bands and a scalloped brocade edge. The atlas under
the dye shares the existing thread and rain maps from the courier."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from surface_lib import *
root='/Game/River/People/FerryRunner/Post'
g=Graph('CrimsonCloud','/Game/River/Kit',two=True,fx=True)
args=dict(U=g.make('TextureCoordinate',coordinate_index=0),
          Warp=g.tex(root+'/T_PostJacquard','LINEAR_COLOR'),Dew=g.tex(root+'/T_PostDew','LINEAR_COLOR'))
shared="""
float2 tex=U*float2(1.8,2.35);
float3 shine=Texture2DSample(Warp,WarpSampler,tex).rgb;
float3 fibre=Texture2DSample(Dew,DewSampler,tex).rgb;
float across=abs(2.*U.y-1.);
float along=U.x*8.;
float l=along-.404*cos(3.1*across)-.21*cos(12.8*across);
float a=l-floor(l);
float b=across+.011*sin(6.283*along*2.);
float edge=b+.049*cos(6.283*along);
float wave=.5+.5*cos(l*6.283);
float filt=clamp(fwidth(l),.005,.29);
float stripe=1.-smoothstep(.04,.04+filt,abs(a-.162));
float gold=smoothstep(.636,.826,wave);
float wool=smoothstep(.873,.904,edge);
float trim=1.-smoothstep(.020,.03,abs(edge-.815));
float crown=1.-smoothstep(.045,.061,b+.013*cos(6.283*along));
"""
g.result('BASE_COLOR',3,shared+"""
// Raised silk crossing the same frame and pattern on all three pairs.
// White vertices keep the old street brocade. Each school in the hall
// uses a separate dye bath for the body, wave and scalloped selvage.
float blue=saturate(1.-House.r);
float black=saturate(1.-House.g);
float body=.31+.66*wave;
float3 ground=lerp(float3(.24,.007,.009),float3(.79,.032,.012),body);
ground=lerp(ground,lerp(float3(.005,.051,.068),float3(.017,.339,.291),body),blue);
ground=lerp(ground,lerp(float3(.006,.011,.029),float3(.082,.062,.041),body),black);
float3 straw=lerp(float3(.975,.476,.086),float3(1.,.746,.378),blue);
float3 floss=lerp(float3(1.,.825,.564),float3(.818,.948,1.),blue);
float3 braid=lerp(float3(.012,.148,.142),float3(.348,.018,.009),blue);
braid=lerp(braid,float3(.694,.268,.011),black);
float3 dye=lerp(ground,braid,stripe);
dye=lerp(dye,straw,gold*.912);
float2 petal=float2((a-.526)*1.54,frac(b*3.91)-.5);
float ring=length(petal);
float curl=1.-smoothstep(.019,.038+filt,abs(ring-.227));
dye=lerp(dye,straw,curl*.74);
dye=lerp(dye,braid,smoothstep(.72,.73,edge));
dye=lerp(dye,straw,trim);
dye=lerp(dye,floss,wool);
float3 knot=lerp(float3(.97,.044,.012),float3(.012,.229,.215),blue);
dye=lerp(dye,lerp(knot,float3(.058,.006,.022),black),smoothstep(.96,.976,b));
dye=lerp(dye,floss,crown*.917);
return dye*(.734+.449*shine.r+.18*shine.b)*(.826+.192*fibre.g);
""",'Cloud brocade',House=g.make('VertexColor'),**args)
g.result('ROUGHNESS',1,shared+'return .49+.13*shine.r-.21*gold+.23*wool;','Gold thread',**args)
g.result('NORMAL',3,shared+'return normalize(float3((fibre.rg-.5)*.678,1.));','Fine weave',**args)
g.output('SPECULAR',.42)
g.finish()
u.EditorLoadingAndSavingUtils.save_dirty_packages(True,True)
u.log('BIAN two-person silk')
