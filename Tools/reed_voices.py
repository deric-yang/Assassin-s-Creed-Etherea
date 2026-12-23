"""Publish the optional single-file listening edition of the six real walks.

The field book records one outcome per story. Keep speech, in-game pictures
and album leaves sealed until the reader opens the current stop.
"""
import argparse
import hashlib
import io
import json
from pathlib import Path
import re
import subprocess
import wave

from imageio_ffmpeg import get_ffmpeg_exe
from PIL import Image

from airbook import audio_source, url
from reed_walk import DATA, ROOT, compose, gather, line_cast, read_json, readings, steps_for


def transcode(content, *args):
    # Discard all workstation and third-party metadata when making listening copies.
    return subprocess.run([
        get_ffmpeg_exe(), '-nostdin', '-hide_banner', '-loglevel', 'error',
        '-threads', '1', '-i', 'pipe:0', '-map_metadata', '-1',
        '-filter_threads', '1', '-threads', '1', *args, 'pipe:1'
    ], input=content, stdout=subprocess.PIPE, check=True).stdout


def frame(file, panel=False):
    image = file.read_bytes()
    wanted = (1536, 1024) if panel else (1600, 900)
    with Image.open(io.BytesIO(image)) as original:
        if original.format != 'PNG' or original.size != wanted:
            raise ValueError(f'Expected {wanted} PNG for {file.name}')
        original.verify()
    jpg = transcode(image, '-frames:v', '1', '-c:v', 'mjpeg', '-q:v', '4', '-f', 'image2pipe')
    with Image.open(io.BytesIO(jpg)) as copy:
        if copy.format != 'JPEG' or copy.size != wanted:
            raise ValueError(f'Incomplete plate for {file.name}')
        copy.load()
    return url(jpg, 'image/jpeg')


def recording(take):
    key = take['key']
    if not re.fullmatch(r'Q[0-9a-f]+', key):
        raise ValueError('Unexpected voice name')
    source = audio_source('Visitors', f'VO_{key}.wav', take['wav'])
    data = source.read_bytes()
    with wave.open(io.BytesIO(data), 'rb') as sound:
        if (sound.getnchannels() != 1 or sound.getsampwidth() != 2 or
                sound.getframerate() != 24000 or
                abs(sound.getnframes()/24000 - take['duration']) > .005):
            raise ValueError('Unexpected format or length for ' + key)
    mp3 = transcode(data, '-c:a', 'libmp3lame', '-b:a', '96k', '-f', 'mp3')
    if abs(len(mp3)/12000 - take['duration']) > .15:
        raise ValueError('Incomplete listening copy for ' + key)
    return url(mp3, 'audio/mpeg')


def rolls(tag, books):
    stories = read_json(DATA/'Reeds.json')['tales']
    takes = line_cast(stories)
    gallery = []
    count = stills = voices = leaves = 0
    length = 0.
    for tale, book in zip(stories, books, strict=True):
        key = tale['id']
        folder = ROOT/'Saved/Checks'/f'heronEavesReedsTrek{key}Keys{tag}'
        people = {p['id']: p['name'] for p in tale['people']}
        if tale['title'] != book['name']:
            raise ValueError('Story order changed')
        groups = []
        for stop, beats in zip(book['steps'], readings(tale, steps_for(key)), strict=True):
            count += 1
            heard = [p['head'] for p in stop['picks']] + [stop['reply']]
            panels = []
            for index, beat in enumerate(beats):
                item = {}
                if beat.picture:
                    item['frame'] = frame(folder/(beat.picture + '.png'))
                    stills += 1
                else:
                    # As in the game, display the assigned quarter of a 2x2 leaf.
                    item['frame'] = frame(ROOT/'SourceAssets/Prints/Afterword'/(key + '.png'), True)
                    item['panel'] = beat.panel
                    leaves += 1
                if beat.voice:
                    take = takes[beat.voice]
                    if beat.picture and (beat.actor != stop['who'] or take['text'] != heard[index]):
                        raise ValueError(f'Wrong speaker or caption in {key} at {stop["place"]}')
                    item.update(speaker=people[beat.actor], speech=take['text'], sound=recording(take))
                    voices += 1
                    length += take['duration']
                panels.append(item)
            groups.append(panels)
        gallery.append(groups)
        print(tale['title'], len(groups), 'stops', sum(map(len, groups)), 'scenes', flush=True)
    print(count, 'stops', stills, 'photos', voices, 'voices', leaves, 'album leaves',
          round(length, 3), 's of original speech')
    if count < 6 or leaves != 6 or voices < leaves * 2:
        raise ValueError('Incomplete edition')
    return gallery


def edition(tag):
    if not re.fullmatch(r'HearHUD[A-Za-z0-9]+', tag):
        raise ValueError('Use one common, rendered -ReadAloud run')
    # This also checks cut order, timing, speech starts, the travel log and choices.
    books = gather(tag, {}, None, readings=True)
    gallery = rolls(tag, books)
    extra = Path(__file__).with_suffix('.html').read_text(encoding='utf-8')
    labels = ''.join(cue['speaker'] + cue['speech'] for volume in gallery for scenes in volume
                     for cue in scenes if 'speaker' in cue)
    page = compose(books, insert=extra, glyphs=labels)
    page = page.replace('异闻路书</title>', '有声路书</title>').replace(
        '<h1>异闻路书</h1>', '<h1>有声路书</h1>')
    if page.count('@@ROLLS@@') != 1 or '<h1>有声路书</h1>' not in page:
        raise ValueError('Reading template changed')
    payload = json.dumps(gallery, ensure_ascii=False, separators=(',', ':')).replace('<', '\\u003c')
    return page.replace('@@ROLLS@@', payload)


def publish(tag):
    data = edition(tag).encode('utf-8')
    target = ROOT/'Distribution/Films/InkVoices.html'
    target.parent.mkdir(parents=True, exist_ok=True)
    temporary = target.with_suffix('.html.new')
    temporary.write_bytes(data)
    temporary.replace(target)
    print(target.name, len(data), hashlib.sha256(data).hexdigest())


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('tag', help='Common suffix after Keys, e.g. HearHUD145')
    publish(parser.parse_args().tag)
