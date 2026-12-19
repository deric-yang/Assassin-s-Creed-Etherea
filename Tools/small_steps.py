"""Separate paces for the river children, measured on the fitted boots."""
from stride_export import *
from small_coats import CUTS as SUITS
from stride_studio import Studio, Image, ImageDraw, ImageFont
ACTS=('Rest','Wave','Point','Call','Talk','Nod','Pause')
PACE={
    'Musician': (('Neutral_FW',.897,50,0),('35_18',2.046,34,1)),
    'Traveller':(('35_01',1.012,52,0),('Neutral_FR',2.263,34,1)),
    'SilkDyer': (('35_01',1.144,54,0),('35_18',2.351,36,1)),
    'ReedGirl': (('Neutral_FW',1.123,56,0),('Neutral_FR',2.270,38,1)),
}
def body(r):
    # Inputs from the original bind, before the market hinge pass.
    old=Rig(r.name)
    for label in ACTS:
        raw=old.read(label)
        m=correct(r,old,raw,False)
        m.metadata=dict(source=old.version+' / '+label,operation='Fit for new shoulder span, swept hands and planted shoes.')
        yield m
def filter_cycle(r,m,sigma=2.63):
    # The wide, joyous take passes through a near-straight elbow around
    # half a step. Filter local rotation and forearm twist separately.
    # Padding both ends preserves the loop. Keep the planted legs untouched.
    from stride_ease import gentle
    h=14
    ids=np.arange(-h,m.n+h)%(m.n-1)
    wide=place(r,{k:q[ids] for k,q in m.Q.items()},m.P['pelvis'][ids],m.clip,np.arange(len(ids))/60.)
    wide.metadata={}
    gentle(r,wide,[True],sigma)
    m.Q={k:q[h:-h] for k,q in wide.Q.items()}
    m.P=r.fk(m.Q,m.P['pelvis'])
    m.metadata={**getattr(m,'metadata',{}),**wide.metadata}
    return m
def school(r):
    clips=list(body(r))
    for label,cut in zip(['Walk','Jog'],PACE[r.name]):
        clips.append(fit(r,*cut,label=label))
    # Different hang time and a light, double-contact skip when the
    # children run ahead. Distances refer to each individual bind pose.
    clips.append(fit(r,'Skip_FW',1.46*(r.h/1.09)**.6,46,1,label='Skitter'))
    clips.append(filter_cycle(r,fit(r,'Elated_FW',1.04*(r.h/1.09)**.6,50,0,label='Cheer')))
    return clips
def picture(tag,rows,poses=7,angle=-68,height=255,grid=False):
    w=int(height*.793);h=height+22
    page=Image.new('RGB',((w+1)*poses,h*len(rows)),'#132028')
    draw=ImageDraw.Draw(page)
    title=ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',13)
    for j,(r,m) in enumerate(rows):
        ref=r.g
        r.g=Rig(r.name).g
        studio=Studio(r,w,height)
        r.g=ref
        for k,i in enumerate(np.linspace(0,m.n-1,poses,endpoint=False).round().astype(int)):
            v=angle[k%len(angle)] if isinstance(angle,list) else angle
            frame=studio.render(m,i,angle=v,joints=grid)
            page.paste(frame,((w+1)*k,j*h))
            draw.text(((w+1)*k+7,j*h+height+1),f'{r.name}  {m.clip}   {i:02d}',font=title,fill='#dcc9a5')
        studio.close()
    page.save(CACHE/(tag+'.jpg'),quality=95,subsampling=0)
def build(publish=True):
    rows=[];index={};legs=[];arms=[];stats=[];bind={}
    for name in SUITS:
        r=Rig(name,'Small')
        bank=school(r)
        bind[name]=[round(float(v)*100.,4) for v in (r.P['neck_01'][1],r.P['pelvis'][1],
                   min(abs(r.P[k][0]) for k in ['hand_l','hand_r']),r.P['upperarm_l'][1])]
        for m in bank:
            rows.extend(check(r,m))
            if hasattr(m,'speed'):
                legs.append((r,m));d=metrics(r,m,m.speed,m.speed)
                stats.append(d);print(line(d),flush=True)
            elif m.clip in ('Rest','Wave','Talk'):
                arms.append((r,m))
        if publish:pack(r,bank,folder='SmallFlow')
        index[name]={m.clip:round(m.speed*100.,4) for m in bank if hasattr(m,'speed')}
    write(rows,'ChildrenJoints')
    (CACHE/'ChildrenSteps.json').write_text(json.dumps(stats,default=float,indent=2))
    if publish:
        (ROOT/'Design/small_coats.json').write_text(json.dumps(bind,indent=2)+'\n')
        (ROOT/'Content/River/Data/Children.json').write_text(json.dumps(index,indent=2))
    picture('ChildPace',legs)
    picture('ChildGreet',arms,5,[0,-36,-96,48,7],241)
if __name__=='__main__':build('-study' not in sys.argv)
