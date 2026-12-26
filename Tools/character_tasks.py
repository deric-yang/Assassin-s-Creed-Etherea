"""Explicit, resumable single-character production. Never retry a generation POST."""
from pathlib import Path
import sys, json, time, hashlib, argparse
sys.path.insert(0,str(Path.home()/'.codex/skills/tripo-ai/scripts'))
import tripo
ROOT=Path(__file__).resolve().parents[1]
def save(path,obj):
    path.write_text(json.dumps(obj,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
def read(path):
    return json.loads(path.read_text(encoding='utf-8'))
def process(name,stage,fetch=True):
    folder=ROOT/'SourceAssets/Characters'/name
    def step(label,api,payload):
        record=folder/(label+'.task.json')
        # Supplemental rig job after matching the original receipt to
        # settled usage. Never submit automatically on a missing response.
        if label=='rig' and (folder/'portrait.task.json').is_file():
            record=folder/'portrait.task.json'
        if not record.is_file():
            if api=='text-to-model':
                if not 0<len(payload['prompt'])<=1024 or len(payload.get('negative_prompt',''))>255:
                    raise ValueError('Tripo text limit is 1024 characters, negative prompt 255')
            payload=dict(payload,external_task_id='bian-'+name+'-'+label)
            save(folder/(label+'.request.json'),payload)
            response=tripo.submit(api,payload,record)
        else:
            response=read(record).get('response',{})
        if 'task_id' not in response: raise RuntimeError('Uncertain previous submission. Verify task in history first.')
        tid=response['task_id']
        print(name,label,tid,flush=True)
        status=folder/(label+'.result.json')
        if not status.is_file():
            for attempt in range(90):
                try: item=tripo.task(tid)
                except (ValueError,OSError) as e:
                    if attempt>=89: raise
                    print('Read error',str(e)[:50],flush=True)
                    time.sleep(10)
                    continue
                if item['status']=='success': break
                if item['status'] in ('failed','cancelled','canceled','banned','expired'): raise RuntimeError(item['status'])
                time.sleep(12)
            else: raise RuntimeError('Resume the same task later')
            summary={k:item[k] for k in ('task_id','type','status','progress','create_time','finish_time','cost','charge','model_version','consumed_credit','credits_consumed','cost_amount','currency','created_at','completed_at') if k in item}
            if label=='check': summary['output']={k:v for k,v in item['output'].items() if not isinstance(v,str) or not v.startswith('http')}
            save(status,summary)
        if label=='check':
            print(read(status))
            return tid
        if not fetch:return tid
        out=folder/(label+'.glb')
        if not out.exists():
            d=tripo.download(tid,out)
            d['output']=out.name
            save(folder/(label+'.sha256.json'),d)
        print(out.name,out.stat().st_size,flush=True)
        return tid
    photo=folder/'Concept.png'
    if photo.exists():
        data=read(folder/'model.request.json')
        if not (folder/'model.task.json').exists() and not data.get('input'):
            data['input']=tripo.upload(photo)['file_token']
        mid=step('model','image-to-model',data)
    else:
        mid=step('model','text-to-model',read(folder/'model.request.json'))
    if stage=='model':return
    step('check','rig-check',dict(input=mid))
    if stage=='check':return
    result=read(folder/'check.result.json')['output']
    if not result.get('riggable',result.get('is_riggable',False)): raise ValueError('Inspect rig-check before proceeding')
    rig_type=result.get('rig_type','biped')
    if rig_type not in ('biped','quadruped'): raise ValueError('Inspect rig type')
    payload=dict(input=mid,model='v1.0-20240301' if rig_type=='biped' else 'v2.5-20260210',rig_type=rig_type,out_format='glb')
    if rig_type=='biped':payload['spec']='mixamo'
    step('rig','rig',payload)
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('name')
    p.add_argument('stage',choices=['model','check','rig'])
    p.add_argument('--defer-download',action='store_true',help='Save final status now. Fetch on the next invocation.')
    args=p.parse_args()
    process(args.name,args.stage,not args.defer_download)
