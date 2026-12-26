"""Run in UnrealEditor-Cmd on its own project. Do not overwrite other project's maps."""
import json,sys
import unreal as u
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'Tools'))
from town import START, Layout
town=Layout()
import precincts
precincts.export()
OPTIONS=u.SystemLibrary.get_command_line()
TRIAL='-Trial' in OPTIONS
ART='-Dressed' in OPTIONS
if not TRIAL:town.write()
else:(ROOT/'QA/layout_trial.json').write_text(json.dumps(vars(town),indent=1),encoding='utf-8')
E=u.EditorAssetLibrary
A=u.get_editor_subsystem(u.EditorActorSubsystem)
T=u.AssetToolsHelpers.get_asset_tools()
M=u.MaterialEditingLibrary
MAP_PATH='/Game/Blockout/L_Trial' if TRIAL else '/Game/River/Maps/L_Bian'
u.EditorLoadingAndSavingUtils.new_blank_map(False)
W=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
def v(p): return u.Vector(*(float(c)*100 for c in p))
def rot(yaw=0,pitch=0,roll=0):return u.Rotator(yaw=yaw,pitch=pitch,roll=roll)
def actor(cls,p=(0,0,0),rotation=None,name='',folder=''):
    a=A.spawn_actor_from_class(cls,v(p),rotation or rot())
    if name:a.set_actor_label(name)
    if folder:a.set_folder_path(folder)
    return a
def load(path):
    q=u.load_asset(path)
    if q is None: raise RuntimeError('Missing '+path)
    return q
def clay(name,color):
    path='/Game/Blockout/M_'+name
    if E.does_asset_exist(path):return load(path)
    m=T.create_asset('M_'+name,'/Game/Blockout',u.Material,u.MaterialFactoryNew())
    c=M.create_material_expression(m,u.MaterialExpressionConstant3Vector,-300,0)
    c.set_editor_property('constant',u.LinearColor(*color,1))
    M.connect_material_property(c,'',u.MaterialProperty.MP_BASE_COLOR)
    if name=='Amber':M.connect_material_property(c,'',u.MaterialProperty.MP_EMISSIVE_COLOR)
    M.recompile_material(m)
    E.save_loaded_asset(m)
    return m
colors={'Street':(.32,.36,.38),'Deck':(.49,.36,.23),'Stone':(.33,.34,.34),'Brick':(.18,.22,.24),
        'Tile':(.057,.082,.10),'Lime':(.55,.53,.48),'Timber':(.17,.10,.065),'Amber':(3,.9,.12),
        'Straw':(.67,.45,.12),'Vermilion':(.35,.09,.06),'Water':(.04,.16,.20)}
MATS={k:load('/Game/River/Surfaces/M_'+k) if ART else clay(k,c) for k,c in colors.items()}
if ART:
    for key in ['Deck','Timber']:MATS[key]=load('/Game/River/Surfaces/M_'+key+'World')
cube=load('/Engine/BasicShapes/Cube.Cube')
def shape(name,p,size,material,yaw=0,pitch=0,roll=0,mesh=None,block=True,folder='City',hidden=False):
    a=actor(u.StaticMeshActor,p,rot(yaw,pitch,roll),name,folder)
    c=a.static_mesh_component
    c.set_static_mesh(mesh or cube)
    if material: c.set_material(0,material)
    a.set_actor_scale3d(u.Vector(*size))
    if not block:
        c.set_collision_profile_name('NoCollision')
        c.set_collision_enabled(u.CollisionEnabled.NO_COLLISION)
    if name=='Fork_Span':
        a.set_editor_property('tags',['RiverSpan'])
    if name=='Farm_Brink':
        a.set_editor_property('tags',['RiverBoundary'])
        c.set_collision_profile_name('RiverBoundary')
        assert str(c.get_collision_profile_name())=='RiverBoundary'
        hidden=True
    if hidden:
        a.set_actor_hidden_in_game(True)
        c.set_cast_shadow(False)
        c.set_editor_property('visible',False)
        c.set_editor_property('affect_distance_field_lighting',False)
        c.set_editor_property('visible_in_ray_tracing',False)
        # Component visibility keeps collision volumes out of both the scene and game.
    return a
