"""Individual ears, stalks, crop furrows and the outer tidal shelves.
The 14 x 12 metre modules are reused. They animate in world coordinates.
"""
from bian_mesh import *
from bian_woodland import leaf, crown

def mound(m,a,b,h=.165,seed=0):
    # Slightly bevelled cultivated silt, with rounded and eroded corners.
    # Symmetrical shoulders let the patch be turned end for end.
    v=[]
    for i in range(72):
        s,c=sin(tau*i/72),cos(tau*i/72)
        w=1./(abs(c)**9+abs(s)**9)**(1./9)
        r=1.+.009*sin(i*5.751+seed)+.013*cos(i*.735)
        v.append(V((a*w*r*c,b*w*r*s,0.)))
    m.profile('ClayField',[[V((pt.x*u,pt.y*u,z+(.012*cos(t*1.513+u*8.) if u>.9 else 0))) for t,pt in enumerate(v)]
                 for u,z in [(1.,-.061),(.994,.041),(.965,h*.75),(.913,h),(.748,h*.861)]],True)
    # Rims rise apart from the planted rows like shallow foot bunds.
    for k in [-1,1]:
        pts=[]
        for t in arc(-.78,.78,28):
            pts.append((k*(a-.215+.061*sin(t*7.53)),b*t,h-.042+.037*cos(16.41*t)))
        m.pipe('ClayField',pts,.092,5)

def shoot(m,tone,base,d,span,width,lean=.31,twist=1.):
    # A curled blade. Shared bend weights keep the stem and tip together.
    D=V((cos(d),sin(d),0.))
    Q=V((-sin(d),cos(d),0.))*width
    bend=D*lean*span
    z=Z*span
    i=m.ids([base-.289*Q,base+.289*Q,base+z*.57+bend*.33-Q,base+z*.57+bend*.33+Q,
             base+z+bend+Q*twist])
    m.face(tone,[i[0],i[2],i[3],i[1]],[(0,0),(.14,.565),(.86,.565),(1,0)],True)
    m.face(tone,[i[2],i[4],i[3]],[(.14,.565),(.5,1.),(.86,.565)],True)
    return base+z+bend+Q*twist

def spike(m,tone,A,q,w,small):
    d=Z.cross(q).normalized()*w
    b=A+q*.516
    v=m.ids([A-d*.36,b-d,A+q,b+d,A+d*.36])
    m.face(tone,v,[(.33,.0),(0,.47),(.5,1.),(1.,.47),(.67,0.)])
    if not small:
        f=q.normalized().cross(d)
        m.face(tone,m.ids([A-f*.48,b-f,A+q,b+f,A+f*.48]),[(.26,.0),(0.,.47),(.5,1.),(1.,.47),(.74,0.)])

def raceme(m,tone,pt,d,span,up):
    # Splayed flower head, pitched towards the sky but never parallel
    # across neighbours. Each calyx meets a thin branch at its centre.
    f=V((cos(d),sin(d),0.))
    side=V((-sin(d),cos(d),0.))*span
    r=(up*f+Z*(1.-up*up)**.5)*span
    m.face(tone,m.ids([pt-r-side,pt-r+side,pt+r+side,pt+r-side]),
           [(0,1),(0,0),(1,0),(1,1)])

def stalk(m,tone,a,b,d,w):
    # A tapering strip, texture runs lengthwise. Two crossed strips keep
    # the ear attached when the player looks along a single plane.
    for v in (d,d+pi*.5):
        t=V((-sin(v),cos(v),.0))*w
        m.face(tone,m.ids([a-t,a+t,b+.53*t,b-.53*t]),[(0.,0.),(1.,0.),(.68,1.),(.32,1.)])

