"""Node helpers for the original Bian shader graphs. Imported sources stay separate."""
from pathlib import Path
import unreal as u
import json,hashlib
ROOT=Path(__file__).resolve().parents[1]
BASE='/Game/River/Surfaces'
SOURCE=ROOT.parent/'SourceAssets/Environment/PolyHaven'
E=u.EditorAssetLibrary;T=u.AssetToolsHelpers.get_asset_tools();M=u.MaterialEditingLibrary
class Graph:
    def __init__(self,key,folder=BASE,two=False,normal_world=False,skinned=False,fx=False):
        path=folder+'/M_'+key
        m=u.load_asset(path) if E.does_asset_exist(path) else T.create_asset('M_'+key,folder,u.Material,u.MaterialFactoryNew())
        if m is None:raise RuntimeError('Create '+path)
        self.key=key
        self.m=m
        self.i=-1
        self.cache={}
        M.delete_all_material_expressions(m)
        m.set_editor_property('two_sided',two)
        m.set_editor_property('tangent_space_normal',not normal_world)
        if skinned:
            m.set_editor_property('used_with_skeletal_mesh',True)
            if key in ('Woodworker','Embroiderer','Matron','SilkDyer','PostCoat','Herbalist','Potter','Musician','Hostess','Traveller','Merchant','Runner'):
                m.set_editor_property('used_with_morph_targets',True)
        else:
            m.set_editor_property('used_with_instanced_static_meshes',True)
            if not fx:m.set_editor_property('used_with_nanite',True)
    def make(self,cls,**data):
        self.i+=1
        o=M.create_material_expression(self.m,getattr(u,'MaterialExpression'+cls),-600-240*(self.i//7),630-225*(self.i%7))
        if o is None:raise RuntimeError('Unexpected class '+cls)
        for k,v in data.items():o.set_editor_property(k,v)
        return o
    def get(self,cls):
        if cls not in self.cache:self.cache[cls]=self.make(cls)
        return self.cache[cls]
    def node(self,cls,**params):
        pins={k:v for k,v in params.items() if isinstance(v,u.MaterialExpression)}
        p=self.make(cls,**{k:v for k,v in params.items() if k not in pins})
        for k,v in pins.items():self.link(v,p,k)
        return p
    def scalar(self,v):return self.make('Constant',r=v)
    def color(self,c):return self.make('Constant3Vector',constant=u.LinearColor(*c,1.))
    def link(self,a,b,inp='',out=''):
        if not M.connect_material_expressions(a,out,b,inp):raise ValueError('Material connection '+out+' to '+inp)
        return b
    def output(self,prop,value):
        if isinstance(value,(tuple,list)):value=self.color(value)
        if isinstance(value,(float,int)):value=self.scalar(float(value))
        assert M.connect_material_property(value,'',getattr(u.MaterialProperty,'MP_'+prop)),prop
    def tex(self,path,kind,raw=True):
        alias=path+kind+str(raw)
        if alias not in self.cache:
            t=u.load_asset(path)
            assert t,path
            sampler=getattr(u.MaterialSamplerType,'SAMPLERTYPE_'+kind)
            self.cache[alias]=self.make('TextureObject' if raw else 'TextureSample',texture=t,sampler_type=sampler)
        return self.cache[alias]
    def custom(self,n,code,title,**params):
        pins=[]
        for k in params:
            p=u.CustomInput()
            p.set_editor_property('input_name',k)
            pins.append(p)
        node=self.make('Custom',inputs=pins,output_type=getattr(u.CustomMaterialOutputType,'CMOT_FLOAT'+str(n)),code=code,description=title)
        for name,value in params.items():self.link(value,node,name)
        return node
    def result(self,prop,n,code,title,**params):
        self.output(prop,self.custom(n,code,title,**params))
    def finish(self):
        M.layout_material_expressions(self.m)
        M.recompile_material(self.m)
        assert E.save_loaded_asset(self.m,False),self.key
        return self.m
def materials():
    table=json.loads((ROOT/'SourceAssets/Architecture/palette.json').read_text())
    colors={}
    for k,h in table['srgb'].items():
        rgb=[int(h[j:j+2],16)/255 for j in [0,2,4]]
        colors[k]=tuple(v/12.92 if v<.04045 else ((v+.055)/1.055)**2.4 for v in rgb)
    return colors,table['emission']
CHANNELS={'diff':'COLOR','nor_dx':'NORMAL','rough':'MASKS'}
def texture_name(key,suffix):return BASE+'/Textures/T_'+key+'_'+suffix
LIB=ROOT/'SourceAssets/Materials'
LEGACY=('stone_tiles','medieval_blocks_03','stone_tile_wall','weathered_brown_planks','rock_face')
def import_tex():
    tasks=[];rows=[]
    pending=sorted(f.parent.name for f in LIB.glob('*/provenance.json'))
    for key in [*LEGACY,*pending]:
        origin=SOURCE if key in LEGACY else LIB
        info=json.loads((origin/key/'provenance.json').read_text(encoding='utf8'))
        assert info['license']=='CC0-1.0',key
        maps=dict(CHANNELS)
        if any(f['path'].endswith('_disp_2k.png') for f in info['files']) and origin==LIB:
            maps['disp']='MASKS'
        for suffix,typ in maps.items():
            path=texture_name(key,suffix)
            source=origin/key/(key+'_'+suffix+'_2k.png')
            row=next(f for f in info['files'] if f['path'].endswith('/'+source.name))
            h=hashlib.sha256(source.read_bytes()).hexdigest()
            assert h==row['sha256'],source
            rows.append(dict(asset=path,source=row['path'],url=row['url'],page=info['page'],grant=info['license'],type=typ,sha256=h))
            if E.does_asset_exist(path):continue
            t=u.AssetImportTask()
            t.filename=str(source);t.destination_path=BASE+'/Textures'
            t.destination_name=path.split('/')[-1]
            t.automated=True;t.save=True;t.replace_existing=False
            tasks.append(t)
    if tasks:T.import_asset_tasks(tasks)
    compression={'COLOR':'DEFAULT','NORMAL':'NORMALMAP','MASKS':'MASKS'}
    for r in rows:
        t=u.load_asset(r['asset']);assert t,r['asset']
        t.set_editor_property('srgb',r['type']=='COLOR')
        t.set_editor_property('compression_settings',getattr(u.TextureCompressionSettings,'TC_'+compression[r['type']]))
        t.set_editor_property('lod_group',u.TextureGroup.TEXTUREGROUP_WORLD_NORMAL_MAP if r['type']=='NORMAL' else u.TextureGroup.TEXTUREGROUP_WORLD)
        E.save_loaded_asset(t)
    (ROOT/'SourceAssets/Architecture/surfaces.json').write_text(json.dumps(rows,indent=2))
def fmt(v):return 'float3('+','.join(f'{x:.6f}' for x in v)+')'
def mapset(g,asset):
    return [g.tex(texture_name(asset,slot),CHANNELS[slot]) for slot in CHANNELS]
