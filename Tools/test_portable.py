"""Verify and launch a local Development zip from a separate Unicode directory."""
import argparse
import hashlib
from datetime import datetime
import json
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import zipfile

from portable import PAGES, evening_views, ROOT, archive_name, staged
from daybook import verify as verify_index


def digest(path):
    sha = hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda: f.read(2**20), b''):
            sha.update(block)
    return sha.hexdigest()


def check_daybook(folder):
    guide = folder / 'Daybook.html'
    if not guide.exists():
        return  # Old packages carry only the longer text guide.
    page = guide.read_text(encoding='utf-8-sig')
    if 'id="lookup"' in page:
        print(len(verify_index(folder)), 'searchable chapters', flush=True)
    data = json.JSONDecoder().raw_decode(page.split('const entries=', 1)[1])[0]
    if tuple(row[2] for row in data) != PAGES or any(len(row[5]) != 3 for row in data):
        raise ValueError('Broken introduction routes')
    if 'href="Walk.txt"' not in page or not (folder / 'Walk.txt').read_text(encoding='utf-8-sig').startswith('汴水听澜'):
        raise ValueError('Missing or unreadable keyboard guide')
    if 'href="Fengle.html"' in page:
        from portable import LOFT_FILES
        if not all((folder/item).is_file() for item in LOFT_FILES):
            raise ValueError('Incomplete guest guide')
        items = (folder/'Views/Loft/Lines.js').read_text('utf8')
        shots = json.loads(items.removeprefix('window.journey=').strip().removesuffix(';'))
        if (shots['edition']=='校样' or len(shots['book'])!=4 or
                any(len(hall['stops'])!=5 for hall in shots['book'])):
            raise ValueError('Use the pictures from the sealed game')
        for j,hall in enumerate(shots['book']):
            for i,photo in enumerate(hall['stops']):
                if digest(folder/f'Views/Loft/Visit{j*5+i:02d}.jpg')!=photo['sha']:
                    raise ValueError('A picture and its source record disagree')
    pictures = PAGES
    if 'const nightViews=' in page:
        from ast import literal_eval
        night = literal_eval(page.split('const nightViews=', 1)[1].split(';', 1)[0])
        declared = evening_views(page)
        if tuple(item[1] for item in night) != declared:
            raise ValueError('Night views do not match the local images')
        text = (folder / 'Walk.txt').read_text(encoding='utf-8-sig')
        notes = text.split('\n三条夜游路\n', 1)[1].split('\n头一回先往哪里走\n', 1)[0]
        for prefix, name, alt in night:
            if not alt or sum(line.startswith(prefix) for line in notes.splitlines()) != 1:
                raise ValueError('Lost night view for ' + name)
        pictures += declared
    for picture in pictures:
        with (folder / 'Views' / (picture + '.jpg')).open('rb') as stream:
            if stream.read(2) != b'\xff\xd8':
                raise ValueError('Missing illustration ' + picture)
    print(len(pictures), 'illustrations and Chinese text verified', flush=True)


def copy_archive(name, tag, local_temp=False):
    if not all(re.fullmatch('[A-Za-z0-9_-]+', v) for v in [name, tag]):
        raise ValueError('Invalid build name or tag')
    build = ROOT / 'Distribution' / name
    archive = build / archive_name()
    expected = archive.with_suffix('.zip.sha256').read_text(encoding='ascii').split()[0]
    if digest(archive) != expected:
        raise ValueError('Archive checksum differs')
    # Check against the current local stage, including the game executable.
    items = list(staged((build / 'Windows').resolve()))
    # A separate volume also catches accidental workspace-relative assets.
    folder = Path(tempfile.gettempdir()) / 'BianjingTrials' if local_temp else ROOT / 'QA'
    root = folder / ('试玩 ' + tag)
    if not root.resolve().is_relative_to(folder.resolve()):
        raise ValueError('Unsafe test directory')
    target = root / 'Distribution' / 'Test'
    with zipfile.ZipFile(archive) as z:
        if z.namelist() != [member for _, member in items]:
            raise ValueError('Archive and local manifest differ')
        root.mkdir(parents=True, exist_ok=False)
        for src, member in items:
            dst = target / member
            dst.parent.mkdir(parents=True, exist_ok=True)
            if src.stat().st_size != z.getinfo(member).file_size:
                raise ValueError('Unexpected size ' + member)
            with z.open(member) as source, dst.open('xb') as out:
                shutil.copyfileobj(source, out, 2**20)
            if digest(dst) != digest(src):
                raise ValueError('File checksum differs ' + member)
    check_daybook(target / 'Windows')
    print(len(items), 'verified files', expected, root, flush=True)
    return root


