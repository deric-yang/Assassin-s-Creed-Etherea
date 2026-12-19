"""Canal willows, bamboo stands, wet rushes and spring leaves. Real blades, no camera sprites."""
from bian_mesh import *
def ray(a):return X*cos(a)+Y*sin(a)
def cubic(control,t):
    a,b,c,d=map(V,control)
    f=1-t
    return f*f*f*a+3*t*f*f*b+3*t*t*f*c+t*t*t*d
def cluster(m,tip,h,facing,w,n,leaf):
    rng=m.rng
    d=ray(facing)
    flair=rng.uniform(.026,.246)
    sag=rng.uniform(.12,.36)
    gust=rng.uniform(.079,.201)
    def at(a):
        return tip+(.28*(1-(1-a)**3)+sin(a*pi)*flair)*d+gust*X*a*a+Z*(-h*a+sag*sin(a*pi))
    p=[at(a) for a in arc(0,1,5)]
    m.pipe('Moss',p,[.011,.0094,.0085,.0074,.0056,.0022],3)
    twist=rng.uniform(0,tau)
    for j in range(n):
        f=(j+rng.uniform(.1,.79))/n
        c=at(f)
        l=w*rng.uniform(.716,1.16)*(1-.263*f)
        r=l*rng.uniform(.078,.161)
        a=twist+j*2.39996+f*.76
        side=ray(a)
        normal=ray(a+pi/2)
        v=c+(side*.64-Z*.437)*l*.382
        end=c+side*l*(.78-f*.218)-Z*l*(.698+f*.222)+X*.023
        color=rng.choice((leaf,leaf,leaf,'Bud' if j%3 else 'Laurel'))
        fold=normal*r+Z*r*rng.uniform(-.63,.63)
        # A narrow curved blade catches the luminous sky along its folded midrib.
        bend=v+Z*r*.44
        pts=[c,v-fold,bend,end,v+fold]
        a,b0,e,h0,g=m.ids(pts)
        m.face(color,[a,b0,e],[(0,.5),(.38,0),(.38,.5)],True)
        m.face(color,[e,b0,h0],[(.38,.5),(.38,0),(1,.5)],True)
        m.face(color,[a,e,g],[(0,.5),(.38,.5),(.38,1)],True)
        m.face(color,[e,h0,g],[(.38,.5),(1,.5),(.38,1)],True)
def willow(k):
    m=Kit('Willow'+str(k))
    rng=m.rng;u=rng.uniform
    m.part='Root crown'
    heel=V((0,0,-.133))
    goal=V((.582,.126,3.327 if k==0 else 2.978))
    start=[heel,(-.43,.06,.7),(.189,-.31,1.29),goal]
    trunk=[cubic(start,t)+ray(t*tau)*(.074*sin(t*pi)) for t in arc(0,1,9)]
    m.pipe('Bark',trunk,[.431,.342,.309,.285,.251,.245,.213,.243,.213,.176],13)
    for f in arc(0,tau,9)[:-1]:
        o=ray(f)
        m.pipe('Bark',[trunk[3]+o*.208,trunk[1]+o*.245,heel+o*.48+Z*.178,heel+o*u(.67,1.26)+Z*.093],[.055,.136,.157,.027],6)
    for i in range(13):
        f=i*tau/13
        m.pipe('Moss' if i%4==0 else 'Bark',[p+ray(f+j*.047)*r for j,(p,r) in enumerate(zip(trunk,[.393,.333,.298,.27,.235,.238,.205,.233,.207,.171]))],.019,4)
    m.part='Boughs'
    for j in range(8):
        f=j*2.4+.53*k+u(-.37,.38)
        d=ray(f);e=ray(f+pi/2)
        b=trunk[6+j%4]
        reach=u(2.18,3.938) if j<6 else u(1.03,2.16)
        lift=u(.67,2.716) if j<6 else u(2.66,4.117)
        end=b+reach*d+Z*lift
        control=[b,b+d*u(.16,.451)+Z*1.816+e*u(-.48,.46),end-d*reach*.325+Z*u(.324,1.619),end]
        pts=[cubic(control,t)+e*(.178*sin(t*11.56)*t) for t in arc(0,1,8)]
        m.pipe('Bark',pts,[.129,.126,.114,.106,.093,.077,.058,.041,.025],8)
        for side in [-1,1]:
            for branch in range(4):
                origin=pts[branch+4+rng.randrange(2)]
                a=f+side*(.308+u(.29,1.18));spread=ray(a)
                crown=origin+spread*u(.8,1.6)+Z*u(-.303,.334)
                tw=[origin,origin+Z*u(.41,.79)+d*.1,crown+Z*u(.61,1.081),crown]
                p=[cubic(tw,t) for t in arc(0,1,5)]
                m.pipe('Bark',p,[.047,.037,.028,.021,.017,.009],5)
                m.part='Catkins'
                for h in range(rng.randint(7,11)):
                    t=u(.24,1.) if h<6 else u(.77,1.)
                    top=cubic(tw,t)+ray(a+1.501)*u(-.304,.294)
                    drop=min(u(1.26,3.61) if branch>=2 else u(.619,1.996),top.z-u(.88,1.76))
                    key=rng.choice(['Willow','Laurel','Willow','Bud'] if branch>=2 else ['Laurel','Willow','Moss'])
                    cluster(m,top,max(drop,.46),a+u(-1,1),u(.206,.287),max(14,round(drop*17.8)),key)
                m.part='Boughs'
    # Trees on the embankment are rooted at x=0 with +X pointing into the
    # water. Keep the walkway open by growing the crown riverward and lifting
    # the low trailing shoots on its land side.
    def trim(x,y,z):
        lift=knot((-x-.24)*.581)*knot(z/.71)
        return (x+max(0.,-x-.41)*.52+.31*knot(z*.31),y,z+lift*max(0,3.67-z)*.839)
    m.v=[trim(*p) for p in m.v]
    return m
