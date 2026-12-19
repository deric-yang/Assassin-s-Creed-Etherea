"""Render a short theatrical plume through a convex proxy, with a volume of soot.
All coordinates are stage metres. The lookup is a periodic numerical noise lattice.
"""
from pathlib import Path
import sys,struct,random
sys.path.insert(0,str(Path(__file__).resolve().parent))
from surface_lib import *

def lattice(g):
    path=BASE+'/Textures/T_Lattice'
    if not E.does_asset_exist(path):
        dest=ROOT/'Design/T_Lattice.tga'
        rng=random.Random(970133)
        v=[rng.randrange(256) for _ in range(65536)]
        def fetch(x,y):return v[(x%256)+(y%256)*256]
        buf=bytearray(struct.pack('<BBBHHBHHHHBB',0,0,2,0,0,0,0,0,256,256,32,40))
        for y in range(256):
            for x in range(256):
                buf.extend([fetch(x+74,y+34),fetch(x+37,y+17),fetch(x,y),255])
        dest.write_bytes(buf)
        task=u.AssetImportTask()
        task.filename=str(dest)
        task.destination_path=BASE+'/Textures'
        task.destination_name='T_Lattice'
        task.automated=True
        task.save=True
        task.replace_existing=True
        T.import_asset_tasks([task])
    t=u.load_asset(path)
    assert t
    for k,val in dict(srgb=False,compression_settings=u.TextureCompressionSettings.TC_VECTOR_DISPLACEMENTMAP,
                      mip_gen_settings=u.TextureMipGenSettings.TMGS_NO_MIPMAPS,never_stream=True,
                      filter=u.TextureFilter.TF_BILINEAR,address_x=u.TextureAddress.TA_WRAP,address_y=u.TextureAddress.TA_WRAP).items():
        t.set_editor_property(k,val)
    E.save_loaded_asset(t,False)
    return g.tex(path,'LINEAR_COLOR')

def mat(key,additive=False,two=False):
    g=Graph(key,two=two,fx=True)
    g.m.set_editor_property('blend_mode',u.BlendMode.BLEND_ADDITIVE if additive else u.BlendMode.BLEND_TRANSLUCENT)
    g.m.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT)
    g.m.set_editor_property('enable_responsive_aa',True)
    return g
def fader(g,key,d=0.):
    return g.make('ScalarParameter',parameter_name=key,default_value=d)
def vector(g,key,value):
    return g.make('VectorParameter',parameter_name=key,default_value=u.LinearColor(*value,1.))
def split(g,node):
    rgb=g.link(node,g.make('ComponentMask',r=True,g=True,b=True,a=False))
    opacity=g.link(node,g.make('ComponentMask',r=False,g=False,b=False,a=True))
    g.output('EMISSIVE_COLOR',rgb)
    g.output('OPACITY',opacity)
def ribbon(key,colour,border):
    g=Graph(key,two=True,fx=True)
    # UV.y is the distance across the cloth before it is bent by the trail.
    cloth=g.custom(3,"""
float front=Uv.x;
float v=Uv.y/.158;
float rim=abs(v-.5)*2.;
float gold=smoothstep(.836,.861,rim)*(1.-smoothstep(.951,.975,rim));
float hem=smoothstep(.651,.671,rim)*(1.-smoothstep(.699,.744,rim));
float t=sin(front*42.351+3.*sin(6.283*v));
float stripe=smoothstep(.82,1.,sin(v*12.566+2.83*front)+.27*t);
float3 centre=Colour*(.81+.093*t+.172*v);
float brocade=pow(saturate(.527+.522*cos(front*44.85)*cos(v*15.89)),7.);
return lerp(centre,Gold,saturate(gold+.779*hem+.37*stripe+.581*brocade));
""",'Brocade',Uv=g.get('TextureCoordinate'),Colour=g.color(colour),Gold=g.color(border))
    g.output('BASE_COLOR',cloth)
    g.output('ROUGHNESS',.501)
    g.output('SPECULAR',.397)
    g.result('EMISSIVE_COLOR',3,"return Tone*.24;",'Silk scatter',Tone=cloth)
    g.finish()
def make():
    ribbon('VermilionSilk',(.761,.033,.018),(.97,.54,.152))
    ribbon('GoldSilk',(.928,.427,.121),(.819,.061,.023))
    g=mat('PeonyFlare')
    field=lattice(g)
    stage=dict(Noise=field,Eye=g.get('CameraPositionWS'),P=g.get('WorldPosition'),
        Nozzle=vector(g,'SourcePoint',(0.,0.,0.)),Heading=vector(g,'Heading',(1.,0.,0.)),
        Age=fader(g,'Age',.63),Force=fader(g,'Reach',3.72),Seed=fader(g,'Salt',.812),
        VolumeDepth=g.get('SceneDepth'))
    node=g.custom(4,(ROOT/'Tools/CopperBloom.ush').read_text(), 'Integrated radiance and soot',**stage)
    split(g,node)
    g.finish()
    g=mat('PeonySpark',True,True)
    g.result('EMISSIVE_COLOR',3,"""
float2 q=St*2.-1.;
float core=pow(saturate(1.-dot(q,q)),1.84);
return Hue.rgb*(4.731*core+.467*max(0.,1.-abs(q.x)));
""",'Spark core',St=g.get('TextureCoordinate'),Hue=g.get('VertexColor'))
    g.result('OPACITY',1,'float2 q=St*2.-1.;return saturate(1.-dot(q,q))*saturate(1.-.2*q.y);','Short trail',St=g.get('TextureCoordinate'))
    g.finish()
    u.EditorLoadingAndSavingUtils.save_dirty_packages(True,True)
if __name__=='__main__':make()
