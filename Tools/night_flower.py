"""Blocking and voice sheet for the Sunken Market, in the survey frame."""
import json
from random import Random
from pathlib import Path
from moon_trade import Ground,LOTS,STANDS,MASKS,BED,NOOK

ROOT=Path(__file__).resolve().parents[1]

def ledger():
    folk=[]
    lines={int(s.split('|')[0][1:]):s.split('|')[2] for s in
        (ROOT/'Design/Voices/Lamplight.txt').read_text('utf8').splitlines() if s.startswith('D')}
    rng=Random(18703)
    houses={k:Ground(None,x,y,z,a) for k,_,x,y,z,a,_,_ in LOTS}
    bodies='Potter Merchant Herbalist Hauler Traveller GateClerk Musician Baker Runner RiverElder InkMaster Woodworker Fisher Hostess'.split()
    def actor(p,a=0,body='',mask=None,scale=None,path=(0,0,0),**kw):
        v=dict(p=p,a=a,body=body or rng.choice(bodies),mask=MASKS[mask if mask is not None else rng.randrange(len(MASKS))],
               h=scale or round(rng.uniform(.921,1.037),3),phase=round(rng.uniform(.43,98.14),4),path=path)
        folk.append({**v,**kw})
    def shop(k,who,body,mask,n,call,seller=True,x=.419,y=.263,u=2.477,v=.293):
        r=houses[k]
        return actor(r.pos(x,y,.04),r.a,body,mask,k=k,who=who,line=n,call=call,seller=seller,mark=r.pos(u,v,0),face=r.a+180)
    shop('Serpent','佘娘','Herbalist',5,121,'询问柜中禁药')
    shop('Smith','磨刀客','Woodworker',2,125,'看没有官印的刀')
    shop('Fathom','胡掌柜','RiverElder',3,129,'看看典当的玉佩')
    shop('Ferry','泊月酒保','Baker',1,133,'听酒保说一件怪事',x=.21,y=.21,u=1.636,v=.216)
    shop('Pearl','阿晚','Musician',0,137,'问阿晚为何只唱一首曲子',x=-.623,y=-.79,u=.773,v=-.84)
    shop('Paper','扎纸人','Matron',4,144,'打听空轿子的主人')
    shop('Veil','摹面娘','Potter',3,150,'看看柜上的面具',False)
    shop('Votive','寄灯人','Matron',4,152,'问问灯往哪里漂',False)
    shop('Red','红绡','Hostess',0,153,'打听弹琵琶的姑娘',False,x=-.642,y=-.93,u=.831,v=-.837)
    def listen(k,who,call,p,a,body,mask,n,reach=1.44):
        r=Ground(None,*p,a)
        actor(p,a,body,mask,k=k,who=who,call=call,seller=False,line=n,mark=r.pos(reach,0,0),face=a+180)
    listen('PaperPost','抬轿人','问轿子为何空着',(-230.76,-3.957,BED),34,'Hauler',2,149)
    listen('Bridge','灯船客','听灯船客指路',(-213.464,21.298,BED),8,'Runner',1,151)
    listen('Keeper','守井人','问一问井下的规矩',(-173.728,6.541,.019),0,'GateClerk',5,154,1.16)
    for k in ('Silence','Leaf','Lotus','Honey','Eel','Frost','Wind'):
        r=houses[k]
        actor(r.pos(.29,.37,.04),r.a)
    for j,(x,y,a,form) in enumerate(STANDS):
        actor(Ground(None,x,y,BED if x>-239.4 else NOOK,a).pos(-.134,.187,.011),a)
    # The counters stay on the sides. Two interrupted streams pass one another
    # without passing through the paper chair, steps or the poles at the bridge.
    for x,y0,y1 in [(-204.7,-.29,21.),(-206.54,5.9,44.4),(-205.15,26.,55.),
            (-208.433,6.,27.75),(-208.302,29.,50.67),(-207.94,-3.281,2.93),
            (-229.514,8.53,39.4),(-227.67,8.19,22.),(-230.15,20.,43.84),
            (-228.581,27.3,43.4),(-229.461,52.,59.),(-229.35,-4.77,4.13),
            (-243.52,-6.,13.),(-245.254,1.6,37.71),(-242.144,12.59,41.33),
            (-244.16,31.36,52.),(-241.565,37.,56.)]:
        a=90
        if rng.random()>.5:y1,y0=y0,y1;a=-90
        actor((x,y0,BED if x>-239.4 else NOOK),a,path=(0,y1-y0,0))
    for index,gait in [(0,'Grace'),(3,'Tipsy'),(7,'Grace'),(10,'Tipsy'),(13,'Tipsy'),(16,'Grace')]:
        v=folk[-17+index]
        v.update(gait=gait,body='Baker' if gait=='Tipsy' else 'Musician',
                 h=1.039 if gait=='Tipsy' else 1.08)
    for x,y,a in [(-207.3,-1.76,119),(-208.17,-1.183,-41),(-209.02,12.08,166),(-208.93,17.7,181),
                  (-204.286,30.47,5),(-208.88,55.23,141),(-230.51,13.732,-153),(-230.913,30.31,168),
                  (-227.483,46.,27),(-246.325,14.41,167),(-246.126,32.14,139)]:
        actor((x,y,BED if x>-239.4 else NOOK),a)
    alt=houses['Pearl']
    # Move the mother beyond the partition only after the invitation.
    audience=dict(p=alt.pos(2.221,2.298,.037),mark=alt.pos(3.573,2.132,0),a=-123,face=170)
    for role in ('Pearl','Paper'):
        next(v for v in folk if v.get('k')==role)['h']=1.
    # The four black-armour silhouettes include one stolen suit. No other
    # wolf appears on these beats. The disguise has a meaning in the story.
    def masked(name,x,y,a=0,key='',who='',call='',n=0,z=BED,size=1.,reach=1.42,*,end=None):
        role,eyes={'SnowWidow':('Musician',148.),'OchreHand':('Baker',151.)}.get(name,('GateClerk',164.))
        p=(x,y,z)
        if n:
            actor(p,a,role,0,size,k=key,who=who,call=call,seller=n!=197,line=n,
                  mark=Ground(None,*p,a).pos(reach,0,0),face=a+180)
        else:
            assert end and not key
            actor(p,a,role,0,size,path=(round(end[0]-x,4),round(end[1]-y,4),0),gait='Lane')
        folk[-1].update(portrait=name,eyes=eyes,mask='None')
    masked('SnowWidow',-199.71,80.998,178,'Hull','素娘','看看缺了一支桨的纸船',172)
    masked('OchreHand',-225.656,90.377,174,'Link','青面陶匠','打听窑口那对泥船夫',176)
    masked('CypressMan',-251.415,89.801,0,'Plan','罗木匠','问问院里这口棺材',180,NOOK,.994)
    masked('IronOrchid',-204.483,65.22,-176,'Watch','黑狐 · 乌衣会头领','问黑狐白事巷的规矩',184,size=1.018)
    masked('JackalHelm',-211.035,126.909,-2,'Wolf','戴狼面的人','听听狼面人躲在这里的缘故',187,size=.971)
    masked('NightWarden',-246.66,65.21,0,'Tiger','乌衣会门卫','听听黑甲门卫的警告',197,NOOK,1.067)
    listen('Candles','订纸屋的女客','听听纸屋里要添什么',(-201.034,100.929,BED),179,'Embroiderer',4,198)
    listen('Eaves','扶栏的伙计','问问木廊通向哪里',(-219.5,102.047,NOOK),-90,'Hauler',2,199)
    listen('Empty','守灵人','问起那块空白的牌位',(-208.771,124.89,BED),-5,'Matron',4,200)
    # Always leave the gate, the mourners and the top stair crossings clear.
    for name,x,y,u,v,h,s in [
            ('EbonBlade',-206.063,3.17,-206.063,20.63,BED,1.011),
            ('NightWarden',-229.233,25.938,-229.233,54.32,BED,1.056),
            ('EbonBlade',-243.827,40.46,-243.827,7.742,NOOK,.978),
            ('NightWarden',-206.879,59.315,-206.879,31.93,BED,.987),
            ('EbonBlade',-217.364,68.89,-217.364,96.795,BED,1.026),
            ('NightWarden',-249.02,114.658,-242.18,114.658,NOOK,1.016),
            ('EbonBlade',-226.833,113.273,-215.769,113.273,BED,.953)]:
        masked(name,x,y,z=h,size=s,end=(u,v))
    # The kiln, paper workshop, mortuary and gallery are deliberately quieter
    # than the main street. Unnamed visitors stand off the escape routes.
    for x,y,z,a,b,m in [
            (-203.333,112.145,BED,173,'Fisher',5),(-204.969,112.145,BED,-5,'Potter',0),
            (-229.092,80.621,BED,-137,'Traveller',2),(-226.014,82.713,BED,52,'Hostess',1),
            (-199.773,92.305,BED,157,'Merchant',3),(-225.403,103.306,NOOK,151,'Herbalist',0),
            (-247.048,80.885,NOOK,67,'Woodworker',3),(-246.137,82.428,NOOK,-125,'Potter',1),
            (-245.866,126.298,NOOK,73,'Hauler',2),(-202.177,126.056,BED,98,'RiverElder',5),
            (-220.142,134.731,BED,-116,'Musician',4),(-246.449,72.153,NOOK,-78,'Runner',3)]:
        actor((x,y,z),a,b,m)
    assert len({v['k'] for v in folk if 'k' in v})==21
    actions={'Hull':'AshSkiff','Link':'AshCuff','Plan':'AshDoor','Wolf':'AshSweat',
             'Watch':'AshOrder','Tiger':'AshBlock','Candles':'AshLamps','Eaves':'AshRoof','Empty':'AshMourner'}
    for v in folk:
        if v.get('line'):assert v['line'] in lines
        if v.get('k') in actions:v['craft']=actions[v['k']]
    print('BIAN night',len(folk),'visitors',len(lines),'voices')
    return dict(guests=folk,audience=audience)

def save():
    (ROOT/'Content/River/Data/Masked.json').write_bytes((json.dumps(ledger(),indent=1,ensure_ascii=False)+'\n').encode('utf8'))
if __name__=='__main__':save()
