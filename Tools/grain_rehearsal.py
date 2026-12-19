"""An alternate performance. Original receipts are always retained."""
import json,sys,shutil
import voices as service
from grain_voices import cast,RAW,ROOT

READS={
 'B213':('[strained] 顶住啦！[shouts] 船头别再往前了！','顶住啦！船头别再往前了！'),
 'B214':('[urgent] 好，松绳！[shouts] 把桅杆慢慢放下来！','好，松绳！把桅杆慢慢放下来！'),
 'B215':('[shouts] 喂！桥下那条粮船，快收帆！ [pause]','喂！桥下那条粮船，快收帆！'),
 'B216':('[relieved] 过去了！[excited] 一船新米，没湿一袋！','过去了！一船新米，没湿一袋！')}
def take(folder,task,ids):
    if folder=='Grain03':
        READS['B215']=('[urgent] 喂！桥下那条粮船！[shouts] 快收帆！','喂！桥下那条粮船！快收帆！')
    rows=[dict(r,Mandarin=READS[r['Id']][0]) for r in cast() if r['Id'] in ids]
    if folder=='Grain03':
        for r in rows:
            if r['Id']=='B215':r['Voice']='Jessica'
    assert len(rows)==len(set(ids))
    incoming=RAW.parent/'Takes'/folder
    if task=='record':
        service.RAW=incoming
        for r in rows:
            service.generate(r)
            if not (incoming/(r['Id']+'.mp3')).exists():break
    elif task=='recover':
        service.RAW=incoming
        service.recover(rows)
    elif task=='reel':
        import voice_audit as audit
        audit.RAW=incoming
        audit.OUT=incoming
        audit.stage(rows,folder)
    elif task=='select':
        copy=RAW.parent/'Review'/(folder+'Previous')
        copy.mkdir(parents=True,exist_ok=True)
        file=ROOT/'Design/grain_cast.tsv'
        lines=file.read_text(encoding='utf8').splitlines()
        for r in rows:
            role=r['Id']
            assert (incoming/(role+'.mp3')).is_file()
            written=json.loads((incoming/(role+'.mp3.request.json')).read_text(encoding='utf8'))['request']['text']
            assert written==r['Mandarin']
            for suffix in ['.mp3','.mp3.request.json','.mp3.alignment.json','.zh.txt']:
                source=incoming/(role+suffix)
                f=RAW/source.name
                backup=copy/source.name
                if f.exists():
                    if not backup.exists():f.rename(backup)
                    elif source.exists() and f.read_bytes()==source.read_bytes():continue
                    else:raise RuntimeError('Cannot replace '+str(f))
                if source.is_file():shutil.copy2(source,f)
            for j,line in enumerate(lines):
                if line.startswith(role+'|'):
                    fields=line.split('|');fields[3]=r['Voice'];fields[4]=READS[role][1]
                    if role=='B215':fields[5]='Ho there! Grain boat! Take in your sail!'
                    lines[j]='|'.join(fields)
        file.write_text('\n'.join(lines)+'\n',encoding='utf8')
        (copy/'decisions.json').write_text(json.dumps({k:READS[k] for k in ids},indent=2,ensure_ascii=False),encoding='utf8')
    else:raise ValueError(task)
if __name__=='__main__':take(sys.argv[1],sys.argv[2],sys.argv[3:])
