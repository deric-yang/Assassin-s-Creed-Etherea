"""Open the editor, stage a transient playable scene in memory and run PIE.
No generated gameplay assembly is required for this development path.
"""
import sys,json,time,traceback
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'Tools'))
from tide import *
from river_test import Journey
P=u.EditorPythonScripting
begin=time.monotonic()
group='start'
frames=0
ready=None
runner=None
calls=0
job=None
LIVE=ROOT/'QA/Play'/CASE
LIVE.mkdir(exist_ok=True,parents=True)
def record(event_name,**args):
    item=dict(event=event_name,realtime=round(time.monotonic()-begin,3),frame=frames,**args)
    with (LIVE/'events.jsonl').open('a',encoding='utf8') as f:f.write(json.dumps(item)+'\n')
    out_line(event_name+' '+str(args)[:300])
def scene():
    w=u.EditorLoadingAndSavingUtils.load_map('/Game/River/Maps/L_Bian')
    assert w
    if not NOCAST:
        import river_cast
        river_cast.rehearse()
    if '-RiverClear' not in CMD:
        import river_sky
        river_sky.stage()
    prep_hero()
    A.select_nothing()
    record('staged',actors=len(A.get_all_level_actors()))
def setup(w,pc):
    global runner,job,ready
    cast=find_all(w)
    runner=Player(w,pc,cast)
    if not NOCAST:
        import river_cast
        runner.crowd=river_cast.Crowd(w,cast)
    if '-RiverClear' not in CMD:
        from river_sky import Weather
        runner.weather=Weather(cast)
    if '-RiverMute' not in CMD:
        from river_mix import Mix
        runner.sound=Mix(runner)
    if not NOWIDGETS:
        from river_ui import Overlay
        runner.hud=Overlay(pc)
    ready=G.get_time_seconds(w)
    if QA:job=Journey(runner,LIVE,record)
    record('possessed',world=w.get_path_name(),pawn=str(runner.a.get_name()),camera=pc.get_view_target().get_name(),tagged=len(cast))
def close():
    global group,ending
    if group=='end':return
    group='end'
    ending=time.monotonic()
    if L.is_in_play_in_editor():L.editor_request_end_play()
busy=False
def tick(wall_delta):
    global group,frames,ready,calls,busy
    # Map load and shader progress can pump a nested Slate tick before the outer callback completes.
    if busy:return
    busy=True
    try:
        frames+=1
        if group=='end':
            if L.is_in_play_in_editor() and time.monotonic()-ending<20:return
            u.unregister_slate_post_tick_callback(handle)
            P.set_keep_python_script_alive(False)
            record('closed',steps=calls)
            return
        if group=='start':
            group='staging'
            scene()
            L.editor_request_begin_play()
            group='request'
            return
        if group=='run' and not L.is_in_play_in_editor():
            record('editor stopped');close();return
        if QA and time.monotonic()-begin>float(arg('RiverTimeout','720')):raise TimeoutError('PIE '+group)
        w=U.get_game_world()
        if not w or not L.is_in_play_in_editor():return
        if group=='request':
            pc=G.get_player_controller(w,0)
            if not pc:return
            setup(w,pc)
            group='run';return
        t=G.get_time_seconds(w)
        dt=t-ready
        if dt<=.00001:return
        ready=t;calls+=1
        dt=clamp(dt,.00001,.124)
        if QA:
            if job.test(dt):close();return
        else:runner.keys_in(dt)
        runner.update(dt)
    except Exception:
        error=traceback.format_exc()
        u.log_error('BIAN PIE FAILED '+error)
        record('failure',error=error)
        close()
    finally:busy=False
P.set_keep_python_script_alive(True)
handle=u.register_slate_post_tick_callback(tick)
record('launch',case=CASE,null_rhi=NOGRAPHICS)
