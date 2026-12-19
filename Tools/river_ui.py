"""Live slate overlay for the editor build. All geometry in reference viewport units."""
from tide import *
from town import Layout
B=u.Vector2D
SHOW=u.SlateVisibility.HIT_TEST_INVISIBLE
HIDE=u.SlateVisibility.COLLAPSED
PAPER=(.98,.884,.666,1.)
RICE=(.96,.953,.884,1.)
GOLD=(.985,.644,.294,1.)
SEAL=(.64,.092,.037,1.)
INK=(.007,.016,.023,.84)
MIST=(.565,.718,.715,1.)
def tint(c):return u.LinearColor(*c)
def district(x,y,z):
    if abs(x)<17 and abs(y)<5:return 'Rainbow Bridge'
    if abs(x)<15 and abs(y+62)<3:return 'Reed Bridge'
    if 47.6<x<66 and z>9.8:return 'The watchtower'
    if 51<x<64 and abs(y)<8:return 'East Gate'
    if x>64:
        if y<-22:return 'Oil Merchants’ Lane'
        if y>20:return 'The north yards'
        return 'Silk Market'
    if x>=20 and abs(y)<18:return 'Bridge Street'
    if x<-20 and abs(y)<18:return 'Tea Road'
    if x<-36:return 'Mulberry Fields'
    if abs(x)<15:return 'The ferry steps'
    return 'Dyers’ Bank' if x<0 else 'Timber Quay'
def course(x,y,z,p):
    if p.dived:return 'Follow the wharf to Reed Bridge.'
    if p.surveyed:return 'Return to the beam. Leap to the straw.'
    if p.outlook():return 'Look out over the river.'
    if z>8.3:return 'Find the beam above the gate.'
    if x<-16:return 'Cross Rainbow Bridge.'
    if x<17:return 'Look for the gate beyond the stalls.'
    if x>62:return 'Take the inner stair by Oil Lane.'
    return 'Climb the stair to the right of the gate.'