def sown(name):
    m=Kit(name);u=m.rng.uniform
    mound(m,7.,6.,seed=len(name))
    H=1.013 if name=='ColeFlower' else .82 if name=='SownGrain' else .686
    flower=name=='ColeFlower'
    green='Bud' if name=='SownGrain' else 'Green' if flower else 'Willow'
    grain='Straw' if name=='SownGrain' else 'Kerria' if flower else 'Cloud'
    for j in range(35):
        x=(j-17)*.359
        bends=[(x+.074*sin(y*.731+j*.781),y,.151+.0067*cos(y*6.3)) for y in arc(-5.27,5.27,16)]
        m.pipe('ClayField',bends,.093,5)
        for i in range(37):
            y=(i-18)*.284+u(-.102,.102)
            fall=(abs(x)/6.51)**6+(abs(y)/5.43)**6
            if fall>1.29 or u(0,1)>.997-.19*fall:continue
            c=V((x+.074*sin(y*.731+j*.781)+u(-.055,.055),y,.162))
            top=H*(.92+u(-.156,.152)+.14*sin(.567*x+.493*y)-.123*fall)
            d0=u(0,tau)
            for n in range(7):
                d=d0+2.3999*n+u(-.41,.41)
                base=c+V((cos(d),sin(d),.0))*u(.04,.142)
                if n<5:
                    h=top*u(.426,.802)
                    wide=u(.017,.039) if name=='SownGrain' else u(.026,.051)
                    shoot(m,green,base,d,h,wide,u(.278,.669),u(-.79,.77))
                    continue
                h=top*u(.72,1.03)
                step=V((cos(d),sin(d),0.))
                s=base+Z*h+step*(h*u(.121,.321))
                # Narrow vertical culms carry the actual heads. The wider,
                # curled ribbons only represent basal leaves.
                if name=='SownGrain':
                    q=V((.023+.038*cos(d),.022*sin(d),u(.12,.192)))
                    st=s-Z*.022
                    stalk(m,green,base,s,d,u(.0046,.0082))
                    spike(m,grain,st,q,u(.011,.019),False)
                elif flower:
                    stalk(m,green,base,s,d,.007)
                    for j0 in range(3):
                        a=j0*2.094+d+u(-.27,.27)
                        off=V((cos(a),sin(a),u(.36,.84)))*u(.03,.07)
                        q=s+off
                        stalk(m,green,s-Z*.023,q,a,.0033)
                        raceme(m,grain,q,a,u(.024,.044),u(.29,.978))
                else:
                    stalk(m,green,base,s,d,.0044)
                    raceme(m,grain,s,d+.474,u(.024,.046),u(.19,.949))
                    if n==6:
                        a=d+1.197
                        q=s+V((cos(a),sin(a),.23))*.072
                        stalk(m,green,s-Z*.087,q,a,.0038)
                        raceme(m,grain,q,a,u(.026,.043),u(.4,.91))
    return m

def meadow():
    m=Kit('FenGrass')
    u=m.rng.uniform
    for i in range(127):
        x,y=u(-.827,.827),u(-1.92,1.92)
        t=1.-.55*((x/.827)**2+(y/1.92)**2)
        if t<=.13:continue
        c=V((x,y,-.012))
        for j in range(6):
            d=2.399*j+6.3*i
            s=shoot(m,'Green' if (i+j)%4 else 'Bud',c,d,t*u(.136,.429),u(.013,.029),u(.34,1.55))
            if (i+1)%11==0 and j%3==0:
                raceme(m,'Cloud' if i%4 else 'Kerria',s,d,.025,u(.42,.98))
    for i in range(11):
        x=u(-.416,.416)
        m.melon('Grey',(x,u(-1.28,1.28),.008),.061,.041,.019,5,3)
    return m

def plume():
    m=Kit('ReedPlumes')
    u=m.rng.uniform
    for i in range(165):
        a=2.399963*i;t=u(.03,1.)**.58
        c=V((.67*t*cos(a),1.786*t*sin(a),-.16))
        h=(1.73-.55*t)*u(.59,1.201)
        for n in range(3):
            d=2.3999*n+a
            shoot(m,'Reed' if i%3==0 else 'Green',c,d,h*u(.621,.957),u(.016,.037),u(.168,.538))
        if i%4:continue
        d=u(-.09,.17)
        q=c+V((.135+d,.032*cos(a),h+.23))
        m.rod('Straw',c,q,.014,4,.009)
        for j in range(11):
            v=V((.071*cos(j*2.3999)+.121,.091*sin(j*2.3999),.23-.009*j))
            spike(m,'Cloud' if j%4 else 'Cream',q+Z*(j*.021-.091),v,.031,j%3==0)
    return m

