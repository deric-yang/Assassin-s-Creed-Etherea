"""Verify the White Alley and Spring Stage Tripo ledger without network access.

From an ordinary checkout compare task records in the character and prop
catalogues against the published ledger. --originals additionally verifies
the artist's retained requests, receipts and untouched model and rig files.
"""
import argparse
import hashlib
import json
import re
from collections import Counter
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LEDGER = ROOT / 'Docs/Design/Credits229.md'
KINDS = {'model': 'text_to_model', 'check': 'animate_prerigcheck', 'rig': 'animate_rig'}
TASK = re.compile(r'`([a-f0-9]{8}(?:-[a-f0-9]{4}){3}-[a-f0-9]{12})`')


def read(file):
    return json.loads(file.read_text(encoding='utf-8-sig'))


def verify(condition, label):
    if not condition:
        raise ValueError(label)


def entries():
    for row in LEDGER.read_text(encoding='utf-8').splitlines():
        if not re.match(r'^\|[A-Za-z0-9]+\|', row):
            continue
        name, model, b, c, amount = row.strip('|').split('|')
        verify(TASK.fullmatch(model), name+' model reference')
        jobs = TASK.findall(row)
        verify(len(jobs) in (1, 3), name+' task columns')
        yield name, jobs, Decimal(amount), (int(b.replace(',', '')), int(c)) if len(jobs) == 1 else None


def artist_check(name, stage, record, source_id):
    key = f'{name}/{stage}'
    folder = ROOT/'SourceAssets/Characters'/name
    submitted = read(folder/(stage+'.request.json'))
    task = read(folder/(stage+'.task.json'))
    reply = read(folder/(stage+'.result.json'))
    verify(task['request'] == submitted, key+' submitted parameters')
    verify(reply['status'] == 'success' and reply['task_id'] == task['response']['task_id'], key+' receipt')
    if stage != 'model':
        verify(submitted['input'] == source_id, key+' source model')
    if record is not None:
        for k in ('task_id', 'type', 'credits_consumed', 'currency', 'completed_at'):
            verify(record[k] == reply[k], key+' '+k)
    if stage == 'check':
        verify(reply['output']['riggable'], key+' rig check')
    else:
        path = folder/(stage+'.glb')
        receipt = read(folder/(stage+'.sha256.json'))
        verify(receipt['bytes'] == path.stat().st_size, key+' bytes')
        with path.open('rb') as f:
            digest = hashlib.sha256()
            for block in iter(lambda: f.read(1 << 20), b''):
                digest.update(block)
        verify(receipt['sha256'] == digest.hexdigest(), key+' GLB')
        if record is not None:
            verify(record['sha256'] == receipt['sha256'], key+' catalogued GLB')
    return reply


def check(originals=False):
    props = read(ROOT/'Design/Foundry.json')
    people = read(ROOT/'Design/Silhouettes.json')
    ids = set()
    models = set()
    counts = Counter()
    spent = Decimal(0)
    shown = Decimal(0)
    for name, jobs, amount, limits in entries():
        verify(name not in models, name+' repeated')
        models.add(name)
        spare = name == 'DarkCourier'
        prop = limits is not None
        directory = ROOT/'Content/River'
        package = (directory/'Foundry'/name/('SM_'+name+'.uasset') if prop else
                   directory/'People'/name/'Portrait'/('SK_'+name+'Portrait.uasset'))
        verify(package.is_file() == (not spare), name+' imported package')
        if spare:
            verify(name not in people and name not in props and not prop, name+' is set aside')
            catalog = {}
        elif prop:
            catalog = dict(model=props[name])
            verify(limits == (props[name]['triangles'], props[name]['texture_cap']), name+' delivery limits')
        else:
            verify(people[name]['source'] == name, name+' source')
            catalog = people[name]['jobs']
        paid = Decimal(0)
        for stage, ref in zip(KINDS, jobs):
            key = name+'/'+stage
            verify(ref not in ids, key+' reused task')
            ids.add(ref)
            counts[stage] += 1
            record = catalog.get(stage)
            if not spare:
                verify(record is not None, key+' missing')
                if stage != 'check':
                    verify(record['source'] == f'SourceAssets/Characters/{key}.glb', key+' path')
                    verify(re.fullmatch('[a-f0-9]{64}', record['sha256']), key+' digest')
            if originals:
                record = artist_check(name, stage, record, jobs[0])
            if record is not None:
                verify(record['task_id'] == ref and record['type'] == KINDS[stage], key+' task')
                paid += Decimal(str(record['credits_consumed']))
        if not spare or originals:
            verify(paid == amount, name+' credits')
        if not spare:
            shown += amount
        spent += amount
    verify(counts == dict(model=92, check=17, rig=17), 'Ledger count changed')
    verify((shown, spent) == (2220, 2265), 'Ledger total changed')
    if not originals:
        print('Read 91 catalogue entries and imported packages. Spare guard has ledger metadata only.')
    else:
        print('Compared 126 original tasks and 109 SHA-256 digests.')
    print(len(ids), 'tasks.', shown, 'credits in game,', spent-shown, 'set aside,', spent, 'total.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--originals', action='store_true', help='Check against the workstation GLB archive')
    check(parser.parse_args().originals)
