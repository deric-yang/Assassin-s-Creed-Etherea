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
    assert len({v['k'] for v in folk if 'k' in v})==12
    for v in folk:
        if v.get('line'):assert v['line'] in lines
    print('BIAN night',len(folk),'visitors',len(lines),'voices')
    return dict(guests=folk,audience=audience)

def save():
    (ROOT/'Content/River/Data/Masked.json').write_bytes((json.dumps(ledger(),indent=1,ensure_ascii=False)+'\n').encode('utf8'))
if __name__=='__main__':save()
