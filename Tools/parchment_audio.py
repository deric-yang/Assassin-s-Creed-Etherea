"""Import individual recorded lines. Leave the street and music banks untouched.
Run in the Unreal Python commandlet. Do not read any remote files.
"""
from pathlib import Path
import hashlib
import json
import sys
import wave
import unreal as u
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'Tools'))
from visitor_index import recordings,visitor_data
sources=list(recordings())
expected=visitor_data()['seconds']
assert len(sources)==len(expected)
E=u.EditorAssetLibrary
factory=u.AssetToolsHelpers.get_asset_tools()
folder='/Game/River/Visitors'
if not E.does_directory_exist(folder): E.make_directory(folder)
out=[]
written=0
# Limit how many WAV import buffers have to coexist with the editor.
for i in range(0,len(sources),32):
    pack=sources[i:i+32]
    jobs=[]
    for row in pack:
        k=row['key']
        src=ROOT/'SourceAssets/Audio/Visitors'/('VO_'+k+'.wav')
        target=folder+'/VO_'+k
        h=hashlib.sha256(src.read_bytes()).hexdigest()
        assert h==row['wav'] and k in expected,k
        with wave.open(str(src),'rb') as w:
            assert (w.getnchannels(),w.getframerate(),w.getsampwidth())==(1,24000,2),k
            assert abs(expected[k]-w.getnframes()/24000.)<.006,k
        prev=u.load_asset(target) if E.does_asset_exist(target) else None
        if prev and E.get_metadata_tag(prev,'Bian.Read')==h:continue
        job=u.AssetImportTask()
        job.filename=str(src)
        job.destination_path=folder
        job.destination_name=src.stem
        job.automated=True
        job.save=False
        job.replace_existing=True
        jobs.append(job)
    if jobs:
        factory.import_asset_tasks(jobs)
        assert all(j.imported_object_paths for j in jobs)
    for row in pack:
        k=row['key']
        path=folder+'/VO_'+k
        a=u.load_asset(path)
        assert isinstance(a,u.SoundWave),k
        if E.get_metadata_tag(a,'Bian.Read')!=row['wav']:
            # Dialogue is loaded by utterance. Keep a selected line resident
            # for the duration of the question and release it upon dismissal.
            a.set_editor_property('looping',False)
            a.set_editor_property('loading_behavior',u.SoundWaveLoadingBehavior.FORCE_INLINE)
            a.set_sound_asset_compression_type(u.SoundAssetCompressionType.BINK_AUDIO)
            a.set_editor_property('compression_quality',83)
            E.set_metadata_tag(a,'Bian.Read',row['wav'])
            assert E.save_loaded_asset(a,False),k
            written+=1
        dur=float(a.get_editor_property('duration'))
        assert abs(dur-expected[k])<.072,(k,dur,expected[k])
        assert not a.get_editor_property('looping')
        assert a.get_editor_property('loading_behavior')==u.SoundWaveLoadingBehavior.FORCE_INLINE
        out.append(dict(clip=k,path=path,duration=dur,source=row['wav']))
    u.log('BIAN visitors checked '+str(len(out))+' written '+str(written))
    if i%160==128:u.SystemLibrary.collect_garbage()
(ROOT/'QA/visitor_import.json').write_text(json.dumps(out,indent=1))
u.log('BIAN visitor audio complete '+str(len(out)))
