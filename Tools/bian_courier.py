"""The ferry post's rain gear. Reference frame +X forward, +Y right, root z=0 at sole."""
from bian_mesh import *
from bian_garden import ray
def rain_hat():
    m=Kit('RainHat')
    m.part='Split bamboo and lacquer'
    u=m.rng.uniform
    def at(r,theta):
        out=ray(theta)
        a=r/.428
        h=.246*(1.-a)**1.161+.006*cos(theta*4+.113)*a+.0037*sin(theta*7.)*a*a-.013*cos(theta)*a
        return out*r+Z*h
    angles=arc(0,tau,88)
    body=[[at(r,t) for t in angles] for r in [.011,.072,.164,.288,.382,.414,.428]]
    m.patch('Sedge',body,True)
    m.patch('Sedge',[[v-Z*.01 for v in row] for row in body],True,True)
    m.melon('Charred',(0,0,.226),.033,.033,.023,13,6)
    for i in range(36):
        a=i*tau/36
        m.pipe('Cord',[at(r,a)-Z*.012 for r in arc(.037,.424,7)],.0045,4)
    m.part='Braiding'
    for i in range(59):
        r=.036+i*.00658
        key=m.rng.choice(['ReedOil','Sedge','Sedge','Sedge'])
        rr=.00393+u(-.00034,.00049)
        path=[at(r,a)+Z*(.0013+.00062*cos(a*36+i*pi)) for a in angles[:-1]]
        m.pipe(key,path,rr,4,Z,True)
    for i in range(89):
        a=i*tau/89
        r0=u(.023,.128)
        pts=[at(r,a+sin(r*21.+i)*.004)+Z*(.004+.0014*sin(r*471.+i*pi)) for r in arc(r0,.421,27)]
        m.pipe('ReedOil' if i%3 else 'Sedge',pts,u(.00131,.00262),4)
    for i in range(5):
        key='Cord' if i<3 else 'SealingWax'
        m.pipe(key,[at(.427-.006*i,t) for t in angles[:-1]],.0056,5,Z,True)
    for i in range(93):
        a=u(0,tau)
        r=u(.403,.418);q=u(.006,.026)
        m.rod('Sedge',at(r,a)-Z*.006,at(.428,a)+ray(a)*q-Z*u(.004,.024),u(.00069,.00169),4)
    # A lacquered dispatch mark tied with two gold bindings at the crown.
    m.part='Post seal'
    m.lathe('Cord',(0,0,.19),[(-.017,.111),(.041,.042),(.059,.026),(.063,.012)],32)
    for i in range(7):
        m.ring('SealingWax',(0,0,.164+.007*i),.1365-.00798*i,.0043,38)
    for z,r in [(.221,.061),(.227,.054)]:m.ring('Brass',(0,0,z),r,.0033,29)
    m.rod('Brass',(-.342,.064,.055),(-.354,.064,.067),.028,15)
    m.rod('Vermilion',(-.354,.064,.067),(-.356,.064,.07),.023,15)
    for d in [-1,1]:
        m.pipe('Cord',[V((-.01,.163*d,.095)),V((.058,.109*d,-.053)),V((.071,.088*d,-.126)),V((.064,.013*d,-.202))],.0036,5)
    return m
def mantle():
    m=Kit('ReedCape')
    u=m.rng.uniform
    m.part='Oilskin hood'
    # Origin sits at the spine anchor. Shoulder curve covers the back, clearing the elbows.
    def at(t,a):
        radius=.112+.218*(1.-(1.-min(1.,t*1.67))**2)
        x=-.017-radius*.721*cos(a)-.035*t
        y=radius*sin(a)
        z=.224-.268*t-.14*t*t+.121*t*abs(sin(a))**4+.024*cos(t*5)
        return V((x,y,z))
    mesh=[[at(t,a) for a in arc(-1.616,1.616,32)] for t in arc(.0,.95,9)]
    m.patch('Sedge',mesh,True,True)
    m.part='Rain straw'
    for j in range(3):
        for i in range(178):
            a=(i+u(.08,.92))/178*3.26-1.63
            dd=u(.0029,.019)+.009*(2-j)
            v=V((-cos(a),sin(a),.15))
            tint=m.rng.choice(['Sedge','ReedOil','Sedge','Sedge','Cord'])
            t0=(j*.201+.062)
            t1=u(.384,.61)+j*.246
            t1=min(t1,1.)
            phase=u(0,tau)
            scale=u(.79,1.241)
            tail=[]
            for t in arc(t0,t1,8):
                tip=at(t,a+.014*sin(phase+t*9.))+(dd-.004*cos(phase+8*t))*v
                tail.append(tip)
            m.pipe(tint,tail,[scale*.0033]*7+[scale*.00271,.00087],3)
    m.part='Corded collar'
    for j in range(8):
        c=V((-.021+j*.001,0,.145+j*.006))
        band=[c+ray(t)*(.123-.00237*j+.005*cos(3.*t+j*.26))+Z*(.012*sin(t*2.+j*.13)-.021*cos(t)) for t in arc(0,tau,37)[:-1]]
        m.pipe('SealingWax' if 2<j<6 else 'Cord',band,.0098,6,Z,True)
    for j in (0,1):
        m.pipe('Cord',[at(.216+j*.016,t)+V((-.044*cos(t),.044*sin(t),0)) for t in arc(-1.63,1.63,32)],.006,5)
    # Roundel with an engraved river crossing, repeated as the HUD stamp.
    eye=V((-.245,.017,.139))
    m.rod('Cord',eye+X*.037,eye-X*.024,.042,24)
    m.rod('Brass',eye-X*.021,eye-X*.029,.039,24)
    m.rod('SealingWax',eye-X*.029,eye-X*.031,.031,24)
    for k in [-1,1]:
        m.beam('Brass',eye+V((-.033,k*.016,.02)),eye+V((-.033,k*.016,-.008)),.003,.003)
    m.beam('Brass',eye+V((-.033,-.023,.009)),eye+V((-.033,.023,.009)),.003,.004)
    m.pipe('Brass',[eye+V((-.034,y,-.004-.011*(y/.023)**2)) for y in arc(-.021,.021,12)],.0016,4)
    return m

def tail():
    m=Kit('PostRibbon')
    m.part='Messenger ties'
    for j in range(2):
        k=[1,-1][j];w=[.022,.013][j]
        rows=[]
        for t in arc(0,1,27):
            length=(.36 if j else .528)*t
            x=-.066*sin(1.77*t)-.013*sin(9.*t)-.029*t
            y=k*(.13*t+.038*sin(7.27*t))-.086*t
            z=-length+.011*sin(t*6)
            row=[V((x+w*.487*f*sin(t*9.),y+w*f,z+.016*f*t+.022*cos(f*pi)*t**9)) for f in arc(-1,1,5)]
            rows.append(row)
        m.patch('Tabard',rows,True,True)
    return m

def author():
    yield rain_hat()
    yield mantle()
    yield tail()
