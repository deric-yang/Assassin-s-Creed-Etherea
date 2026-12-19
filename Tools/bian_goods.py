"""Market furnishings, coloured cloth, ceramics, street lanterns and carriers' belongings."""
from bian_mesh import *
def lamp(m,x,y,z,k=1,dye='Amber',round=False,drop=.12):
    # Centre is the centre of the luminous body. Top suspension point lies at z+(.39+drop)*k.
    n=12 if round else 8
    if round:
        shape=[(-.328,.16),(-.26,.233),(-.13,.284),(.0,.302),(.13,.284),(.26,.233),(.328,.16)]
    else:shape=[(-.343,.173),(-.285,.227),(.285,.227),(.343,.173)]
    m.lathe(dye,(x,y,z),[(h*k,r*k) for h,r in shape],n,smooth=round)
    for e in (-1,1):
        m.post('Charred',x,y,z+(e*.36-.038)*k,.076*k,.187*k,n)
        m.post('Brass',x,y,z+(e*.314-.012)*k,.024*k,.203*k,n)
    for i in range(0,n,2):
        theta=tau*i/n
        m.pipe('Vermilion' if round else 'Oak',[(x+cos(theta)*(r+.007)*k,y+sin(theta)*(r+.007)*k,z+h*k) for h,r in shape],.011*k,4)
    m.post('Timber',x,y,z+.38*k,drop*k,.014*k,5)
    m.post('Brass',x,y,z-.477*k,.085*k,.043*k,7)
    m.post('Cinnabar',x,y,z-.672*k,.195*k,.056*k,9,.018*k)
def oil(m,x,y,z,k=1):
    m.lathe('Tea',(x,y,z),[(0,.072*k),(.061*k,.13*k),(.08*k,.136*k)],10)
    m.lathe('Wick',(x,y,z+.08*k),[(0,.025*k),(.05*k,.044*k),(.162*k,.006*k)],8)
def pitcher(m,x,y,z,k=1,key='Celadon',style=0):
    profiles=[
        [(.001,.091),(.011,.096),(.022,.094),(.035,.119),(.064,.136),(.107,.151),(.151,.16),
         (.186,.161),(.212,.157),(.236,.15),(.257,.135),(.275,.118),(.292,.09),(.307,.067),
         (.321,.059),(.352,.055),(.384,.059),(.395,.066),(.399,.074),(.407,.077),(.413,.074),(.414,.064)],
        [(0,.075),(.024,.079),(.044,.112),(.111,.179),(.145,.2),(.171,.203),(.185,.209),(.192,.198),(.137,.167),(.06,.070)],
        [(0,.126),(.02,.131),(.033,.142),(.112,.172),(.184,.19),(.24,.194),(.291,.19),
         (.327,.179),(.351,.158),(.39,.13),(.429,.128),(.437,.135),(.447,.124)],
        [(0,.042),(.01,.041),(.019,.052),(.039,.067),(.059,.078),(.088,.086),(.111,.089),(.112,.081),(.068,.072)],
    ]
    n=22 if style in (0,2) else 16
    m.lathe(key,(x,y,z),[(t*k,r*k) for t,r in profiles[style]],n)
    if style==0 or style==2:
        top,r=profiles[style][-1]
        m.post('Ink',x,y,z+(top-.004)*k,.006*k,r*.82*k,n)
        if style==0:
            # Carved throwing rings and incised lotus petals under the glaze.
            for h,s in [(.031,.114),(.276,.119),(.284,.107),(.333,.059),(.385,.061)]:
                m.post(key,x,y,z+h*k,.005*k,(s+.001)*k,n,(s-.004)*k)
            if key=='Celadon' and k>=1.02:
                for i in range(14):
                    a=tau*i/14
                    pts=[]
                    for h,r,w in [(.051,.130,.025),(.101,.153,.147),(.141,.163,.162),(.177,.165,.098),(.19,.165,.003)]:
                        pts.append([(x+k*r*cos(a+v*w),y+k*r*sin(a+v*w),z+h*k) for v in (-1.,0.,1.)])
                    m.patch('Celadon',pts,True)
                for h,r in [(.248,.146),(.256,.139),(.313,.066)]:
                    m.post('Tea',x,y,z+h*k,.0027*k,r*k,n,(r-.002)*k)
        if style==2:
            m.lathe('Russet',(x,y,z+.42*k),[(0,.141*k),(.041*k,.124*k),(.06*k,.117*k)],9,smooth=False)
            m.post('Straw',x,y,z+.416*k,.027*k,.146*k,12)
    elif style==3:
        m.post('Tea',x,y,z+.083*k,.005*k,.076*k,16)
        m.post(key,x,y,z+.104*k,.0041*k,.091*k,16)
        m.post('Tea',x,y,z+.016*k,.004*k,.051*k,16)
def cask(m,x,y,z,k=1,key='Oak'):
    m.lathe(key,(x,y,z),[(0,.28*k),(.38*k,.345*k),(.78*k,.292*k)],14,smooth=False)
    for h,r in [(.075,.302),(.623,.326),(.753,.306)]:
        m.post('Iron',x,y,z+k*(h-.021),.042*k,r*k,14)
    for f in [-.12,0,.12]:
        m.box('Timber',(x+f*k,y,z+.79*k),(.11*k,(.55-abs(f))*k,.024*k))
