"""Exercise migration on a prior QA playthrough, never a player's save."""
import argparse
from datetime import datetime
import json
from pathlib import Path
import re
import shutil
import subprocess

ROOT = Path(__file__).resolve().parents[1]
FIXTURE = ROOT/'Design/Verification/FirstJourney.json'


def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def prepare(folder):
    data = read(FIXTURE)
    folder.mkdir(parents=True, exist_ok=False)
    (folder/'Folio').mkdir()
    (folder/'SaveGames').mkdir()
    (folder/'Folio/Crossing.json').write_text(
        json.dumps(data['folio'], ensure_ascii=False), encoding='utf-8')
    for key in ('Impressions', 'VotiveLeaves', 'VotiveReplies'):
        (folder/'SaveGames'/(key+'.txt')).write_text(data[key], encoding='ascii')


def normalize(crossing):
    # These collections are UE sets. Order matters for paths and pages.
    crossing['owned'] = sorted(crossing['owned'])
    for story in crossing['stories'].values():
        story['ends'] = sorted(story['ends'])
    # Before the woodblock and the children’s copybook existed.
    crossing.setdefault('primer', 0)
    crossing.setdefault('verses', 0)
    # Stories and purchases at Fengle postdate this fixture. An absent
    # field means the guest has neither paid for a room nor claimed credit.
    crossing.setdefault('fengle', 0)
    return crossing


def mask(letters):
    return sum(1 << i for i, c in enumerate(letters) if c == '1')


def check(folder):
    data = read(FIXTURE)
    report = read(folder/'report.json')
    if report['case'] != folder.name or not report['pass'] or report['resets']:
        raise ValueError('Failed to load the previous visit')
    if data['folio'] != read(folder/'Folio/Crossing.json'):
        raise ValueError('Legacy input changed')
    for key in ('Impressions', 'VotiveLeaves', 'VotiveReplies'):
        if (folder/'SaveGames'/(key+'.txt')).read_text(encoding='ascii') != data[key]:
            raise ValueError('Legacy pages changed')
    before = normalize(data['folio'])
    if normalize(read(folder/'After.json')) != before:
        raise ValueError('Equipment, money, inventory, routes, or endings changed')
    wanted = dict(kept_leaves=mask(data['VotiveLeaves'][5:-1]),
                  kept_page=1+int(data['VotiveLeaves'][-1]),
                  kept_replies=mask(data['VotiveReplies'][5:]),
                  kept_prints=int(data['Impressions'][-1]),
                  carried_goods=len(before['owned']),
                  carried_outcomes=sum(len(t['ends']) for t in before['stories'].values()))
    for key, n in wanted.items():
        if report.get(key) != n:
            raise ValueError(f'{key}: expected {n}, got {report.get(key)}')
    print(folder.name, 'preserved', wanted)


def run(build, tag):
    if not re.fullmatch('[A-Za-z0-9_-]+', build) or not re.fullmatch('[0-9]{1,14}', tag):
        raise ValueError('Use a local build name and numeric tag')
    case = 'heronEavesReedsHistoryCarry'+tag
    folder = ROOT/'QA/Standalone'/build/'Saved/Checks'/case
    prepare(folder)
    cmd = [shutil.which('pwsh') or 'powershell.exe', '-NoProfile', '-NonInteractive',
           '-File', str(ROOT/'Tools/test_game.ps1'), '-Name', build, '-Probe', case,
           '-Quiet', '-NoAudio', '-NoGraphics', '-Hz', '30', '-Timeout', '600',
           '-Options', '-CoreLimit=4 -RiverFoley -NoRiverShots']
    subprocess.run(cmd, cwd=ROOT, stdout=subprocess.DEVNULL, check=True)
    check(folder)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('name', help='Local name under Distribution')
    p.add_argument('--tag', default=datetime.now().strftime('%Y%m%d%H%M%S'))
    opts = p.parse_args()
    run(opts.name, opts.tag)
