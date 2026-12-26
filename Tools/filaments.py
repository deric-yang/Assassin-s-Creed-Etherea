"""Bake verified SOMA motions onto the existing walking and short rigs."""
from thread_gait import *
from stride_carry import efforts
import hashlib
from collections import defaultdict

PACES={
    'K_lithe_414':(1.055,72,'Embroiderer Musician SilkDyer ReedGirl Hostess'),
    'K_slow_778':(1.066,74,'Matron RiverElder Herbalist InkMaster'),
    'K_amble_734':(1.201,66,'Baker Hauler Merchant Traveller Potter GateClerk'),
    'K_hurry_509':(1.361,60,'Woodworker Runner Fisher')
}
LOAD={'Fisher','Merchant','Baker','Hauler','GateClerk','Runner','Woodworker'}

def legs(r):
    return float(np.clip(np.mean([sum(lengths(r,s)) for s in SIDES])/.847,.888,1.075))

def underway():
    for key,(speed,n,cast) in PACES.items():
        for name in cast.split():
            r=Rig(name,'Willow')
            yield name,'Walk','Lane',r,fit(r,key,speed*legs(r),n,0,'Lane',finish=3)
            if name in LOAD:
                m=fit(r,'K_amble_734',.982*legs(r),70,0,'Burden',finish=3)
                efforts(r,m,True)
                yield name,'Carry','Burden',r,m
    for tag,(name,key,speed,n,style) in KIN.items():
        if tag=='Garrison':continue
        r=Rig(ALTER[tag],'Stand')
        m=fit(r,key,speed,n,style,tag,finish=3)
        if tag=='Spring':m=rise(r,m)
        yield name,'Walk',tag,r,m

def render(save=True,plates=False):
    book=defaultdict(dict)
    store=defaultdict(list)
    evidence={}
    for name,default,clip,skin,m in underway():
        small=clip in ['Spring','Dash']
        bank='LittleLane' if small else 'Garments'
        r=Rig(name,'SmallFlow' if small else 'Flow')
        assert max(mag(skin.P[k]-r.P[k]) for k in r.names)<1.e-5
        key=name+clip
        test=measure(r,m,skin,skin,key if plates else None)
        score=test['stats']
        assert score['max_penetration_cm']<.065,(key,score)
        assert test['step_deg']['pelvis']<=9.5
        assert all(t['slide_cm_per_step']<.76 for t in score['sides'])
        if clip in ['Lane','Burden']:
            assert score['flight_percent']<.1,(key,score['flight_percent'])
        receipt=m.take.key[2:]+'.json'
        evidence[key]=dict(source=receipt,rig=name,skin=skin.name,seconds=round(m.t,5),
             sample_count=m.n,highest_joint_step_deg=round(float(max(test['step_deg'].values())),3),
             bad=sum(int(a['bad']+a['skew']) for a in test['limbs']),
             slide_mm=[round(float(a['slide_cm_per_step']*10.),3) for a in score['sides']],
             penetration_mm=round(float(score['max_penetration_cm']*10.),4))
        book[name][clip]=round(m.speed*100.,5)
        store[name,bank].append(m)
    if not save:return
    for (name,bank),takes in store.items():
        r=Rig(name,'SmallFlow' if bank=='LittleLane' else 'Flow')
        _,info=pack(r,takes,bank)
        for move in takes:evidence[name+move.clip]['bank_sha256']=info['sha256']
    assert len(evidence)==29
    for file,table in [('Design/LaneFit.json',evidence),('Content/River/Data/Lanes.json',book)]:
        (ROOT/file).write_bytes((json.dumps(table,indent=2,sort_keys=True,default=float)+'\n').encode())

if __name__=='__main__':render('--test' not in sys.argv,'--plates' in sys.argv)
