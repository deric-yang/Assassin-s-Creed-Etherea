"""Publish a self-contained listening copy of the six game scores.

Use a rendered heronEavesViewsAirs report for each light. Only the names,
compressed recorded frames, full music, a type subset and credits leave
the authoring checkout. No online requests or game installation needed.
"""
import argparse
import base64
import hashlib
import io
import json
from pathlib import Path
import subprocess
import tempfile

from fontTools import subset
from fontTools.ttLib import TTFont
from imageio_ffmpeg import get_ffmpeg_exe
from PIL import Image

from visitor_index import editor_digest

ROOT = Path(__file__).resolve().parents[1]
TRACKS = [
    ('Ferry', '桥下两桨', '汴河', '两声拨弦一前一后，听着像船桨入水。过了桥，笛子才接上船家哼的那一句。',
     '虹桥 灯影 桥市 网架 粮船 苇桥', 'River1 River2 River3 River4 River5 River6'),
    ('Bazaar', '市声渐远', '街市', '小鼓先响，木梆应一声。一句叫卖顺街过去，巷子深处又有人接了下半句。',
     '西街 东水门 纸马坊 签摊 绢市 水轮', 'Street1 Street2 Street3 Street4 Street5 Street6'),
    ('Peony', '满场花', '瓦舍', '台上一个亮相，台下一声好。听两边的短句来回相让，等鼓点停了，且猜头一个回来的会是谁。',
     '牡丹棚 两厢 彩绸 蹴鞠 风流眼 鳌山', 'Fair1 Fair2 Fair3 Fair4 Fair5 Fair6'),
    ('Brush', '墨未干', '书院', '先让琴把话问完。再问一遍，有个急性子的学子抢了话头。两人写到末尾，倒是同时搁下了笔。',
     '曲水 双鹭 明伦堂 夜读 试泉亭 雪屏', 'StreamGate Egrets Lesson Lamp Kettle Hemline'),
    ('Censer', '一龛微雨', '山寺', '山门里只有木鱼和远钟。再往山上走几步，才听出众人的念诵声，有的在前，有的似乎刚刚赶来。',
     '水月窟 供果 云廊 天王殿 叠翠 飞泉', 'Brocade GiltWest Walk Devas Ravine AmberSpray'),
    ('Kite', '天尽头', '郊野', '一根长弦托住三拍。田埂上的人唱到下一句了，远处的回声才慢慢拐过弯来。',
     '北郭 麦畦 桑坞 听竹涧 草市 燕尾坡', 'Field1 Field2 Field3 Field4 Field5 Field6')
]


def url(data, media):
    return 'data:'+media+';base64,'+base64.b64encode(data).decode('ascii')


def audio_source(group, name, original):
    # A normal clone has UE assets. An artist checkout may also have
    # the WAVE masters. Each version has its own measured digest.
    path = ROOT/'Saved/Listening'/name
    if path.is_file():
        expected = editor_digest(path.stem, original)
    else:
        path = ROOT/'SourceAssets/Audio'/group/name
        if not path.is_file():
            raise FileNotFoundError(f'Run ./Tools/ue.ps1 reed_export.py for {name}')
        expected = original
    if hashlib.sha256(path.read_bytes()).hexdigest() != expected:
        raise ValueError('Recheck recording ' + name)
    return path


def typeface(chars):
    fonts = ROOT / 'Content/River/Type'
    face = TTFont(fonts/'MaShanZheng-Regular.ttf', recalcTimestamp=False)
    sub = subset.Subsetter()
    sub.populate(text=chars)
    sub.subset(face)
    name = face['name']
    for number, value in [(1, 'Bian Airs'), (3, 'BianAirs-Lettering'),
                          (4, 'Bian Airs'), (6, 'BianAirs-Lettering')]:
        name.removeNames(nameID=number)
        name.setName(value, number, 3, 1, 1033)
    out = io.BytesIO()
    face.flavor = 'woff'
    face.save(out)
    return url(out.getvalue(), 'font/woff'), (fonts/'OFL-MaShanZheng-Regular.txt').read_text('utf-8-sig')


def plates(folder):
    with (folder/'report.json').open(encoding='utf-8-sig') as src:
        report = json.load(src)
    if not (report['pass'] and not report['resets'] and not report['null_rhi'] and
            report['case'] == folder.name and report['air_stops'] == 36 and
            report['air_changes'] == 5 and report['plates'] == 36):
        raise ValueError('Use the complete rendered music tour')
    return folder


def frame(file):
    out = io.BytesIO()
    with Image.open(file) as f:
        if f.width*9 != f.height*16 or f.width < 1440:
            raise ValueError('Use wide frames of at least 1440 pixels')
        f = f.convert('RGB')
        f.thumbnail((1920, 1080), Image.Resampling.LANCZOS)
        f.save(out, 'JPEG', quality=89, optimize=True, progressive=True)
    return url(out.getvalue(), 'image/jpeg')


def export(day, lamps):
    rows = []
    source = json.loads((ROOT/'Design/Voices/Score.json').read_text(encoding='utf-8-sig'))
    assert len(source) == len(TRACKS)
    with tempfile.TemporaryDirectory() as tmp:
        for meta, (name, title, where, about, labels, codes) in zip(source, TRACKS):
            if name != meta['name']:
                raise ValueError('Recheck the mastered music')
            wave = audio_source('Score', 'SW_'+name+'.wav', meta['sha256'])
            track = Path(tmp)/(name+'.mp3')
            subprocess.run([get_ffmpeg_exe(), '-v', 'error', '-i', str(wave), '-map_metadata', '-1',
                            '-c:a', 'libmp3lame', '-b:a', '192k', str(track)], check=True)
            frames = []
            for i, key in enumerate(codes.split()):
                take = lamps if key in NIGHT else day
                frames.append([labels.split()[i], frame(take/(key+'.png'))])
            assert len(frames) == len(labels.split()) == 6
            seconds = meta['samples']/meta['rate']
            rows.append(dict(title=title, where=where, about=about, seconds=seconds,
                             music=url(track.read_bytes(), 'audio/mpeg'), frames=frames))
    sheet = Path(__file__).with_suffix('.html').read_text(encoding='utf-8')
    style, terms = typeface(sheet + str(TRACKS))
    assert sheet.count('/* AIRS */') == sheet.count('/* FONT */') == 1
    data = json.dumps(dict(rows=rows, terms=terms), ensure_ascii=False, separators=(',', ':'))
    sheet = sheet.replace('/* FONT */', style).replace('/* AIRS */', data.replace('</', '<\\/'))
    dest = ROOT/'Distribution/Films/SixAirs.html'
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(sheet, encoding='utf-8')
    print(dest.name, dest.stat().st_size, 'bytes', round(sum(t['seconds'] for t in rows), 2), 'seconds')


NIGHT = {'River2', 'River4', 'Street2', 'Street3', 'Street5', 'Fair1', 'Fair2', 'Fair6',
         'Lamp', 'Hemline', 'Walk', 'Brocade', 'Field4', 'Field6'}

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('day', type=Path)
    parser.add_argument('lamps', type=Path)
    args = parser.parse_args()
    export(plates(args.day), plates(args.lamps))
