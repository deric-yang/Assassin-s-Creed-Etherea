"""The shared meal, changing room and the things a mendicant takes on foot.
All the broad pieces use the same plan as the capsule and route checks.
"""
from bian_fixtures import *

def wrapped(m,p,u,width,near,far,base,trim,repairs=False):
    # One continuous surface that changes tangent around the top of the
    # pole. Flatten the pleats on contact. Edging and darns are inlaid.
    a=Z.cross(u)
    def point(s,t):
        sign=1 if t>=0 else -1
        bend=min(1.,abs(t)*10.)
        v=max(.0,(abs(t)-.1)/.9)
        reach=near if sign>0 else far
        ridges=.037*cos(8.*pi*s-.81*v)+.017*sin(19.*pi*s+.231*v)+.011*sin(27.*pi*s+1.28*v)
        flap=sin(v*pi*.5)*(.017+.073*s*s)+sin(pi*v)**2*.039
        dx=width*(s-.5)*(1.-.081*v)+.024*sin(v*3.73)*s
        dy=sign*(.051*sin(bend*pi*.5)+flap+ridges*(v**.554))
        dz=.051*cos(bend*pi*.5)-v*reach+v*(.016*sin(s*24.)+.028*cos(s*4.11))
        return p+u*dx+a*dy+Z*dz
    n=46 if repairs else 28
    ticks=[-.1-i*.9/21 for i in range(21,0,-1)]+[k/70 for k in range(-7,7)]+[.1+i*.9/21 for i in range(22)]
    grid=[m.ids([point(i/n,t) for i in range(n+1)]) for t in ticks]
    # Plain-weave borders. Salvaged brown and faded red squares are
    # stitched *into* the long red garment, with two turned hems.
    for j,(r,s) in enumerate(each(grid)):
        for i in range(n):
            c=base
            if not i or i+1==n or j==0 or j+2==len(grid):c=trim
            elif repairs and abs(ticks[j])>.116:
                g=(i-1)//9
                f=(j+(g%2)*4)%13
                if i%9==0 or f in (1,11):c='OldLacquer'
                elif (g,f//5) in ((1,0),(4,1)):c='Sealed'
                elif (g,f//4) in ((0,2),(3,1)):c='Russet'
            m.face(c,[r[i],r[i+1],s[i+1],s[i]],
                [(i/n,-ticks[j]),((i+1)/n,-ticks[j]),((i+1)/n,-ticks[j+1]),(i/n,-ticks[j+1])],True)
    for side in (-1,1):
        for t in (.946,.973):
            m.pipe('Bamboo',[point(i/n,t*side)+a*side*.005 for i in range(n+1)],.004,4,Z)
        for end in (.044,.959):
            m.pipe('Bark',[point(end,side*v)+a*side*.005 for v in arc(.105,.996,20)],.005,4,u)

def tub(m,o,diameter,high,water):
    r=diameter/2
    m.lathe('Bamboo',o,[(0.,r*.82),(.074*high,r*.87),(.985*high,r),(high,r*.91),
                         (.127*high,r*.773),(.126*high,r*.011)],21)
    for i in range(21):
        v=ray(i*tau/21)
        m.rod('Bark',o+v*r*.871+Z*high*.073,o+v*r+Z*high*.985,.0033,5)
    for q in [.114,.261,.826]:
        m.ring('Iron',o+Z*high*q,r*(.859+.14*q),.0121,27,Z)
    if water:
        m.melon('Glaze',o+Z*high*.657,r*.874,r*.874,.007,32,4)
        for k in range(2):
            m.ring('Celadon',o+Z*(high*.657+.007)-X*r*.182+Y*r*.317,r*(.163+.074*k),.0022,27)
        # A cedar dipper, floating by the handle and resting on the lip.
        b=o+Z*high*.557-X*r*.277-Y*r*.277
        m.lathe('Timber',b,[(.0,.064),(.113,.104),(.114,.09),(.011,.06)],15)
        m.rod('Oak',b+Z*.061+X*.068,b+Z*.196+X*.538,.024,8,.014)
    else:
        for side in (-1,1):
            m.box('Oak',o+X*side*r*.938+Z*high*.918,(.027,.072,high*.624))
        m.rod('Timber',o-X*1.13*r+Z*high*1.161,o+X*1.13*r+Z*high*1.161,.024)
        m.rod('Hemp',o+Z*.084+Y*.021,o+Z*high*.684+Y*.021,r*.652,20,r*.736)
        for i in range(3):
            m.melon(('Hemp','Woad','Hemp')[i],o+Z*high*(.67+.124*i)+ray(2.1*i)*r*.371,.133,.113,.107,12,5)

def leaf_carving(m,i,q,u,n,w,h):
    # Five blossoms on the table side of the lattice. Only the central
    # disc is solid wood. Trace the herb drawers on the opposite wall.
    for t in (-1,1):
        a=q+Z*t*.528
        m.rod('OldLacquer',a-n*.031,a+n*.013,.154,24)
        m.ring('Burnished',a+n*.016,.138,.011,26,n)
        glyph(m,'陈白甘薄当'[i] if t>0 else '皮芷草荷归'[i],a+n*.023,u,Z,.176,'Cloud')
        for s in (-1,1):
            b=a+u*s*.233
            for d in (-1,1):
                y=b+Z*d*.171
                m.beam('Ochre',y,y-u*s*.084,.022)
                m.beam('Ochre',y,y-Z*d*.063,.022)
    m.rod('Woad',q-n*.036,q+n*.02,.201,27)
    m.ring('Burnished',q+n*.02,.206,.018,29,n)
    m.ring('Brass',q+n*.024,.184,.004,28,n)
    m.ring('Brass',q+n*.014,.252,.009,26,n)
    m.melon('Loquat',q+n*.043,.034,.034,.034,13,6)
    number=(5,6,8,7,9)[i]
    for j in range(number):
        a=tau*j/number+pi*.5
        axis=u*cos(a)+Z*sin(a)
        across=Z*cos(a)-u*sin(a)
        for s in (-1.,1.):
            o=q+n*.039+axis*.024
            p=[o+axis*.151*t+across*s*.044*max(0.,sin(t*pi))**.871 for t in arc(0.,1.,8)]
            m.pipe('Hemp',p,.009,5,n)
        m.pipe('Brass',[q+axis*t+n*.047 for t in (.061,.09,.104)],.008,5,n)

def mended(m):
    # Facing the table, the long painting is on the west. From the bed,
    # the writing on its back is read from right to left.
    fold(m,'Washing','WashingDay',positive=True,verse=['同担云水','手里残针','衣上明月','夜听砧声','春深雨后','溪头晒衲'])
    fold(m,'Patch',n=5,dye='Hemp',verse=['收衣','惜水','莫弃','勤补','共用'],medallion=leaf_carving)
    x,y,z,w,d,h=VOWS['Bundle']
    p=V((x,y,z+h))
    m.box('Elm',p-Z*h*.5,(w,d,h))
    m.box('OldLacquer',p-Z*.087,(w+.026,d+.019,.169))
    for t in (-1,1):
        q=p-Y*d*.5-Z*.184+X*t*w*.351
        m.box('Bark',q-Z*.182,(.083,.027,h-.016))
        m.box('Brass',q,(.183,.038,.148))
        m.ring('Burnished',q-Y*.048-Z*.036,.056,.01,16,Y)
    m.box('Brass',p-Y*.432-Z*.208,(.116,.036,.244))
    for j in (-1.,1.):
        q=p+X*j*.31+Z*.147
        m.rod('Hemp' if j<0 else 'Woad',q-Y*.311,q+Y*.301,.148,23)
        for k in (-1.,1.):m.ring('Cord',q+Y*k*.183,.148,.008,20,Y)
    x,y,z,w,d,h=VOWS['Rack']
    o=V((x,y,z+.036));p=V((x,y,z+h-.151))
    for s in (-1.,1.):
        a=o+X*s*1.093
        m.box('Timber',a+Z*.054,(.12,d-.01,.108))
        m.beam('Elm',a+Z*.079,a+Z*(h-.094),.083)
        for t in (-1,1):m.beam('Timber',a+Z*.093+Y*t*.281,a+Z*.393,.045)
        for k in range(4):m.ring('Hemp',p+X*s*(1.178+k*.012),.046,.007,10,X)
    m.rod('Bamboo',p-X*w*.5,p+X*w*.5,.045,14)
    m.rod('Timber',p-X*1.088-Z*.184+Y*.012,p+X*1.088-Z*.184+Y*.012,.027,12)
    wrapped(m,p-X*.452,-X,1.014,1.346,1.198,'Madder','Bark',True)
    wrapped(m,p+X*.356,-X,.502,.734,.582,'Cloud','Woad')
    wrapped(m,p+X*.821,-X,.302,1.183,.944,'Woad','Hemp')
    tub(m,o+X*.401,.621,.322,True)
    tub(m,o-X*.549,.473,.434,False)
    m.box('Bamboo',o+Z*.046-X*.021,(.194,.626,.089))
    for j in range(9):
        m.box('Oak',o+Z*.091-X*.021-Y*(.25-j*.06),(.18,.022,.016))

def bench(m,key):
    x,y,z,w,d,h=VOWS[key];o=V((x,y,z));q=o+Z*h
    m.part=key
    m.box('Oak',q-Z*.082,(w,d,.069))
    for s in (-1.,1.):
        m.box('Elm',q+Y*s*.179-Z*.136,(w-.072,.074,.113))
        m.box('Burnished',q+Y*s*.219-Z*.151,(w-.107,.013,.009))
        for k in [-2.478,-.823,.823,2.478]:
            leg=o+X*k+Y*s*.168
            m.beam('Timber',leg+Y*s*.024,leg+Z*(h-.113),.083)
            m.box('Brass',leg+Y*s*.022+Z*.056,(.092,.094,.033))
            m.box('Elm',leg+Z*.186,(.154,.081,.031))
    for i in range(3):
        mat(m,q+X*(i-1)*1.737-Z*.051,1.59,.428,'Woad' if i%2 else 'Bark')

def rice(m,p,r,half):
    cup(m,p,r,'Hare','Tea' if half else None)
    if half:
        for j in range(3):
            q=p+X*.042+Z*r*.767+ray(j*2.12)*.018
            m.melon('Cloud',q,.034,.028,.007,8,3)
        return
    u=m.rng.uniform
    # A broken surface with grains lying along its tangent. Each grain
    # is only the upper shell, in contact with the mound beneath.
    def surface(x,y):
        s=(x*x+y*y)**.5
        curl=.0056*cos(8.1*x+1.33*y)*sin(9.*y-1.7*x)+.0023*sin(31.*y+.2*x)*cos(16.*x)
        return p+X*r*x+Y*r*y+Z*(.857*r+.041*sqrt(max(.0,1.-s*s/.87))+curl)
    v0=m.ids([surface(.0,.0)])[0]
    prev=None
    for j in range(1,22):
        h=j*.0441
        loop=m.ids([surface(h*cos(t),h*sin(t))+Z*u(-.0017,.0017) for t in arc(.0,tau,56)[:-1]])
        for i in range(56):
            if prev is None:m.face('Cloud',[v0,loop[i-1],loop[i]],smooth=True)
            else:m.face('Cloud',[prev[i-1],loop[i-1],loop[i],prev[i]],smooth=True)
        prev=loop
    for i in range(1536):
        a=u(0,tau);t=.917*sqrt(u(0,1))
        x=t*cos(a);y=t*sin(a)
        c=surface(x,y)+Z*u(-.0004,.0016)
        d=ray(u(.0,tau));v=Z.cross(d)
        stem=d*u(.0032,.0056)
        stem.z=(surface(x+d.x*.024,y+d.y*.024).z-c.z)*.77
        b=v*u(.0015,.0023)
        q=m.ids([c-stem,c-stem*.49-b,c+stem*.49-b,c+stem,c+stem*.49+b,c-stem*.49+b,c+Z*.0022])
        tint='Cloud' if i%13 else 'Rag'
        for k in range(6):m.face(tint,[q[(k-1)%6],q[k],q[6]],smooth=True)

def pickle(m,p,j,fresh):
    saucer(m,p,.115)
    u=m.rng.uniform
    # Slices of pickled cucumber, julienne and two dark olives.
    for n in range(2 if not fresh else 6):
        o=p+X*((n-2.2)*.014)-Y*.034+Z*(.019+.006*n)
        m.lathe('Green',o,[(.0,.031),(.0067,.032),(.008,.03)],13)
        m.melon('Pear',o+Z*.008,.028,.028,.002,15,3)
        for k in range(3):
            c=o+Z*.01+ray(k*2.09+n*.338)*.012
            m.melon('Hemp',c,.002,.004,.0014,6,3)
    for i in range(5 if not fresh else 21):
        angle=u(-1.1,.729)+j*.88
        r=sqrt(u(0,1))
        q=p+Y*.028+ray(i*2.3)*r*.035+Z*(.018+u(.011,.033)*(1.-r*r))
        m.box('Cream' if i%3==0 else 'Ochre',q,(u(.032,.069),.009,.008),angle*57.296)
    for i in range(1 if not fresh else 2):
        m.melon('Hare',p+Y*(.028*i)+X*.064+Z*.03,.014,.021,.014,10,5)

def meal(m):
    for k in ['InnerSeat','OuterSeat']:bench(m,k)
    # All six have the same crockery turned towards them. At one
    # setting the rice and preserved greens are nearly gone.
    main=table(m,'Table','Elm',True)
    mat(m,main,5.934,.968,'OldLacquer','Hemp')
    o=main+Z*.04
    for j in range(6):
        side=1 if j<3 else -1
        u=-X*side
        p=o+X*(j%3-1)*1.738+Y*side*.233
        m.box('OldLacquer',p,(1.176,.429,.024))
        m.box('Timber',p+Z*.017,(1.122,.396,.012))
        for k in (-1,1):
            m.box('Brass',p+Y*k*.2+Z*.013,(1.131,.009,.014))
        p+=Z*.024
        if j in (0,2,3,4):rice(m,p-u*.071,.141,j==4)
        else:cup(m,p-u*.071,.141,'Hare',None)
        cup(m,p-u*.422-Y*side*.041,.082,'Glaze','Tea' if j!=5 else None)
        pickle(m,p+u*.236,j,j!=4)
        b=p+u*.454+Z*.018
        if j!=4:
            m.box('Celadon',b-Y*side*.097,(.094,.044,.032))
            for i in range(2):
                t=b+u*(i-.5)*.032
                m.rod('Bamboo',t+Y*side*.173-Z*.011,t-Y*side*.179+Z*.029,.0074,7,.004)
        else:
            for i in (-1,1):
                m.rod('Bamboo',b+u*.048+Y*side*.144*i,b-u*.194+Y*side*.071*i+Z*.055,.007,7,.004)
    for s in (-1.,1.):
        v=o+X*s*.864
        saucer(m,v,.217,'Glaze')
        for j in range(9):
            p=v+ray(j*2.43)*.049*sqrt(j)+Z*.054
            if s==1:
                m.melon('Cloud',p,.046,.038,.039,10,5)
                for i in (-1,1):m.melon('Cream',p+X*.026*i+Z*.022,.017,.037,.013,8,3)
            else:
                m.melon('Bark',p,.055,.047,.024,9,5)
                m.melon('Hemp',p+X*.006+Z*.024,.023,.009,.005,7,3)
                m.melon('Hemp',p-X*.006+Z*.024,.009,.024,.005,7,3)
    for s in (-1,1):
        p=o+X*s*2.649
        if s==1:
            m.lathe('OldLacquer',p,[(0.,.128),(.054,.168),(.233,.202),(.256,.194),(.268,.208),(.277,.168),(.093,.151)],18)
            m.melon('Tea',p+Z*.212,.18,.18,.012,24,5)
            m.rod('Bamboo',p+Z*.217,p+X*.371+Y*.176+Z*.408,.019,7,.012)
            m.ring('Burnished',p+Z*.067,.179,.008,21)
        else:
            m.lathe('Bamboo',p,[(0.,.196),(.037,.203),(.17,.204),(.176,.188),(.137,.18),(.134,.01)],24)
            for i in range(3):m.ring('Bark',p+Z*(.037+i*.055),.205,.009,26)
            for j in range(7):
                q=p+ray(j*2.392)*.06*sqrt(j)+Z*.176
                m.melon('Hemp' if j%3 else 'Cloud',q,.053,.046,.039,12,6)
                for a in (-1,0,1):m.melon('Cream',q+X*.019*a+Z*.032,.01,.018,.009,6,3)

def washday(m):
    mended(m)
    meal(m)
