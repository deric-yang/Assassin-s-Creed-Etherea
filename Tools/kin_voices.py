"""The four families, the lion company and the pitch. Request only missing clips."""
import sys,csv,json
from voices import roster,ROOT,RAW,generate,recover

def cast():
    with (ROOT/'Design/kin_cast.tsv').open(encoding='utf8') as f:
        rows=list(csv.DictReader(f,delimiter='|'))
    assert [r['Id'] for r in rows]==[f'B{a}' for a in range(223,241)]
    earlier=roster()
    total=earlier[:222]+rows+earlier[240:]
    for k in ['Id','Name','Trade','Mandarin','Subtitle']:
        values=[r[k] for r in total]
        assert len(values)==len(set(values)),(k,[v for v in values if values.count(v)>1])
    assert all(r['Subtitle'].isascii() and r['Trade'].isascii() for r in rows)
    assert len(earlier)==222 or earlier[222:240]==rows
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
        stage(group,'Kin')
    elif task=='merge':
        assert not subset and len(group)==18
        if len(roster())==222:
            q=json.loads((ROOT/'QA/Speech_Kin.json').read_text())
            assert [r['id'] for r in q]==[r['Id'] for r in group]
            p=ROOT/'Design/cast.tsv'
            p.write_text(p.read_text(encoding='utf8').rstrip()+'\n'+'\n'.join((ROOT/'Design/kin_cast.tsv').read_text(encoding='utf8').splitlines()[1:])+'\n',encoding='utf8')
        names=ROOT/'Design/neighbours.tsv'
        records=names.read_text(encoding='utf8').strip().splitlines()
        additions=(ROOT/'Design/kin_names.tsv').read_text(encoding='utf8').strip().splitlines()[1:]
        if len(records)==223:
            assert len(set(row.split('|')[1] for row in records[1:]+additions))==240
            names.write_text('\n'.join(records+additions)+'\n',encoding='utf8')
        assert roster()[222:240]==group
        assert names.read_text(encoding='utf8').strip().splitlines()[223:241]==additions
    elif task=='audit':
        print(len(group),sum(len(r['Mandarin']) for r in group))
    else:raise ValueError(task)
if __name__=='__main__':run(sys.argv[1],sys.argv[2:])
