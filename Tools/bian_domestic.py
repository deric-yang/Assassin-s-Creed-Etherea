"""Secondary joinery at street distance. The unseen returns of a party
wall do not get a second skin. No entrance or running ledge changes."""
from bian_mesh import *
from bian_revet import ashlar, bond, block, grass
from bian_woodland import leaf


def stool_window(m,x,y,z,w,h,pattern):
    c=V((x,y,z))
    glow='Haze' if pattern%2 else 'Paper'
    k='Elm' if pattern in (0,3) else 'Timber'
    m.box('Charred',c,(.134,w+.119,h+.14))
    m.box(glow,c+X*.075,(.03,w,h))
    for sign in (-1,1):
        m.box(k,c+V((.096,sign*w*.5,0)),(.123,.071,h+.197))
        m.box(k,c+V((.107,0,sign*h*.5)),(.121,w+.225,.081))
        m.box('Oak',c+V((.124,0,sign*(h*.5+.054))),(.154,w+.307,.04))
    # Ends, pegged frames, mortises and the pair of hinged lower sashes.
    for i in range(3):
        m.box(k,c+V((.112,(i-1)*w*.25,0)),(.053,.042,h))
    for sign in (-1,1):
        m.box('Oak',c+V((.109,0,h*.312*sign)),(.041,w,.043))
        for j in range(12):
            q=y+((j+.5)/12-.5)*w
            m.box('Elm',(x+.107,q,z+sign*.409*h),(.043,.021,h*.176))
    for j in range(4):
        for i in range(2):
            C=c+V((.114,((j+.5)/4-.5)*w,(i-.5)*h*.304))
            if pattern%2:
                pts=[C+Y*sin(a)*w*.119+Z*cos(a)*h*.153 for a in arc(0,tau,4)]
                for p,q in each(pts):m.beam(k,p,q,.024)
            else:
                m.box(k,C,(.033,.028,h*.311))
                m.box(k,C,(.033,w*.25,.027))
                m.ring('Oak',C+X*.014,min(w*.049,h*.091),.015,9,X)
        if j in (1,2):m.melon('Burnished',c+V((.15,(j-1.5)*.121,-.176*h)),.029,.019,.024,8,4)
    m.box('Oak',c+V((.142,0,-.5*h-.109)),(.363,w+.466,.076))
    for s in (-1,1):
        a=c+V((.021,s*.37*w,-h*.5-.42))
        m.beam(k,a,a+V((.264,0,.288)),.071)


def planter(m,p,scale,hue):
    u=m.rng.uniform
    m.lathe(hue,p,[(a*scale,b*scale) for a,b in [(0,.081),(.018,.086),(.032,.078),(.061,.16),(.228,.196),(.251,.177),(.262,.209),(.286,.209),(.286,.181),(.219,.165)]],17)
    m.rod('Charred',p+Z*.201*scale,p+Z*.241*scale,.168*scale,14)
    for i in range(12):
        t=i*2.393
        d=X*cos(t)+Y*sin(t)
        root=p+(Z*.227+d*.036)*scale
        twig=(d*u(.112,.273)+Z*u(.072,.392))*scale
        leaf(m,'ElmSpray' if i%5 else 'Kerria',root,twig,u(-.742,.666),scale*.074)
        if i%3==1:
            a=root+twig*.916
            for j in range(4):
                v=(X*sin(j*1.57)+Y*cos(j*1.57))*.022*scale
                m.melon('SnowInSummer' if i%2 else 'Loquat',a+v,scale*.018,scale*.021,scale*.016,5,3)

