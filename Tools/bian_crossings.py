"""Pierless timber crossings with two interlocking sets of chords and pegged handrails."""
from bian_mesh import *
from bian_goods import lamp
from town import BRIDGES
from bian_carpentry import board
def crossing(n):
    midY,L,H,w=BRIDGES[n]
    m=Kit('Reed' if n else 'Rainbow')
    a=w/2
    wood='Timber' if n else 'Vermilion'
    def h(x):return H*(1-(x/L)**2)
    m.part='Surfacing'
    for j,(x0,x1) in enumerate(each(arc(-L,L,24))):
        A=V((x0,0,h(x0)));B=V((x1,0,h(x1)))
        d,side,up=frame(A,B)
        m.beam('Timber',A-up*.186,B-up*.186,w-.044,.144)
        for i in range(6):
            p=mid(A,B,(i+.5)/6)
            b=a+m.rng.uniform(.012,.064)
            v=m.rng.uniform
            middle=(j*6+i)%5
            cuts=([-b,[-1.4,.72,-.24,1.44,-1.93][middle]+v(-.102,.112),b]
                  if n or (j+i)%4 else [-b,-2.028+v(-.08,.074),1.131+v(-.112,.236),b])
            for y0,y1 in each(cuts):
                k=m.rng.random()
                key='Deck' if k>.15 else 'Oak' if k>.036 else 'Timber'
                q=p+up*v(-.004,.006)
                board(m,key,q+Y*(y0+.005),q+Y*(y1-.005),(B-A).length/6-v(.005,.013),.113,up)
        for s in [-1,1]:
            m.beam('Timber',A+Y*a*s-up*.096,B+Y*a*s-up*.096,.139,.254)
            m.beam('Bamboo',A+Y*(a+.071)*s-up*.16,B+Y*(a+.071)*s-up*.16,.014,.038)
    m.part='Transverse sleepers'
    for j,x in enumerate(arc(-L+.92,L-.92,24)):
        z=h(x)-.372
        m.rod('Timber',(x,-a-.334,z),(x,a+.334,z),.154,10)
        for s in [-1,1]:
            m.rod('Oak',(x,(a+.31)*s,z),(x,(a+.355)*s,z),.157,10)
            m.rod('Iron',(x,(a+.213)*s,z),(x,(a+.262)*s,z),.168,10)
            if j%2==0:m.rod('Brass',(x,(a+.356)*s,z),(x,(a+.37)*s,z),.049,7)
    m.part='Woven girders'
    # Alternate a three-piece arch with a four-piece arch. The crossing beams
    # pass between the two groups and into the timber abutments on either bank.
    length=13.39
    archA=[-length,-5.19,5.19,length]
    archB=[-length,-8.05,.0,8.05,length]
    def bed(x):
        return h(x)-.741-1.43*(abs(x)/length)**4
    for j,y in enumerate(arc(-a+.193,a-.193,18 if not n else 10)):
        line=archA if j%2==0 else archB
        for i,(x0,x1) in enumerate(each(line)):
            A=V((x0,y,bed(x0)));B=V((x1,y,bed(x1)))
            D=(B-A).normalized()
            m.rod('Timber' if j%3 else 'Oak',A-D*.291,B+D*.291,.184,10)
            for p in [A,B]:
                for side in [-1,1]:
                    t=p+D*side*.261
                    m.rod('Iron',t-D*.029,t+D*.029,.197,10)
            for t in [.28,.72]:
                v=mid(A,B,t);top=h(v.x)-.41
                if top>v.z+.202:m.box('Timber',(v.x,y,(v.z+top)*.5),(.242,.196,top-v.z))
    for i,x in enumerate(sorted(archA[1:-1]+archB[1:-1])):
        z=bed(x)-.289
        m.rod('Charred',(x,-a-.407,z),(x,a+.407,z),.173,10)
        for s in [-1,1]:
            m.rod('Oak',(x,s*(a+.396),z),(x,s*(a+.449),z),.177,10)
            m.rod('Iron',(x,s*(a+.326),z),(x,s*(a+.388),z),.189,10)
            m.rod('Timber',(x,s*(a+.235),z),(x,s*(a-.238),z+.265),.105)
            if not n:
                for d in [-1,1]:m.beam('Oak',(x,s*(a-.068),z),(x+d*1.53,s*(a-.038),h(x+1.53*d)-.419),.137,.167)
    for s in [-1,1]:
        x=length*s;z=bed(x)-.146
        m.box('Stone',(x,0,z-1.674),(1.368,w+.826,3.32))
        m.box('Oak',(x,0,z-.057),(.975,w+.56,.274))
        for y in arc(-a+.118,a-.118,6):
            m.post('Charred',x-s*.528,y,-2.2,z+2.435,.164,10)
            m.post('Iron',x-s*.528,y,z+.078,.069,.174,10)
    m.part='Parapets'
    for s in [-1,1]:
        y=s*(a-.077)
        for j,x in enumerate(arc(-L+L/12,L-L/12,22)):
            z=h(x)
            m.box(wood,(x,y,z+.501),(.17,.169,1.076))
            m.box('Oak',(x,y,z+1.007),(.213,.214,.091))
            m.lathe('Grey' if n else 'Brass',(x,y,z+1.052),[(0,.085),(.066,.083),(.133,.044),(.155,.015)],8)
            m.box('Iron',(x,y,z+.162),(.184,.176,.052))
            if j==22:break
            dx=L/12
            X1=x+dx
            A=V((x,y,z));B=V((X1,y,h(X1)))
            for key,k,r,t in [(wood,.898,.157,.123),('Timber',.227,.137,.12),('Oak',.578,.064,.052)]:
                m.beam(key,A+Z*k,B+Z*k,r,t)
            for k in [.23,.5,.77]:
                m.box(wood,mid(A,B,k)+Z*.539,(.059,.066,.594))
        for e in [-1,1]:
            xp=e*11*L/12
            x=xp-e*.216
            m.post('Timber',x,y,h(x),3.974,.098,11,.062)
            m.post('Brass',x,y,h(x)+3.711,.148,.102)
            m.lathe('Brass',(x,y,h(x)+3.874),[(0,.096),(.099,.14),(.226,.056),(.28,.019)],9)
            m.beam('Oak',(x,y-.95,h(x)+3.494),(x,y+.95,h(x)+3.494),.086)
            lamp(m,x,y-s*.819,h(x)+2.682,1.037,'Amber',True,.341)
            lamp(m,x,y+s*.821,h(x)+2.623,1.037,'Lamp',True,.411)
            m.beam('Timber',(x,y,h(x)+2.978),(x,y+s*.51,h(x)+3.504),.054)
            m.beam('Timber',(x,y,h(x)+2.978),(x,y-s*.51,h(x)+3.504),.054)
    return m
def author():
    yield crossing(0)
    yield crossing(1)
