"""UE Editor Play mode. Engine CharacterMovement supplies gravity, sweeps, floor and jumps."""
import json,math,sys,functools,random,re
from pathlib import Path
import unreal as u
ROOT=Path(__file__).resolve().parents[1]
G=u.GameplayStatics;K=u.SystemLibrary;V=u.Vector
A=u.get_editor_subsystem(u.EditorActorSubsystem)
U=u.get_editor_subsystem(u.UnrealEditorSubsystem)
L=u.get_editor_subsystem(u.LevelEditorSubsystem)
MODE=u.MovementMode
CMD=K.get_command_line()
QA='-RiverQA' in CMD
NOGRAPHICS='-nullrhi' in CMD.lower()
NOCAST='-RiverNoCast' in CMD
NOWIDGETS='-RiverNoHUD' in CMD
def arg(name,default=''):
    v=re.search(r'(?:^|\s)-'+name+r'=([\w.-]+)',CMD,flags=re.IGNORECASE)
    return v[1] if v else default
CASE=arg('RiverCase','roof' if QA else 'play')
def out_line(msg):u.log('BIAN PIE '+msg)
def clamp(x,l=0,h=1):return max(l,min(h,x))
def smooth(a,b,x):
    k=clamp((x-a)/(b-a))
    return k*k*(3-2*k)
def lerp(a,b,k):return a+(b-a)*k
def yawto(dx,dy):return math.degrees(math.atan2(dy,dx))
def turn(a,b,t):return a+((b-a+180)%360-180)*t
def move(a,b,t):return a+clamp((b-a+180)%360-180,-t,t)
def rot(a=0,b=0,r=0):return u.Rotator(yaw=a,pitch=b,roll=r)
def direction(yaw,pitch=0):
    y=math.radians(yaw);p=math.radians(pitch)
    return V(math.cos(y)*math.cos(p),math.sin(y)*math.cos(p),math.sin(p))
def length(v):return math.sqrt(v.x*v.x+v.y*v.y+v.z*v.z)
def flat(v):return math.hypot(v.x,v.y)
def xyz(v):return [round(val,3) for val in (v.x,v.y,v.z)]
def see(p,t):
    d=t-p
    return rot(yawto(d.x,d.y),yawto(flat(d),d.z))
def get(o,s):return o.get_editor_property(s)
def setp(o,**params):
    for prop,value in params.items():o.set_editor_property(prop,value)
    return o
@functools.lru_cache(None)
def asset(path):
    full=path if path.startswith('/') else '/Game/River/'+path
    item=u.load_asset(full)
    if item is None:raise FileNotFoundError(full)
    return item
@functools.lru_cache(None)
def key(name):
    f=u.Key()
    f.set_editor_property('key_name',u.Name(name))
    return f
def add(kind,tag,at=V(0,0,0),yaw=0):
    o=A.spawn_actor_from_class(kind,at,rot(yaw),transient=False)
    assert o,tag
    setp(o,tags=[u.Name('Tide'),u.Name(tag)])
    o.set_actor_label(tag)
    o.set_folder_path('Rehearsal')
    return o
def prep_hero():
    a=add(u.Character,'Runner',V(-3100,-150,105))
    setp(a,use_controller_rotation_yaw=False)
    a.capsule_component.set_capsule_size(33,90,True)
    c=a.character_movement
    setp(c,orient_rotation_to_movement=True,rotation_rate=rot(635),max_walk_speed=327,max_acceleration=2300,
         braking_deceleration_walking=1900,ground_friction=7.,air_control=.51,gravity_scale=1.55,jump_z_velocity=541,max_step_height=39)
    c.set_walkable_floor_angle(48)
    a.mesh.set_skeletal_mesh_asset(asset('People/FerryRunner/SK_FerryRunner'))
    a.mesh.set_collision_enabled(u.CollisionEnabled.NO_COLLISION)
    a.mesh.set_relative_location_and_rotation(V(0,0,-92.2),rot(-90),False,True)
    a.mesh.override_animation_data(asset('People/FerryRunner/Moves/FerryRunnerRest'),True,True,0.,1.)
    cam=add(u.CameraActor,'Lens',V(-3470,-113,227),2)
    cam.camera_component.set_field_of_view(78.)
    setp(cam.camera_component,constrain_aspect_ratio=False)
    A.select_nothing()
