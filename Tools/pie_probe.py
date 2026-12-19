"""Exercise an unmodified editor's PIE controls and HUD in a temporary scene."""
import unreal as u
import time, json, traceback
from pathlib import Path
root=Path(__file__).resolve().parents[1]
out=root/'QA/pie_probe.json'
K=u.SystemLibrary
P=u.EditorPythonScripting
G=u.GameplayStatics
L=u.get_editor_subsystem(u.LevelEditorSubsystem)
D=u.get_editor_subsystem(u.EditorActorSubsystem)
E=u.get_editor_subsystem(u.UnrealEditorSubsystem)
begin=time.monotonic()
state={'events':[]}
def mark(step,**kwargs):
    state['events'].append(dict(sec=round(time.monotonic()-begin,3),step=step,**kwargs))
    out.write_text(json.dumps(state,indent=1),encoding='utf8')
    u.log('BIAN PIE '+step)
def tagged(cls,xyz,key):
    a=D.spawn_actor_from_class(cls,u.Vector(*xyz),u.Rotator())
    assert a,cls
    a.set_editor_property('tags',[u.Name(key)])
    return a
def key(name):
    k=u.Key()
    k.set_editor_property('key_name',u.Name(name))
    return k
def prepare():
    W=u.EditorLoadingAndSavingUtils.new_blank_map(False)
    floor=tagged(u.StaticMeshActor,(0,0,-50),'Floor')
    floor.static_mesh_component.set_static_mesh(u.load_asset('/Engine/BasicShapes/Cube.Cube'))
    floor.set_actor_scale3d(u.Vector(60,40,1))
    start=tagged(u.PlayerStart,(0,-300,130),'Start')
    runner=tagged(u.Character,(0,0,106),'Runner')
    c=runner.mesh
    c.set_skeletal_mesh_asset(u.load_asset('/Game/River/People/FerryRunner/SK_FerryRunner'))
    c.set_relative_location_and_rotation(u.Vector(0,0,-88),u.Rotator(yaw=-90),False,True)
    c.override_animation_data(u.load_asset('/Game/River/People/FerryRunner/Moves/FerryRunnerRest'),True,True,0.,1.)
    cam=tagged(u.CameraActor,(-450,0,212),'Lens')
    D.select_nothing()
    mark('ready',key=str(key('W').export_text()),actor=runner.get_path_name(),slot=u.GameViewportWidgetSlot.__doc__)
def interact(w,pc):
    global actor,cam,startt,overlay
    actor=G.get_all_actors_with_tag(w,'Runner')[0]
    cam=G.get_all_actors_with_tag(w,'Lens')[0]
    old=pc.get_controlled_pawn()
    pc.possess(actor)
    if old:old.set_actor_hidden_in_game(True)
    pc.set_view_target_with_blend(cam,.0)
    actor.mesh.play_animation(u.load_asset('/Game/River/People/FerryRunner/Moves/FerryRunnerWalk'),True)
    startt=G.get_time_seconds(w)
    mark('input',pawn=pc.get_controlled_pawn().get_path_name(),w=pc.is_input_key_down(key('W')),pose=str(actor.get_actor_location()),view=str(pc.get_view_target()))
    try:
        V=u.get_engine_subsystem(u.GameViewportSubsystem)
        overlay=u.TextBlock(outer=pc)
        overlay.set_text('A still morning')
        slot=u.GameViewportWidgetSlot()
        mark('widget',ok=V.add_widget(overlay,slot),viewport=str(V))
    except Exception as e:mark('widget test',message=str(e))
P.set_keep_python_script_alive(True)
phase='prepare'
ticks=0
def close():
    global phase
    if phase=='end':return
    phase='end'
    if L.is_in_play_in_editor():L.editor_request_end_play()
def tick(dt):
    global phase,ticks
    try:
        ticks+=1
        if phase=='end':
            if L.is_in_play_in_editor() and time.monotonic()-begin<96:return
            u.unregister_slate_post_tick_callback(handle)
            P.set_keep_python_script_alive(False)
            mark('finish',ticks=ticks)
            return
        if time.monotonic()-begin>80:raise TimeoutError('PIE stage '+phase)
        if phase=='prepare':
            prepare()
            L.editor_request_begin_play()
            phase='wait'
            return
        world=E.get_game_world()
        if not world or not L.is_in_play_in_editor():return
        pc=G.get_player_controller(world,0)
        if not pc:return
        if phase=='wait':
            interact(world,pc)
            phase='run'
            return
        t=G.get_time_seconds(world)-startt
        if t<2:
            actor.add_movement_input(u.Vector(1,0,0),1.0,True)
        else:
            loc=actor.get_actor_location()
            mark('motion',game_seconds=t,location=[loc.x,loc.y,loc.z],velocity=str(actor.get_velocity()),moved=loc.x>100)
            close()
    except Exception:
        err=traceback.format_exc()
        mark('failed',message=err)
        u.log_error('BIAN PIE FAILED '+err)
        close()
handle=u.register_slate_post_tick_callback(tick)
mark('begin')
