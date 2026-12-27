"""Pack the optional player field book separately from the verified Win64 build."""
import argparse
import base64
import hashlib
import json
from pathlib import Path
import re
import shutil
import tempfile
import zipfile

from airbook import typeface, TRACKS
from daybook import verify, index as fill_guide
from portable import PAGES, CREDITS, NIGHT_CREDITS, LOFT_FILES, evening_views, ROOT

SHELF = '汴京随行册'
ARCHIVE = 'Bianjing-Fieldbook.zip'
COVER = '翻开.html'
ARTICLES = ('InkPaths', 'InkVoices', 'BianAtlas', 'SixAirs')
SCREENINGS = ('Hills.jpg', 'Eaves.jpg', 'Paper.txt', 'Paper.mp4',
              'Across.txt', 'Across.mp4', 'Stage.jpg', 'Stage.txt', 'Stage.mp4', 'Review.html')
BINDINGS = {
    'LanternBridge': ('Ferry', 'Ferry'),
    'Scholars': ('Byline', 'Brush'),
    'Vigil': ('Clay', 'Censer'),
    'Peony': ('Curtain', 'Peony'),
    'Fitting': ('Glass', 'Bazaar'),
    'Tomorrow': ('Ferry', 'Ferry'),
    'Court': ('Cricket', 'Peony'),
    'Wheat': ('Ferry', 'Kite'),
    'WineShop': ('Glass', 'Bazaar'),
    'HighPosts': ('Curtain', 'Peony'),
}


def digest(stream):
    sha = hashlib.sha256()
    for chunk in iter(lambda: stream.read(1024 * 1024), b''):
        sha.update(chunk)
    return sha.hexdigest()


def fingerprint(path):
    with path.open('rb') as f:
        return digest(f)


def replace_one(text, before, after):
    if text.count(before) != 1:
        raise ValueError('Refresh the field book template for ' + before)
    return text.replace(before, after)


# Two further stops use the same photographed plates as the score. Their
# text and images live only in the companion, never in a staged installation.
STOPS = [
    ['球场', '谁先叫了一声好', 'Court', '两色小旗夹着风流眼，两队球手在网前等球。',
     '一只促织叫好，比看台上的人总快半拍。到底是它会看球，还是球听它的？',
     ['过苇桥，往双鱼灯的对面走。站到红衣球头身后，按 [E] 接球。',
      '看小珠掠过金线，按 [空格] 射风流眼。一场有三脚。没等到好时机，就让队友再传一回。',
      '按 [E] 或 [Esc] 离场。按 [N] 选《半声彩》，用 [Q] 找小秋，按 [回车] 循迹。'],
     '开球前不妨先去西门听一听。想自己找证物，在卷首按 [T]。'],
    ['郊野', '让水走一趟木桥', 'Wheat', '北郭田间，白花和麦穗长在土路两旁。',
     '在望禾台下找一根旧木柄。你替水车出一点力，田那头的麦子就能喝上水。',
     ['从苇桥沿西岸往北出小门。循水声找望禾台，登木梯按 [E] 望远，拨开北郭的雾。',
      '下到水埠，按 [E] 接过木柄。压下三回，跟着水看它怎样过堤、上桥、流进麦田。',
      '从台下向西走，过山口的两盏灯到桑坞。等丝线垂成浅弧再按 [1]。转足三匝，留一段朱丝。'],
     '朱丝能系在燕尾上。在本册按 [/] 查「纸鸢」，再进城沿东岸向南去找放风筝的孩子。'],
]
PLATES = {'Court': ('Peony', 'Fair5'), 'Wheat': ('Kite', 'Field2')}


