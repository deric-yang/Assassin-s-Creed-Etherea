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
from portable import ROOT, staged


def copy_archive(name, tag):
    if not all(re.fullmatch('[A-Za-z0-9_-]+', v) for v in [name, tag]):
        raise ValueError('Invalid build name or tag')
    build = ROOT / 'Distribution' / name
    archive = build / 'Bianjing-Win64.zip'
    expected = archive.with_suffix('.zip.sha256').read_text(encoding='ascii').split()[0]
    if digest(archive) != expected:
        raise ValueError('Archive checksum differs')
    # Check against the current local stage, including the game executable.
    items = list(staged((build / 'Windows').resolve()))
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
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL)
        folder = root / 'QA/Standalone/Test/Saved/Checks' / case
        result = json.loads((folder / 'report.json').read_text(encoding='utf-8-sig'))
        if (not result['pass'] or result['case'] != case or result['resets']
                or result['null_rhi'] or not result['fixed_time_step']):
            raise RuntimeError('Invalid run ' + case)
        if 'Visit' in case and (result['folio_seen'], result['folio_closed']) != (1, 1):
            raise RuntimeError('Missing review of the answer ' + case)
        print(case, 'PASS', len(list(folder.glob('*.png'))), 'pictures', flush=True)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('name', help='Same name as portable.py')
    p.add_argument('--tag', default=datetime.now().strftime('%Y%m%d%H%M%S'))
    p.add_argument('--cpu', action='store_true', help='Disable model acceleration')
    args = p.parse_args()
    play(copy_archive(args.name, args.tag), args.cpu)
