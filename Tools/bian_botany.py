"""Riverbank and temple plantings. Branches grow in game axes, +X faces water.
The joints are deliberately shared between shoots and petioles. No atlas cards.
"""
from bian_mesh import *
from bian_garden import cubic,ray,cluster

def blade(m,tone,base,tip,sweep,arch=0.):
    centre=base.lerp(tip,.475)+Z*arch
    a,l,b,c,r=m.ids([base,centre-sweep,centre+Z*sweep.length*.41,tip,centre+sweep])
    for tri,uv in (((a,l,b),((0,.5),(.42,0),(.42,.5))),
                   ((b,l,c),((.42,.5),(.42,0),(1,.5))),
                   ((a,b,r),((0,.5),(.42,.5),(.42,1))),
                   ((b,c,r),((.42,.5),(1,.5),(.42,1)))):
        m.face(tone,tri,uv,True)

def mainstem(m,bend,r,h):
    u=m.rng.uniform
    start=V((0,0,-.076))
    axis=[start,start+Z*(h*.296)-Y*.185,bend*.08+Z*(h*.642)+Y*.39,bend+Z*h]
    p=[cubic(axis,f)+ray(f*10.5)*(.083*sin(f*pi)) for f in arc(0,1,11)]
    m.part='Root flare'
    radii=[r*(.59+.97*(1.-t)**4+.12*sin(13*t)) for t in arc(0,1,11)]
    m.pipe('Bark',p,radii,15)
    for j in range(12):
        a=ray(j*2.4)
        thread=[pt+ray(j*2.4-.069*k)*v for k,(pt,v) in enumerate(zip(p,radii))]
        m.pipe('Moss' if j%5==0 else 'Bark',thread,u(.012,.021),4)
        m.pipe('Bark',[thread[3],thread[1],start+a*r*1.633+Z*.19,start+a*u(.522,.715)+Z*.041],
               [.034,.079,.068,.021],6)
    return p

def osier():
    m=Kit('Osier')
    u=m.rng.uniform
    p=mainstem(m,X*1.05-Y*.316,.249,3.414)
    for i in range(9):
        m.part='Pollard'
        turn=i*2.4+.195
        d=ray(turn)
        start=p[8+i%4]
        top=start+d*u(1.48,2.69)+X*.421+Z*u(.84,2.481)
        joints=[start,start+Z*u(1.32,2.28)-Y*.391,top-d*.749+Z*.691,top]
        limb=[cubic(joints,t)+X*.061*sin(22.14*t) for t in arc(0,1,9)]
        m.pipe('Bark',limb,[.088*(1.-.77*t) for t in arc(0,1,9)],7)
        for j in range(7):
            t=turn+(-1 if j%2 else 1)*u(.383,1.412)
            a=limb[min(9,3+j)]
            b=a+ray(t)*u(.58,1.312)+Z*u(-.37,.438)
            twig=[a,a+Z*.551+d*.245,b+Z*u(.19,.61),b]
            m.pipe('Bark',[cubic(twig,q) for q in arc(0,1,6)],[.031,.028,.019,.015,.011,.009,.006],5)
            m.part='New growth'
            for _ in range(7):
                q=cubic(twig,u(.26,1))
                c=q.x
                # Under the canopy the landward channel remains clear. A few
                # of the lowest riverward shoots skim the current.
                drop=min(q.z-(2.473 if c<.72 else u(-1.11,.641)),u(1.824,5.891) if j>3 else u(.423,2.617))
                drop=max(.31,drop)
                tone=m.rng.choice(['Bud','Willow','Willow','Green','Laurel'])
                cluster(m,q,drop,t+u(-.32,.632),u(.162,.303),int(12+drop*17.),tone)
    return m

def rosette(m,c,d,r,pink):
    u=m.rng.uniform
    key=m.rng.choice(['Lotus','Lotus','Cloud','Peach'] if pink else ['Rag','Rag','Cloud','Lotus'])
    north=d.cross(X if abs(d.z)>.9 else Z).normalized()
    east=north.cross(d)
    m.rod('Bud',c,c+d*.61*r,.179*r,4,.065*r)
    for k in range(5):
        a=1.256637*k
        f=(north*cos(a)+east*sin(a))
        w=(east*cos(a)-north*sin(a))*.373*r
        z=d*r*u(.22,.68)
        m.face(key,m.ids([c,c+f*(.65*r)+w+z*.582,c+f*r+w*.46+z,c+f*(.994*r)-w*.46+z,c+f*(.65*r)-w+z*.53]),
               [(0,.5),(.42,.98),(.92,.742),(.96,.33),(.42,.02)],True)

