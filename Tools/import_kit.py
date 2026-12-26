"""Import measured Blender meshes directly with Interchange. Verify slot mapping and pivot at source scale."""
import unreal as u, json, hashlib, re, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'Tools'))
OUT=ROOT/'SourceAssets/Architecture'
kit=json.loads((OUT/'kit.json').read_text())
E=u.EditorAssetLibrary
A=u.AssetToolsHelpers.get_asset_tools()
MANAGER=u.InterchangeManager.get_interchange_manager_scripted()
CLI=u.SystemLibrary.get_command_line()
from canopy import FOLIAGE,LEAVES
from mason_skins import stonework,bind,stones
if '-CutStone' in CLI:stones()
BRUSH='-BrushOnly' in CLI
RAW='-RawKit' in CLI
FORCE='-RebuildKit' in CLI
GALLERY='-KitTest' in CLI
BASE='/Game/Proof' if GALLERY else '/Game/River/Kit'
dest=ROOT/'QA'/('kit_test.json' if GALLERY else 'kit_import.json')
past=json.loads(dest.read_text()) if dest.exists() else {}
def show(a):return [a.x,a.y,a.z]
# A river crossing can put a movable hull directly under the player
# before Nanite has fetched the fine pages. Keep the moving rails, cargo,
# oar and the mooring net available on the first visible frame. Budgets
# are per unique hull asset, shared by all instances in the fleet.
RESIDENT=set('PassageBoat PassageBridge PassageSeat Scull Barge Ferry Tidegrain GrainLighter ClothBoat FishingDory WickerBoat HerringNet '
             'QuayLine WharfFloor0 WharfFloor1 WharfFloor2 WaterStair WharfBeacon Pier WharfLip WharfStone AcademyPendents'.split())
cache={}
def color(name):
    if name not in cache:
        cache[name]=u.load_asset('/Game/River/Surfaces/'+(name if name.startswith('MI_') else 'M_'+name))
        if not cache[name]:raise RuntimeError('Missing surface '+name)
    return cache[name]