def cellar(m):
    m.part='Low wall'
    for j in range(4):
        for a,b in bond(m,-3.514,3.514,11+j%2,.43*(j%2),.15):
            ashlar(m,m.rng.choice(['Gritstone','Gritstone','Grey','Stone']),(.037,(a+b)*.5,.109+j*.189),b-a-.009,.181,.013,m.rng.uniform(.013,.045))
    for i in range(7):
        block(m,'Gritstone',(.043,(i-3),.851),.23,.986,.119,.012)
    for j in (-1,1):
        for i in range(8):
            p=V((.129,m.rng.uniform(1.78,3.45)*j,.012))
            grass(m,p,m.rng.uniform(.086,.244),9)
            leaf(m,'ElmSpray',p,X*.13+Y*.051+Z*m.rng.uniform(.119,.453),.17,.094)

def panel(m,n):
    m.part='Returns'
    if n:
        stool_window(m,.036,0,1.952,1.513,1.166,n)
        for s in (-1,1):
            stool_window(m,.023,2.403*s,1.922,1.293,1.223,1-n)
            if s*n>0:planter(m,V((.192,2.23*s,1.2375)),.686,'Celadon')
    else:
        for s in (-1,1):stool_window(m,.034,1.879*s,1.871,1.536,1.037,0)
        # One sealed high relief roundel between the framed windows.
        o=V((.102,0,1.943))
        m.rod('Charred',o-X*.126,o,.664,24)
        for r,t in [(.657,.055),(.593,.019),(.226,.052)]:
            m.ring('Oak',o+X*.024,r,t,28,X)
        for j in range(10):
            a=j*pi*.2
            d=Y*cos(a)+Z*sin(a)
            m.rod('Elm',o+.225*d,o+.584*d,.018,6)
            m.ring('Elm',o+X*.013+d*.434,.144,.022,12,X)
        m.melon('Brass',o,.091,.149,.149,12,6)
    for x,z,size,t in [(.048,.963,.074,'Charred'),(.013,2.983,.106,'Oak'),(.046,3.12,.136,'Timber')]:
        m.box(t,(x,0,z),(.111,7.012,size))
    for s in (-1,1):
        m.box('Elm',(.069,s*1.066,1.949),(.108,.126,2.152))
    for j in range(15):
        m.box('Charred' if j%4 else 'Timber',(.061,(j-7)*.455,2.893),(.146,.068,.13))

def wall(n):
    m=Kit('ReturnLeaves'+str(n))
    if n<2:cellar(m)
    panel(m,n)
    return m

def front(n):
    m=Kit('StormDoors'+str(n))
    m.part='Plinths and post bindings'
    for i,y in enumerate((-4.01,-1.326,1.326,4.01)):
        o=V((4.076,y,0))
        m.lathe('Gritstone',o,[(.029,.238),(.112,.244),(.166,.229),(.183,.214),(.218,.207),(.241,.182),(.329,.196),(.373,.179),(.389,.146)],16)
        m.ring('Stone',o+Z*.228,.204,.016,15)
        m.ring('Stone',o+Z*.367,.173,.022,15)
        for h in (.462,2.584):
            m.post('Iron',o.x,o.y,h-.056,.105,.134,16)
            for k in [-1,1]:
                m.ring('Burnished',o+Z*(h+k*.039),.134,.007,12)
            for k in range(5):
                a=pi*k/4.-1.57
                t=o+V((.135*cos(a),.135*sin(a),h))
                m.melon('Burnished',t,.014,.014,.014,6,4)
        # A carved knee to either side, leaving the centre aisle clear.
        for j in (-1,1):
            if j<0 and i==0 or j>0 and i==3:continue
            if i==1 and j==1 or i==2 and j==-1:continue
            a=o+V((.037,.09*j,2.323))
            b=o+V((.047,.652*j,2.782))
            m.beam('Timber',a,b,.123,.096)
            m.beam('Oak',o+V((.03,.128*j,2.679)),b-Z*.088,.083,.069)
            for k,r in enumerate((.121,.067)):
                q=o+V((.117,(.231+.185*k)*j,2.536+.136*k))
                m.ring('Brass' if n==1 else 'Oak',q,r,.019,15,X)
                m.pipe('Timber',[q+(Z*cos(t)+Y*sin(t)*j)*r*(1.-.099*t) for t in arc(0.,pi*2.38,17)],.012,5)
    m.part='Sill and apron'
    for l,r in bond(m,-4.134,4.134,11,.5,.236):
        h=.211
        block(m,m.rng.choice(['Grey','Stone','Gritstone']),(4.195,.5*(l+r),h+.009),.161,r-l-.016,.207,.017)
    m.part='Lintels'
    for j in (-1,1):
        for k in range(7):
            p=V((4.238,j*(1.583+.351*k),2.831))
            m.box('Oak',p,(.052,.297,.138))
            m.box('Timber',p+X*.027,(.032,.26,.089))
            m.melon('Burnished' if n==1 else 'Elm',p+X*.048,.017,.037,.036,8,4)
        if n==1:
            for i in range(10):
                x=j*(1.48+i*.264)
                m.ring('Oak',(4.473,x,4.077),.111,.013,11,X)
    return m

