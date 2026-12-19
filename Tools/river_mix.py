"""Adaptive non-repeating footfalls and independent loop volumes for street, eaves and canal."""
from tide import *
class Mix:
    def __init__(self,runner):
        self.p=runner
        self.w=runner.w
        self.rng=random.Random(203211)
        self.lasts=['','']
        self.pace=0;self.dist=0;self.tick=0;self.air=False
        self.old=runner.a.get_actor_location()
        self.effects={}
        self.loops={}
        self.spoken=None
        self.traces=[]
        self.footsteps=0
        data=json.loads((ROOT/'SourceAssets/Audio/field_manifest.json').read_text())
        for item in data:
            k=item['name'];self.effects[k]=asset('Audio/S_'+k)
            if item['loop']:
                a=G.spawn_sound2d(self.w,self.effects[k],.037,1.,self.rng.uniform(.2,8.),None,False,True)
                self.loops[k]=a
    def cue(self,key):
        G.play_sound2d(self.w,self.effects[key],{'Survey':.71,'Straw':.76,'Plunge':.548}.get(key,.41),1.)
    def step(self,p,v,landing):
        board=(abs(p.x)<1740 and abs(p.y)<460 or abs(p.x)<1540 and abs(p.y+6200)<251 or
               1930<p.x<4500 and -885<p.y<-550 and p.z>158 or
               4780<p.x<5410 and abs(p.y)<138 and p.z>1100 or 903<abs(p.x)<1310 and p.z<80)
        prefix='Board' if board else 'Stone'
        picks=[prefix+str(n) for n in range(1,5) if prefix+str(n) not in self.lasts]
        call=self.rng.choice(picks);self.lasts=self.lasts[1:]+[call]
        base=.66 if board else .36
        gain=base*(1.18 if landing else clamp(v/330,.69,1.07))*self.rng.uniform(.937,1.052)
        pitch=self.rng.uniform(.942,1.053)
        self.footsteps+=1
        if QA:self.traces.append([round(self.p.clock,3),call,round(gain,3),round(pitch,3)])
        G.play_sound2d(self.w,self.effects[call],gain,pitch)
    def voice(self,take,at,forced):
        if self.spoken and K.is_valid(self.spoken):self.spoken.stop()
        self.spoken=G.spawn_sound_at_location(self.w,take,at,rot(),.96 if forced else .793,1,0,None,None,True)
    def update(self,runner,dt):
        pos=runner.a.get_actor_location()
        dist=flat(pos-self.old);self.old=pos
        speed=flat(runner.a.get_velocity())
        ground=runner.c.is_moving_on_ground() and runner.mode=='free'
        if ground:
            if .1<dist<96:self.dist+=dist
            span=119. if speed>454 else 87. if speed>220 else 66.
            hit=self.air and runner.mode=='free'
            if hit or speed>36 and self.dist>=span and self.pace>.14:
                self.dist=0;self.pace=0
                self.step(pos,speed,hit)
        else:self.dist=0
        self.pace+=dt
        self.air=runner.c.is_falling()
        self.tick+=dt
        if self.tick<.154:return
        self.tick=0
        x,y,h=pos.x*.01,pos.y*.01,pos.z*.01
        river=1.-smooth(7,29,abs(x))
        bustle=(1.-smooth(6,31,abs(y)))*smooth(-56,-26,x)*(1.-smooth(110,146,x))
        eaves=1.-smooth(1.,5.5,min(abs(abs(y)-7.3),abs(abs(x)-23)))
        hush=.67 if runner.crowd and runner.crowd.remain>0 else 1.
        roofs=.53 if (53.5<x<61.5 and h<6.8 or 24<x<46 and -8.6<y<-5.5 and h<3.25) else 1.
        levels={'RoofRain':.377*roofs,'Market':(.046+.343*bustle)*(1.-.44*smooth(5,11,h)),
                'Canal':.009+.334*river,'Rigging':.166*river*river,'Eaves':.109*eaves}
        for k,component in self.loops.items():
            if component and K.is_valid(component):component.adjust_volume(.291,hush*levels[k])