def guide(game):
    text = (game/'Walk.txt').read_text('utf-8-sig')
    text = replace_one(text, '若收到压缩包，请先完整解压。双击本文件旁的 Bianjing.exe 入城，',
                       '本册可单独翻阅。要试玩，请另将 Bianjing-Win64.zip 完整解压。双击 Windows 里的 Bianjing.exe 入城，')
    text = replace_one(text, '双击本目录的 Daybook.html，可以离线翻八页实景图解，',
                       '双击本目录的「翻开.html」，可以离线翻十页实景图解，')
    text = replace_one(text, '保存在这份试玩目录里', '保存在游戏的试玩目录里')
    songs = '\n'.join(f'《{row[1]}》　{row[2]}。{row[3]}' for row in TRACKS)
    return text.rstrip() + f"""

随行册的曲目与短片

六首常驻配乐收在「汴京六调」。选曲后按播放，可以一边听一边翻看沿途实景。游戏里从一地走入另一地，旧曲会渐渐淡去。

{songs}

《汴梁朝暮》　从虹桥出发，往书院和山寺走一趟。片中可以按章转到感兴趣的地方。
《牡丹棚里》　四十秒看全场，再用八秒跟着两卷绸走。可以逐帧看抛接、喷火和走索。
《檐上春游》　重游改建前的汴京。选「慢看动作」里的题目，半速回看拾风筝、滑索落地和放河灯。
《汴京舆图》　对照正交取景与画稿，再看登高时怎样揭开十二处云雾。

想看手里的异闻怎样走，查当事人的姓名或卷名，可以打开「读路书」或「听原声」。每卷只记一种走法。进城后，你可以另作选择。
"""

def plates():
    album = (ROOT/'Distribution/Films/SixAirs.html').read_text('utf8')
    data, _ = json.JSONDecoder().raw_decode(album.split('const {rows,terms}=', 1)[1])
    for name, (air, code) in PLATES.items():
        pos = [t[0] for t in TRACKS].index(air)
        row, meta = data['rows'][pos], TRACKS[pos]
        slot = meta[5].split().index(code)
        label, source = row['frames'][slot]
        if row['title'] != meta[1] or label != meta[4].split()[slot]:
            raise ValueError('Unexpected subject on ' + name)
        kind, encoded = source.split(',', 1)
        if kind != 'data:image/jpeg;base64':
            raise ValueError('Expected a JPEG')
        yield 'Views/' + name + '.jpg', base64.b64decode(encoded, validate=True)


def extra_stops(page):
    marker = 'const entries='
    start = page.index(marker) + len(marker)
    entries, end = json.JSONDecoder().raw_decode(page, start)
    ids = [x[2] for x in entries]
    if len(ids) != len(PAGES) or set(ids) != set(PAGES):
        raise ValueError('Check the starter pages')
    if set(x[2] for x in STOPS) != set(PLATES) or set(BINDINGS) != set(ids) | set(PLATES):
        raise ValueError('Check destination plates')
    new = json.dumps(entries + STOPS, ensure_ascii=False).replace('<', '\\u003c')
    page = page[:start] + new + page[end:]
    page = replace_one(page, '八处可游之地', '十页实景图解')
    page = replace_one(page, r'\b(?:[A-Z]|Ctrl', r'C\+\+|\b(?:[A-Z]|Ctrl')
    page = replace_one(page, '换版存档</button>', '换版存档</button>\n'
                       '    <button type="button" data-topic="随行册的曲目与短片">曲目</button>')
    page = replace_one(page, "const numerals='一二三四五六七八'", "const numerals='一二三四五六七八九十'")
    return replace_one(page, 'const topics=[],aliases={', "const topics=[],aliases={\n '去城外，循两岸走一圈':'郊野 望禾台 麦田 纸鸢 北郭 桑坞 水车 郊外',\n '随行册的曲目与短片':'音乐 配乐 背景音乐 bgm 视频 影片 录屏 录音 乐曲 看戏 双绸 舞绸 走索 读路书 听原声',")


