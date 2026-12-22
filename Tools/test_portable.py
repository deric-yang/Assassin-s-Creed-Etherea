"""Verify and launch a local Development zip from a separate Unicode directory."""
import argparse
from datetime import datetime
import json
from pathlib import Path
import re
import shutil
import subprocess
import zipfile

from lecturer_runtime import digest
from portable import ROOT, archive_name, staged


def copy_archive(name, tag, *, paper=False):
    if not all(re.fullmatch('[A-Za-z0-9_-]+', v) for v in [name, tag]):
        raise ValueError('Invalid build name or tag')
    build = ROOT / 'Distribution' / name
    archive = build / archive_name(paper)
    expected = archive.with_suffix('.zip.sha256').read_text(encoding='ascii').split()[0]
    if digest(archive) != expected:
        raise ValueError('Archive checksum differs')
    # Check against the current local stage, including the game executable.
    items = list(staged((build / 'Windows').resolve(), paper=paper))
    root = ROOT / 'QA' / ('试玩 ' + tag)
    if not root.resolve().is_relative_to((ROOT / 'QA').resolve()):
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


def play(root, cpu):
    # Use the same driver as in the workspace, with a separate UserDir.
    (root / 'Tools').mkdir()
    script = root / 'Tools/test_game.ps1'
    shutil.copy2(ROOT / 'Tools/test_game.ps1', script)
    stage = root / 'Distribution/Test/Windows/Bianjing'
    tests = [('heronEavesTitleHUDBox', '-RiverTitles -ScholarPaper')]
    if (stage / 'Local/Scholar/qwen.gguf').is_file():
        option = '-ScholarCPU' if cpu else '-ScholarGPU'
        tests.append(('heronEavesVisitDebateHUDBox', '-ScholarLocal -ScholarTiming ' + option))
    else:
        tests.append(('heronEavesVisitOnlyLecturerFolioHUDBox', '-ScholarPaper'))
    shell = shutil.which('pwsh') or 'powershell.exe'
    cast = ROOT / 'Content/River/Data/Riverfolk.json'
    count = len(json.loads(cast.read_text(encoding='utf-8-sig'))['residents'])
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
    p.add_argument('--cpu', action='store_true', help='Disable model acceleration')
    p.add_argument('--paper', action='store_true', help='Check the same-build edition without the on-device model')
    args = p.parse_args()
    play(copy_archive(args.name, args.tag, paper=args.paper), args.cpu)