def exit_delay(log):
    # This interval used to exceed a minute on a fresh install when the
    # title was closed before the driver finished warming its pipelines.
    events = {}
    for line in log.read_text(encoding='utf-8-sig', errors='replace').splitlines():
        for token in ('Slate User Destroyed.', 'LogExit: Preparing to exit.'):
            if token in line and line.startswith('['):
                events[token] = datetime.strptime(line[1:24], '%Y.%m.%d-%H.%M.%S:%f')
    if len(events) != 2:
        return 'not recorded'
    seconds = (events['LogExit: Preparing to exit.'] - events['Slate User Destroyed.']).total_seconds()
    return f'{seconds:.2f}s'


def play(root):
    # Use the same driver as in the workspace, with a separate UserDir.
    (root / 'Tools').mkdir()
    script = root / 'Tools/test_game.ps1'
    shutil.copy2(ROOT / 'Tools/test_game.ps1', script)
    tests = [('heronEavesTitleHUDBox', '-RiverTitles'), ('heronEavesVisitDebateHUDBox', '')]
    shell = shutil.which('pwsh') or 'powershell.exe'
    data = ROOT / 'Content/River/Data'
    count = sum(len(json.loads((data / file).read_text(encoding='utf-8-sig'))['residents'])
                for file in ('Riverfolk.json', 'Littoral.json'))
    for case, flags in tests:
        cmd = [shell, '-NoProfile', '-NonInteractive', '-File', str(script),
               '-Probe', case, '-Name', 'Test', '-Quiet', '-Width', '1920', '-Height', '1080',
               '-ExpectedCast', str(count), '-Hz', '30', '-Timeout', '1050',
               '-Options', '-CoreLimit=6 -RiverFoley ' + flags]
        base = root / 'QA/Standalone/Test'
        log = base / (case + '.log')
        if subprocess.run(cmd, stdout=subprocess.DEVNULL).returncode != 0:
            raise RuntimeError(f'Launch or route failed, see {log}')
        folder = base / 'Saved/Checks' / case
        result = json.loads((folder / 'report.json').read_text(encoding='utf-8-sig'))
        if (not result['pass'] or result['case'] != case or result['resets']
                or result['null_rhi'] or not result['fixed_time_step']):
            raise RuntimeError('Invalid run ' + case)
        if result['subject_checks'] < 1 or result['subject_missing']:
            raise RuntimeError('Hero render proxy missing ' + case)
        if 'Visit' in case and (result['folio_seen'], result['folio_closed']) != (1, 1):
            raise RuntimeError('Missing review of the answer ' + case)
        shots = {p.stem for p in folder.glob('*.png') if p.stat().st_size}
        expected = {'Title', 'Street'} if 'Title' in case else {'Lecturer2Act', 'Folio'}
        if not expected.issubset(shots):
            raise RuntimeError('Missing pictures in ' + str(folder))
        print(case, 'PASS', len(shots), 'pictures, window to engine teardown', exit_delay(log), flush=True)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('name', help='Same name as portable.py')
    p.add_argument('--tag', default=datetime.now().strftime('%Y%m%d%H%M%S'))
    p.add_argument('--temp', action='store_true', help='Use a new test folder under system temporary storage')
    args = p.parse_args()
    play(copy_archive(args.name, args.tag, args.temp))
