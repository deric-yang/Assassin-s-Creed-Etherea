"""Play every order of the three witnesses with either decision.

Uses the dialogue IDs of the seven families as assertions. Each run has
its own profile. The placement commands isolate story state; use Wake,
Yards and YardsBack for actual foot travel.
"""
import argparse
import json
from itertools import permutations
from pathlib import Path

TRADES = {
    'P': ('Hull',172,'-201.1291 81.0476 -24.92 358'),
    'C': ('Link',176,'-227.0682 90.5254 -24.92 354'),
    'W': ('Plan',180,'-249.9950 89.8010 -20.61 180'),
}
WOLF = '-209.6159 126.8594 -24.92 178'
CASES = ['Oath'+''.join(keys)+end for keys in permutations(TRADES) for end in '12']


def backwater():
    """Same feet and views as Wake. Take the private choice, then return
    past the paper maker to the seven clay figures at the service window.
    """
    src=Path(__file__).resolve().parents[1]/'Design/Boatwalk/Wake.txt'
    rows=src.read_text('ascii').splitlines()
    vote=rows.index('say Wolf2 NightWolf D189 2')+1
    if rows[vote]!='one -' or sum(r.startswith('place ') for r in rows)!=1:
        raise ValueError('Check the approach to the wolf')
    rows[vote]='two -'
    updates={
        'say Wolf3 NightWolf D190 0':'say Wolf3 NightWolf D191 0',
        'say News0 NightHull D192 0':'say News0 NightHull D175 0',
        'own - AshFlood 0':'own - AshCrowd 0',
        'own - AshCrowd':'own - AshFlood',
        'inspect Letter AshCrowd':'inspect Letter AshFlood',
        'berths - 7':'berths - 4', 'lake - 7':'lake - 4',
        **{f'letter - {i} 1':f'letter - {i} 0' for i in (2,3,5)}
    }
    for row in updates:
        if rows.count(row)!=(2 if row.startswith('own ') else 1):
            raise ValueError('Check the aftermath of the hearing at '+row)
    return [updates.get(r,r) for r in rows]


def story(case):
    if case=='Backwater':
        return backwater()
    if case not in CASES:
        raise ValueError(case)
    order = case[4:7]
    public = case.endswith('1')
    rows = (Path(__file__).resolve().parents[1]/'Design/Boatwalk/Echo.txt').read_text('ascii').splitlines()
    # Borrow the mask on foot using the same opening as the scenic visit.
    commands = rows[:rows.index('mask - 0')+1]

    def issue(*lines):
        commands.extend(lines)

    def visit(pos):
        issue('place - '+pos+' -8','wait - 1.35','use -','wait - 1.632')

    def one():
        issue('one -','wait - .99')

    def leave():
        issue('exit -','wait - 1.458')

    def say(actor, line, choices):
        issue(f'say - Night{actor} D{line} {choices}')

    def bags(collected,done=False):
        for key,(name,_,_) in TRADES.items():
            issue(f'own - Ash{name} {int(key in collected)}')
        issue(f'own - AshCrowd {int(done and public)}',
              f'own - AshFlood {int(done and not public)}')

    # Cut a conversation short. Hearing half the answer must not give
    # the proof or complete the case, even after asking the wolf first.
    name,start,pos = TRADES[order[0]]
    visit(pos)
    say(name,start,1)
    one()
    say(name,start+1,1)
    leave()
    for i,key in enumerate(order):
        bags(order[:i])
        visit(WOLF)
        say('Wolf',187,1)
        one()
        say('Wolf',196,0)
        leave()
        name,start,pos = TRADES[key]
        visit(pos)
        say(name,start,1)
        one()
        say(name,start+1,1)
        one()
        say(name,start+2,0)
        leave()
        bags(order[:i+1])
        issue('testfolio -')
        # The owner recognises the return visit and can retell the story.
        visit(pos)
        say(name,start+3,1)
        one()
        say(name,start,1)
        leave()

    for commit in (False,True):
        visit(WOLF)
        say('Wolf',187,1)
        one()
        say('Wolf',188,1)
        one()
        say('Wolf',189,2)
        bags(order)
        if commit:
            issue('one -' if public else 'two -','wait - .99')
            say('Wolf',190 if public else 191,0)
        leave()
        bags(order,commit)
        issue('testfolio -')

    # Every shop has a postscript. Nobody should offer to decide again.
    for key in reversed(order):
        name,_,pos = TRADES[key]
        visit(pos)
        say(name,{'P':192 if public else 175, 'C':195, 'W':183 if public else 193}[key],0)
        leave()
    visit('-205.8995 65.1209 -24.92 4')
    say('Watch',194,1)
    leave()
    bags(order,True)

    # Check each family by position, rather than counting burning lights.
    visit('-220.48 127.47 -24.92 180')
    issue('wait - 2.51','letter - -1 0')
    for i in range(7):
        issue('one -','wait - 2.75' if not i else 'wait - 1.47',
              f'letter - {i} {int(public or i in (0,1,4,6))}')
    issue('two -','wait - 2.87','letter - -1 0')
    leave()
    return commands


def verify_folios(folder):
    """Match each saved set to the lines heard so far, also on repeat visits."""
    rows = (folder/'Walk.txt').read_text('utf-8-sig').splitlines()
    report = json.loads((folder/'report.json').read_text('utf-8-sig'))
    if not report['pass'] or report['case'] != folder.name:
        raise ValueError('Missing or unrelated run for '+folder.name)
    witnesses = {f'D{n+2}': 'Ash'+item for item,n,_ in TRADES.values()}
    outcomes = {'D190': 'AshCrowd', 'D191': 'AshFlood'}
    starting = {'Heron','Reed','OldJian','ReedDagger'}
    earned = set()
    saved = set()
    owned = None
    rest = None
    for index,line in enumerate(rows):
        fields = line.split()
        if not fields:
            continue
        if fields[0]=='say':
            speech = fields[3]
            if speech in witnesses:
                earned.add(witnesses[speech])
            if speech in outcomes:
                if earned != set(witnesses.values()):
                    raise ValueError('Unexpected decision at '+line)
                earned.add(outcomes[speech])
        if fields[0]!='testfolio':
            continue
        name = f'Voyage{index:03d}.json'
        state = json.loads((folder/name).read_text('utf-8-sig'))
        owned = state.pop('owned')
        if set(owned)!=starting|earned or len(set(owned))!=len(owned):
            raise ValueError(f'{folder.name}/{name} expected {sorted(earned)} once each with the initial gear')
        if rest is not None and rest!=state:
            raise ValueError(f'{folder.name}/{name} unrelated journal change')
        rest = state
        saved.add(name)
    if not saved or saved!={p.name for p in folder.glob('Voyage*.json')} or len(saved)!=report['folio_checks']:
        raise ValueError('Checkpoint count changed for '+folder.name)
    if len(earned)!=4 or owned is None or set(owned)!=starting|earned:
        raise ValueError('No saved decision at '+folder.name)
    return len(saved)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('case',choices=CASES+['list','Backwater','verify'])
    ap.add_argument('output',nargs='?',type=Path)
    args=ap.parse_args()
    if args.case=='list':
        print(*CASES,sep='\n')
    elif args.case=='verify':
        if not args.output:
            ap.error('verify needs the folder containing the check results')
        print(args.output.name, verify_folios(args.output), 'folios checked')
    elif args.output:
        with args.output.open('x',encoding='ascii',newline='\n') as stream:
            stream.write('\n'.join(story(args.case))+'\n')
    else:
        print(*story(args.case),sep='\n')
