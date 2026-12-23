"""Import only the original edited place sounds, with no changes to the score."""
from pathlib import Path
import hashlib
import json
import wave
import unreal as u

root = Path(__file__).resolve().parents[1]
editor = u.EditorAssetLibrary
factory = u.AssetToolsHelpers.get_asset_tools()
output = '/Game/River/Audio'
rows = json.loads((root/'Design/Voices/InkField.json').read_bytes())['edits']
assert len(rows) == 15
for item in rows:
    name = 'S_'+item['key']
    file = root/'SourceAssets/Audio/InkField/Edits'/(name+'.wav')
    assert hashlib.sha256(file.read_bytes()).hexdigest() == item['wav']
    with wave.open(str(file), 'rb') as w:
        assert (w.getframerate(), w.getnchannels(), w.getnframes()) == (32000, 1, item['size'])
    path = output+'/'+name
    repeat = item['overlap'] > 0
    src = u.load_asset(path) if editor.does_asset_exist(path) else None
    if not src or editor.get_metadata_tag(src, 'Bian.InkField') != item['wav']:
        job = u.AssetImportTask()
        job.automated = True
        job.save = False
        job.filename = str(file)
        job.destination_path = output
        job.destination_name = name
        job.replace_existing = True
        factory.import_asset_tasks([job])
        assert job.imported_object_paths, path
        src = u.load_asset(path)
        src.set_editor_property('looping', repeat)
        if repeat:
            src.set_editor_property('virtualization_mode', u.VirtualizationMode.PLAY_WHEN_SILENT)
        src.set_editor_property('loading_behavior', u.SoundWaveLoadingBehavior.FORCE_INLINE)
        src.set_sound_asset_compression_type(u.SoundAssetCompressionType.BINK_AUDIO)
        src.set_editor_property('compression_quality', 90)
        editor.set_metadata_tag(src, 'Bian.InkField', item['wav'])
        assert editor.save_loaded_asset(src, False), path
    assert src.get_editor_property('looping') == repeat
    assert abs(src.get_editor_property('duration')-item['size']/32000.) < .053
    u.log('BIAN place sound '+name)