def milk_bank(y):
    # Keep the shore contact profile in one place. The worn flags and
    # flood line sample the same lattice as the physics surface.
    # Grade the centre under the flat stone and timber treads. Restore
    # the natural scoured profile before it joins the next bank section.
    t=min(1.,max(0.,(abs(y)-1.889)/1.917))
    grade=t*t*(3.-2.*t)
    amp=(sin(y*1.734)+.37*sin(y*18.37))*grade
    x=.124+.053*amp
    dx=(2.87+.216*amp)*max(.0,1.-grade*(abs(y)/6.012)**3)
    return [(.444,-.022),(.188,.04),(.0,.013),
            (-.127-.092*dx,-.067),(-x-.38*dx,-.626),(-x-.622*dx,-1.171),
            (-.207-.971*dx,-1.729),(-.413-1.062*dx,-1.944),(-.607-1.125*dx,-2.497)]


def waterline(open_bank):
    # One stretch is three metres of shallow mud. The other is an old
    # steep revetment on piles where the tow road meets the water.
    m=Kit('FenInlet' if open_bank else 'ReedLip')
    u=m.rng.uniform
    rows=[]
    span=6.018
    for y in arc(-span,span,48):
        amp=sin(y*1.734)+.37*sin(y*18.37)
        x=.124+.053*amp
        if open_bank:profile=milk_bank(y)
        else:
            profile=[(.672,-.083),(.336,.037+.03*amp),(.117,.055),(-.023,.012),
                (-.059,-.49),(-x,-1.29),(-.22,-1.62),(-.5,-1.94),(-.653,-2.49)]
        rows.append([V((a,y,z)) for a,z in profile])
    m.patch('ClayField',rows,True,True)
    if not open_bank:
        for y in arc(-5.73,5.73,18):
            h=u(1.733,2.132)
            m.post('Elm',-.143,y,-2.254,h,.082,7,u(.048,.091))
        for z in (-.387,-.836,-1.364):
            m.box('Timber',(-.089,0,z),(.141,12.066,.262))
        for i in range(117):
            y=u(-6.09,6.09)
            z=u(-1.745,-1.512)
            m.melon('Gritstone' if i%3 else 'Moss',(u(-.338,.226),y,z),u(.16,.282),u(.144,.352),u(.11,.281),6,3)
    return m

def belt():
    m=Kit('Hawthorn')
    for j in range(9):
        pos=V((m.rng.uniform(-.45,.456),j*1.52-6.08,m.rng.uniform(.41,.79)))
        m.rod('Bark',V((0,pos.y,-.15)),pos,.067,6,.043)
        crown(m,17391+j,pos,m.rng.uniform(1.244,1.71),'ElmSpray' if j%2 else 'FirSpray',12,j%2==1)
        for k in range(9):
            a=2.51*k+1.261*j
            tip=pos+V((.347*cos(a),.88*sin(a),.356+.41*cos(a*.53)))
            m.rod('Bark',pos,tip,.026,4,.013)
            leaf(m,'ElmSpray',tip,V((.43*cos(a),.41*sin(a),.253)),.391,.167)
    # Lash short cut stakes together behind the hedgerow.
    for y in arc(-6.525,6.525,11):
        m.post('Bark',.5,y,-.04,m.rng.uniform(.71,1.491),.049,6)
    m.rod('Timber',(.483,-6.58,.547),(.483,6.58,.51),.064,6)
    return m

def author():
    for name in ['SownGrain','MarshFlax','ColeFlower']:yield sown(name)
    yield meadow()
    yield plume()
    yield waterline(False)
    yield waterline(True)
    yield belt()
