"""Only the new residents. Never submit jobs from the build."""
import json,hashlib
from pathlib import Path
import stride_export as exp
import weave_motion as wm
from stride_carry import SLOW,CALM
from stride_rig import DEFS
from stride_audit import check
ROOT=Path(__file__).resolve().parents[1]
CAST={'Lecturer':179,'Cantor':173}
STATUES={'Vairocana':375,'Lokapala':369,'Lutenist':371,'ParasolKing':383,'DragonKing':365,'WaterMoon':457}
ACTIONS={'Rest','Walk','Talk','Nod','Pick','Point','Pause','Call','Carry'}
def build():
    receipt={}
    gaits=ROOT/'Content/River/Data/Gaits.json'
    data=json.loads(gaits.read_text(encoding='utf-8'))
    CALM.add('Cantor');SLOW.add('Lecturer')
    for name,h in (CAST|STATUES).items():
        folder=ROOT/'SourceAssets/Characters'/name
        info=dict(height_cm=h,jobs={})
        for stage in (('model','check','rig') if name in CAST else ('model',)):
            reply=json.loads((folder/(stage+'.result.json')).read_text(encoding='utf-8'))
            assert reply['status']=='success'
            entry=dict(id=reply['task_id'],credits=reply.get('credits_consumed'))
            if stage!='check':
                entry['sha256']=hashlib.sha256((folder/(stage+'.glb')).read_bytes()).hexdigest()
                assert entry['sha256']==json.loads((folder/(stage+'.sha256.json')).read_text())['sha256']
            info['jobs'][stage]=entry
        receipt[name]=info
        if name not in CAST:continue
        DEFS[name]='r01'
        if not (folder/'Prepared/r01/motion.json').is_file():
            if not hasattr(wm,'LIBRARY'):wm.LIBRARY=wm.load_motion()
            wm.bake(name,h,False,'r01',ACTIONS)
        rig,clips=exp.actions(name)
        rows,record=exp.pack(rig,clips)
        data[name]={m.clip:round(100*m.speed,6) for m in clips if hasattr(m,'speed')}
        info['actions']=dict(source='Flow',count=len(clips),sha256=record['sha256'])
        print(name,info['actions'],data[name])
        assert ACTIONS=={m.clip for m in clips}
        (ROOT/'QA/Eaves'/(name+'Joints.json')).write_text(json.dumps([row for m in clips for row in check(rig,m)],default=float))
    old=gaits.read_text(encoding='utf-8')
    indent=2 if '\n ' in old else None
    gaits.write_text(json.dumps(data,indent=indent,separators=None if indent else (',',':'))+('\n' if old.endswith('\n') else ''),encoding='utf-8')
    (ROOT/'Design/eaves_people.json').write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8')

if __name__=='__main__':build()
