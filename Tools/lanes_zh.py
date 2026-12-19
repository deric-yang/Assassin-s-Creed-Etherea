"""Stage only what is spoken. English transcriptions remain in the audio ledger."""
from pathlib import Path
import csv,json,re
root=Path(__file__).resolve().parents[1]
runtime=root/'Content/River/Data'
def source(key):
    with (root/'Design'/(key+'.tsv')).open(encoding='utf-8-sig') as f:
        rows=list(csv.DictReader(f,delimiter='|'))
    d={r['Id']:r for r in rows}
    assert len(d)==len(rows)
    return d
def spoken(r):
    s=re.sub(r'\[[^\]]+\]\s*','',r['Mandarin']).strip()
    assert not re.search('[A-Za-z]',s),s
    return s
def residents(rows):
    table=source('neighbours')
    voices=source('cast')
    assert set(table)==set(voices)=={r['id'] for r in rows}
    assert len({v['Name'] for v in table.values()})==len(table)
    for r in rows:
        k=r['id'];v=table[k]
        r.update(name=v['Name'],trade=v['Trade'],line=spoken(voices[k]))
    return rows
def refresh():
    path=runtime/'Riverfolk.json'
    body=json.loads(path.read_text(encoding='utf8'))
    rows=residents(body['residents'])
    path.write_text(json.dumps(body,indent=1,ensure_ascii=True),encoding='utf8')
    path=runtime/'Responses.json'
    reactions=json.loads(path.read_text(encoding='utf8'))
    more=source('encounters')
    assert set(more)==set(reactions)
    for k,v in reactions.items():
        assert more[k]['Owner']==v['owner']
        v['subtitle']=spoken(more[k])
    path.write_text(json.dumps(reactions,indent=2,ensure_ascii=True),encoding='utf8')
    print('Mandarin',len(rows),len(reactions),max([len(r['line']) for r in rows]))
if __name__=='__main__':refresh()
