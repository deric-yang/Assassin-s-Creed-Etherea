"""Audit existing calls and local files. --refresh-missing issues only status GETs."""
from pathlib import Path
import json,hashlib,sys
from decimal import Decimal
ROOT=Path(__file__).resolve().parents[1]
def read(p):return json.loads(p.read_text(encoding='utf-8'))
def save(p,info):p.write_text(json.dumps(info,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def main():
    cast=read(ROOT/'Design/import_people.json')
    book=[]
    for name,rev in cast.items():
        folder=ROOT/'SourceAssets/Characters'/name
        for stage in ['model','check','rig']:
            path=folder/(stage+'.result.json')
            if not path.exists():
                assert name=='Miller' and stage=='rig' and not read(folder/'check.result.json')['output']['riggable']
                continue
            r=read(path)
            assert r['status']=='success' and r['task_id']==read(folder/(stage+'.task.json'))['response']['task_id']
            if 'credits_consumed' not in r and '--refresh-missing' in sys.argv:
                from character_tasks import tripo
                obj=tripo.task(r['task_id'])
                assert r['status']==obj['status']
                for key in ('credits_consumed','cost_amount','currency','created_at','completed_at'):
                    if key in obj:r[key]=obj[key]
                save(path,r)
            item=dict(name=name,operation=stage,task=r['task_id'],status=r['status'],credits=r.get('credits_consumed'),
                      cost=r.get('cost_amount'),currency=r.get('currency'),result=path.relative_to(ROOT).as_posix())
            if stage!='check':
                f=folder/(stage+'.glb')
                h=hashlib.sha256(f.read_bytes()).hexdigest()
                assert h==read(folder/(stage+'.sha256.json'))['sha256']
                item.update(source=f.relative_to(ROOT).as_posix(),sha256=h)
            else:item.update(riggable=r['output']['riggable'])
            book.append(item)
    assert len({row['task'] for row in book})==len(book)
    totals=dict(characters=len(cast),requests=len(book),raw_glbs=sum('sha256' in r for r in book),
        missing_costs=sum(i['credits']==None for i in book),credits=sum(i['credits'] or 0 for i in book),
        usd=str(sum(Decimal(i['cost'] or 0) for i in book if i['currency']=='USD')))
    save(ROOT/'SourceAssets/Characters/ledger.json',dict(totals=totals,jobs=book))
    print(totals)
if __name__=='__main__':main()
