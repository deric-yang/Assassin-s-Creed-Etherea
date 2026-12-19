"""Market and boat director for the content-only editor play session."""
import math,json
from tide import *
import canal
MANIFEST=json.loads((ROOT/'Content/River/Data/Riverfolk.json').read_text())['residents']
METRICS={r['name']:r['seconds'] for r in json.loads((ROOT/'QA/audio_import.json').read_text())}
def cm(x,y,z):return V(x*100,y*100,z*100)
def deck(x,y):
    for off,L,H,w in [(0.,17.,4.55,8.6),(-62.,15.,3.5,4.8)]:
        if abs(y-off)<=w*.5 and abs(x)<=L:
            a=(x/L+1)*12;i=math.floor(a)
            return H*(1.-lerp((i/12-1)**2,((i+1)/12-1)**2,a-i))
    return 0.
def prop(key,name):
    item=add(u.StaticMeshActor,key,V(0,0,-626))
    c=item.static_mesh_component
    c.set_mobility(u.ComponentMobility.MOVABLE)
    c.set_collision_profile_name('NoCollision')
    c.set_collision_enabled(u.CollisionEnabled.NO_COLLISION)
    c.set_static_mesh(asset('Kit/SM_'+name))
    if name in ('RiverLamp','Lantern','Basket','Hat','Umbrella'):c.set_cast_shadow(False)
    return item
def actor(key,skin,dress=None):
    item=add(u.SkeletalMeshActor,key,V(0,0,-760))
    c=item.skeletal_mesh_component
    c.set_mobility(u.ComponentMobility.MOVABLE)
    c.set_collision_profile_name('NoCollision')
    c.set_collision_enabled(u.CollisionEnabled.NO_COLLISION)
    c.set_skeletal_mesh_asset(asset('People/'+skin+'/SK_'+skin))
    if dress:
        c.set_material(0,asset('People/Livery/MI_'+key))
        item.set_actor_scale3d(V(dress['width'],dress['width'],dress['height']))
    c.set_cast_shadow(False)
    return item
def rehearse():
    # All staging takes place in a temporary editor world. PIE clones this world before possession.
    assert len(MANIFEST)>=100
    for r in MANIFEST:
        key=r['id']
        actor(key,r['skin'],r)
        if r['carry']:prop(key+'_Prop',r['carry'])
        asset('Audio/VO_'+key)
    for i in range(14):
        prop('Hull'+str(i),canal.skiff_asset(i))
        prop('Spar'+str(i),'Mast')
    for i in range(42):prop('Light'+str(i),'RiverLamp')
    for i,kind in enumerate(['Carriage','HandCart']):
        prop('Bed'+str(i),kind)
        for side in ['L','R']:prop('Wheel'+str(i)+side,'Wheel')
        if '-RiverNoAnimals' not in CMD:actor('Team'+str(i),['Chestnut','Miller'][i])
    A.select_nothing()
