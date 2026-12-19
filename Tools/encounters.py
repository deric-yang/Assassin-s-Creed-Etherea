"""A small set of responses for the world, with the original speaker assignments."""
from voices import ROOT,roster,RAW,generate,recover
import json,sys,csv

def lines():
    actors={x['Id']:x for x in roster()}
    with (ROOT/'Design/encounters.tsv').open(encoding='utf8') as f:
        rows=list(csv.DictReader(f,delimiter='|'))
    out=[]
    for line in rows:
        assert line['Id'].isascii() and line['Id'].isalpha() and line['Subtitle'].isascii()
        assert not any(r['Id']==line['Id'] for r in out)
        cast=actors[line['Owner']]
        out.append(dict(line,Voice=cast['Voice'],Name=cast['Name'],Trade=cast['Trade']))
    return out

def main(action):
    rows=lines()
    if action=='record':
        for r in rows:generate(r)
    elif action=='recover':
        recover(rows)
    elif action in ('stage','breeze'):
        from voice_audit import stage
        assert all((RAW/(r['Id']+'.mp3')).is_file() for r in rows)
        from kin_reeds import render
        reply=[r for r in rows if r['Owner'] in {f'B{i}' for i in range(223,231)}]
        assert len(reply)==8
        if action=='stage':stage([r for r in rows if r not in reply],'Responses')
        render(reply,'Breeze')
        from lanes_zh import spoken
        body={r['Id']:dict(owner=r['Owner'],subtitle=spoken(r)) for r in rows}
        out=ROOT/'Content/River/Data'
        (out/'Responses.json').write_text(json.dumps(body,indent=2))
        actors={a['id']:a for a in json.loads((out/'Riverfolk.json').read_text())['residents']}
        exchanges={}
        with (ROOT/'Design/exchanges.tsv').open(encoding='utf8') as f:
            for entry in csv.DictReader(f,delimiter='|'):
                first,second,line=entry['First'],entry['Answer'],entry['Line']
                assert first not in exchanges and first!=second
                assert actors[first]['partner']==int(second[1:]) and actors[second]['partner']==int(first[1:])
                assert line=='Primary' or body[line]['owner']==second
                exchanges[first]=dict(answer=second,line=line)
        # Hand-in-hand households are registered together in RiverKin.
        assert set(exchanges)=={key for key,a in actors.items() if 'partner' in a and a.get('company')!='Family'}
        (out/'Exchanges.json').write_text(json.dumps(exchanges,indent=2))
    else:raise ValueError(action)
if __name__=='__main__':main(sys.argv[1])