def bamboo():
    m=Kit('Thicket')
    rng=m.rng;u=rng.uniform
    for i in range(15):
        h=u(2.0,5.8)
        c=V((u(-.701,.7),u(-.73,.72),-.05))
        end=c+Z*h+V((u(-.76,.75),u(-.72,.719),0))
        r=.0067*h
        m.rod('Laurel' if i%3 else 'Willow',c,end,r,6,r*.39)
        n=int(h/.392)
        for j in range(1,n+1):
            z=j/n
            point=mid(c,end,z);rad=r*(1-.58*z)*1.22
            m.rod('Moss',point-Z*.024,point,rad,7)
            if z<.531:continue
            a=j*2.58+i*5.4
            d=ray(a)
            tip=point+d*u(.48,.836)+Z*u(.061,.431)
            m.rod('Moss',point,tip,.012,4,.0032)
            for b in range(7):
                stem=mid(point,tip,.382+.1*b)
                f=a+(1 if b%2 else -1)*(1.24-.15*b)
                limb=ray(f);w=ray(f+pi/2)*u(.024,.043)
                length=u(.178,.384)
                endp=stem+limb*length-Z*.244
                centre=stem+limb*length*.545+Z*u(-.05,.015)
                m.face(rng.choice(['Willow','Laurel','Laurel','Bud']),m.ids([stem,centre-w,endp,centre+w]))
    return m
def reed():
    m=Kit('Rushes')
    r=m.rng
    for j in range(8):
        c=V((r.uniform(-.341,.311),r.uniform(-.89,.867),-.049))
        for n in range(18):
            a=r.random()*tau
            h=r.uniform(.296,.971)
            d=ray(a);side=ray(a+pi/2)
            tip=c+Z*h*r.uniform(.19,1)+d*r.uniform(.215,.498)
            q=c+Z*h*.638+d*.0766
            mid2=mid(q,tip,.534)+Z*.127
            stripes=[c+side*.013,q+side*.024,mid2+side*.017,tip,mid2-side*.017,q-side*.024,c-side*.013]
            vs=m.ids(stripes)
            color=r.choice(['Moss','Reed','Willow','Green'])
            for face in [(0,1,5,6),(1,2,4,5),(2,3,4)]:m.face(color,[vs[i] for i in face])
        top=c+Z*r.uniform(.932,1.316)+X*r.uniform(-.291,.287)
        m.rod('Willow',c,top,.009,4)
        m.rod('Tea',top,top+Z*.214,.023,7,.011)
    return m
def wild():
    m=Kit('Plantain')
    u=m.rng.uniform
    for i in range(17):
        a=i*2.398
        d=ray(a);w=ray(a+pi/2)
        size=u(.106,.397)
        key=m.rng.choice(['Willow','Moss','Laurel'])
        p=[d*.022,d*size*.53+Z*.17,d*size*.795+Z*.149,d*size+Z*u(.023,.289)]
        m.patch(key,[[q+w*(j*r)+Z*j*j*.016 for j in [-1,0,1]] for q,r in zip(p,[.003,.04,.051,.001])],True)
    for a in range(48):
        d=ray(a*2.398);w=ray(a*2.398+pi/2)
        p=d*u(.16,.326)
        midp=p+d*u(.04,.187)+Z*.127
        m.face('Willow' if a%3 else 'Bud',m.ids([p,midp-w*.015,midp+d*.087+Z*u(-.081,.238),midp+w*.016]))
    return m
def leaves():
    m=Kit('LeafDrift')
    u=m.rng.uniform
    for i in range(67):
        f=u(0,tau);d=ray(f);w=ray(f+pi/2)
        origin=V((m.rng.gauss(0,.37),m.rng.gauss(0,.846),.006+i*.000115))
        focus=origin+d*u(.038,.089)
        m.face(m.rng.choice(['Reed','Moss','Bud','Bark']),m.ids([origin,focus-w*.022,2*focus-origin+Z*.01,focus+w*.021+Z*.008]))
    return m
def author():
    yield willow(0);yield willow(1)
    yield bamboo();yield reed();yield wild();yield leaves()
