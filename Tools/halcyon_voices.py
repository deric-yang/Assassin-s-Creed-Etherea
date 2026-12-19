"""Six voices for the southern water stage. Request only missing clips."""
import sys,csv,json
from voices import roster,ROOT,RAW,generate,recover

def cast():
    with (ROOT/'Design/halcyon_cast.tsv').open(encoding='utf8') as f:
        rows=list(csv.DictReader(f,delimiter='|'))
    assert [r['Id'] for r in rows]==[f'B{a}' for a in range(217,223)]
    earlier=roster()
    total=earlier[:216]+rows+earlier[222:]
    for k in ['Id','Name','Trade','Mandarin','Subtitle']:
        values=[r[k] for r in total]
        assert len(values)==len(set(values)),(k,[v for v in values if values.count(v)>1])
    assert all(r['Subtitle'].isascii() and r['Trade'].isascii() for r in rows)
    assert len(earlier)==216 or earlier[216:222]==rows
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
        stage(group,'Halcyon')
    elif task=='merge':
        assert not subset and len(group)==6
        if len(roster())==216:
            q=json.loads((ROOT/'QA/Speech_Halcyon.json').read_text())
            assert [r['id'] for r in q]==[r['Id'] for r in group]
            p=ROOT/'Design/cast.tsv'
            p.write_text(p.read_text(encoding='utf8').rstrip()+'\n'+'\n'.join((ROOT/'Design/halcyon_cast.tsv').read_text(encoding='utf8').splitlines()[1:])+'\n',encoding='utf8')
        assert roster()[216:222]==group
    elif task=='audit':
        print(len(group),sum(len(r['Mandarin']) for r in group))
    else:raise ValueError(task)
if __name__=='__main__':run(sys.argv[1],sys.argv[2:])
