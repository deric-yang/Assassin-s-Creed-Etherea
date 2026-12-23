"""Native Cycles material authoring for the editable study and assembly.
No baking into the GLB. Unreal uses its own surface functions on the exported slots.
"""
from bian_mesh import SWATCH,linear,OUT,ROOT
import bpy, os, json

# Diffuse linear means (sRGB decoded), measured on a 25 px lattice.
MEAN={'rock_face':(.122,.061,.032),'stone_tiles':(.087,.097,.068),
      'brick_moss_001':(.137,.094,.047),'fine_grained_wood':(.056,.031,.016),
      'bark_willow':(.057,.038,.025),'mud_forest':(.044,.022,.008),
      'worn_planks':(.185,.124,.084),'medieval_blocks_03':(.191,.15,.102),
      'rock_tile_floor':(.314,.287,.245),'weathered_brown_planks':(.122,.075,.045)}
# Primary scan, patch span in metres, base roughness, bump height, diffuse weight.
FINISH={}
def set_finish(keys,*a):
    for k in keys.split():FINISH[k]=a
set_finish('KilnMoss','mud_forest',.319,.547,.014,.724)
set_finish('RustTower','rock_face',.624,.222,.005,.319)
set_finish('ChalkTower','rock_face',.619,.259,.007,.746)
set_finish('FiredClay','rock_face',.624,.236,.006,.961)
set_finish('Tile Glaze','rock_face',1.61,.217,.006,.86)
set_finish('RiverFlag Rill','rock_face',1.581,.263,.024,.844)
set_finish('Stone Gritstone Grey','rock_face',1.42,.287,.033,.78)
set_finish('Brick','medieval_blocks_03',1.344,.462,.022,.552)
set_finish('Lime Haze','rock_face',4.821,.632,.015,.321)
set_finish('Street','rock_tile_floor',3.91,.284,.032,.855)
set_finish('Timber Oak Charred Vermilion Cinnabar OldLacquer Elm','fine_grained_wood',1.639,.364,.013,.766)
set_finish('Deck','worn_planks',1.926,.291,.022,.73)
set_finish('Bamboo Straw Sedge ReedOil Cord','weathered_brown_planks',.75,.459,.013,.602)
set_finish('Moss','brick_moss_001',2.27,.524,.029,.546)
set_finish('Bark','bark_willow',1.87,.566,.041,.764)
set_finish('Willow Reed Laurel Bud Ivy Verdure Loquat LotusLeaf','mud_forest',1.371,.426,.008,.243)
set_finish('Woad Madder Hemp Rag Sealed Reserve FloatingSilk','fine_grained_wood',.284,.562,.004,.327)
set_finish('ClayField','mud_forest',1.891,.314,.026,.654)
set_finish('BallHide RedHide DyedHide DrumSkin','mud_forest',.347,.466,.004,.345)
set_finish('Iron Brass Burnished','rock_face',.832,.294,.003,.208)

def file(name,suffix):
    for root in (ROOT/'SourceAssets/Materials',ROOT.parent/'SourceAssets/Environment/PolyHaven'):
        src=root/name/(name+'_'+suffix+'_2k.png')
        if src.is_file():return src
    return None

