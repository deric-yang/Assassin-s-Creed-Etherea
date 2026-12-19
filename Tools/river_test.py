"""Control an actual UE pawn with movement input. Never teleport within a route."""
from tide import *
from collections import Counter
FIRST=[(-31,-1.5,0,'Arrival'),(-18,0,0),(-1,0,4.55,'Crown'),(17.4,0,0,'GateStreet')]
PATHS={
 'roof':FIRST+[(18.7,-6.7,0),(19.04,-6.7,0,'Planks','climb'),(20.72,-6.7,1.07,'Low','climb'),
               (22.75,-6.7,2.2,'High','climb'),(28.9,-6.7,3.3,'Gap','jump'),(36.85,-6.7,3.3,'NextGap','jump'),
               (43.5,-6.7,3.3,'LastRoof'),(47,-6.7,0,'Alley')],
 'rise':FIRST+[(33,2.95,0),(47,2.95,0,'Cart'),(47.65,36.6,0,'GateFoot'),(51.35,36.6,0),(51.35,13.3,10.6,'Top'),
               (57.45,13.3,10.6),(57.45,0,10.6),(49,0,10.6,'Outlook','survey'),(49,0,10.6,'Leap','dive'),
               (39,0,1.35,'Straw'),(34,0,0,'Return')],
 'vault':FIRST+[(27,3.76,0,'Counter','vault'),(27,7.2,0,'Across')],
 'loop':FIRST+[(33,-2.85,0),(47,-2.85,0),(55,0,0,'ThroughGate'),(95.5,0,0,'InnerStreet'),(95.5,-18.15,0),(67,-18.15,0),
               (67,-36,0,'OilLane'),(45.98,-36,0),(19.9,-36,0,'Wharf'),(16.7,-36,0),(16.7,-62,0),(0,-62,3.5,'ReedBridge'),
               (-16.25,-62,0),(-16.25,0,0,'SouthQuay'),(-31,-1.5,0,'Home')],
 'visit':[(-31,-1.5,0,'Arrival'),(-26.24,-3.07,0,'Market','talk'),(-17.1,.6,0,'Bridgehead'),(-8,1.4,3.54,'Baker'),
          (-2.56,2.05,4.4,'Caller','talk'),(4.1,1.316,4.28,'Stalls'),(17.3,0,0,'GateStreet')]
}
class Journey:
    def __init__(self,p,folder,log):
        self.p=p;self.folder=folder;self.log=log
        self.runs={};self.durations=[];self.modes=Counter();self.shot=set()
        self.queue=list(PATHS)[:4] if CASE.startswith('all') else [CASE.split('_')[0]]
        self.none=CASE.startswith('still')
        self.menus=CASE.startswith('menu')
        self.requests=[]
        self.initialize()
    def initialize(self):
        self.name=self.queue.pop(0)
        self.trace=[];self.visits=[];self.i=0;self.total=0;self.timer=0;self.idle=0;self.issued=False;self.waited=0
        self.marks=PATHS.get(self.name,FIRST)
        self.p.run=True;self.p.clear();self.p.run=True
        self.last_record=-10
        self.log('begin route',name=self.name,marks=len(self.marks))
    def snap(self,label):
        if not label or NOGRAPHICS or label in self.shot or '-RiverShots' not in CMD:return
        self.shot.add(label)
        image=(self.folder/(label+'.png')).as_posix()
        K.execute_console_command(self.p.w,'HighResShot 1 filename="'+image+'"')
        self.log('image requested',path=image)
    def finish(self,error=''):
        p=self.p
        if not error:
            if self.name=='rise' and not (p.surveyed and p.dived):error='Missing survey or leap'
            if self.name=='roof' and not (p.climbs==3 and p.jumps==2):error='Expected three climbs and two running jumps'
            if self.name=='vault' and p.vaults!=1:error='Expected one vault'
            if self.name=='visit':
                if len(set(self.requests))<2:error='Expected two different speakers'
                if '-RiverQuiet' in CMD and [v[0] for v in p.crowd.heard if v[2]=='asked']!=self.requests:error='Conversation mismatch'
        record=dict(name=self.name,passed=not bool(error),error=error,elapsed=round(self.total,3),completed=self.i,
                    marks=len(self.marks),visits=self.visits,**p.diagnostics())
        if p.sound:
            record['footfalls']=p.sound.footsteps
            calls=[v[1] for v in p.sound.traces]
            record['repeat_errors']=sum(n in calls[max(0,i-2):i] for i,n in enumerate(calls))
            (self.folder/'audio.json').write_text(json.dumps(dict(steps=p.sound.traces,
                voices=p.crowd.heard if p.crowd else [],loops=list(p.sound.loops)),indent=1))
        if p.crowd:record['asked']=self.requests[:]
        self.runs[self.name]=record
        (self.folder/(self.name+'.trace.json')).write_text(json.dumps(self.trace))
        durations=sorted(self.durations) or [0]
        result=dict(case=CASE,passed=all(item['passed'] for item in self.runs.values()) and not self.queue,
                    no_graphics=NOGRAPHICS,frames=len(self.durations),states=dict(self.modes),runs=self.runs,
                    p50_ms=round(1000*durations[len(durations)//2],3),p95_ms=round(1000*durations[int(.95*len(durations))],3))
        (self.folder/'report.json').write_text(json.dumps(result,indent=2))
        self.log('route result',name=self.name,passed=not error,reason=error,metres=record['dist_m'],marks=self.i)
        if not self.queue:return True
        p.reset()
        self.initialize()
        return False
    def test(self,dt):
        p=self.p
        self.total+=dt;self.durations.append(dt)
        self.modes[p.pose]+=1
        if self.total<(.47 if NOGRAPHICS else 4.6):return False
        pos=p.a.get_actor_location()
        if self.total-self.last_record>=.17:
            self.trace.append([round(self.total,3),self.i,*xyz(pos),p.mode,p.pose,round(flat(p.a.get_velocity()),2)])
            self.last_record=self.total
        if self.menus:
            phase=int((self.total-(.47 if NOGRAPHICS else 4.6))/(.61 if NOGRAPHICS else 2.2))
            p.map=phase==1;p.help=phase==2;p.clean=phase==3
            if phase>3 and p.hud is not None:
                (self.folder/'hud.json').write_text(json.dumps({'pages':list(p.hud.pages),'mapped':p.hud.viewport.is_widget_added(p.hud.root)},indent=2))
                return self.finish()
            if phase>3:return self.finish('HUD missing')
            label=['Street','Map','Help','Clean'][phase]
            if self.waited==phase:self.snap(label)
            self.waited=phase
            return False
        if self.none:
            self.snap('Arrival')
            if self.total>float(arg('RiverHold','9')):return self.finish()
            return False
        if p.blocked or p.resets:return self.finish('Blocked sweep or reset')
        if self.i>=len(self.marks):
            self.idle+=dt
            return self.finish() if self.idle>1 else False
        self.timer+=dt
        m=self.marks[self.i]
        if self.timer>18:return self.finish('Timeout targeting '+str(m))
        if p.mode!='free':
            if p.mode=='survey' and p.t>=3.1:self.snap('Panorama')
            if p.mode=='dive' and p.t>.71:self.snap('Air')
            if p.mode=='climb' and p.t>.38:self.snap('Climb')
            return False
        d=V(m[0]*100,m[1]*100,m[2]*100+92)-pos
        act=m[4] if len(m)>4 else ''
        name=m[3] if len(m)>3 else ''
        step=act in ['climb','vault']
        if not self.issued and (flat(d)>(13 if step else 34) or abs(d.z)>72 or not p.c.is_moving_on_ground()):
            if flat(d)>8:
                p.a.add_movement_input(V(d.x/flat(d),d.y/flat(d),0),1. if act=='jump' else clamp(flat(d)/(175 if step else 120),.1,1),True)
            if flat(d)>53:
                p.yaw=turn(p.yaw,yawto(d.x,d.y),clamp(7*dt))
                p.pitch=lerp(p.pitch,-10,clamp(6*dt))
            return False
        self.snap(name)
        if act and not self.issued:
            if step:
                fw=V(0,1,0) if act=='vault' else V(1,0,0)
                p.a.set_actor_rotation(rot(90 if act=='vault' else 0),True)
                p.a.add_movement_input(fw,.04,True)
                self.waited+=dt
                if self.waited<.16:return False
            if act in ('survey','talk'):
                p.use()
                if act=='talk' and p.crowd and p.crowd.focus:self.requests.append(p.crowd.focus.id)
            else:p.spring(fw if step else None)
            self.issued=True
            if act!='jump':return False
        if act=='talk':
            self.waited+=dt
            if self.waited>1.1:self.snap(name+'Voice')
            if self.waited<4.4:return False
        visit=dict(label=name,action=act,at=round(self.total,2),pos=xyz(pos))
        self.visits.append(visit)
        if name:self.log('reached',**visit)
        self.i+=1;self.timer=0;self.waited=0;self.issued=False
        return False
