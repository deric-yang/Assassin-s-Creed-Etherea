"""Rebuild the spoken Clay edition from project takes. No requests to the voice service.

The game keeps its original scene names for save compatibility. Playback IDs
come from the selected recording, never from the old subtitle at that index.
The keys in ClayReadings point back to the original tales production ledger.
"""
import argparse
import json
from pathlib import Path
import tempfile

from conclave import selection
import visitor_voice as studio


def publish(verify):
    folder = studio.RELEASE
    originals = json.loads((folder/'tales.json').read_bytes())
    masters = [r for r in originals if r['key'].startswith('Q2')]
    cuts = json.loads((folder/'Clay.json').read_bytes())
    script = selection('tales2')
    if len(script) != 36 or len(script) != len(masters):
        raise ValueError('Review Clay recording order')
    edition = {}
    versions = set()
    wav_folder = studio.OUT
    # Regenerate into a scratch directory, including during --verify. Keep the
    # checked studio masters immutable and reject any accidental re-edit.
    with tempfile.TemporaryDirectory() as scratch:
        try:
            studio.OUT = Path(scratch)
            for original, line in zip(masters, script):
                old = original['key']
                earlier = cuts.get(old, original)
                key = line['Id']
                if original['voice'] != line['Voice'] or key in versions:
                    raise ValueError('Review actor and script order at ' + old)
                versions.add(key)
                target = wav_folder / ('VO_' + key + '.wav')
                if key == earlier['key']:
                    if earlier['text'] != line['Mandarin'] or studio.digest(target) != earlier['wav']:
                        raise ValueError('Mismatched retained take ' + key)
                    continue
                row = studio.make(line)
                if not row or row['flags'] not in ([], ['listened']):
                    raise ValueError('Cut needs listening ' + key)
                if row['text'] != line['Mandarin'] or row['key'] != key:
                    raise ValueError('Subtitle does not match the take ' + key)
                if not target.exists() and not verify:
                    with target.open('xb') as stream:
                        stream.write((studio.OUT/target.name).read_bytes())
                if studio.digest(target) != row['wav']:
                    raise ValueError('Different master under the same name ' + key)
                edition[old] = row
        finally:
            studio.OUT = wav_folder
    if len(edition) != 33:
        raise ValueError('Recheck retained lines and the resolved endings')
    ledger = folder/'ClayReadings.json'
    body = (json.dumps(edition, ensure_ascii=False, indent=1)+'\n').encode('utf8')
    if verify:
        if ledger.read_bytes() != body:
            raise ValueError('Changed Clay reading ledger')
    else:
        ledger.write_bytes(body)
    duration = sum(r['duration'] for r in edition.values())
    print(f'{len(edition)} new spoken readings, {duration:.2f} seconds, {len(versions)} distinct performances')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--verify', action='store_true')
    publish(parser.parse_args().verify)
