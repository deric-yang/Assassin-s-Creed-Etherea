"""Build the cast extension before making the new locations active on the map."""
import csv,sys
from voices import ROOT,roster,generate,recover
from voice_audit import stage
def local():
    rows=list(csv.DictReader((ROOT/'Design/peony_cast.tsv').open(encoding='utf8'),delimiter='|'))
    assert [r['Id'] for r in rows]==['B'+str(i) for i in range(138,193)]
    shared=roster()[:137]+rows
    for k in ['Id','Name','Trade','Mandarin','Subtitle']:
        assert len({r[k] for r in shared})==len(shared),k
    return rows
if __name__=='__main__':
    task=sys.argv[1]
    a,b=map(int,sys.argv[2:4])
    group=local()[a-138:b-137]
    if task=='record':
        for r in group:generate(r)
    elif task=='recover':recover(group)
    elif task=='prepare':stage(group,f'{a:03}_{b:03}')
    else:raise ValueError(task)