def weave(m,x,y,z,k=.8,handle=True):
    m.lathe('Straw',(x,y,z),[(0,.22*k),(.093*k,.249*k),(.45*k,.29*k),(.45*k,.264*k),(.095*k,.227*k)],12)
    for h in [.067,.227,.39,.44]:m.post('Bamboo',x,y,z+h*k,.014*k,(.243+h*.132)*k,12)
    for i in range(8):
        d=V((cos(i*pi/4),sin(i*pi/4),0))*k
        m.rod('Bamboo',V((x,y,z))+.241*d,V((x,y,z+.46*k))+.296*d,.011*k,4)
    if handle:
        m.pipe('Oak',[(x+.296*k*cos(t),y,z+(.42+.41*sin(t))*k) for t in arc(0,pi,11)],.022*k,6)
def bundle(m,x,y,z,k=1,key='Straw'):
    m.lathe(key,(x,y,z),[(0,.161*k),(.09*k,.257*k),(.31*k,.274*k),(.474*k,.231*k),(.564*k,.056*k),(.64*k,.109*k)],10,.94)
    m.post('Timber',x,y,z+.542*k,.049*k,.081*k,9)
    for i in range(3):m.ring('Bamboo',(x,y,z+(.519+i*.017)*k),(.097-.014*i)*k,.012*k,11)
    for a in arc(0,pi,4)[:-1]:
        for s in [-1,1]:
            t=a+(0 if s==-1 else pi);d=V((cos(t),sin(t),0))
            m.pipe('Straw',[V((x,y,z+h*k))+d*(r*k) for h,r in [(.104,.261),(.306,.276),(.463,.242),(.522,.126),(.547,.082)]],.008*k,4)
def crate(m,x,y,z,l=1,w=1,h=1,key='Oak'):
    m.box('Timber',(x,y,z+h*.5),(l-.064,w-.064,h-.042))
    for side in [-1,1]:
        for i in (-1,1):
            m.box(key,(x+side*(l*.5-.036),y+i*(w*.5-.036),z+h*.5),(.075,.075,h))
        for b in [.076,h-.076]:
            m.box(key,(x+side*(l*.5-.018),y,z+b),(.062,w,.092))
            m.box(key,(x,y+side*(w*.5-.018),z+b),(l,.062,.092))
        m.beam(key,(x+side*l*.5,y-w*.41,z+.1),(x+side*l*.5,y+w*.41,z+h-.1),.071,.071)
        m.beam(key,(x-l*.41,y+side*w*.5,z+.1),(x+l*.41,y+side*w*.5,z+h-.1),.071,.071)
    for q in [-1,1]:
        m.box('Straw',(x+q*.24*l,y,z+h-.014),(.023,w,.022))
def fruit(m,x,y,z,key='Pear',k=1):
    m.lathe('Bamboo',(x,y,z),[(0,.217*k),(.11*k,.28*k),(.127*k,.287*k)],12)
    m.post('Oak',x,y,z+.083*k,.018*k,.285*k,12)
    for j,(r,h,n) in enumerate([(.193,.15,9),(.094,.219,5),(.01,.265,1)]):
        for i in range(n):
            a=tau*i/n+j*.61
            f=V((x,y,z))+k*V((r*cos(a),r*sin(a),h+m.rng.uniform(-.019,.019)))
            m.melon(key,f,.069*k,.067*k,(.083 if key=='Pear' else .059)*k,7,4)
            if i%2 or key=='Pear':
                v=f+V((.022,.011,.101 if key=='Pear' else .078))*k
                m.rod('Timber',f,v,.005*k,4)
                t=V((cos(a+j),sin(a+j),-.22));s=V((-t.y,t.x,0))
                m.face('Green',m.ids([v,v+t*.042-s*.023,v+t*.107,v+t*.063+s*.019]))
def parasol(m,x,y,z,r=.83,key='Russet',handle=True):
    n=16
    # Fold lines alternate gentle paper troughs and fine bamboo ribs.
    def at(t,a,v=0):
        return V((x+cos(a)*r*t,y+sin(a)*r*t,z-r*(.215*t+.217*t*t+v)))
    for i in range(n):
        a=i*tau/n;b=(i+1)*tau/n
        cloth=[[at(t,a),at(t,(a+b)*.5,.034*t),at(t,b)] for t in [.018,.36,.7,1]]
        m.patch(key,cloth,False,True)
        m.pipe('Bamboo',[p[0]-Z*.008 for p in cloth],.009,4)
        m.pipe('Cream',cloth[-1],.009,4)
        m.rod('Bamboo',(x,y,z-.48*r),at(.57,a),.009,4)
    m.post('Timber',x,y,z-1.39*r,r*1.46,.021,9)
    m.post('Brass',x,y,z+.018,.052,.055,9,.03)
    if handle:m.post('Timber',x,y,z-1.48*r,.217*r,.032,8)
