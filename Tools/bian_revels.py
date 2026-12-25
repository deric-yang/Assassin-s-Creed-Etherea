"""Objects attached to the performers. Origin in metres on the hand or floor contact."""
from bian_ballcourt import *

def drum():
    m=Kit('RedDrum')
    m.part='Stand'
    # Sculpted cradle, the bottom of the drum sits inside a waist of open frames.
    m.lathe('OldLacquer',(0,0,0),[(.003,.526),(.071,.531),(.091,.479),(.136,.462)],32)
    for i in range(8):
        v=V((cos(tau*i/8),sin(tau*i/8),0))
        t=Z.cross(v)
        m.beam('OldLacquer',v*.486+Z*.074,v*.418+Z*.652,.078,.086)
        m.beam('Vermilion',v*.417+Z*.095+t*.081,v*.416+Z*.285+t*.199,.052,.044)
        m.beam('Elm',v*.416+Z*.338+t*.2,v*.417+Z*.475+t*.057,.054,.054)
        m.rod('Burnished',v*.484+Z*.217,v*.522+Z*.217,.0421,10,.024)
    for z,r,key in [(.151,.435,'Brass'),(.318,.452,'Charred'),(.416,.46,'OldLacquer')]:
        m.ring(key,Z*z,r,.027,36)
    m.part='Hide'
    shape=[(.327,.373),(.391,.411),(.585,.476),(.745,.491),(.872,.478),(1.123,.412),(1.162,.409)]
    m.lathe('Sealed',(0,0,0),shape,48)
    for j in range(48):
        phi=tau*j/48
        v=X*cos(phi)+Y*sin(phi)
        m.pipe('OldLacquer',[v*r+Z*z for z,r in shape],.0075,5,Z.cross(v))
        for z,r in [(.433,.431),(1.053,.442),(1.101,.424)]:
            m.rod('Burnished',Z*z+v*(r-.016),Z*z+v*(r+.017),.0196,10,.0146,True)
    for z,r in [(.411,.427),(.485,.458),(1.031,.445),(1.127,.417)]:
        m.ring('Iron',Z*z,r,.0123,42,Z)
        m.ring('Brass',Z*(z+.017),r,.006,42,Z)
    m.lathe('DrumSkin',(0,0,0),[(1.112,.417),(1.151,.428),(1.172,.412),(1.172,.041)],64)
    for radius in (.033,.28,.286,.362):
        m.ring('Sealed',Z*1.171,radius,.0034,52,Z)
    # Brass lion rings on the sides are separate geometric hangers.
    for j in range(6):
        theta=tau*j/6
        v=X*cos(theta)+Y*sin(theta)
        t=Z.cross(v)
        p=v*.496+Z*.84
        ornament(m,p,.107,'Brass','Sealed',6,t,v)
        m.ring('Burnished',p+.036*v,.041,.011,10,t)
        m.ring('Brass',p+.055*v-Z*.089,.086,.016,24,v)
    return m
def baton(drum=True):
    name='RedBeater' if drum else 'SilkBaton'
    m=Kit(name)
    m.part='Stick'
    if drum:
        m.rod('Oak',-X*.074,X*.416,.0152,12,.0146)
        m.melon('RedHide',X*.431,.057,.042,.042,16,7)
        m.rod('Brass',X*.379,X*.397,.021,12)
        m.ring('Hemp',X*.414,.04,.004,14,X)
        m.ring('Burnished',X*.436,.042,.003,14,X)
    else:
        m.rod('Vermilion',-X*.089,X*.311,.016,10,.011)
        m.ring('Brass',X*.321,.019,.006,10,X)
        m.melon('Burnished',X*.308,.026,.021,.021)
    if drum:
        m.rod('Cord',-X*.071,X*.067,.0171,12)
        for j in range(13):
            m.ring('DrySilk',X*(-.065+j*.0105),.0166,.0021,10,X)
        m.rod('Burnished',-X*.078,-X*.064,.0198,12,.017)
        return m
    m.rod('Cord',-X*.075,X*.067,.022,12)
    for j in range(11):
        m.ring('DrySilk',X*(-.069+j*.0125),.021,.0035,8,X)
    m.rod('Burnished',-X*.111,-X*.086,.028,12,.017)
    return m
def balance():
    m=Kit('BalanceStaff')
    m.part='Bamboo'
    m.rod('Bamboo',-Y*1.665,Y*1.665,.032,14)
    m.rod('Sealed',-Y*.464,Y*.464,.035,14)
    for s in (-1,1):
        for j in [.0,.168,.354,.468,.931,1.423,1.576]:
            m.rod('Brass',Y*j*s,Y*(j+.018)*s,.038,12)
        m.rod('Vermilion',Y*1.524*s,Y*1.644*s,.048,12)
        m.melon('Burnished',Y*1.67*s,.061,.087,.061,14,8)
        m.ring('Iron',Y*1.606*s-Z*.044,.039,.009,14,X)
        lash(m,Y*.681*s,Y,.034,6,.008,key='Cord')
    return m
def tail_lamp():
    m=Kit('SwingLantern')
    lamp(m,0,0,-.482,.657,'EmberPaper',True,.345)
    m.ring('Brass',-Z*.037,.034,.007,14,Y)
    for i in range(3):
        m.ring('Burnished',Z*(-.478+.024*i),.191,.005,18,Z)
    return m
def ribbon():
    m=Kit('RopeSpan')
    for i in range(3):
        t=tau*i/3
        m.pipe('Bamboo' if i else 'ReedOil',[X*v+(Y*sin(t+v*tau*2.7)+Z*cos(t+v*tau*2.7))*.014
               for v in arc(0,1,44)],.016,6)
    for x in (.123,.173):
        m.rod('Woad',X*x,X*(x+.016),.031,12)
    return m
def author():return [drum(),baton(),baton(False),balance(),tail_lamp(),ribbon()]
