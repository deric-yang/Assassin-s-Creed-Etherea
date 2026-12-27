"""Run the visitor shortcut and regular bootstrap against one synthetic legacy save.

Run test_portable.py --temp first. Each profile name can be used only once.
No real account data and no automation hooks in the game are needed here.
"""
import argparse
import hashlib
import os
from pathlib import Path
import re
import subprocess
import tempfile
import time

from test_continuity import FIXTURE, ROOT, prepare, read
from test_portable import digest


def tree(saved):
    files = [file for slot in ('Folio', 'SaveGames')
             for file in (saved / slot).rglob('*') if file.is_file()]
    return {file.relative_to(saved): (file.stat().st_mtime_ns, hashlib.sha256(file.read_bytes()).digest())
            for file in files}


def launch(trial, profile, night, count):
    label = 'Night' if night else 'Return'
    win = trial / 'Distribution/Test/Windows'
    log = profile / (label + '.log')
    if log.exists():
        raise FileExistsError(log)
    options = ['-unattended', '-NoSplash', '-RenderOffscreen', '-Windowed', '-ResX=1920',
               '-ResY=1080', '-Seconds=46']
    started = time.monotonic()
    if night:
        # Exact released path including the full-width parentheses. Validate
        # the command before adding the isolated paths and waiting for exit.
        body = (win / '丰乐楼夜游（不存档）.cmd').read_text(encoding='ascii')
        lines = ['@echo off', 'setlocal DisableDelayedExpansion',
                 'start "" /D "%~dp0." "%~dp0Bianjing.exe" -FengleTour -LampHour -RiverNoSave']
        if body.splitlines() != lines:
            raise ValueError('Unexpected visitor command')
        cmd = win / ('Check' + profile.name + '.cmd')
        extra = ' -UserDir="%REHEARSAL_USER%" -abslog="%REHEARSAL_LOG%"'
        with cmd.open('x', encoding='ascii') as script:
            script.write('\n'.join(lines[:2]) + '\n')
            script.write(lines[2].replace(' /D ', ' /wait /D ') + ' ' + ' '.join(options) + extra + '\n')
            script.write('exit /b %errorlevel%\n')
        # Use fixed ASCII names within a verified temporary extraction. The
        # directory containing spaces and Chinese characters is resolved by cmd.
        args = [os.environ['COMSPEC'], '/d', '/v:off', '/c', 'Distribution\\Test\\Windows\\' + cmd.name]
    else:
        args = subprocess.list2cmdline([str(win / 'Bianjing.exe'), *options])
        args += f' -UserDir="{profile}" -abslog="{log}"'
    env = dict(os.environ, REHEARSAL_USER=str(profile), REHEARSAL_LOG=str(log))
    subprocess.run(args, cwd=trial, env=env, creationflags=subprocess.CREATE_NO_WINDOW,
                   check=True, timeout=300)
    text = log.read_text(encoding='utf-8-sig', errors='replace')
    if re.search(r'RiverProbe=|Log\w+: Error:|Fatal error:|Ensure condition failed|'
                 r'Default Material will be used|Failed to compile Material|Unrecognized journey', text):
        raise ValueError(f'Review {log}')
    for pattern in [r'LogWorld: Bringing World /Game/River/Maps/L_Bian',
                    r'BIAN title unlock .+subject=1 early=0', r'BIAN ready prepared',
                    rf'BIAN impression \d+ frames, \d+ patterns, {count} collected',
                    r'Log file closed|LogExit: Exiting']:
        if not re.search(pattern, text):
            raise ValueError(f'Missing {pattern} in {log}')
    print(label, count, 'prints, normal title and exit,', round(time.monotonic() - started, 1), 's', flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build')
    parser.add_argument('tag', help='Tag passed to test_portable.py --temp')
    parser.add_argument('--profile', default='VisitorBook')
    args = parser.parse_args()
    if os.name != 'nt' or not all(re.fullmatch(r'[a-zA-Z0-9_]{1,40}', value) for value in vars(args).values()):
        parser.error('Use Windows and plain letters, digits and underscores.')
    base = (Path(tempfile.gettempdir()) / 'BianjingTrials').resolve(strict=True)
    trial = (base / ('试玩 ' + args.tag)).resolve(strict=True)
    win = (trial / 'Distribution/Test/Windows').resolve(strict=True)
    profile = trial / 'QA' / args.profile
    if (trial.parent != base or not win.is_relative_to(trial) or not profile.resolve().is_relative_to(trial)
            or digest(win / 'Bianjing.exe') != digest(ROOT / 'Distribution' / args.build / 'Windows/Bianjing.exe')):
        raise ValueError('Check test archive, folder and bootstrap')
    profile.mkdir(exist_ok=False)
    saved = profile / 'Saved'
    prepare(saved)
    before = tree(saved)
    if len(before) != 4:
        raise ValueError('Incomplete fixture')
    launch(trial, profile, True, 0)
    if tree(saved) != before:
        raise ValueError('Tour touched the old files')
    print('Night preserved timestamps and SHA-256 for all four ledger files', flush=True)
    # Starting the regular version is allowed to update its own main journal.
    launch(trial, profile, False, int(read(FIXTURE)['Impressions'][-1]).bit_count())
    for rel, (_, signature) in before.items():
        if rel.parts[0] == 'SaveGames' and digest(saved / rel) != signature.hex():
            raise ValueError(f'Return changed {rel}')
    print('All legacy prints, wishes and answers present on return', flush=True)


if __name__ == '__main__':
    main()