def farm(n):
    m=Kit('SpindleEnd'+str(n))
    m.part='Wicker and drying sill'
    if not n:
        stool_window(m,.014,-1.741,1.736,1.897,1.186,1)
        planter(m,V((.18,-2.302,1.071)),.816,'FiredClay')
        planter(m,V((.18,-1.86,1.071)),.657,'Tea')
    else:
        for y in (-2.831,.03):
            m.rod('Timber',(.019,y,.105),(.019,y,2.912),.067,8)
            m.rod('Cord',(.019,y,1.278),(.019,y,1.398),.074,9)
        for y in arc(-2.751,-.17,14):
            m.rod('Bamboo',(0,y,1.332),(.008,y,2.774),.031,7)
        for z in (1.343,2.018,2.734):
            m.rod('Oak',(.015,-2.926,z),(.015,.147,z),.044,7)
    m.box('Timber',(.128,1.684,2.641),(.196,3.272,.131))
    for y in (.326,1.472,2.977):
        m.post('Bamboo',.14,y,.11,2.53,.043,8)
    for i in range(14):
        y=.288+i*.192
        z=2.573-m.rng.uniform(.017,.177)
        m.rod('Cord',(.172,y,z),(.13,y,2.679),.012,4)
        u=m.rng.uniform
        # Plaited garlic and clusters of bright dried jujubes.
        key='Russet' if i in (1,2,5,6,11) else m.rng.choice(['Cream','SnowInSummer','Straw'])
        start=u(0,tau)
        for j in range(m.rng.randint(5,10)):
            d=X*cos(start+j*2.41)+Y*sin(start+j*2.41)
            q=V((.168+.006*j,y,z-.055*j))
            m.rod('Cord',q,q+X*.006-Z*.061,.008,5)
            a=q+d*.037-Z*.058
            size=u(.028,.039)
            m.rod('Straw',q,a,.006,6,.018)
            if key=='Russet':
                m.melon(key,a,size,.037,.047,9,5)
            else:
                m.melon(key,a,size,.036,.031,9,5)
                m.rod('Ochre',a-Z*.024,a+d*.012-Z*.041,.009,5,.002)
        if i%3==1:
            m.rod('Cord',(.151,y,2.678),(.15,y,2.715),.018,6,.009)
    for j in range(3 if n==0 else 5):
        y=-2.863+j*1.32
        p=V((.286,y,.063))
        block(m,'Gritstone',(.279,y,.067),.501,.531,.088,.016)
        m.lathe('Cinnabar' if j%5==2 else 'Tea',p,[(0,.24),(.04,.241),(.136,.273),(.42,.298),(.536,.223),(.56,.14),(.588,.163),(.637,.147),(.61,.113),(.526,.114)],17)
        m.ring('Cord',p+Z*.564,.157,.016,16)
    return m

def author():
    for j in range(2):
        yield wall(j)
        yield front(j)
        yield farm(j)
    yield wall(2)