def film_links():
    """Resolve links by chapter name so a new cut cannot silently change the destination."""
    page = (ROOT/'Docs/Views/Review.html').read_text('utf8')
    def reel(key):
        value, _ = json.JSONDecoder().raw_decode(page.split('const ' + key + '=', 1)[1])
        chapters = value['chapters']
        cuts = [r[0] for r in chapters]
        names = [r[1] for r in chapters]
        if (cuts[0] != 0 or cuts[-1] >= value['frames'] or sorted(set(cuts)) != cuts
                or len(set(names)) != len(names)):
            raise ValueError('Invalid chapters in ' + key)
        return value['title'], names

    _, names = reel('paper')
    play, _ = reel('stage')
    stops = {
        'LanternBridge': '虹桥听橹', 'Scholars': '明伦堂', 'Vigil': '天王殿',
        'WineShop': '试剑', 'HighPosts': '瓦舍开场',
        'Fitting': '试穿', 'Tomorrow': '系舟汴岸', 'Court': '两队蹴鞠', 'Wheat': '北郭观田',
    }
    links = {key: ('?part=' + str(names.index(name)+1), name) for key, name in stops.items()}
    links['Peony'] = ('?stage', play)
    if set(links) != set(BINDINGS):
        raise ValueError('A film link is missing')
    return links


def index(game, notes):
    verify(game)
    page = (game/'Daybook.html').read_text(encoding='utf-8-sig')
    stories = json.loads((ROOT/'Content/River/Data/Reeds.json').read_text('utf-8-sig'))['tales']
    tales = {r['id']: (i, r['title']) for i, r in enumerate(stories, 1)}
    songs = {r[0]: (i, r[1]) for i, r in enumerate(TRACKS, 1)}
    page, _ = fill_guide(extra_stops(page), notes)
    if set(tales) != {v[0] for v in BINDINGS.values()} or set(songs) != {v[1] for v in BINDINGS.values()}:
        raise ValueError('Check that all tales and tracks are reachable')
    films = film_links()
    picks = {key: tales[tale] + songs[air] + films[key] for key, (tale, air) in BINDINGS.items()}
    data = json.dumps(picks, ensure_ascii=False).replace('<', '\\u003c')
    tools = Path(__file__).with_suffix('.html').read_text('utf8')
    font, _ = typeface(tools + data)
    tools = replace_one(replace_one(tools, '@@SEAL@@', font), '@@RECOMMEND@@', data)
    style, nav = tools.split('</style>\n')
    nav, script = nav.split('<script>\n')
    page = replace_one(page, '</style>', '</style>\n' + style + '</style>')
    page = replace_one(page, '</header>', '</header>\n' + nav)
    page = replace_one(page, '</html>', '<script>\n' + script + '</html>')
    page = replace_one(page, '初游路引</title>', '随行册</title>')
    page = replace_one(page, '初游路引</span>', '随行册</span>')
    page = replace_one(page, '单人离线试玩　<strong>完整解压后，双击 Windows 文件夹中的 Bianjing.exe</strong>',
                       '此册可离线翻阅。进城请另解压 <strong>Bianjing-Win64.zip</strong>，双击 Windows 里的 Bianjing.exe。')
    return page.encode('utf-8')


def bind_return(title, page):
    # Chapter and originating leaf are small integers. Keep them in the
    # fragment so direct file:// links need no referrer or shared storage.
    seals = {
        'Review': '<i>汴</i>',
        'SixAirs': '<span class="seal" aria-label="汴水听澜"><span>听</span><span>汴</span><span>澜</span><span>水</span></span>',
        'BianAtlas': '<span class="seal" aria-hidden="true">汴</span>',
    }
    stamp = seals.get(title, '<b class="seal">汴水<br>听澜</b>')
    home = '../' + COVER if title == 'Review' else COVER
    anchor = (f'<a id="returnSeal" href="{home}" aria-label="返回随行册" title="返回随行册">'
              '返回<br>卷首</a>')
    style = """<style>
#returnSeal{display:block;flex:none;text-align:center;padding:4px 5px;letter-spacing:.05em;color:#fff1d2;
 background:#963d2d;border-radius:5px 3px 5px 3px;box-shadow:inset 0 0 0 1px #f5c07e9c,0 0 0 2px #963d2d;
 text-decoration:none;font:15px/1.02 'STKaiti','KaiTi',serif;text-shadow:none;transform:rotate(-3deg)}
#returnSeal:is(:hover,:focus-visible){background:#b6523b;outline:2px solid #ffd08a;outline-offset:3px}
@media(max-width:500px){#returnSeal{font-size:13px}}
@media print{#returnSeal{display:none}}
</style>"""
    back = r"""<script>
(()=>{
 const leaf=/^#[0-6]\.([1-8])$/.exec(location.hash)
 if(!leaf)return
 document.getElementById('returnSeal').hash=leaf[1]
 for(const film of document.querySelectorAll('nav.editions a'))film.hash=leaf[0]
})()
</script>"""
    page = replace_one(page, stamp, anchor)
    page = replace_one(page, '<header>', style + '\n<header>')
    return replace_one(page, '</html>', back + '\n</html>').encode('utf8')