def twigleaf(m,origin,d,h,tint):
    u=m.rng.uniform
    end=origin+d*h+Z*u(.066,.296)
    s=Z.cross(d)
    peak=origin.lerp(end,.416)+Z*.079
    m.pipe('Moss',[origin,peak,end],[.019,.011,.005],4)
    for j in range(11):
        a=(j+.68)/12
        p=origin.lerp(peak,a*2) if a<.5 else peak.lerp(end,2*a-1.)
        turn=s*(-1. if j%2 else 1.)
        blade(m,tint,p,p+turn*u(.13,.246)+d*u(.047,.205)+Z*u(-.156,.098),
              (d+Z*u(-.67,.82))*u(.038,.077),.037)
    blade(m,tint,end,end+d*.198-Z*.047,s*.058,.034)

def blossom(style):
    shade=style=='Sophora'
    m=Kit(style)
    u=m.rng.uniform
    trunk=mainstem(m,V((.17,.24,0)),.23 if shade else .189,3.581 if shade else 2.807)
    for i in range(9):
        m.part='Crooked bough'
        a=i*2.39963
        d=ray(a)
        w=ray(a+pi/2)
        origin=trunk[6+i%6]
        tip=origin+d*u(1.6,2.791)+Z*(u(1.219,2.49)+(.71 if shade else 0.))
        limb=[origin,origin+d*.318+Z*u(.24,1.461),tip-d*.923+w*u(-.48,.67)-Z*.78,tip]
        p=[cubic(limb,t)+w*(sin(t*19.)*.134)+Z*(sin(t*15.)*.075) for t in arc(0,1,9)]
        m.pipe('Bark',p,[.105-.087*t for t in arc(0,1,9)],8)
        for j in range(9):
            m.part='Scions'
            start=p[min(9,j+2)]
            ang=a+(-1 if j%2 else 1)*u(.51,1.473)
            v=ray(ang)
            end=start+v*u(.59,1.231)+Z*u(.137,1.153)
            bud=[start,start+Z*.226+d*.093,end-v*.332+Z*u(-.19,.461),end]
            knots=[cubic(bud,t)+w*(sin(t*9.4)*.069) for t in arc(0,1,7)]
            m.pipe('Bark',knots,[.037-.033*t for t in arc(0,1,7)],5)
            for k in range(6):
                m.part='Paired leaflets'
                ga=ang+(-1 if k%2 else 1)*u(.4,1.17)
                twig=knots[k+2]
                f=ray(ga)
                if shade:
                    for q in range(3):
                        tone=m.rng.choice(['Laurel','Laurel','Willow','Green','Bud'])
                        twigleaf(m,twig,ray(ga+q*1.028),u(.31,.623),tone)
                    continue
                end=twig+f*u(.241,.581)+Z*u(.027,.57)
                m.rod('Bark',twig,end,.015,4,.004)
                for q in range(4):
                    c=twig.lerp(end,(q+u(.397,1.))/4.)
                    e=ray(q*2.39+ga)
                    blade(m,'Willow' if q%3 else 'Bud',c,c+e*.144+Z*u(-.091,.13),ray(ga+1.31)*.043,.037)
                    m.part='Five petals'
                    for n in range(3):
                        dx=(ray(ga+q+n*1.819)+Z*u(-.397,1.34)).normalized()
                        center=c+dx*u(.014,.09)
                        rosette(m,center,dx,u(.039,.085),style=='ApricotTree')
    return m