class Overlay:
    def __init__(self,pc):
        self.pc=pc;self.viewport=u.get_engine_subsystem(u.GameViewportSubsystem)
        self.root=u.CanvasPanel(outer=pc)
        self.root.set_visibility(SHOW)
        slot=u.GameViewportWidgetSlot()
        assert self.viewport.add_widget(self.root,slot)
        self.pages={};self.cache={};self.slots={}
        self.ready='';self.update_at=0.;self.active='';self.all={}
        self.page('compass')
        self.box(51,52,5,58,SEAL)
        self.box(62,52,1,58,GOLD)
        self.text('district',79,46,374,42,25,RICE,bold=True)
        self.text('where',80,89,546,37,15,PAPER)
        self.text('keys',-484,52,432,33,14,PAPER,'M    River chart       H    Controls',right=True,pin=(1,0))
        self.page('prompt')
        self.box(-261,-113,522,49,INK,pin=(.5,1))
        self.box(-261,-113,4,49,SEAL,pin=(.5,1))
        self.text('action',-253,-106,506,40,19,PAPER,center=True,bold=True,pin=(.5,1))
        self.page('caption')
        self.box(-503,-241,1006,97,INK,pin=(.5,1))
        self.text('speaker',-500,-235,1000,31,15,GOLD,center=True,bold=True,pin=(.5,1))
        self.text('line',-497,-201,994,46,21,RICE,center=True,pin=(.5,1))
        self.page('tip')
        self.text('tip',-592,-285,1184,46,19,PAPER,center=True,pin=(.5,1))
        self.page('letter')
        self.box(0,0,0,50,(.004,.007,.009,1.),pin=(0,0),wide=True)
        self.box(0,-50,0,50,(.004,.007,.009,1.),pin=(0,1),wide=True)
        self.show_pages(set())
    def page(self,label):
        self.active=label
        canvas=u.CanvasPanel(outer=self.pc)
        self.pages[label]=canvas
        self.all[label]=False
        slot=self.root.add_child_to_canvas(canvas)
        slot.set_anchors(u.Anchors(minimum=B(0,0),maximum=B(1,1)))
        slot.set_offsets(u.Margin(0,0,0,0))
        canvas.set_visibility(HIDE)
    def item(self,obj,x,y,w,h,pin,wide=False):
        slot=self.pages[self.active].add_child_to_canvas(obj)
        if wide:
            slot.set_anchors(u.Anchors(minimum=B(*pin),maximum=B(1,pin[1])))
            slot.set_offsets(u.Margin(0,y,0,h))
        else:
            slot.set_anchors(u.Anchors(minimum=B(*pin),maximum=B(*pin)))
            slot.set_position(B(x,y));slot.set_size(B(w,h))
        return slot
    def box(self,x,y,w,h,c,pin=(0,0),angle=0,wide=False,tag=''):
        obj=u.Border(outer=self.pc)
        obj.set_brush_color(tint(c))
        slot=self.item(obj,x,y,w,h,pin,wide=wide)
        if angle:obj.set_render_transform_angle(angle)
        if tag:self.slots[tag]=(obj,slot)
        return obj
    def text(self,k,x,y,w,h,size,c,label='',center=False,right=False,bold=False,pin=(0,0),shadow=True):
        t=u.TextBlock(outer=self.pc)
        font=t.get_editor_property('font')
        setp(font,font_object=asset('/Engine/EngineFonts/Roboto'),size=size,typeface_font_name=u.Name('Bold' if bold else 'Regular'))
        t.set_font(font)
        t.set_text(label)
        if center or right:setp(t,justification=u.TextJustify.CENTER if center else u.TextJustify.RIGHT)
        sc=u.SlateColor()
        setp(sc,specified_color=tint(c))
        t.set_color_and_opacity(sc)
        if shadow:
            t.set_shadow_offset(B(1.2,1.5))
            t.set_shadow_color_and_opacity(tint((.002,.003,.005,.81)))
        self.item(t,x,y,w,h,pin)
        if k:self.cache[k]=(t,label)
        return t
    def say(self,k,s):
        t,before=self.cache[k]
        if s!=before:
            t.set_text(s)
            self.cache[k]=(t,s)
    def show_pages(self,lamps):
        for k,v in self.pages.items():
            active=k in lamps
            if self.all[k]!=active:
                self.all[k]=active
                v.set_visibility(SHOW if active else HIDE)
    def folio(self,nn,title,back,width,height):
        self.page(nn)
        a,b=width/2,height/2
        pin=(.5,.5)
        def panel(x,y,w,h,c,**kw):return self.box(x-a,y-b,w,h,c,pin=pin,**kw)
        def line(k,x,y,w,h,n,c,label='',**kw):return self.text(k,x-a,y-b,w,h,n,c,label,pin=pin,**kw)
        panel(0,0,width,height,(.009,.021,.024,.96))
        panel(0,0,7,height,SEAL)
        panel(41,89,width-82,1,(.688,.503,.271,.76))
        line('',42,24,width-340,64,29,PAPER,title,bold=True)
        line('',width-308,38,265,40,16,MIST,back,right=True)
        return panel,line
    def build_help(self):
        bar,line=self.folio('help','Rain on the Bian','H    Return to the street',1032,792)
        line('',44,114,928,42,18,GOLD,'A courier on the road to the eastern gate.',bold=True)
        entries=[('W  A  S  D','Move relative to the camera.'),
          ('Mouse   /   Arrows','Look around.'),
          ('Shift   /   Ctrl','Hold to run or walk slowly.'),
          ('Space','Jump. Face a low counter or ledge to vault or climb.'),
          ('E','Listen to a neighbour or survey the river from the beam.'),
          ('M   /   Tab','Open the river chart or hide all text.'),
          ('R   /   Esc','Return to Tea Road or leave the play session.')]
        for i,(key,action) in enumerate(entries):
            y=169+i*58
            line('',45,y,254,39,19,PAPER,key,bold=True)
            line('',304,y,696,62,18,RICE,action)
        bar(43,580,945,1,(.51,.439,.259,.58))
        line('',44,606,900,39,18,GOLD,'THE TOWER WALK',bold=True)
        for i,s in enumerate(['Cross the bridge. Turn right just before the gate to find the stone stair.',
             'At the top, follow the wall back to the watchtower. Step out onto the beam.',
             'Press E to take in the view, then Space to dive into the straw below.']):
            line('',44,650+i*35,931,39,18,RICE,s)
    def build_map(self):
        bar,line=self.folio('map','The river wards','M    Fold the chart',1260,880)
        self.map_origin=(449,449)
        self.map_scale=3.53
        def ground(x,y,w,h,c,**kw):
            ox,oy=self.map_origin;s=self.map_scale
            return bar(ox+(x-w*.5)*s,oy+(y-h*.5)*s,max(1,w*s),max(1,h*s),c,**kw)
        def label(x,y,text,c=PAPER):
            ox,oy=self.map_origin
            line('',ox+x*self.map_scale-106,oy+y*self.map_scale-13,212,37,14,c,text,center=True,bold=True)
        street=(.255,.247,.175,1)
        quay=(.452,.372,.241,1)
        building=(.199,.179,.123,1)
        soot=(.087,.119,.112,1)
        ground(36,-3,226,174,soot)
        ground(31,0,187,11,street)
        for n in (-1,1):ground(n*17,-3,8,170,street)
        ground(33,-62,105,6,street)
        ground(94,-36,100,8,street);ground(98,36,72,9,street)
        ground(48,-1,6,82,street)
        ground(0,-3,26,174,(.061,.225,.236,1))
        ground(-12.7,-3,.55,174,MIST);ground(12.7,-3,.55,174,MIST)
        for item in Layout().shops:
            x=item['x'];y=item['y'];w=item['w'];d=item['d']
            if item['yaw']%180:w,d=d,w
            ground(x,y,d,w,building)
            ground(x,y,d*.93,w*.88,(.138,.138,.097,1))
        for y,r,w in [(0,34,8.6),(-62,30,4.8)]:
            ground(0,y,r,w,quay)
            for k in [-1,1]:ground(0,y+k*w*.49,r,.53,PAPER)
        for a,b in [(-90,-39),(-33,-5),(5,84)]:ground(57.5,(a+b)*.5,8,b-a,(.29,.323,.29,1))
        for x,y in [(51,25),(64,-34)]:
            ground(x,y,4,20,quay)
            for step in range(7):ground(x,y+step*3-9,4,.72,GOLD)
        ground(51,0,6,2.35,GOLD)
        ground(39,0,4.2,2.6,PAPER)
        ground(54.6,0,3,3,SEAL,angle=45)
        ground(-31,-1.5,2.8,2.8,(.612,.88,.9,1),angle=45)
        label(0,-72,'Reed Bridge')
        label(0,-12,'Rainbow Bridge')
        label(-47,8,'Tea Road')
        label(106,-36,'Oil Lane')
        label(103,10,'Silk Market')
        label(106,36,'Timber Yards')
        label(57,11,'East Gate',GOLD)
        label(28,61,'Dyers’ Bank')
        ground(0,0,4.4,4.4,(.032,.039,.034,.9),angle=45,tag='outer')
        ground(0,0,3,3,SEAL,angle=45,tag='self')
        ground(0,0,2,2,RICE,angle=45,tag='front')
        bar(995,128,1,625,(.358,.305,.213,.66))
        line('',1024,144,229,66,19,GOLD,'In the wards',bold=True)
        line('map_pos',1024,207,225,87,16,PAPER,'')
        line('',1024,321,218,35,14,MIST,'RIVER VOICES',bold=True)
        line('map_heard',1024,361,219,42,22,RICE,'',bold=True)
        line('',1024,469,218,35,14,MIST,'ON THE WALL',bold=True)
        line('map_look',1024,511,219,82,17,RICE,'')
        line('map_leap',1024,561,219,82,17,RICE,'')
        line('',1024,664,218,70,14,PAPER,'Gold steps lead\nup to the tower.')
        bar(42,786,1173,1,(.51,.439,.259,.58))
        line('map_note',42,810,1152,48,18,PAPER,'')
    def map_position(self,p,x,y,z):
        for label,h,off in [('outer',2.2,0),('self',1.5,0),('front',1,3.56)]:
            target=direction(p.yaw)*off
            u0,v=self.map_origin
            self.slots[label][1].set_position(B(u0-630+(x+target.x-h)*self.map_scale,v-440+(y+target.y-h)*self.map_scale))
        self.say('map_pos',district(x,y,z))
        self.say('map_note',course(x,y,z,p))
        count=len(set(r[0] for r in p.crowd.heard)) if p.crowd else 0
        self.say('map_heard',str(count)+'  /  '+str(len(p.crowd.people) if p.crowd else 0))
        self.say('map_look','View recorded' if p.surveyed else 'Find the beam')
        self.say('map_leap','Leap complete' if p.dived else 'Straw cart below')
    def show(self,p):
        if p.clock<self.update_at and self.ready==(p.map,p.help,p.clean,p.mode):return
        self.update_at=p.clock+.086;self.ready=(p.map,p.help,p.clean,p.mode)
        where=p.a.get_actor_location()
        x,y,z=where.x*.01,where.y*.01,where.z*.01-.92
        if p.clean and not p.help and not p.map:return self.show_pages(set())
        if p.help:
            if 'help' not in self.pages:self.build_help()
            return self.show_pages({'help'})
        if p.map:
            if 'map' not in self.pages:self.build_map()
            self.map_position(p,x,y,z)
            return self.show_pages({'map'})
        if p.mode in ('survey','dive'):return self.show_pages({'letter'} if p.mode=='survey' else set())
        on={'compass'}
        self.say('district',district(x,y,z))
        self.say('where',course(x,y,z,p))
        c=p.crowd
        if c and c.current and c.remain>0:
            r=c.current.row
            self.say('speaker',r['name']+'     /     '+r['trade'])
            self.say('line',r['line'])
            on.add('caption')
        a=p.hint()
        if a and not ('caption' in on and c.focus==c.current):self.say('action',a);on.add('prompt')
        if p.until>p.clock:self.say('tip',p.notes);on.add('tip')
        elif p.clock<7.7 and not a and 'caption' not in on:
            self.say('tip','W A S D    Move         Shift    Run         Space    Jump or climb         E    Listen')
            on.add('tip')
        self.show_pages(on)