def chapter(title):
    path = ROOT/('Docs/Views' if title == 'Review' else 'Distribution/Films')/(title + '.html')
    page = path.read_text('utf8')
    if '<html' not in page or '</html>' not in page or '@@' in page:
        raise ValueError('Invalid edition ' + title)
    # Select a related chapter without opening an answer or starting playback.
    start = "(location.hash[1]-1)"
    valid = r"/^#[1-6](?:\.[1-8])?$/.test(location.hash)"
    if title in ('InkPaths', 'InkVoices'):
        page = replace_one(page, 'size();volume(0)', f'size();volume({valid}?{start}:0)')
    elif title == 'SixAirs':
        page = replace_one(page, 'track(4);', f'track({valid}?{start}:4);')
    return bind_return(title, page)


def sources(game):
    # Use an explicit list. Never traverse installations, recordings or save folders.
    notes = guide(game)
    yield COVER, index(game, notes)
    yield 'Walk.txt', notes.replace('\n', '\r\n').encode('utf-8-sig')
    if (game/'Fengle.html').is_file():
        for item in LOFT_FILES:
            yield item, game/item
    yield from plates()
    extra = evening_views((game/'Daybook.html').read_text(encoding='utf-8-sig'))
    for name in PAGES + extra:
        yield f'Views/{name}.jpg', game/'Views'/(name + '.jpg')
    for name in CREDITS + (NIGHT_CREDITS if extra else ()):
        yield f'Credits/{name}.txt', game/'Credits'/(name + '.txt')
    for name in SCREENINGS:
        yield f'Views/{name}', chapter('Review') if name == 'Review.html' else ROOT/'Docs/Views'/name
    for title in ARTICLES:
        yield title + '.html', chapter(title)


def check(folder, archive, expected):
    with zipfile.ZipFile(archive, 'r') as z:
        if set(z.namelist()) != set(expected) or len(z.namelist()) != len(expected):
            raise ValueError('Unexpected file list')
        for name, sha in expected.items():
            local = folder/name
            with z.open(name) as f:
                if digest(f) != sha or fingerprint(local) != sha:
                    raise ValueError('Content changed for ' + name)


