"""One recorded ElevenLabs sound request; never retries a paid submission."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import urllib.error
import urllib.request

parser=argparse.ArgumentParser()
parser.add_argument('--request',type=Path,required=True)
parser.add_argument('--output',type=Path,required=True)
args=parser.parse_args()
skill=Path.home()/'.codex/skills/elevenlabs-voice/scripts/elevenlabs.py'
spec=importlib.util.spec_from_file_location('voice_skill',skill)
voice=importlib.util.module_from_spec(spec)
spec.loader.exec_module(voice)
payload=json.loads(args.request.read_text(encoding='utf-8'))
if not isinstance(payload.get('text'),str) or not payload['text'].strip():
    raise SystemExit('Non-empty text is required')
duration=payload.get('duration_seconds')
if duration is not None and not 0.5 <= duration <= 30:
    raise SystemExit('Duration is outside the documented range')
record=voice.reserve(args.output,payload)
req=urllib.request.Request('https://api.elevenlabs.io/v1/sound-generation?output_format=mp3_44100_128',
    data=json.dumps(payload).encode(),headers={'xi-api-key':voice.credential(),'Content-Type':'application/json'})
try:
    with urllib.request.build_opener(voice.NoRedirect()).open(req,timeout=120) as response:
        audio=response.read()
        headers=response.headers
except (urllib.error.URLError,TimeoutError) as error:
    code=getattr(error,'code','network')
    raise SystemExit(f'SFX request did not complete locally ({code}). Keep reservation; check provider history before any retry.') from None
if len(audio)<100:
    raise SystemExit('Unexpected audio length; reservation retained')
with args.output.open('xb') as output:
    output.write(audio)
meta={'state':'completed','request':payload,'bytes':len(audio),'sha256':hashlib.sha256(audio).hexdigest(),
      'request_id':headers.get('request-id'),'character_cost':headers.get('character-cost')}
record.write_text(json.dumps(meta,indent=2),encoding='utf-8')
print(json.dumps({'output':str(args.output),'bytes':len(audio),'character_cost':meta['character_cost'],'sha256':meta['sha256']},indent=2))