def find_all(w):
    return {str(a.tags[1]):a for a in G.get_all_actors_with_tag(w,'Tide')}
class Track:
    def __init__(self,mesh,skin):
        self.obj=mesh;self.name=skin;self.current=None;self.clip=None
    def pose(self,state,rate=1.,phase=None,initial=None):
        if state!=self.current:
            self.clip=asset('People/'+self.name+'/Moves/'+self.name+state)
            self.obj.play_animation(self.clip,True)
            self.current=state
            if initial is not None:self.obj.set_position(initial*self.clip.get_play_length(),False)
        self.obj.set_play_rate(0 if phase is not None else rate)
        if phase is not None:self.obj.set_position(clamp(phase,0,.999)*self.clip.get_play_length(),False)
class Player:
    def __init__(self,w,pc,cast):
        self.w=w;self.pc=pc
        old=pc.get_controlled_pawn()
        self.a=cast['Runner'];self.cam=cast['Lens']
        pc.possess(self.a)
        if old and old!=self.a:
            old.set_actor_hidden_in_game(True)
            old.set_actor_enable_collision(False)
        assert pc.get_controlled_pawn()==self.a
        self.c=self.a.character_movement
        pc.set_view_target_with_blend(self.cam,0.)
        self.mode='free';self.t=0;self.duration=0
        self.yaw=2.;self.pitch=-10;self.fov=78.;self.arm=370.
        self.track=Track(self.a.mesh,'FerryRunner')
        self.visited=set()
        self.notes='';self.until=0;self.clock=0
        self.yaw_last=2;self.landing=0;self.airborne=False
        self.pose='Rest';self.lean=0;self.clean=False;self.help=False;self.map=False
        self.crowd=None;self.sound=None;self.hud=None;self.weather=None
        self.keys={};self.clear()
        self.last=self.a.get_actor_location();self.chase=None;self.screenshot=False
        self.camera(0.)
    def clear(self):
        self.surveyed=False;self.dived=False;self.climbs=0;self.jumps=0;self.vaults=0;self.blocked=0;self.resets=0
        self.travel=0.;self.apex=0;self.mode='free';self.run=False;self.walk=False;self.dir=V(0,0,0);self.airborne=False
    def down(self,k):return self.pc.is_input_key_down(key(k))
    def pressed(self,k):
        down=self.down(k)
        before=self.keys.get(k,False)
        self.keys[k]=down
        return (down and not before) or self.pc.was_input_key_just_pressed(key(k))
    def note(self,line,sec=3.6):
        self.notes=line;self.until=self.clock+sec
    def reset(self):
        self.resets+=1
        self.mode='free';self.c.stop_movement_immediately();self.c.set_movement_mode(MODE.MOVE_FALLING)
        self.a.set_actor_location_and_rotation(V(-3100,-150,105),rot(),False,True)
        self.last=self.a.get_actor_location();self.chase=None;self.yaw=2.;self.pitch=-10
        self.note('Back at the ferry steps.')
    def outlook(self):
        p=self.a.get_actor_location()
        return 4770<p.x<5160 and abs(p.y)<139 and 1120<p.z<1220
    def begin(self,mode,duration,end):
        self.mode=mode;self.t=0;self.duration=duration;self.start=self.a.get_actor_location();self.end=end
        self.c.stop_movement_immediately()
        self.c.set_movement_mode(MODE.MOVE_NONE)
        if self.sound and mode in ('survey','dive','recover'):self.sound.cue({'survey':'Survey','dive':'Plunge','recover':'Straw'}[mode])
    def use(self):
        if self.mode!='free' or not self.c.is_moving_on_ground():return
        if self.outlook():
            self.a.set_actor_rotation(rot(180),True)
            self.begin('survey',6.8,self.a.get_actor_location())
            self.until=0;self.help=False;self.map=False
        elif not (self.crowd and self.crowd.listen(self)):self.note('Take the stair to the right of the gate.')
    def trace(self,start,end,r=0):
        args=(u.TraceTypeQuery.ECC_VISIBILITY,False,[self.a],u.DrawDebugTrace.NONE,True)
        if r:
            hit=K.sphere_trace_single(self.w,start,end,r,*args)
        else:
            hit=K.line_trace_single(self.w,start,end,*args)
        if not hit:return None
        points=hit.to_tuple()
        return (points[4],points[5],points[7]) if points[0] else None
    def clear_at(self,p):
        hit=K.capsule_trace_single(self.w,p,p+V(0,0,.6),32,89,u.TraceTypeQuery.ECC_VISIBILITY,False,[self.a],u.DrawDebugTrace.NONE,True)
        return not hit or not hit.to_tuple()[0]
    def seek(self,fw):
        p=self.a.get_actor_location();up=V(0,0,1)
        front=None
        for h in [-33,0,23,45,65,84]:
            hit=self.trace(p+up*h,p+up*h+fw*124.)
            if hit and abs(hit[2].z)<.28:front=hit[1];break
        if not front:return False
        crest=front+fw*45
        top=self.trace(crest+up*168,crest-up*26)
        if not top or top[2].z<.75:return False
        height=top[1].z-p.z+90
        if not 50<height<187:return False
        mode='climb';target=top[1]+up*94
        if height<120:
            b=front+fw*177
            far=self.trace(b+up*96,b-up*108)
            if far and far[2].z>.8 and abs(far[1].z-p.z+90)<28 and not self.trace(p+up*(height+7),b+up*(height+40)):
                landing=far[1]+up*94
                if self.clear_at(landing):target=landing;mode='vault'
        if not self.clear_at(target):return False
        self.a.set_actor_rotation(rot(yawto(fw.x,fw.y)),True)
        self.lift=height+12
        self.begin(mode,.76 if mode=='vault' else .58+height*.001,target)
        return True
    def spring(self,fw=None):
        if self.mode!='free' or not self.c.is_moving_on_ground():return
        if self.surveyed and self.outlook():
            self.yaw=180;self.pitch=-16;self.a.set_actor_rotation(rot(180),True)
            self.begin('dive',1.67,V(3900,0,229))
            self.until=0
            return
        if fw is None:fw=direction(self.a.get_actor_rotation().yaw)
        if not self.seek(fw):self.a.jump();self.jumps+=1
    def step(self,dt):
        self.t+=dt
        k=clamp(self.t/self.duration)
        if self.mode in ['climb','vault','dive']:
            if self.mode=='dive':
                p=lerp(self.start,self.end,k)
                p.z=lerp(self.start.z,self.end.z,k*k)+540*k*(1-k)
            else:
                p=lerp(self.start,self.end,smooth(.31,.94,k))
                peak=self.start.z+self.lift
                p.z=lerp(self.start.z,peak,smooth(0,.34,k))+(self.end.z-peak)*smooth(.91,1,k)
            self.a.set_actor_location(p,True,False)
            if length(self.a.get_actor_location()-p)>3.0:
                self.blocked+=1;self.mode='free';self.c.set_movement_mode(MODE.MOVE_FALLING)
                return
        if k<1:return
        if self.mode=='dive':
            self.dived=True;self.begin('recover',.62,self.a.get_actor_location())
            return
        if self.mode=='climb':self.climbs+=1
        if self.mode=='vault':self.vaults+=1
        if self.mode=='survey':
            self.yaw=180;self.pitch=-16;self.surveyed=True
            self.note('The river is charted.    SPACE   Leap into the straw.',4)
        self.mode='free'
        self.c.set_movement_mode(MODE.MOVE_FALLING)
    def keys_in(self,dt):
        if self.pressed('R'):self.reset()
        if self.pressed('M'):self.map=not self.map;self.help=False
        if self.pressed('H'):self.help=not self.help;self.map=False
        if self.pressed('Tab'):self.clean=not self.clean
        if self.mode!='free':return
        if self.pressed('E'):self.use()
        self.run=self.down('LeftShift');self.walk=self.down('LeftControl')
        if self.map or self.help:return
        dx,dy=self.pc.get_input_mouse_delta()
        self.yaw+=dx*.185+122*dt*(int(self.down('Right'))-self.down('Left'))
        self.pitch=clamp(self.pitch+dy*.161+81*dt*(int(self.down('Up'))-self.down('Down')),-63.,39.)
        x=int(self.down('W'))-self.down('S')
        y=int(self.down('D'))-self.down('A')
        fw=None
        if x or y:
            fw=direction(self.yaw+yawto(x,y))
            self.a.add_movement_input(fw,1,True)
        if self.pressed('SpaceBar'):self.spring(fw)
    def update(self,dt):
        self.clock+=dt
        p=self.a.get_actor_location()
        self.travel+=length(p-self.last);self.last=p;self.apex=max(self.apex,p.z-90)
        if p.z<-225:self.reset();return
        if self.mode!='free':self.step(dt)
        self.c.set_editor_property('max_walk_speed',153. if self.walk else 626. if self.run else 327.)
        self.landing=max(0,self.landing-dt)
        is_air=self.c.is_falling()
        if self.airborne and not is_air:
            self.a.stop_jumping();self.landing=.22
        self.airborne=is_air
        v=flat(self.a.get_velocity())
        k=clamp(self.t/max(self.duration,.01))
        rate=1.;phase=None
        if self.mode in ('climb','vault'):state='Climb';phase=k
        elif self.mode=='survey':state='Gaze';rate=.8
        elif self.mode=='dive':state='Dive';phase=k
        elif self.mode=='recover':state='Land';phase=k
        elif is_air:state='Sail'
        elif self.landing>0 and v<190:state='Land';phase=.28+.6*(1-self.landing/.22)
        elif v>440:state='Run';rate=clamp(v/525,.86,1.29)
        elif v>216:state='Jog';rate=clamp(v/304,.82,1.28)
        elif v>15:state='Walk';rate=clamp(v/138,.56,1.4)
        else:state='Rest'
        self.pose=state
        self.track.pose(state,rate,phase)
        if self.sound:self.sound.update(self,dt)
        if self.crowd:self.crowd.tick(self,dt)
        if self.hud:self.hud.show(self)
        self.camera(dt)
        if self.weather:self.weather.step(self)
    def camera(self,dt):
        p=self.a.get_actor_location()
        k=clamp(self.t/max(.01,self.duration))
        self.arm=lerp(self.arm,411. if self.run else 367.,clamp(dt*5.6))
        self.fov=lerp(self.fov,83. if self.run and flat(self.a.get_velocity())>400 else 78.,clamp(dt*4))
        fw=direction(self.yaw,self.pitch)
        origin=p+V(0,0,63)
        if self.chase is None or length(origin-self.chase)>104:self.chase=origin
        self.chase=lerp(self.chase,origin,clamp(17*dt))
        dest=self.chase-fw*self.arm+direction(self.yaw+90)*38
        hit=self.trace(origin,dest,12)
        if hit:dest=hit[0]+fw*7
        r=rot(self.yaw,self.pitch)
        fov=self.fov
        if self.mode in ('survey','dive'):
            if self.mode=='survey':
                f=smooth(0,1,k);a=math.radians(128+104*f)
                cam=p+V(1960*math.cos(a),2722*math.sin(a),1008+555*math.sin(k*math.pi))
                look=V(1200-635*f,1398*math.sin((.5-f)*math.pi),310)
                weight=smooth(0,.178,k)*(1-smooth(.798,1,k))
                if k>.79:
                    self.yaw=180;self.pitch=-16
                    r=rot(180,-16);dest=origin-direction(180,-16)*self.arm+V(0,-38,0)
                fov=lerp(fov,68.,weight)
            else:
                weight=math.sin(math.pi*k)
                cam=p+V(350,261,426)
                look=p;fov+=weight*8
            goal=see(cam,look)
            dest=lerp(dest,cam,weight)
            r=rot(turn(r.yaw,goal.yaw,weight),lerp(r.pitch,goal.pitch,weight))
        self.cam.set_actor_location_and_rotation(dest,r,False,True)
        self.cam.camera_component.set_field_of_view(fov)
        self.pc.set_control_rotation(rot(self.yaw,self.pitch))
    def hint(self):
        if self.mode!='free':return ''
        if self.outlook():return 'SPACE    Leap to the cart      E    Look again' if self.surveyed else 'E    Survey the river'
        if self.crowd and self.crowd.near:return 'E    Listen to '+self.crowd.near['name']
        return ''
    def diagnostics(self):
        return dict(mode=self.mode,dist_m=round(self.travel/100,2),apex_m=round(self.apex/100,2),
          pos=xyz(self.a.get_actor_location()),blocked=self.blocked,resets=self.resets,climbs=self.climbs,vaults=self.vaults,jumps=self.jumps,
          surveyed=self.surveyed,dived=self.dived,clip=self.pose,
          weather_shifts=self.weather.shifts if self.weather else 0,
          **(self.crowd.metrics() if self.crowd else {}))