def inspect_book(folder):
    # Check the plain directory as a reader sees it, independently of the
    # staging or archive writers. Test the local references and article media.
    entry = (folder/COVER).read_text('utf8')
    text = (folder/'Walk.txt').read_text('utf-8-sig')
    expected, topics = fill_guide(entry, text)
    if entry != expected or '随行册的曲目与短片' not in topics or '本文件旁' in text:
        raise ValueError('Check the guide of the standalone edition')
    pages, _ = json.JSONDecoder().raw_decode(entry.split('const entries=', 1)[1])
    if len(pages) != len(BINDINGS) or set(x[2] for x in pages) != set(BINDINGS):
        raise ValueError('Incomplete list of leaves')
    for leaf in pages:
        plate = folder/'Views'/(leaf[2]+'.jpg')
        with plate.open('rb') as f:
            if f.read(3) != b'\xff\xd8\xff':
                raise ValueError('Missing plate for ' + leaf[2])
    picks, _ = json.JSONDecoder().raw_decode(entry.split('const gifts=', 1)[1])
    if {key: tuple(data[4:]) for key, data in picks.items()} != film_links():
        raise ValueError('Unexpected film destination')
    if 'href="Fengle.html"' in entry:
        if not all((folder/item).is_file() for item in LOFT_FILES):
            raise ValueError('The four plans and pictures must travel with the field book')
    for name in ('Across', 'Paper', 'Stage'):
        with (folder/'Views'/(name + '.mp4')).open('rb') as f:
            if f.read(8)[4:] != b'ftyp':
                raise ValueError('Missing film ' + name)
    counts = {'InkPaths': (1, 0, 0), 'InkVoices': (1, 97, 69),
              'SixAirs': (0, 36, 6), 'BianAtlas': (3 + len(json.loads((ROOT/'Design/Survey/Registration.json').read_text('utf8'))['chart']['covered']), 0, 0), 'Views/Review': (0, 0, 0)}
    for title, expected in counts.items():
        path = folder/(title + '.html')
        h = path.read_bytes()
        total = tuple(h.count(b'data:' + kind + b';base64,')
                      for kind in [b'image/png', b'image/jpeg', b'audio/mpeg'])
        if expected != total or h.count(b'id="returnSeal"') != 1:
            raise ValueError('Check media, captions and return link for ' + title)
        if any(marker in h for marker in (b'fetch(', b'XMLHttpRequest', b'@@')):
            raise ValueError('Incomplete or online chapter ' + title)
    print(len(pages), 'leaves,', len(topics), 'topics,', len(counts), 'linked editions')


def compare(release):
    archive = release/ARCHIVE
    sha = fingerprint(archive)
    if (release/(ARCHIVE + '.sha256')).read_bytes() != f'{sha}  {ARCHIVE}\n'.encode('ascii'):
        raise ValueError('Check the checksum file')
    expected = {}
    for name, data in sources(release/'Windows'):
        expected[SHELF + '/' + name] = (fingerprint(data) if isinstance(data, Path)
                                        else hashlib.sha256(data).hexdigest())
    check(release, archive, expected)
    inspect_book(release/SHELF)
    print(len(expected), 'files match the archive and sources', sha)


def assemble(game, destination):
    folder = destination/SHELF
    folder.mkdir()
    archive = destination/ARCHIVE
    hashes = {}
    with zipfile.ZipFile(archive, 'x') as z:
        for name, data in sources(game):
            target = folder/name
            target.parent.mkdir(parents=True, exist_ok=True)
            if isinstance(data, Path):
                if data.is_symlink() or not data.is_file():
                    raise FileNotFoundError(data)
                shutil.copyfile(data, target)
            else:
                target.write_bytes(data)
            if not target.stat().st_size:
                raise ValueError('Empty file ' + name)
            key = SHELF + '/' + name
            hashes[key] = fingerprint(target)
            binary = target.suffix in ('.mp4', '.jpg')
            z.write(target, key, compress_type=zipfile.ZIP_STORED if binary else zipfile.ZIP_DEFLATED,
                    compresslevel=None if binary else 5)
    check(destination, archive, hashes)
    inspect_book(folder)
    sha = fingerprint(archive)
    (destination/(ARCHIVE + '.sha256')).write_bytes(f'{sha}  {ARCHIVE}\n'.encode('ascii'))
    print(len(hashes), 'files,', archive.stat().st_size, 'bytes,', sha)


def publish(name, validate=False):
    if not re.fullmatch('[A-Za-z0-9_-]+', name):
        raise ValueError('Use a release folder name')
    release = (ROOT/'Distribution'/name).resolve(strict=True)
    if validate:
        compare(release)
        return
    files = [SHELF, ARCHIVE, ARCHIVE + '.sha256']
    for item in files:
        if (release/item).exists():
            raise FileExistsError(release/item)
    with tempfile.TemporaryDirectory(dir=release) as temp:
        stage = Path(temp)
        assemble(release/'Windows', stage)
        for item in files:
            (stage/item).rename(release/item)
    print(release/SHELF/COVER)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('name', help='Existing Windows release from package.ps1')
    parser.add_argument('--check', action='store_true', help='Recheck a published set against the same source editions')
    options = parser.parse_args()
    publish(options.name, options.check)