def pine():
    m=Kit('GreyPine')
    u=m.rng.uniform
    p=mainstem(m,-X*.193+Y*.241,.274,5.374)
    for j in range(13):
        m.part='Elbow'
        a=j*2.4+u(-.231,.13)
        d=ray(a)
        level=min(11,4+int(j*.62))
        b=p[level]
        e=b+d*(3.08-level*.132+u(-.35,.412))+Z*u(.363,.984)
        shoot=[b,b+d*1.23+Z*u(-.271,.278),e+Z*u(.032,.212)-d*.57,e]
        stem=[cubic(shoot,t)+Z*.044*sin(t*11.9) for t in arc(0,1,7)]
        m.pipe('Bark',stem,[.093-.074*t for t in arc(0,1,7)],6)
        for k in range(6):
            f=a+(1 if k%2 else -1)*u(.51,1.392)
            w=ray(f)
            t=stem[2+k]+w*u(.312,1.025)+Z*u(.252,.626)
            m.pipe('Bark',[stem[2+k],stem[2+k]+w*.214,t-Z*.17,t],[.043,.037,.028,.014],5)
            m.part='Clouds'
            for i in range(13):
                sweep=ray(i*2.3+f)
                h=t+sweep*u(.074,.706)+Z*u(-.016,.294)
                m.rod('Bark',t,h,.011,4,.003)
                for n in range(15):
                    az=i*.21+n*2.399
                    offset=ray(az)
                    v=h+(t-h)*u(.0,.4)
                    hue=m.rng.choice(['Laurel','Laurel','Willow','Moss'])
                    size=u(.179,.379)
                    blade(m,hue,v,v+offset*size+Z*u(.121,.314),ray(az+pi*.5)*u(.026,.071),.064)
    return m

def marsh(irises):
    m=Kit('SweetFlag' if irises else 'MarshClub')
    u=m.rng.uniform
    for j in range(12):
        o=V((u(-.147,.164),u(-.841,.774),-.047))
        m.part='Ribbon leaves'
        for k in range(14):
            f=k*2.4+j
            d=ray(f)
            w=ray(f+pi/2)
            h=u(.39,.92) if irises else u(.632,1.45)
            l=u(.17,.63)
            width=u(.014,.034)
            c=o+d*u(0.,.16)
            tone=m.rng.choice(['Bud','Green','Willow','Laurel','Willow'])
            p=[]
            for t in arc(0,1,7):
                v=c+d*(l*t*t)+Z*h*(t-t**3*l*.871)
                r=width*(.035+sin(t*pi*.84+.412)**.67)*(1.-t*.816)
                p.append([v-w*r,v+d*(r*.45),v+w*r])
            m.patch(tone,p,True)
        m.part='Inflorescence'
        for k in range(2):
            v=ray(j+2.4*k)*u(.07,.224)
            if irises:
                e=o+Z*u(.56,.991)+v
                m.rod('Green',o,e,.01,5,.006)
                for f in arc(0,tau,3)[:-1]:
                    a=ray(f+k+j);b=ray(f+k+j+pi/2)
                    blade(m,'Lotus',e,e+a*.072+Z*.128,b*.031,.036)
                    blade(m,'Rag',e,e-a*.121-Z*.038,b*.046,.058)
                    m.rod('Bud',e,e-a*.035+Z*.026,.009,5,.005)
            else:
                e=o+Z*u(.915,1.263)+v
                m.rod('Reed',o,e,.009,4,.007)
                v=Z+v
                m.rod('Sedge',e,e+v*.156,.023,8,.017)
                m.rod('Reed',e+v*.156,e+v*.273,.009,6,.002)
    return m

def berm():
    m=Kit('Berm')
    u=m.rng.uniform
    m.part='Edge gravel'
    for i in range(39):
        c=V((u(-.346,.341),u(-1.16,1.09),.006))
        a=u(.021,.084)
        m.melon(m.rng.choice(['Sedge','Gritstone','Oak']),c,a,a*u(.617,1.7),a*.51,6,3)
    m.part='Ground flora'
    for j in range(15):
        o=V((u(-.32,.31),u(-1.08,1.09),-.005))
        for k in range(17):
            a=(j*17+k)*2.4
            d=ray(a)
            c=o+d*u(.0,.136)
            h=u(.057,.262)
            blade(m,m.rng.choice(['Green','Willow','Bud','Reed']),c,c+d*h+Z*u(.068,h),ray(a+pi/2)*u(.007,.021),.041)
    return m

def confetti():
    m=Kit('FallenBloom')
    u=m.rng.uniform
    for i in range(244):
        a=i*2.4
        d=ray(a)
        r=ray(a+pi/2)
        c=d*u(.396,2.819)+Z*u(.026,.034)
        blade(m,m.rng.choice(['Rag','Lotus','Cloud','Peach']),c,c+d*u(.028,.077)+Z*.003,r*.016,.012)
    return m
def author():
    yield osier()
    for label in ('Sophora','WhitePlum','ApricotTree'):yield blossom(label)
    yield pine()
    yield marsh(True)
    yield marsh(False)
    yield berm()
    yield confetti()
