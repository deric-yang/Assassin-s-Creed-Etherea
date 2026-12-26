"""Treads over existing straked alluvium and interrupted quay guards.
No new hard edge on the swimming line. Coordinates in metres."""
from bian_mesh import *
from bian_farmland import milk_bank
from bian_stone import grass
from bian_revet import block
from functools import lru_cache
from math import floor

DY=6.018/24

@lru_cache(None)
def station(i):
    return [V((x,i*DY,z)) for x,z in milk_bank(i*DY)]

def bed(t,y):
    n=int(t)
    i=floor(y/DY)
    a,b=station(i),station(i+1)
    # Interpolate the profile along the original mesh edges.
    return a[n].lerp(a[n+1],t-n).lerp(b[n].lerp(b[n+1],t-n),y/DY-i)

def slab(m,key,lo,hi,left,right,depth):
    """Following the horizontal grid lines prevents a bridge over a trough."""
    u=m.rng.uniform
    lip=depth*.54
    y=[left]+[i*DY for i in range(-23,24) if left+.047<i*DY<right-.047 and abs(i*DY)>1.59]+[right]
    head,tail=(.008,.009) if key=='Deck' else (u(.016,.047),u(.015,.041))
    rows=[]
    for j,d in enumerate(y):
        end=j==0 or j==len(y)-1
        offset=(1 if j==0 else -1) if end else 0
        a=lo+u(.003,head)*end
        b=hi-u(.003,tail)*end
        rows.append((d,a,b,offset))
    def points(j):
        q=[]
        w=[-.128,-.015,.0][j]
        for d,a,b,ofs in rows:
            gap=.021 if j==2 else .0
            side=gap+(.009 if j==2 else .0)*ofs*ofs
            l=bed(a+side,d+gap*ofs)
            r=bed(b-side,d+gap*ofs)
            lift=Z*(w+depth-(lip if j==1 else 0.))
            q.append((l+lift,r+lift))
        return q
    foot,bite,top=[points(j) for j in range(3)]
    m.patch(key,top,False,True)
    if key=='Deck':
        for i in (0,-1):
            a,b=top[i]
            c=(a+b)*.5+Y*(.095 if i==0 else -.095)
            m.rod('Iron',c-Z*.021,c+Z*.003,.016,8)
            m.rod('Iron',c+Z*.003,c+Z*.008,.016,8,.011)
    for level,upper in [(foot,bite),(bite,top)]:
        for k in (0,-1):
            m.patch(key,[[a[k],b[k]] for a,b in zip(level,upper)],False,k==0)
            m.patch(key,[level[k],upper[k]],False,k==0)


def shingle(m,p,r):
    x=2.*r
    n=m.rng.choice([6,7,8])
    rays=[V((x*cos(t),r*sin(t),0))*m.rng.uniform(.783,1.095) for t in arc(.15,tau+.15,n)[:-1]]
    m.profile(m.rng.choice(['Gritstone','Rill','RiverFlag','Stone','KilnMoss']),
        [[p+v*s+Z*r*(k+m.rng.uniform(-.13,.06)) for v in rays] for k,s in ((-1.66,.787),(-.163,1.),(.376,.857),(.64,.48))],True,True)

