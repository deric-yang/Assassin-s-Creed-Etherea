"""Pedestrian and porter gaits from captured walks. Fit stride length
per leg length and match the carrier or barrow contacts above the belt.
"""
from stride_correct import *
SLOW={'RiverElder','Matron'}
DENSE={'Merchant','Baker'}
CALM={'Potter','Herbalist','ReedGirl','Hostess','SilkDyer','Embroiderer','Musician'}
def style_of(name):
    if name in SLOW:return 'Old_FW',1.064,72
    if name in DENSE:return 'Heavyset_FW',1.1,68
    if name in CALM:return 'Neutral_FW',1.178,66
    return '35_01',1.276,64
def cadence(r,k):
    key,speed,n=style_of(r.name)
    L=np.mean([sum(lengths(r,s)) for s in SIDES])
    multiplier=np.clip(L/.866,.84,1.065)
    if k=='Carry':
        key,speed,n='Neutral_FW',.956,68
    if k=='Push':
        key,speed,n='35_01',.411,78
    return key,speed*multiplier,n
def efforts(r,m,carry):
    Q=m.Q;hip=m.P['pelvis']
    n=m.n
    p=m.time/m.t
    vendor=r.name=='ReedGirl'
    height,width=(1.059,.986) if vendor else (.947,.996)
    forward=[.702,.648][int(vendor)]
    tilt=.107 if carry else forward
    for k,amount in [('spine_01',1.),('spine_02',1.),('spine_03',1.),('clavicle_l',1.),('clavicle_r',1.),('neck_01',.476),('Head',.17)]:
        Q[k]=turn(0,tilt*amount)@mix(E,Q[k],.709 if carry else .282)
    P=r.fk(Q,hip)
    for s,sg in SIGN.items():
        arm=P['upperarm_'+s]
        if carry:
            # Flex to support a bundle. Keep both palms under the load.
            d=arm-hip
            length=mag(r.delta['lowerarm_'+s])+mag(r.delta['hand_'+s])
            goal=np.array([sg*.173,.115,.284])+hip
            reach=goal-arm
            aim=unit(reach)*length*.818
            aim[:,0]=sg*.172-arm[:,0]
            elbow(r,Q,s,aim,None,None,roll=-1.12)
        else:
            # Horizontal bar centres at -71 cm in both carts, relative
            # to the rolling axle. Account for each carrier's local scale.
            goal=np.array([sg*.201/width,((1.041 if vendor else 1.058)+.019)/height,
                           ((1.387 if vendor else 1.476)-.71-.092)/width])
            aim=goal-arm
            elbow(r,Q,s,aim,None,None,roll=.99)
    m.P=r.fk(Q,hip)
def market(r,k):
    key,v,n=cadence(r,k)
    m=fit(r,key,v,n,0,k)
    if k in ('Push','Carry'):efforts(r,m,k=='Carry')
    return m
if __name__=='__main__':
    for name in sorted(HUMANS[1:],key=style_of):
        r=Rig(name)
        for k in ['Walk','Carry','Push']:
            m=market(r,k)
            d=metrics(r,m,m.speed,m.speed)
            print(line(d))