for row in town.boxes:
    hide=ART and not row['dress']
    if hide and not row['block']:continue
    shape(row['name'],row['p'],row['size'],MATS[row['mat']],row['yaw'],row['pitch'],block=row['block'],
          folder='Physics' if hide else 'Footprint/'+row['name'].split('_')[0],hidden=hide)
# The two diagonal channels retain exactly the same vertices during
# dressing. A stone lip and piling are decorative, never a hidden wall.
shelf=load('/Game/River/Kit/SM_ForkShelf')
assert shelf.get_editor_property('body_setup').get_editor_property('collision_trace_flag')==u.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE
shape('ForkShelf',(0,0,0),(1,1,1),MATS['Street'],mesh=shelf,folder='Footprint/Boatyards')
from town import WATER
shape('ForkRun',(0,0,WATER),(1,1,1),None if ART else MATS['Water'],
      mesh=load('/Game/River/Kit/SM_ForkRun'),block=False,folder='Footprint/Boatyards')
quay=load('/Game/River/Kit/SM_BowGround')
assert quay.get_editor_property('body_setup').get_editor_property('collision_trace_flag')==u.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE
shape('BowGround',(0,0,0),(1,1,1),None if ART else MATS['Street'],mesh=quay,folder='Footprint/Boatyards')
shape('BowWater',(0,0,WATER),(1,1,1),None if ART else MATS['Water'],
      mesh=load('/Game/River/Kit/SM_BowWater'),block=False,folder='Footprint/Boatyards')
if TRIAL:
    # New paths can run directly on a bare slope. Use exactly the same
    # registered triangulation for the greybox and the dressed game.
    ground=load('/Game/River/Kit/SM_FenContact')
    shape('FenWalks',(0,0,0),(1,1,1),None,mesh=ground,block=True,folder='Physics',hidden=True)
actor(u.PlayerStart,START,rot(2),'Arrival','Story')
sun=actor(u.DirectionalLight,(0,0,80),rot(-48,-35),'Cloud break','Light')
sun.light_component.set_mobility(u.ComponentMobility.MOVABLE)
sun.light_component.set_editor_property('intensity',5.0)
sun.light_component.set_editor_property('atmosphere_sun_light',True)
sun.light_component.set_light_color(u.LinearColor(.77,.84,1))
sky=actor(u.SkyLight,(0,0,100),name='Sky fill',folder='Light')
sky.light_component.set_mobility(u.ComponentMobility.MOVABLE)
sky.light_component.set_editor_property('real_time_capture',True)
sky.light_component.set_editor_property('intensity',1.5)
atmos=actor(u.SkyAtmosphere,folder='Light')
fog=actor(u.ExponentialHeightFog,(0,0,0),name='Canal haze',folder='Light')
f=fog.get_component_by_class(u.ExponentialHeightFogComponent)
f.set_editor_property('fog_density',.015)
f.set_editor_property('fog_height_falloff',.25)
f.set_editor_property('start_distance',1200)
if ART:
    import runpy
    dressed=runpy.run_path(str(ROOT/'Tools/dress.py'),init_globals=globals().copy())
W.get_world_settings().set_editor_property('kill_z',-3500)
u.get_editor_subsystem(u.UnrealEditorSubsystem).set_level_viewport_camera_info(v((-7.9,-23.82,3.486)),rot(65.22,-2.362))
assert u.EditorLoadingAndSavingUtils.save_map(W,MAP_PATH)
u.EditorLoadingAndSavingUtils.save_dirty_packages(True,True)
report=dict(map=MAP_PATH,dressed=ART,actors=len(A.get_all_level_actors()),collision_shapes=sum(r['block'] for r in town.boxes)+(len(dressed['plan'].solids) if ART else 0),shops=len(town.shops),stalls=len(town.stands))
(ROOT/'QA'/('level_trial.json' if TRIAL else ('level_art.json' if ART else 'level_grey.json'))).write_text(json.dumps(report,indent=2))
u.log('BIAN_BUILD '+str(report))