def landing(index):
    m=Kit('InletPath'+str(index))
    u=m.rng.uniform
    m.part='Causeway'
    span=[1.39,1.12,1.82][index]
    def bend(q):
        return [-.42+.34*sin(q*.733),.34+.24*cos(.87*q),-.11+.21*cos(.74*q)][index]
    line=0
    for band in range(1,7):
        n=1 if band in (1,2,6) else 3 if index==1 else 2
        for i in range(n):
            q=band+i/n
            line+=1
            w=span+u(-.134,.076)-max(.0,(q-4.)*.151)
            centre=bend(q)
            count=(1 if band in (3,4,5) else 2) if index==1 else 4 if index==2 else 3
            l=centre-w
            g=[l]+[l+2*w*(j+u(-.26,.213))/count for j in range(1,count)]+[centre+w]
            for a,b in each(g):
                key='Deck' if index==1 and band in (3,4,5) else m.rng.choice(['Stone','Grey','Gritstone','RiverFlag'])
                slab(m,key,q+.02,q+1/n-.014,a+.019,b-.018,u(.034,.059))
            for k in (-1,1):
                y=centre+k*(w+.061)
                grass(m,bed(q+.01,y),u(.065,.19),12)
                if line%2==0:
                    shingle(m,bed(q,y),u(.061,.114))
    m.part='Waterworn margins'
    for side in (-1,1):
        for j in range(32):
            t=u(2.307,6.17)
            y=side*u(2.492,5.61)
            p=bed(t,y)
            shingle(m,p,u(.104,.286) if j<21 else u(.051,.131))
            if j%3==1 or t<3.4:grass(m,p,u(.14,.459),16)
            for i in range(5):
                s=bed(t+u(-.114,.19),y+u(-.301,.22))
                m.melon(m.rng.choice(['Grey','Gritstone','Rill','KilnMoss']),s,u(.036,.121),u(.031,.106),u(.042,.107),7,4)
        for j in range(18):
            t=u(1.,6.)
            a=side*u(2.03,2.48)
            y=bed(t,a)
            grass(m,y,u(.078,.19),11)
            for i in range(4):
                b=bed(t+u(-.14,.04),a+u(-.18,.27))
                m.melon('Stone' if j%2 else 'Rill',b,u(.017,.051),u(.013,.048),.024,6,3)
    from bian_woodland import leaf
    m.part='Ferns in the splash zone'
    for side in (-1,1):
        for i in range(16):
            y=side*u(2.26,5.727)
            t=u(1.77,5.74)
            p=bed(t,y)-Z*.016
            size=u(.169,.471)
            for j in range(13):
                a=j*2.394
                tip=X*cos(a)+Y*sin(a)
                stem=(tip*u(.47,.81)+Z*u(.23,.927))*size
                leaf(m,'ElmSpray' if j%3 else 'Kerria',p,stem,u(-.546,.567),size*u(.088,.241))
    m.part='Toe pins'
    if index!=2:
        for j in (1,-1):
            knots=[]
            for t in (2.721,4.056,5.761):
                p=bed(t,bend(t)+j*(span+.493))
                h=u(.421,.719)
                knots.append(p+Z*(h-.134))
                m.rod('Elm',p-.216*Z,p+h*Z,.081,9,.063)
                m.ring('Iron',p+(h-.041)*Z,.065,.009,11)
                for n in range(4):m.ring('Cord',knots[-1]+.018*n*Z,.07,.011,10)
            if j==1-index*2:
                for a,b in each(knots):
                    m.pipe('Cord',[a.lerp(b,s)-.129*Z*sin(s*pi) for s in arc(0,1,9)],.018,7)
    return m

def screen():
    m=Kit('WharfParapet')
    for x in (-1.141,0,1.141):
        block(m,'Gritstone',(x,0,.106),.242,.241,.14,.019)
        m.box('Grey',(x,0,.313),(.14,.14,.486))
        block(m,'Gritstone',(x,0,.565),.199,.199,.068,.012)
        m.melon('Stone',(x,0,.621),.083,.083,.092,10,7)
    for x in (-.57,.57):
        block(m,'Grey',(x,0,.257),1.042,.116,.183,.017)
        block(m,'Stone',(x,0,.506),1.067,.137,.093,.013)
        for i in range(-3,4):
            a=V((x+i*.133,0,.252))
            if i%2:m.rod('Stone',a,a+Z*.172,.029,8)
            else:m.ring('Gritstone',a+Z*.081,.068,.019,13,Y)
    return m

def author():
    for i in range(3):yield landing(i)
    yield screen()