def signet(m,x,y,z,r,kind,turn=False):
    # Nonverbal trade mark on circular signs. No lettering from commercial games.
    axis=Y if turn else X
    face=X if turn else Y
    c=V((x,y,z))
    m.rod('Timber',c-.042*axis,c+.042*axis,r,16)
    for s in [-1,1]:
        p=c+s*.044*axis
        m.ring('Brass',p,r*.88,r*.036,16,axis)
        def q(a,b):return p+face*(a*r)+Z*b*r
        n=kind%4+3
        for j in range(n):
            a=j*tau/n
            m.rod('Cream',q(.21*cos(a),.21*sin(a)),q(.64*cos(a+.28),.64*sin(a+.28)),r*.084,5,r*.038)
        m.rod('Brass',p,p+.018*s*axis,r*.13,7)
def streetlight():
    m=Kit('Beacon')
    m.lathe('Stone',(0,0,0),[(0,.279),(.123,.271),(.19,.223),(.36,.202),(.417,.182)],8,smooth=False)
    m.post('Timber',0,0,.31,4.55,.101,10,.075)
    for h in [.36,.52,3.14,3.53,4.68]:
        m.post('Brass',0,0,h,.055,.111,10)
    m.box('Oak',(.323,0,4.64),(1.34,.116,.135))
    m.beam('Timber',(0,0,4.08),(.545,0,4.63),.085)
    lamp(m,.817,0,3.878,1.19,'Amber',True,.205)
    m.lathe('Brass',(0,0,4.835),[(0,.102),(.13,.087),(.24,.008)],10)
    return m
def riverlight():
    m=Kit('RiverLamp')
    m.lathe('Oak',(0,0,0),[(-.067,.18),(.052,.234),(.079,.218)],10)
    m.lathe('Amber',(0,0,.059),[(0,.13),(.212,.17),(.29,.123)],6,smooth=False)
    for i in range(6):
        o=V((cos(i*tau/6),sin(i*tau/6),0))
        m.rod('Oak',.145*o+Z*.042,.137*o+Z*.36,.011,5)
        m.melon('Cinnabar',.181*o+Z*.085,.058,.058,.086,7)
    m.post('Vermilion',0,0,.35,.023,.148,6)
    oil(m,0,0,.369,.53)
    return m
def author():
    yield streetlight()
    yield riverlight()
    m=Kit('Hat')
    m.lathe('Straw',(0,0,0),[(-.052,.378),(-.022,.397),(.148,.088),(.174,.039)],19)
    m.ring('Oak',(0,0,-.025),.39,.015,19)
    m.post('Cinnabar',0,0,.116,.033,.146,16,.093)
    for t in arc(0,tau,15)[:-1]:
        m.rod('Bamboo',(0,0,.184),(.395*cos(t),.395*sin(t),-.022),.006,4)
    yield m
    m=Kit('Umbrella');parasol(m,0,0,1.12,.806,'Ochre')
    yield m
    m=Kit('Bundle');bundle(m,0,0,-.04,.88)
    yield m
    m=Kit('Basket');weave(m,0,0,-.59,.71)
    for i in range(7):
        a=i*tau/7
        m.melon('Pear',(.13*cos(a),.13*sin(a),-.32),.058,.061,.069,7)
    yield m
    m=Kit('Lantern');lamp(m,0,0,-.384,.627,'Lamp',False,.235)
    # Arched handle reaches the grip, including the offset from wrist to palm.
    m.pipe('Cord',[V((.094*cos(t),.035,-.16+.173*sin(t))) for t in arc(0,pi,13)],.012,6)
    m.rod('Oak',(-.073,.03,-.003),(.073,.03,-.003),.016,6)
    yield m
    m=Kit('Store')
    crate(m,-.33,-.065,0,1,1.3,1.02)
    cask(m,.522,-.527,0)
    cask(m,.409,.364,0,.85)
    bundle(m,-.308,.077,1.02,1.23)
    yield m
    m=Kit('Jars')
    for x,y,t in [(.2,.2,1.51),(-.321,-.34,1.41),(-.33,.37,1.07),(.28,-.45,1.09)]:
        pitcher(m,x,y,0,t,'Tea' if x<0 else 'Glaze',2)
    yield m
    m=Kit('Bales')
    for x,y,z,f in [(-.22,-.361,0,1.3),(.39,.00,0,1.13),(-.27,.364,0,1.28),(-.16,.01,.626,1.08)]:
        bundle(m,x,y,z,f)
    yield m
    m=Kit('Cargo')
    crate(m,0,0,0,1.7,1.48,.99)
    yield m
    m=Kit('TeaTable')
    m.post('Timber',0,0,.06,.66,.18,8)
    m.post('Oak',0,0,.675,.069,.634,14)
    m.post('Timber',0,0,0,.087,.474,12)
    pitcher(m,0,0,.75,.9,'Celadon')
    for t in [0,pi*.66,pi*1.33]:
        pitcher(m,.36*cos(t),.36*sin(t),.75,.76,'Cloud',3)
        m.post('Oak',.92*cos(t),.92*sin(t),0,.344,.119,8)
        m.post('Timber',.92*cos(t),.92*sin(t),.332,.066,.236,9)
    yield m
