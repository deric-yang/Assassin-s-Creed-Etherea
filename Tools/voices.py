"""Cast production with exclusive requests. No POST retries. Read-only recovery by request text."""
import json, sys, argparse, csv, time, hashlib, urllib.parse, urllib.request
from pathlib import Path
sys.path.insert(0,str(Path.home()/'.codex/skills/elevenlabs-voice/scripts'))
import elevenlabs as voice
ROOT=Path(__file__).resolve().parents[1]
RAW=ROOT/'SourceAssets/Audio/Cast'
VOICES={'Gavin':'YGeNjTKY1wBaKygyl4y8','Sarah':'EXAVITQu4vr4xnSDxMaL','Roger':'CwhRBWXzGAHq8TQ4Fs17',
        'Jessica':'cgSgspJ2msm6clMCkdW9','George':'JBFqnCBsd6RMkjVDRZzb','Matilda':'XrExE9yKIg1WjnnlVkGX'}
def roster():
    with (ROOT/'Design/cast.tsv').open(encoding='utf8') as f:
        rows=list(csv.DictReader(f,delimiter='|'))
    for k in ['Id','Name','Trade','Mandarin','Subtitle']:
        vals=[r[k] for r in rows]
        assert len(set(vals))==len(vals) and all(vals),k
    return rows
def matches(r,content):
    if content==r['Mandarin']:return True
    if r['Id'] not in {'B213','B214','B215','B216'}:return False
    for cue in ['[urgent] ','[shouts] ','[strained] ','[relieved] ','[excited] ']:
        content=content.replace(cue,'')
    return content==r['Mandarin']
def generate(r):
    path=RAW/(r['Id']+'.mp3')
    rec=path.with_name(path.name+'.request.json')
    if rec.exists():
        data=json.loads(rec.read_text(encoding='utf8'))
        assert matches(r,data['request']['text']),r['Id']
        if not path.exists(): print(r['Id'],'check history',flush=True)
        return
    path.parent.mkdir(parents=True,exist_ok=True)
    (RAW/(r['Id']+'.zh.txt')).write_text(r['Mandarin'],encoding='utf8')
    try:
        result=voice.synthesize(r['Mandarin'],VOICES[r['Voice']],'eleven_v3','zh',path)
        print(r['Id'],result['bytes'],result['character_cost'],flush=True)
    except Exception as err:
        print(r['Id'],type(err).__name__,str(err)[:120] if type(err) is ValueError else '',flush=True)
def recover(rows):
    remaining={r['Mandarin']:r for r in rows if (RAW/(r['Id']+'.mp3.request.json')).exists() and not (RAW/(r['Id']+'.mp3')).exists()}
    if not remaining:return
    query='/v1/history?page_size=100'
    for page in range(3):
        items,_=voice.api(query)
        for item in items['history']:
            content=item.get('text')
            if content not in remaining:continue
            r=remaining[content]
            if item['voice_id']!=VOICES[r['Voice']]:continue
            hid=urllib.parse.quote(item['history_item_id'],safe='')
            req=urllib.request.Request(voice.BASE+'/v1/history/'+hid+'/audio',headers={'xi-api-key':voice.credential()})
            with urllib.request.build_opener(voice.NoRedirect()).open(req,timeout=90) as resp:
                data=resp.read()
            assert len(data)>1000
            path=RAW/(r['Id']+'.mp3')
            with path.open('xb') as f:f.write(data)
            rec=path.with_name(path.name+'.request.json')
            meta=json.loads(rec.read_text(encoding='utf8'))
            meta.update(state='recovered_from_history',history_item_id=hid,bytes=len(data),alignment=False,character_cost=item.get('character_count_change_from',0)-item.get('character_count_change_to',0))
            rec.write_text(json.dumps(meta,ensure_ascii=False,indent=2),encoding='utf8')
            print(r['Id'],'recovered',flush=True)
            remaining.pop(content)
        if not remaining or not items['has_more']:break
        query='/v1/history?page_size=100&start_after_history_item_id='+urllib.parse.quote(items['last_history_item_id'],safe='')
    print('Unmatched:',[r['Id'] for r in remaining.values()])
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('task',choices=['sample','record','recover','list'])
    p.add_argument('--first',type=int,default=1);p.add_argument('--last',type=int,default=None)
    args=p.parse_args()
    cast=roster()
    rows=cast[args.first-1:args.last]
    if args.task=='list':print(len(cast))
    if args.task=='sample':rows=cast[:6]
    if args.task=='recover':recover(rows)
    if args.task in ('sample','record'):
        for row in rows:generate(row)
