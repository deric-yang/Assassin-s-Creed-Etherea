"""A sheltered back garden. The spillway is entirely fed by the roof line."""
from bian_tea import *
from bian_stone import block,grass,rubble
from bian_garden import cluster
from mathutils.noise import noise
def ray(t):return X*cos(t)+Y*sin(t)
def flower(m,at,s,phase):
    m.part='Lotus'
    for tier,(count,length,lift,r) in enumerate([(10,.112,.064,.023),(9,.094,.097,.019),(6,.062,.104,.018)]):
        for j in range(count):
            a=phase+tau*(j+.31*tier)/count
            v=ray(a);side=Z.cross(v)
            h=lift*m.rng.uniform(.762,1.17)
            l=length*m.rng.uniform(.824,1.084)
            width=m.rng.uniform(.031,.038)*s*(1-.123*tier)
            grid=[]
            for i,t in enumerate(arc(0,1,7)):
                p=at+v*s*(r+t**1.57*l)+Z*(h*s*(t+.086*sin(t*pi)))
                w=width*(.027+max(.0,sin(t*pi))**.73)
                grid.append([p+w*side*u+w*u*u*(Z*(.62-.11*tier)-v*.43) for u in arc(-1,1,4)])
            ids=[m.ids(row) for row in grid]
            for k in range(7):
                for q in range(4):
                    face=[(k,q),(k+1,q),(k+1,q+1),(k,q+1)]
                    m.face('Lotus', [ids[i][b] for i,b in face],[(b/4.,1.-i/7.) for i,b in face],True)
    m.rod('Ochre',at,at+Z*.045*s,.017*s,11,.026*s)
    for a in arc(0,tau,14)[:-1]:
        v=ray(a)
        m.rod('Ochre',at+v*.023*s,at+(v*.036+Z*.054)*s,.002*s,5)
        m.melon('Whisk',at+(v*.036+Z*.054)*s,.004,.004,.006,6,3)
def lily(m,at,r,t,key):
    c=V(at)
    m.part='Floating leaves'
    seed=m.rng.uniform(.15,6.2)
    curve=m.rng.uniform(.082,.182)
    sep=m.rng.uniform(.035,.107)
    def at_uv(span,a):
        lip=sin(13*a+seed)*.024+.043*sin(3*a+t)
        reach=(1.+.069*cos(a-t)+lip*span*span)*span
        u=cos(a)*reach
        v=sin(a)*reach
        # Damp curled edges and radiating pleats are continuous across vein boundaries.
        lobed=curve*span**1.56 + (.418*sin(a)+.376*sin(3*a+t)+.134*sin(12*a+seed))*curve*span**3
        lobed+=.017*span*(.61+.42*sin(span*4.831))*sin(a*18.+span*.315)
        lobed+=.044*max(0.,(span-.813)/.187)**2*(.654+sin(5.*a+seed))
        p=c+(ray(t)*u+ray(t+pi*.5)*v+Z*lobed)*r
        return p,(.5+.409*u,.5+.409*v)
    samples=90
    rings=[.006,.088,.183,.332,.509,.682,.815,.909,.963,1.]
    shape=[]
    for span in rings:
        verts=[]
        for a in arc(sep,tau-sep,samples):
            verts.append(at_uv(span,a))
        shape.append(verts)
    vi=[m.ids([pair[0] for pair in row]) for row in shape]
    for k in range(len(shape)-1):
        for i in range(samples):
            q=[(k,i),(k+1,i),(k+1,i+1),(k,i+1)]
            m.face('LotusLeaf',[vi[h][j] for h,j in q],[shape[h][j][1] for h,j in q],True)
    for j in range(m.rng.randrange(3,9)):
        a=m.rng.uniform(.34,tau-.34)
        span=m.rng.uniform(.049,.793)
        p=at_uv(span,a)[0]
        size=m.rng.uniform(.0015,.0054)
        m.melon('FreshWater',p+Z*size*.269,size,size*.854,size*.627,8,4)
    m.melon('Bud',c+Z*.001,r*.042,r*.049,r*.022,10,4)
def flowers():
    m=Kit('LotusBed')
    u=m.rng.uniform
    for bx,by in [(-26.378,16.577),(-24.371,17.967),(-25.836,18.277),(-23.678,16.667)]:
        for k in range(9):
            a=k*2.39;d=.159*sqrt(k);r=u(.087,.233)
            p=V((bx+d*cos(a),by+d*sin(a),.39+u(.002,.015)))
            if p.x> -23.493 and p.y<17.1:p.x-=.123
            lily(m,p,r,u(0,tau),m.rng.choice(['Green','Laurel','Willow']))
            if k in (2,5):
                top=p+Z*u(.093,.25)+ray(a)*.087
                m.rod('Green',p-Z*.082,top,.006,6,.004)
                flower(m,top,u(.556,.916),u(0,tau))
    return pivot(m)
def rock(m,c,r):
    m.part='Grotto'
    phases=arc(0,tau,18)[:-1]
    seed=m.rng.uniform(15,135)
    def at(a,t):
        v=V((cos(a)*cos(t),sin(a)*cos(t),sin(t)))
        off=noise(v*2.91+Z*seed,noise_basis='PERLIN_ORIGINAL')*.304
        off+=noise(v*6.7+X*seed,noise_basis='PERLIN_ORIGINAL')*.189
        q=v*(1.+off)
        return V(c)+V((r[0]*(q.x+.16*q.z),r[1]*q.y,r[2]*q.z))
    shape=[]
    for t in arc(-1.495,1.466,12):shape.append([at(a,t) for a in phases])
    m.profile('Stone',shape,True,True)
    for k in range(6):
        a=m.rng.choice(phases)
        p=at(a,m.rng.uniform(.06,1.35))
        grass(m,p,.138,9)
def bank():
    m=Kit('LotusBank')
    m.part='Two courses'
    left,right,front,back=BANK
    u=m.rng.uniform
    m.box('Brick',((left+right)*.5,(back+front)*.5,.067),(right-left,back-front,.128))
    for y in (front+.116,back-.116):
        for j in range(2):
            for p,q in each(arc(left,right,7+j)):
                block(m,m.rng.choice(['Grey','Stone','Stone']),((p+q)*.5,y,.218*(j+1)),q-p-.006,.242,.222,.027)
    for x in (left+.121,right-.121):
        for j in range(2):
            for p,q in each(arc(front+.22,back-.217,5-j)):
                block(m,'Stone',(x,(p+q)*.5,.219*(j+1)),.242,q-p-.006,.227,.029)
    for i in range(43):
        x=u(left+.142,right-.143)
        y=u(back-.01,back+.126) if i%4==0 else u(front-.131,front+.014)
        grass(m,(x,y,.002),u(.065,.147),8)
        if i%3==0:rubble(m,(x,y,.01),.035,(.132,.096),6)
    for x,y,w,h in [(-27.609,19.59,.581,1.532),(-27.663,18.68,.466,.779),(-22.491,19.733,.421,1.094)]:
        rock(m,(x,y,h*.424),(w,w*.867,h*.605))
        for j in range(5):
            a=2.39*j
            d=u(.17,.38)
            rock(m,(x+cos(a)*w,y+sin(a)*w*.73,.113),(d,d*.788,d*u(.71,1.64)))
    return pivot(m)
def pool():
    m=Kit('StillPool')
    a,b,c,d=BANK
    m.patch('Pond', [[(x,y,.39) for x in arc(a+.182,b-.182,74)] for y in arc(c+.188,d-.188,57)], True)
    return pivot(m)
def author():
    yield flowers()
    yield bank()
    yield pool()
