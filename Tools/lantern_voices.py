"""Twelve voices of the potters' lane. Checks precede paid generation.
Reconcile missing receipts with the read-only history operation in voices.py."""
import sys,csv,json
from voices import roster,ROOT,RAW,generate,recover

def cast():
    with (ROOT/'Design/lantern_cast.tsv').open(encoding='utf8') as f:
        rows=list(csv.DictReader(f,delimiter='|'))
    assert [r['Id'] for r in rows]==[f'B{a}' for a in range(201,213)]
    earlier=roster()
    total=earlier[:200]+rows+earlier[212:]
    for k in ['Id','Name','Trade','Mandarin','Subtitle']:
        values=[r[k] for r in total]
        assert len(values)==len(set(values)),(k,[v for v in values if values.count(v)>1])
    assert all(r['Subtitle'].isascii() and r['Trade'].isascii() for r in rows)
    assert len(earlier)==200 or earlier[200:212]==rows
    return rows

def run(task,subset):
    group=cast()
    if subset:group=[r for r in group if r['Id'] in subset]
    if task=='record':
        for r in group:
            generate(r)
            if not (RAW/(r['Id']+'.mp3')).exists():break
    elif task=='recover':recover(group)
    elif task=='prepare':
        from voice_audit import stage
        stage(group,'Mountain')
    elif task=='merge':
        assert not subset and len(group)==12
        if len(roster())==200:
            q=json.loads((ROOT/'QA/Speech_Mountain.json').read_text())
            assert [r['id'] for r in q]==[r['Id'] for r in group]
            p=ROOT/'Design/cast.tsv'
            p.write_text(p.read_text(encoding='utf8').rstrip()+'\n'+'\n'.join((ROOT/'Design/lantern_cast.tsv').read_text(encoding='utf8').splitlines()[1:])+'\n',encoding='utf8')
        assert roster()[200:212]==group
    elif task=='audit':
        print(len(group),sum(len(r['Mandarin']) for r in group))
    else:raise ValueError(task)
if __name__=='__main__':run(sys.argv[1],sys.argv[2:])