class Fleet:
    def __init__(self,items):
        self.actors=items
        self.lamps=canal.lamps()
        self.boats=[canal.vessel(i,0) for i in range(14)]
        self.lit={i:None for i in range(len(self.lamps))}
        self.carts=[]
        self.ready=0
        self.passes=0;self.ducks=0;self.calls=0;self.warn=False
        self.seen=set()
        for i,b in enumerate(self.boats):
            scale=V(b['s'],b['s'],b['s'])
            items['Hull'+str(i)].set_actor_scale3d(scale)
            items['Spar'+str(i)].set_actor_scale3d(scale)
        self.teams=0
        for i,skin in enumerate(('Chestnut','Miller')):
            team=items.get('Team'+str(i))
            if not team:continue
            self.teams+=1
            c=team.skeletal_mesh_component
            c.set_cast_shadow(True)
            c.play_animation(asset('People/'+skin+'/Moves/'+skin+'Walk'),True)
    def step(self,t,p,frame):
        warn=False
        A=self.actors
        X=p.x*.01;Y=p.y*.01
        for i in range(14):
            b=canal.vessel(i,t)
            if b['crossing'] and not self.boats[i]['crossing']:
                self.passes+=1
                if b['fold']>.999:self.ducks+=1
            self.boats[i]=b
            if b['call']:warn=True
            if abs(b['y']-Y)>95 and (i+frame)%6:continue
            if i>=8 and abs(b['y']-Y)>30 and (i+frame)%3:continue
            A['Hull'+str(i)].set_actor_location_and_rotation(cm(b['x'],b['y'],b['z']),rot(b['yaw'],b['pitch'],b['roll']),False,True)
            pos,r=canal.mast(b)
            A['Spar'+str(i)].set_actor_location_and_rotation(cm(*pos),rot(*r),False,True)
        if warn and not self.warn:self.calls+=1
        self.warn=warn
        for i,lamp in enumerate(self.lamps):
            if self.ready and (abs(X)>48 or abs(lamp[1]-Y)>45) and (i+frame)%12:continue
            if self.ready and (abs(X)>22 or abs(lamp[1]-Y)>23) and (i+frame)%4:continue
            o=A['Light'+str(i)]
            if not self.ready:o.set_actor_rotation(rot(67*i),True)
            o.set_actor_location(cm(*canal.float_light(lamp,t)),False,True)
        self.carts=[]
        for i in range(2):
            q=canal.cart(i,t);self.carts.append(q)
            if self.ready and abs(X-q['x'])>57 and frame%5:continue
            s=str(i);x=q['x'];y=q['y'];r=q['yaw'];w=.85 if not i else .61
            A['Bed'+s].set_actor_location_and_rotation(cm(x,y,0),rot(r),False,True)
            lateral=direction(r+90)*w*100
            for sign,tag in [(-1,'L'),(1,'R')]:
                A['Wheel'+s+tag].set_actor_location_and_rotation(cm(x,y,.55)+lateral*sign,rot(r,q['pitch']),False,True)
            team=A.get('Team'+s)
            if team:
                team.set_actor_location_and_rotation(cm(*q['front']),rot(q['heading']-90),False,True)
                team.skeletal_mesh_component.set_play_rate(q['walk']/(1. if not i else .8333))
        self.ready=1
