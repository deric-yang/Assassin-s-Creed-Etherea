"""Use ./Tools/ue.ps1 reed_export.py to recover dialogue and score sources.

Only use Unreal's source SoundWave export. Do not substitute compressed game
output for the archival masters or import anything into the editor.
"""
from array import array
import hashlib
import io
import json
from pathlib import Path
import re
import sys
import tempfile
import wave

import unreal


def export(destination, group, stem):
    clip = unreal.load_asset(f'/Game/River/{group}/{stem}')
    if not isinstance(clip, unreal.SoundWave):
        raise ValueError('Missing SoundWave ' + stem)
    path = destination / (stem + '.wav')
    task = unreal.AssetExportTask()
    task.object = clip
    task.filename = path.as_posix()
    task.automated = True
    task.prompt = False
    # Unique temporary destination. Do not compare with a nonexistent file.
    task.replace_identical = True
    if not unreal.Exporter.run_asset_export_task(task) or not path.is_file():
        raise RuntimeError('WAV export failed for ' + stem)

    # RIFF chunk order is not guaranteed across editor versions. The source
    # manifest hashes a bare PCM WAV made by Python's wave writer.
    output = io.BytesIO()
    with wave.open(str(path), 'rb') as sound, wave.open(output, 'wb') as result:
        result.setparams(sound.getparams())
        result.writeframes(sound.readframes(sound.getnframes()))
    return output.getvalue()


def match_master(path, original, exported):
    """Authoring only. A PCM import can round a loud sample toward zero by one."""
    master = path.read_bytes()
    if hashlib.sha256(master).hexdigest() != original:
        raise ValueError('Changed master for ' + path.name)
    count = 0
    lowest = 32768
    with wave.open(io.BytesIO(master), 'rb') as dry, wave.open(io.BytesIO(exported), 'rb') as copy:
        if dry.getparams() != copy.getparams() or dry.getsampwidth() != 2:
            raise ValueError('Different number of samples, channels or frequency for ' + path.name)
        while True:
            a, b = dry.readframes(16384), copy.readframes(16384)
            if not a:
                break
            if a == b:
                continue
            for x, y in zip(array('h', a), array('h', b), strict=True):
                if x == y:
                    continue
                if abs(x - y) != 1 or abs(y) >= abs(x):
                    raise ValueError(f'Mismatched audio in {path.name}: {x}, {y}')
                count += 1
                lowest = min(lowest, abs(x))
    if count and lowest < 16000:
        raise ValueError(f'Rounding outside observed high-level range in {path.name}: {lowest}')
    return {'master': original, 'editor': hashlib.sha256(exported).hexdigest(), 'adjusted': count}


def recover():
    root = Path(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()))
    sys.path.insert(0, str(root/'Tools'))
    from visitor_index import recordings, editor_digest

    flags = unreal.SystemLibrary.get_command_line().split()
    matching = '-MatchMasters' in flags
    audit = matching or '-CheckAllVoices' in flags
    registry = {}
    takes = [take for take in recordings() if audit or take['key'].startswith('Q')]
    music = json.loads((root/'Design/Voices/Score.json').read_text(encoding='utf-8-sig'))
    music.extend(json.loads((root/'Design/Voices/Evening.json').read_text(encoding='utf-8-sig')))
    records = [('Visitors', 'VO_' + row['key'], row['wav']) for row in takes]
    records.extend(('Score', 'SW_' + row['name'], row['sha256']) for row in music)
    if len(records) != len({name for _, name, _ in records}):
        raise ValueError('Duplicated recording')
    folder = root/'Saved/Listening'
    folder.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        for group, name, digest in records:
            if not re.fullmatch(r'VO_[MQDP][A-Za-z0-9]+|SW_[A-Za-z]+', name):
                raise ValueError('Unexpected recording name')
            source = export(Path(tmp), group, name)
            if matching:
                master_path = root/'SourceAssets/Audio'/group/(name + '.wav')
                registry[name] = match_master(master_path, digest, source)
            elif hashlib.sha256(source).hexdigest() != editor_digest(name, digest):
                raise ValueError('Check the imported audio for ' + name)
            if group == 'Visitors' and not name.startswith('VO_Q'):
                continue
            verified = folder / (name + '.wav')
            if not verified.is_file() or verified.read_bytes() != source:
                verified.write_bytes(source)
    if matching:
        from visitor_index import LINES
        if len(takes) != LINES or len(music) != 8:
            raise ValueError('Need the complete voice list to register this edition')
        record = root/'Design/Voices/Listening.json'
        lines = [json.dumps(name) + ': ' + json.dumps(registry[name]) for name in sorted(registry)]
        data = '{\n ' + ',\n '.join(lines) + '\n}\n'
        record.write_bytes(data.encode('utf-8'))
    unreal.log(f'BIAN verified {len(takes)} dialogue sounds and {len(music)} scores')


recover()