def one(k,entry):
    name='SM_'+k
    package=BASE+'/'+name
    glb=OUT/(name+'.glb')
    source=entry['sha256']
    assert hashlib.sha256(glb.read_bytes()).hexdigest()==source
    exists=E.does_asset_exist(package)
    old=past.get(k,{})
    from placement import EFFECTS
    # Silk has bounded WPO. The wood around it also uses Nanite.
    roof_contact=k.endswith('TopWalk') or (k.startswith('Blaze') and k.endswith('Walk'))
    dynamic=k.startswith(('RidgeFoot','Pitch')) or roof_contact or k in EFFECTS or entry['category']=='breeze' or k in ('ForkRun','BowWater','StoneRecord','SlopeContact','RidgeContact','FenContact','FenInlet','ForkShelf','BowGround','Shale','Limestone','CloudSpur')
    cloth='FloatingSilk' in entry['slots']
    held=k in RESIDENT or (entry['category'] in ('college','cloister') and k!='SnowRoof')
    bound_slots=(not held or old.get('minimum_kb')==4096) and (not old.get('retired_slots') or old.get('inactive_remapped'))
    if stonework(k) and not RAW and not old.get('hewn'):bound_slots=False
    if k in FOLIAGE and not RAW and (BRUSH or not old.get('veiled')):bound_slots=False
    if exists and bound_slots and not FORCE and old.get('sha256')==source and (old.get('applied') or RAW) and (not dynamic or old.get('non_nanite')) and (not cloth or old.get('silk_nanite')):
        return old
    # A fresh checkout includes the baked meshes but not the local QA
    # ledger. Interchange may keep a retired slot so old level overrides
    # retain their indices. Trust only slots on the pre-import asset.
    prior_slots=set(old.get('slots',[])+old.get('retired_slots',[]))
    if exists and not old:
        existing=u.load_asset(package)
        prior_slots={str(s.get_editor_property('material_slot_name')) for s in existing.static_materials}
        prior_slots={re.sub(r'_\d+$','',s).removeprefix('Mat_') for s in prior_slots}
    if not exists or FORCE or old.get('sha256',source)!=source:
        pipe=u.InterchangeGenericAssetsPipeline()
        pipe.set_editor_property('asset_name',name)
        pipe.set_editor_property('import_offset_uniform_scale',1.0)
        pipe.mesh_pipeline.set_editor_property('import_static_meshes',True)
        pipe.mesh_pipeline.set_editor_property('import_skeletal_meshes',False)
        pipe.mesh_pipeline.set_editor_property('collision',False)
        pipe.material_pipeline.set_editor_property('import_materials',False)
        pipe.animation_pipeline.set_editor_property('import_animations',False)
        params=u.ImportAssetParameters()
        params.is_automated=True;params.replace_existing=exists
        params.override_pipelines=[u.SoftObjectPath(pipe.get_path_name())]
        assert MANAGER.import_asset(BASE,u.InterchangeManager.create_source_data(str(glb)),params),name
    mesh=u.load_asset(package)
    assert mesh,package
    if dynamic or cloth or held:
        nan=mesh.get_editor_property('nanite_settings')
        if held:
            assert not dynamic
            u.log_warning('BIAN hull '+k+' nanite='+str(nan.get_editor_property('enabled')))
            nan.set_editor_property('target_minimum_residency_in_kb',4096)
        if dynamic or cloth:nan.set_editor_property('enabled',cloth)
        if cloth or held:
            # Keep the same source and proxy silhouette. Thin rolled edges
            # on a long frame otherwise move when the fallback is reduced.
            nan.set_editor_property('fallback_target',u.NaniteFallbackTarget.PERCENT_TRIANGLES)
            nan.set_editor_property('fallback_percent_triangles',1.0)
            nan.set_editor_property('fallback_relative_error',0.)
            nan.set_editor_property('position_precision',4)
        mesh.set_editor_property('nanite_settings',nan)
    if held:
        assert mesh.get_editor_property('nanite_settings').get_editor_property('target_minimum_residency_in_kb')==4096,k
    bound=mesh.get_bounds()
    lo=show(bound.origin-bound.box_extent)
    hi=show(bound.origin+bound.box_extent)
    actual=[str(s.get_editor_property('material_slot_name')) for s in mesh.static_materials]
    u.log_warning('KITCHECK '+k+' '+str(actual)+' '+str([lo,hi]))
    # Interchange retains the previous material indices when an existing
    # module loses a surface. Verify each rendered section still maps to
    # a live material. Do not change indices held by placed components.
    retired=[]
    used=set(range(len(actual)))
    if len(actual)!=len(entry['slots']):
        assert exists and len(actual)>len(entry['slots']),(actual,entry['slots'])
        service=u.get_editor_subsystem(u.StaticMeshEditorSubsystem) or u.get_default_object(u.StaticMeshEditorSubsystem)
        used={service.get_lod_material_slot(mesh,0,i) for i in range(mesh.get_num_sections(0))}
        assert -1 not in used and len(used)==len(entry['slots']),(used,entry['slots'])
    translate=[]
    for i,s in enumerate(actual):
        clean=re.sub(r'_\d+$','',s).removeprefix('Mat_')
        if i not in used:
            assert clean in prior_slots,s
            retired.append(clean)
        else:assert clean in entry['slots'],s
        translate.append(clean)
    if not RAW:
        slots=list(mesh.static_materials)
        # Nanite validates every material on the asset, even those for
        # which Interchange has retained an unused slot. Keep its name
        # and index but bind it to an already validated live surface.
        first=translate[min(used)]
        bound_keys=[key if i in used else first for i,key in enumerate(translate)]
        if k in FOLIAGE:bound_keys=['Veil'+x if x in LEAVES else x for x in bound_keys]
        bound_keys=[bind(k,key) for key in bound_keys]
        for slot,key in zip(slots,bound_keys):
            slot.set_editor_property('material_interface',color(key))
        mesh.set_editor_property('static_materials',slots)
        for i,key in enumerate(bound_keys):assert mesh.get_material(i)==color(key),(name,key)
    live=[translate[i] for i in sorted(used)]
    assert sorted(live)==sorted(entry['slots']),(live,entry['slots'])
    error=max(abs(a*100-b) for a,b in zip(entry['min']+entry['max'],lo+hi))
    assert error<.4,(name,'oversize',error)
    if k.startswith(('RidgeFoot','Pitch')) or roof_contact or k in ('SlopeContact','RidgeContact','FenContact','FenInlet','ForkShelf','BowGround','Shale','Limestone','CloudSpur'):
        body=mesh.get_editor_property('body_setup')
        body.set_editor_property('collision_trace_flag',u.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
        body.set_editor_property('double_sided_geometry',True)
    assert E.save_loaded_asset(mesh,False),name
    return dict(source=glb.relative_to(ROOT).as_posix(),sha256=source,asset=package,slots=live,retired_slots=retired,
                mincm=lo,maxcm=hi,bounds_error_cm=error,applied=not RAW,hewn=(stonework(k) and not RAW),inactive_remapped=not RAW,non_nanite=dynamic,silk_nanite=cloth,minimum_kb=4096 if held else 0,veiled=(k in FOLIAGE and not RAW))
if BRUSH and not RAW:
    from canopy import leaf
    for surface in LEAVES:leaf(surface,near=True)
subset=re.search(r'-KitOnly=([A-Za-z_0-9,]+)',CLI)
for k,entry in kit.items():
    if subset and k not in subset.group(1).split(','):continue
    if BRUSH and k not in FOLIAGE:continue
    if (entry['category']=='proof')!=GALLERY:continue
    past[k]=one(k,entry)
    dest.write_text(json.dumps(past,indent=1))
u.EditorLoadingAndSavingUtils.save_dirty_packages(True,True)
u.log('BIAN KIT assets '+str(len(past)))
