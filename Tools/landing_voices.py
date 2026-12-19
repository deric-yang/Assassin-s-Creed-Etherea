"""Eight trades on the landings. Requests and audio assembly are separate."""
import csv,sys
from voices import ROOT,roster,generate,recover
from voice_audit import stage
def local():
    rows=list(csv.DictReader((ROOT/'Design/landing_cast.tsv').open(encoding='utf8'),delimiter='|'))
    assert [r['Id'] for r in rows]==['B'+str(i) for i in range(193,201)]
    shared=roster()[:192]+rows
    for k in ['Id','Name','Trade','Mandarin','Subtitle']:
        seen=set()
        for r in shared:
            assert r[k] not in seen,r[k]
            seen.add(r[k])
    return rows
if __name__=='__main__':
    task=sys.argv[1]
    group=local()
    if len(sys.argv)>2:group=[r for r in group if r['Id'] in sys.argv[2:]]
    if task=='record':
        for r in group:generate(r)
    elif task=='recover':recover(group)
    elif task=='prepare':stage(group,'Landing')
    elif task=='merge':
        assert len(roster())==192
        path=ROOT/'Design/cast.tsv'
        path.write_text(path.read_text(encoding='utf8').rstrip()+'\n'+
            '\n'.join('|'.join(r.values()) for r in group)+'\n',encoding='utf8')
        assert len(roster())==200
    elif task=='check':print(len(group),sum(len(r['Mandarin']) for r in group))
    else:raise ValueError(task)