class Resident:
    def __init__(self,row,items):
        self.row=row;self.id=row['id'];self.body=items[self.id];self.prop=items.get(self.id+'_Prop')
        self.track=Track(self.body.skeletal_mesh_component,row['skin'])
        self.base=asset('Audio/VO_'+self.id)
        self.duration=METRICS['VO_'+self.id]
        self.prop_kind=row['carry']
        self.order=int(self.id[1:])-1
        self.partner=row.get('partner',0)-1
        self.watch=row['bridge']
        self.crew=row.get('boat',-1)
        self.speech=0;self.last=-180;self.spoken=0
        self.speed=row['speed']
        self.stops=[]
        path=row['places']
        self.cycle=0
        for i,(x,y,hold,act,angle) in enumerate(path):
            a,b=path[(i+1)%len(path)][:2]
            travel=math.hypot(a-x,b-y)/self.speed
            self.cycle+=hold+travel
            self.stops.append((x,y,hold,act,angle,travel,a,b))
        self.time=self.cycle*row['phase']
        self.pose='Rest';self.moving=False;self.visibility=None;self.shadow=None
        self.yaw=path[0][4];self.x=path[0][0];self.y=path[0][1];self.z=deck(self.x,self.y)
        self.dist=1e6;self.walked=0;self.switches=0;self.skip=0;self.ax=0;self.ay=0
        self.position=cm(self.x,self.y,self.z)
        self.seen=False;self.rate=1;self.greeting=False
    def schedule(self,dt,elapsed,boats,viewer,pause=False):
        self.speech-=dt
        self.greeting=boats.warn and self.watch and abs(self.x)<14.2
        if not self.greeting and self.speech<=0:self.time+=dt
        self.moving=False
        a=self.time%self.cycle
        if self.crew==14:
            x,y,z,f,act=-7.39,-32.81,-1.17,245.,'Rest'
        elif self.crew>=0:
            b=boats.boats[self.crew]
            x,y,z=canal.crew(b)
            f=b['yaw']
            act='Call' if b['call'] else ('Point' if a<1.9 else 'Rest')
        else:
            for x,y,hold,act,f,travel,x1,y1 in self.stops:
                if a<hold or len(self.stops)==1:
                    part=a/max(.01,hold)
                    if part>.46:act='Wave' if (part>.79 and self.order%7==0) else 'Rest'
                    if self.partner>=0:
                        talking=(int(elapsed/4.6+min(self.order,self.partner))%2==0)==(self.order<self.partner)
                        act='Talk' if talking else 'Nod'
                    break
                a-=hold
                if a<travel:
                    self.moving=True
                    x=lerp(x,x1,a/travel);y=lerp(y,y1,a/travel)
                    f=yawto(x1-x,y1-y)
                    act='Carry' if self.prop_kind=='Bundle' else 'Walk'
                    break
                a-=travel
            z=deck(x,y)
        if self.greeting:
            self.moving=False
            f=90
            act='Nod' if self.prop_kind=='Bundle' else 'Call' if self.order%3==0 else 'Point'
        dx=viewer.x*.01-x;dy=viewer.y*.01-y
        if self.speech>0:
            self.moving=False;f=yawto(dx,dy)
            act='Call' if self.order==0 or self.crew>=0 else 'Talk'
        self.dist=math.hypot(dx,dy)
        if self.pose!=act:self.switches+=1
        if elapsed>dt and self.crew<0:self.walked+=math.hypot(x-self.x,y-self.y)
        self.x=x;self.y=y;self.z=z
        self.yaw=move(self.yaw,f,dt*(435 if self.speech>0 else 219)) if self.seen else f
        self.pose=act
        self.rate=clamp(self.speed/(.94 if act=='Carry' else 1.33),.62,1.46) if self.moving else self.row['timing']
        self.skip+=dt
    def place(self,crowd,viewer,frame):
        d=self.dist
        visible=d<91
        if visible!=self.visibility:
            self.body.set_actor_hidden_in_game(not visible)
            if self.prop:self.prop.set_actor_hidden_in_game(not visible)
            self.visibility=visible
        if not visible:return
        threshold=.0 if d<15 else .037 if d<29 else .09 if d<54 else .176
        if self.seen and self.skip<threshold:return
        dt=self.skip;self.skip=0
        shadow=d<17
        changed=not self.seen or self.pose!=self.track.current
        c=self.body.skeletal_mesh_component
        if shadow!=self.shadow:
            c.set_cast_shadow(shadow)
            self.shadow=shadow
        shiftX=0.;shiftY=0.
        if self.moving and d<39:
            side=direction(self.yaw+90)
            length=0.
            for ref in crowd.people:
                if ref is self:continue
                a=self.x-ref.x;b=self.y-ref.y
                if abs(a)>.9 or abs(b)>.9 or abs(self.z-ref.z)>1.05:continue
                length+=clamp((.88-math.hypot(a,b))*.86,0,.42)*(1 if side.x*a+side.y*b>-.01 else -1)
            dx=self.x-viewer.x*.01;dy=self.y-viewer.y*.01
            if abs(self.z+.9-viewer.z*.01)<1.1:
                length+=clamp((1.21-d)*.86,0,.51)*(1 if side.x*dx+side.y*dy>-.01 else -1)
            for q in crowd.fleet.carts:
                for x,y in [(q['x'],q['y']),q['front'][:2]]:
                    dx=self.x-x;dy=self.y-y
                    dist=math.hypot(dx,dy)
                    if dist<2.5:
                        length+=clamp((2.4-dist)*1.16,0,1.29)*(1 if side.x*dx+side.y*dy>=0 else -1)
            cap=.41 if abs(self.x)<17 else (1.18 if self.x>68 else .49)
            shiftX=clamp(length,-cap,cap)*side.x
            shiftY=clamp(length,-cap,cap)*side.y
        self.ax=lerp(self.ax,shiftX,clamp(dt*6.3));self.ay=lerp(self.ay,shiftY,clamp(dt*6.3))
        x=self.x+self.ax;y=self.y+self.ay
        z=self.z if self.crew>=0 else deck(x,y)
        self.position=cm(x,y,z+.004)
        if not self.seen or self.moving or self.crew>=0 or abs(self.ax)+abs(self.ay)>.001 or abs(turn(self.old_yaw,self.yaw,1)-self.old_yaw)>.01:
            self.body.set_actor_location_and_rotation(self.position,rot(self.yaw-90),False,True)
            self.old_yaw=self.yaw
        if changed:self.track.pose(self.pose,self.rate,initial=self.row['phase']*.87)
        self.seen=True
        if self.prop:
            Z=V(0,0,1)
            fw=direction(self.yaw);side=direction(self.yaw+90)
            h=self.row['height'];k=self.prop_kind
            hand=c.get_socket_location('hand_l')
            if k=='Hat':
                p=c.get_socket_location('Head')+Z*(22.5*h)
            elif k=='Bundle':
                p=(hand+c.get_socket_location('hand_r'))*.5-fw*5 if self.pose=='Carry' else c.get_socket_location('spine_03')-fw*24-Z*23
            elif k=='Lantern':p=hand-side*8
            elif k=='Basket':p=hand-side*12
            elif k=='Umbrella':p=hand+fw*8-side*6-Z*8
            else:p=hand
            self.prop.set_actor_location_and_rotation(p,rot(self.yaw),False,True)
