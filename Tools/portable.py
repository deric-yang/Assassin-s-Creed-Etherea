"""Archive a staged Win64 Bianjing build without settings, saves or logs."""
import argparse
import hashlib
from pathlib import Path, PurePosixPath
import re
import zipfile

ROOT = Path(__file__).resolve().parents[1]
RUNTIME = 'Manifest_NonUFSFiles_Win64.txt'
CREDITS = ('Sources', 'Marcellus', '100STYLE-CC-BY-4', 'OFL-LXGWWenKai-Medium',
           'OFL-MaShanZheng-Regular', 'OFL-ZhiMangXing-Regular', 'Quaternius1', 'Quaternius2')
PAGES = ('LanternBridge', 'Scholars', 'Vigil', 'Peony', 'Fitting', 'Tomorrow', 'WineShop', 'HighPosts')
NIGHT_VIEWS = ('GlassLights', 'TallHall', 'RingRoad', 'MaskGate')
WELL_VIEWS = ('Wellspring', 'WhiteLane', 'ClayWindow', 'PaperLoft', 'Basin', 'SpringStage', 'PipaPlayer')
NIGHT_CREDITS = ('Kimodo-Apache', 'NVIDIA-Open-Model')
COOKED = ('Bianjing-Windows.pak', 'Bianjing-Windows.ucas', 'Bianjing-Windows.utoc',
          'global.ucas', 'global.utoc')


LOFT_FILES = ('Fengle.html','Views/Loft/Lines.js','Views/Loft/Steps.jpg',
              *(f'Views/Loft/Visit{n:02d}.jpg' for n in range(20)))


def evening_views(daybook):
    if 'const nightViews=' not in daybook:
        return ()
    return NIGHT_VIEWS + (WELL_VIEWS if "'WhiteLane'" in daybook else ())


def staged(folder):
    # Use UAT's list, never a recursive glob over a played build.
    runtime = (folder / RUNTIME).read_text(encoding='utf-8-sig').splitlines()
    names = {line.split('\t')[0].replace('\\', '/') for line in runtime if line}
    if not {'Bianjing.exe', 'Bianjing/Binaries/Win64/Bianjing.exe'} <= names:
        raise ValueError('Missing Win64 launchers')
    names.update([RUNTIME, 'Manifest_UFSFiles_Win64.txt', 'Walk.txt'])
    if (folder / 'Daybook.html').is_file():  # Legacy builds shipped only Walk.txt.
        names.add('Daybook.html')
        names.update('Views/' + image + '.jpg' for image in PAGES)
    visit = '丰乐楼夜游（不存档）.cmd'
    if visit in (folder / 'Walk.txt').read_text('utf-8-sig'):
        if (folder / visit).read_text('ascii') != (ROOT / 'Tools/FengleTour.cmd').read_text('ascii'):
            raise ValueError('Unexpected night tour command')
        names.add(visit)
        names.update(LOFT_FILES)
    names.update('Credits/' + item + '.txt' for item in CREDITS)
    if 'Kimodo-SOMA-RP-v1' in (folder / 'Credits' / 'Sources.txt').read_text(encoding='utf-8-sig'):
        names.update('Credits/' + item + '.txt' for item in NIGHT_CREDITS)
    if (folder / 'Daybook.html').is_file():
        leaves = evening_views((folder / 'Daybook.html').read_text(encoding='utf-8-sig'))
        names.update('Views/' + item + '.jpg' for item in leaves)
    names.update('Bianjing/Content/Paks/' + item for item in COOKED)
    if any(n.casefold().startswith('bianjing/local/') or n.casefold().endswith('.gguf') for n in names):
        raise ValueError('Unexpected external service in stage')
    if len(names) != len({item.casefold() for item in names}):
        raise ValueError('Case collision in stage')
    for name in sorted(names):
        p = PurePosixPath(name)
        if ':' in name or p.is_absolute() or p.as_posix() != name or any(
                part.casefold() in {'..', '.', 'saved', 'intermediate', 'logs'}
                for part in p.parts):
            raise ValueError('Unsafe staged path ' + name)
        src = folder / p
        if not src.resolve().is_relative_to(folder) or not src.is_file() or not src.stat().st_size:
            raise FileNotFoundError(name)
        yield src, 'Windows/' + name


def archive_name():
    return 'Bianjing-Win64.zip'


def archive(name):
    if not re.fullmatch('[A-Za-z0-9_-]+', name):
        raise ValueError(name)
    folder = (ROOT / 'Distribution' / name / 'Windows').resolve()
    files = list(staged(folder))
    book = folder / 'Daybook.html'
    if book.is_file() and 'id="lookup"' in book.read_text(encoding='utf-8-sig'):
        from daybook import verify
        verify(folder)
    target = folder.parent / archive_name()
    temp = target.with_suffix('.zip.partial')
    with zipfile.ZipFile(temp, 'w', zipfile.ZIP_DEFLATED, compresslevel=4) as z:
        for src, path in files:
            z.write(src, path)
    with zipfile.ZipFile(temp) as z:
        if z.namelist() != [key for _, key in files] or z.testzip() is not None:
            raise ValueError('Archive failed CRC verification')
    sha = hashlib.sha256()
    with temp.open('rb') as f:
        for block in iter(lambda: f.read(2**20), b''):
            sha.update(block)
    temp.replace(target)
    target.with_suffix('.zip.sha256').write_text(sha.hexdigest() + '  ' + target.name + '\n', encoding='ascii')
    print(target, len(files), 'files', target.stat().st_size, 'bytes', sha.hexdigest())


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('name', help='Same name as package.ps1 -Name')
    opts = parser.parse_args()
    archive(opts.name)
