"""Two tones of indigo with a woven cloud hem and two cinnabar tapes."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from surface_lib import *
root='/Game/River/People/FerryRunner/Post'
g=Graph('Windward',root,two=True,fx=True)
args=dict(U=g.make('TextureCoordinate',coordinate_index=0),Dye=g.make('VertexColor'),
          Weave=g.tex(root+'/T_PostJacquard','LINEAR_COLOR'),Bead=g.tex(root+'/T_PostDew','LINEAR_COLOR'))
common="""
float tape=Dye.r;
float2 uv=U*float2(lerp(.438,.134,tape),1.117);
float4 loom=Texture2DSample(Weave,WeaveSampler,uv);
float3 grain=Texture2DSample(Bead,BeadSampler,uv).rgb;
float seam=min(min(U.x,1.-U.x)*lerp(.314,.108,tape),1.-U.y);
float feather=max(fwidth(seam),.0009);
float cord=1.-smoothstep(.0016,.0016+feather,abs(seam-.0058));
float draw=1.-smoothstep(.0012,.0012+feather,abs(seam-.0182));
float edge=(cord+.71*draw*(1.-tape))*saturate(.007/feather);
float wet=saturate(grain.z*1.51-.065);
"""
g.result('BASE_COLOR',3,common+"""
float3 base=lerp(float3(.006,.012,.025),float3(.014,.033,.051),Dye.g);
base=lerp(base,lerp(float3(.094,.006,.008),float3(.317,.018,.009),Dye.g),tape);
float3 gold=float3(.356,.184,.053)*(.41+.67*loom.g);
float3 ink=base*(.85+.58*loom.r);
float p=2.*abs(U.x-.5);
float curl=.826+.059*cos(5.2*p)+.014*cos(13.*p);
float wave=1.-smoothstep(.009,.014,abs(U.y-curl));
float clouds=smoothstep(.55,.94,U.y);
float swallow=(1.-tape)*wave*(1.-smoothstep(.77,.83,p));
ink+=float3(.084,.117,.123)*loom.b*(.15+.27*clouds)*(1.-tape);
ink=lerp(ink,float3(.095,.117,.124),swallow*.54);
return lerp(ink,gold,edge*.78)*(1.-.25*wet);
""",'Twin cloud hem',**args)
g.result('ROUGHNESS',1,common+'return clamp(.422-.147*tape+.18*(loom.g-.5)-.21*wet-.128*edge,.15,.65);','Silk satin',**args)
g.result('NORMAL',3,common+'return normalize(float3((grain.rg-.5)*.971,1.));','Rain beads',**args)
g.output('SPECULAR',.439)
g.finish()
u.EditorLoadingAndSavingUtils.save_dirty_packages(True,True)
u.log('BIAN WINDWARD hems')
