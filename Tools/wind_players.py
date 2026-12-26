"""UE editor import of the instrumental loops. Reruns skip unchanged masters."""
from pathlib import Path
import json
import hashlib
import wave
import unreal as u

root=Path(__file__).resolve().parents[1]
E=u.EditorAssetLibrary
dest='/Game/River/Score'
if not E.does_directory_exist(dest):E.make_directory(dest)
ledger=json.loads((root/'Design/Voices/Score.json').read_text(encoding='utf8'))
ledger+=json.loads((root/'Design/Voices/Evening.json').read_text(encoding='utf8'))
assert len(ledger)==8
report=[]
for piece in ledger:
    asset=root/'SourceAssets/Audio/Score'/piece['file']
    with wave.open(str(asset),'rb') as w:
        assert (w.getnchannels(),w.getframerate(),w.getnframes())==(2,piece['rate'],piece['samples'])
    h=hashlib.sha256(asset.read_bytes()).hexdigest()
    assert h==piece['sha256']
    path=dest+'/'+asset.stem
    sound=u.load_asset(path) if E.does_asset_exist(path) else None
    if not sound or E.get_metadata_tag(sound,'Bian.Loop')!=h:
        job=u.AssetImportTask()
        job.automated=True
        job.filename=str(asset)
        job.destination_path=dest
        job.destination_name=asset.stem
        job.replace_existing=True
        job.save=False
        u.AssetToolsHelpers.get_asset_tools().import_asset_tasks([job])
        assert job.imported_object_paths,path
        sound=u.load_asset(path)
        sound.set_editor_property('looping',True)
        sound.set_editor_property('virtualization_mode',u.VirtualizationMode.PLAY_WHEN_SILENT)
        sound.set_editor_property('loading_behavior',u.SoundWaveLoadingBehavior.FORCE_INLINE)
        sound.set_sound_asset_compression_type(u.SoundAssetCompressionType.BINK_AUDIO)
        sound.set_editor_property('compression_quality',84)
        E.set_metadata_tag(sound,'Bian.Loop',h)
        assert E.save_loaded_asset(sound,False),path
    assert sound.get_editor_property('looping')
    assert sound.get_editor_property('virtualization_mode')==u.VirtualizationMode.PLAY_WHEN_SILENT
    secs=float(sound.get_editor_property('duration'))
    assert abs(secs-piece['samples']/piece['rate'])<.072,(path,secs)
    report.append(dict(name=path,duration=secs,sha256=h))
    u.log('BIAN loop '+path+' '+str(secs))
(root/'QA/score_import.json').write_text(json.dumps(report,indent=1))
u.log('BIAN music import complete')