class Crowd:
    def __init__(self,w,cast):
        self.w=w
        self.people=[Resident(r,cast) for r in MANIFEST]
        self.fleet=Fleet(cast)
        self.frame=0;self.near=None;self.focus=None;self.until=0.
        self.remain=0;self.until=2.8;self.timer=0;self.current=None;self.heard=[]
        self.watches=0;self.close_calls=0;self.attenuation=0
        self.voiceassets=sum(bool(x.base) for x in self.people)
        self.new_warning=False
    def metrics(self):
        return dict(residents=len(self.people),loaded_bodies=sum(bool(r.body) for r in self.people),seen=sum(r.seen for r in self.people),
                    walk_or_errand=sum(r.walked>1 for r in self.people),gestures=sum(r.switches>1 for r in self.people),
                    voices=self.voiceassets,lines=len(self.heard),speakers=[v[0] for v in self.heard],bridge_watchers=self.watches,
                    river_calls=self.close_calls,boats=len(self.fleet.boats),passages=self.fleet.passes,lowered=self.fleet.ducks,
                    mast_signals=self.fleet.calls,caravans=len(self.fleet.carts),animals=self.fleet.teams,lamps=len(self.fleet.lamps))
    def say(self,p,r,forced=False):
        if not r:return False
        if self.current==r and self.remain>0:return True
        if self.current:self.current.speech=0
        self.remain=max(2.65,r.duration+.32)
        self.current=r;r.last=self.timer;r.spoken+=1;r.speech=self.remain
        self.until=self.timer+self.remain+(5.7 if forced else 7.65)
        self.heard.append((r.id,round(self.timer,2),'asked' if forced else 'street'))
        if p.sound:p.sound.voice(r.base,r.position+V(0,0,148),forced)
        if forced:p.until=0.
        if QA:out_line('speech '+str(self.heard[-1]))
        return True
    def listen(self,p):return self.say(p,self.focus,True)
    def tick(self,p,dt):
        self.remain-=dt;self.frame+=1;self.timer+=dt
        viewer=p.a.get_actor_location()
        self.fleet.step(self.timer,viewer,self.frame)
        if self.fleet.warn:self.new_warning=True
        else:self.new_warning=False
        closest=2.429;winner=None
        candidate=None;score=4.51
        n=0
        for r in self.people:
            r.schedule(dt,self.timer,self.fleet,viewer)
            if r.greeting:n+=1
            if abs(viewer.z*.01-.92-r.z)>1.57:continue
            if r.dist<closest:closest=r.dist;winner=r
            v=r.dist+clamp((58-self.timer+r.last)*.016,0,.582)
            if v<score and self.timer-r.last>46 and self.current!=r:score=v;candidate=r
        self.watches=max(self.watches,n)
        self.focus=winner;self.near=winner.row if winner else None
        for r in self.people:r.place(self,viewer,self.frame)
        if self.remain<=0 and p.mode=='free' and not p.map and not p.help and not (QA and '-RiverQuiet' in CMD):
            caller=self.people[0]
            if self.new_warning and caller.dist<11.9 and self.timer-caller.last>48 and viewer.z>90:
                self.say(p,caller);self.close_calls+=1
            elif self.timer>=self.until:
                boats=[r for r in self.people if r.crew>=0 and r.dist<10.5 and self.timer-r.last>46]
                if boats and (candidate is None or self.current==caller):candidate=min(boats,key=lambda o:o.dist)
                if candidate:self.say(p,candidate)
