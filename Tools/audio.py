"""Ingest prepared PCM audio, mark ambient loops, and verify asset durations."""
from pathlib import Path
import json,wave,hashlib
import unreal as u
ROOT=Path(__file__).resolve().parents[1]
E=u.EditorAssetLibrary
folder='/Game/River/Audio/'
dest=ROOT/'QA/audio_import.json'
old={r['name']:r for r in json.loads(dest.read_text())} if dest.exists() else {}
settings=json.loads((ROOT/'SourceAssets/Audio/field_manifest.json').read_text())
loops={'S_'+s['name'] for s in settings if s['loop']}
tasks=[];files=[];changed=set()
force='-RetuneAll' in u.SystemLibrary.get_command_line()
for src in sorted((ROOT/'SourceAssets/Audio/Prepared').glob('*.wav')):
    key=src.stem
    with wave.open(str(src),'rb') as w:
        channels=w.getnchannels()
        assert channels==(2 if (key in loops and key!='S_Race') or key=='S_RiverWings' else 1) and w.getsampwidth()==2
        duration=w.getnframes()/w.getframerate()
    h=hashlib.sha256(src.read_bytes()).hexdigest()
    files.append(dict(name=key,channels=channels,wav=src.relative_to(ROOT).as_posix(),sha256=h,loop=key in loops,seconds=duration,asset=folder+key))
    exists=E.does_asset_exist(folder+key)
    if exists and old.get(key,{}).get('sha256')==h:continue
    t=u.AssetImportTask()
    t.filename=str(src)
    t.destination_path=folder[:-1];t.destination_name=key
    t.automated=True;t.save=True;t.replace_existing=True
    tasks.append(t);changed.add(key)
if tasks:u.AssetToolsHelpers.get_asset_tools().import_asset_tasks(tasks)
for t in tasks:
    assert t.imported_object_paths,t.filename
for r in files:
    a=u.load_asset(r['asset'])
    assert a and isinstance(a,u.SoundWave),r['asset']
    def assign(prop,value):
        if force or a.get_editor_property(prop)!=value:
            a.set_editor_property(prop,value)
            changed.add(r['name'])
    def compression(mode):
        if force or a.get_editor_property('sound_asset_compression_type')!=mode:
            a.set_sound_asset_compression_type(mode)
            changed.add(r['name'])
    assign('looping',r['loop'])
    if r['loop']:
        # Maintain phase across a fade and when their gain falls below the audible threshold.
        # Keep the ambient layers in phase through silent stretches.
        assign('loading_behavior',u.SoundWaveLoadingBehavior.FORCE_INLINE)
        r['inline']=a.get_editor_property('loading_behavior')==u.SoundWaveLoadingBehavior.FORCE_INLINE
        assert r['inline']
        compression(u.SoundAssetCompressionType.PROJECT_DEFINED)
        assign('virtualization_mode',u.VirtualizationMode.PLAY_WHEN_SILENT)
        r['stayActive']=a.get_editor_property('virtualization_mode')==u.VirtualizationMode.PLAY_WHEN_SILENT
        assert r['stayActive']
    # Speech, close handwork, ball strikes and steps must start even on
    # their first play. Measured >120 ms of cold-start lag on the flags.
    short = not r['loop'] and r['seconds'] <= 4.75
    if short or r['name'].startswith('VO_') or r['name'] in {'S_KingfisherReed','S_KingfisherDrum','S_AmberCascade','S_AzureCascade','S_Tinder','S_Float','S_RiverWings','S_FestivalWind','S_CopperFall','S_JadeFall'}:
        # Keep the absolute musical and hydraulic cues available on a cold first play.
        assign('loading_behavior',u.SoundWaveLoadingBehavior.FORCE_INLINE)
        compression(u.SoundAssetCompressionType.PCM)
        r['inline']=a.get_editor_property('loading_behavior')==u.SoundWaveLoadingBehavior.FORCE_INLINE
        assert r['inline']
        r['pcm']=True
    r['engineDuration']=float(a.get_editor_property('duration'))
    assert abs(r['engineDuration']-r['seconds'])<.12,r
    if r['name'] in changed: E.save_loaded_asset(a,False)
cast={x['id'] for x in json.loads((ROOT/'Content/River/Data/Riverfolk.json').read_text())['residents']}
assert {'VO_'+k for k in cast}.issubset({s['name'] for s in files})
extra=json.loads((ROOT/'Content/River/Data/Responses.json').read_text())
assert all(row['owner'] in cast and any('一'<=c<='鿿' for c in row['subtitle']) and
           not any(c.isascii() and c.isalpha() for c in row['subtitle']) for row in extra.values())
assert {'VO_'+k for k in extra}.issubset({s['name'] for s in files})
kitchen=set(json.loads((ROOT/'Design/TwoBanks/Voices.json').read_text(encoding='utf8')))
assert not kitchen.intersection(cast.union(extra))
assert {'VO_'+k for k in kitchen}.issubset({s['name'] for s in files})
assert len(files)==len(cast)+len(settings)+len(extra)+len(kitchen),len(files)
assert {r['name'] for r in files if r['name'].startswith('S_')}=={'S_'+row['name'] for row in settings}
dest.write_text(json.dumps(files,indent=1))
u.log('BIAN audio clip verification '+str(len(files))+' written '+str(len(changed)))