def prepare():
    imgs={};links={};mapped=[]
    for k in sorted(SWATCH):
        m=bpy.data.materials.get('Mat_'+k)
        if not m:continue
        n=m.node_tree
        p=n.nodes.get('Principled BSDF')
        p.location=(413,245)
        n.nodes.get('Material Output').location=(812,220)
        def connect(a,b):n.links.new(a,b)
        def put(ty,name,x,y):
            ob=n.nodes.new('ShaderNode'+ty);ob.name=name;ob.label=name;ob.location=(x,y);return ob
        if k in ('Water','Pond','FreshWater','MotherVat'):
            g=put('NewGeometry','World position',-845,173)
            u=put('VectorMath','Waterway direction',-605,181);u.operation='MULTIPLY'
            connect(g.outputs['Position'],u.inputs[0]);u.inputs[1].default_value=(3.71,.717,.341)
            wash=put('TexNoise','Short ripples',-389,197)
            connect(u.outputs[0],wash.inputs['Vector'])
            wash.inputs['Scale'].default_value=2.82
            wash.inputs['Detail'].default_value=4
            wash.inputs['Roughness'].default_value=.476
            wash.inputs['Distortion'].default_value=.36
            b=put('Bump','Reflection breaks',-77,128)
            b.inputs['Distance'].default_value=.014 if k=='Water' else .006
            b.inputs['Strength'].default_value=.38
            connect(wash.outputs['Fac'],b.inputs['Height'])
            connect(b.outputs[0],p.inputs['Normal'])
            p.inputs['IOR'].default_value=1.333
            p.inputs['Roughness'].default_value=.134
            p.inputs['Base Color'].default_value=(.014,.032,.033,1)
            p.inputs['Metallic'].default_value=.167
            mapped.append(k)
            continue
        if k not in FINISH:continue
        source,width,r,h,opacity=FINISH[k]
        links[k]=source
        def image(part,height):
            path=file(source,part)
            if path not in imgs:
                im=bpy.data.images.load(str(path),check_existing=True)
                if part!='diff':im.colorspace_settings.name='Non-Color'
                # Reference source scans in place. Paths are remapped at Save As.
                im.filepath_raw="//"+os.path.relpath(path,OUT).replace(chr(92),"/")
                imgs[path]=im
            o=put('TexImage',source.replace('_',' ').title()+' / '+part,-675,height)
            o.image=imgs[path];o.projection='BOX';o.projection_blend=.137
            connect(scale.outputs['Vector'],o.inputs['Vector'])
            return o.outputs['Color']
        geo=put('NewGeometry','Position in metres',-1208,168)
        scale=put('VectorMath','Patch width %.2f m'%width,-952,175)
        scale.operation='SCALE';scale.inputs['Scale'].default_value=1./width
        connect(geo.outputs['Position'],scale.inputs[0])
        color=image('diff',588)
        rough=image('rough',220)
        height=image('disp',-184) if file(source,'disp') else color
        dye=put('VectorMath','Neutralise the scan colour',-236,559)
        dye.operation='MULTIPLY'
        base=linear(SWATCH[k])
        dye.inputs[1].default_value=tuple(c/max(x,.011) for c,x in zip(base,MEAN[source]))
        connect(color,dye.inputs[0])
        mix=put('MixRGB','Original dye',45,554)
        mix.inputs[0].default_value=opacity
        mix.inputs[1].default_value=(*base,1.)
        connect(dye.outputs['Vector'],mix.inputs[2])
        connect(mix.outputs[0],p.inputs['Base Color'])
        rnode=put('Math','Rain film',-159,179);rnode.operation='MULTIPLY_ADD'
        connect(rough,rnode.inputs[0]);rnode.inputs[1].default_value=.277;rnode.inputs[2].default_value=r-.164
        connect(rnode.outputs[0],p.inputs['Roughness'])
        bump=put('Bump','Fine relief',-151,-166)
        connect(height,bump.inputs['Height']);bump.inputs['Strength'].default_value=.529
        bump.inputs['Distance'].default_value=h;connect(bump.outputs[0],p.inputs['Normal'])
        mapped.append(k)
    (ROOT/'QA/blender_finishes.json').write_text(json.dumps(dict(slots=mapped,maps=len(imgs),sources=links,
        provenance='See each scan directory and Docs/REFERENCES.md'),indent=2))
    print('BIAN Cycles',len(mapped),'materials from',len(imgs),'maps',flush=True)

def air(scene):
    # The camera mist is editable and deterministic. It is separate from the UE volume.
    scene.world.mist_settings.start=4
    scene.world.mist_settings.depth=194
    scene.world.mist_settings.falloff='LINEAR'
    scene.view_layers[0].use_pass_mist=True
    scene.use_nodes=True
    graph=scene.node_tree
    graph.nodes.clear()
    def make(ty,x,y,desc):
        o=graph.nodes.new('CompositorNode'+ty)
        o.location=(x,y);o.label=desc;return o
    layer=make('RLayers',-732,127,'Beauty and depth')
    layer.scene=scene
    link=graph.links.new
    power=make('Math',-466,-63,'Ease the horizon')
    power.operation='POWER';power.inputs[1].default_value=.81
    link(layer.outputs['Mist'],power.inputs[0])
    mix=make('MixRGB',-201,136,'Canal mist')
    mix.inputs[2].default_value=(.268,.385,.414,1.)
    link(power.outputs[0],mix.inputs[0])
    link(layer.outputs['Image'],mix.inputs[1])
    lamp=make('Glare',50,151,'Lantern halation')
    lamp.glare_type='FOG_GLOW';lamp.quality='HIGH'
    for key,v in [('Threshold',1.36),('Strength',.162),('Size',.341)]:
        if key in lamp.inputs:lamp.inputs[key].default_value=v
    link(mix.outputs[0],lamp.inputs[0])
    out=make('Composite',336,136,'Final image')
    link(lamp.outputs[0],out.inputs[0])
