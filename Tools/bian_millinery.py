"""Fitted headpieces in metres, relative to Head at the Tripo bind frame.
A measured radial section supplies the inner seam, including asymmetric knots.
None of the original rig or pose transforms are changed.
"""
from bian_mesh import *
import millinery_plan as source
import os
sections=json.loads((ROOT/'Design/fillets.json').read_text())
DYE=('Indigo','Jade','Russet','Ochre','Ink','Cinnabar','Cream','Verdure','DyedHide','RedHide')
TRIM=('Cream','Burnished','Cloud','DeepCeladon','Loquat')
BLOOM=('Lotus','Cinnabar','Cream','Loquat','Peach','RedHide')
def ray(a):return X*cos(a)+Y*sin(a)
def side(a):return Y*cos(a)-X*sin(a)
def radial(chart,a,z):
    f=max(0,min(49.999,z*200))
    r=a*48/tau
    n=int(f);u=f-n
    i=int(r//1)%48;j=(i+1)%48
    v=r-r//1
    return (chart[n][i]*(1-v)+chart[n][j]*v)*(1.-u)+(chart[n+1][i]*(1-v)+chart[n+1][j]*v)*u
def point(d,a,z,gap=0,tight=False):
    k='tight' if tight else 'envelope'
    return V(d['centre'])+ray(a)*(radial(d[k],a,z)+gap)+Z*z
def thread(m,key,p,axis,r,tip=None):
    p=V(p);normal=V(axis).normalized()
    m.rod(key,p-normal*.006,p+normal*.009,r,7,tip)
def wrap(m,d,e):
    rng=m.rng
    order=e['order']
    wide=e['family']=='Kerchief'
    shade=DYE[(order*3+int(e['id'][1:]))%len(DYE)]
    edge=TRIM[order%len(TRIM)]
    knots=1 if order%2 else -1
    tilt=rng.uniform(.003,.009)*knots
    z0=rng.uniform(.024,.033) if wide else rng.uniform(.037,.048)
    height=rng.uniform(.033,.046) if wide else rng.uniform(.014,.021)
    fall=rng.uniform(.006,.015)
    fold=rng.uniform(.0014,.0026)
    phase=rng.uniform(0,1)
    def loc(a,t,pad=0.):
        z=z0+height*t+tilt*cos(a)+fall*sin(a)+.0016*sin(a*3+phase*5)*sin(t*pi)
        gap=pad+.0056+fold*sin(t*tau*1.6+a*2+phase)+.0011*sin(3*a-t*pi)
        return point(d,a,z,gap)
    angles=[i*tau/48 for i in range(49)]
    # Roll the margins towards the head. The space under a rolled seam
    # should show a cloth edge even when the wearer bows.
    bands=[(-.016,-.009),(0,-.002),(.046,0.),(.264,.001),(.49,.002),(.58,.0008),(.63,-.001),(.81,.001),(.964,0),(1,-.002),(1.003,-.008)]
    m.part='Folded linen'
    m.patch(shade,[[loc(a,t,u) for a in angles] for t,u in bands],True)
    for t in ((.136,.185) if order%3==0 else (.173,)):
        m.pipe(edge,[loc(a,t,.001) for a in angles[:-1]],.00095,4,Z,True)
    if order%4==1:
        m.pipe(edge,[loc(a,.765,.0017) for a in angles[:-1]],.0014,4,Z,True)
    # Tie to one side of the nape. Pinch into two short overlapping tails.
    m.part='Knotted ends'
    a=-pi*.5+knots*(.62+.26*phase)
    tie=loc(a,.52,.006)
    m.melon(shade,tie,.019,.014,.012 if wide else .009,9,6)
    for j,s in enumerate((-1,1)):
        drop=rng.uniform(.036,.074)*(1 if wide else .74)
        def end(t,u):
            return (tie+ray(a)*(.005+.009*sin(t*pi)+t*.007+u*u*.004)+side(a)*(.022*s*t+u*(.006+.01*t))+
                    Z*(.002-t*drop+.007*s*u*t*t+.003*sin(t*tau+u)))
        m.patch(shade,[[end(t,u) for u in arc(-1,1,5)] for t in arc(0,1,7)],True)
        if wide:m.pipe(edge,[end(.88,u) for u in arc(-1,1,6)],.001,4)
    if not wide:
        face=pi*.5+knots*.17
        mid=loc(face,.522,.003)
        m.melon('Burnished',mid,.010,.006,.0096,10,6)
        m.melon('DeepCeladon',mid+ray(face)*.004,.006,.004,.006,8,5)
    return dict(dye=shade,thread=edge)
def sedge(m,d,e):
    # Ribs, braided double lip, breast cord and a bound crown. Reference
    # the tallest knot and the widest circumference independently.
    top=d['crown']
    rng=m.rng
    c=V(d['centre'])
    kind=e['order']%3
    peak=top+rng.uniform(.025,.038)
    r=rng.uniform(.247,.302) if kind==0 else rng.uniform(.206,.268)
    inner=max(.119,max(max(row) for row in d['envelope'][9:])+.009)
    h=rng.uniform(.055,.068) if kind<2 else rng.uniform(.061,.079)
    finish=('Sedge','Bamboo','Straw')[kind]
    lining=('Cord','Charred','ReedOil')[kind]
    rim=DYE[(e['order']+3)%len(DYE)]
    # A cap directly over the head supports the cone even for large hair buns.
    steps=48
    aa=[tau*i/steps for i in range(steps+1)]
    def pt(a,t,rise=0):
        if t<.34:
            z=peak-.053*(t/.34)**1.38
            rad=.016+(inner-.019)*(t/.34)**.82
        else:
            u=(t-.34)/.66
            z=(peak-.053)*(1-u)+h*u-r*.089*sin(pi*u)
            rad=inner-.003+(r-inner+.003)*u
        return c+Z*(z+.007*sin(a+.41)*t+.001*cos(13*a)*t+rise)+ray(a)*rad
    m.part='Rush crown'
    m.patch(finish,[[pt(a,t) for a in aa] for t in (0,.09,.192,.3,.34,.43,.52,.65,.82,.95,1.)],True,True)
    m.patch(lining,[[pt(a,t,-.004) for a in aa] for t in (0,.1,.21,.34,.52,.65,.86,1.)],True)
    for z,k in [(0,lining),(-.004,finish)]:
        m.pipe(k,[pt(a,1,z) for a in aa[:-1]],.0032,5,Z,True)
    m.part='Tied ribs'
    for a in aa[:-1:2]:
        m.pipe(lining,[pt(a,t,-.004) for t in (.281,.34,.5,.68,.86,1)],.002,4)
    # Narrow rush splints turn slightly in the weave.
    for j in range(48):
        angle=tau*j/48
        t=rng.uniform(.909,.991)
        m.pipe(lining if j%4 else 'Bamboo',[pt(angle+.022*(1.-u),u,.0005) for u in (.161,.305,.34,.51,.69,.84,t)],.00115,3)
    for j in range(7):
        t=.192+.108*j
        m.pipe(finish if j%3 else lining,[pt(a,t,.0007) for a in aa[:-1]],.00092,4,Z,True)
    for t in (.898,.926,.372):
        m.pipe(lining if t!=.926 else rim,[pt(a,t,.0017) for a in aa[:-1]],.0017,4,Z,True)
    m.lathe(rim,c,[(peak-.016,.054),(peak+.003,.031),(peak+.012,.014),(peak+.014,.009)],16)
    m.ring('Cord',c+Z*(peak-.006),.043,.0035,16)
    m.part='Inner band'
    m.patch(lining,[[point(d,a,z,.007+t) for a in aa] for z,t in [(.05,-.011),(.05,.001),(.07,.002),(.083,.001)]],True)
    for i in range(8):
        a=tau*i/8
        m.rod(lining,point(d,a,.066,.007),pt(a,.393,-.005),.005,5)
    for a in (0,pi):
        p=point(d,a,.052,.007)
        b=pt(a,.63,-.003)
        m.cord(lining,p,b,.016,.002,6)
    return dict(dye=finish,thread=rim)

def flower(m,base,facing,length,main,edge,tier=2):
    # The first whorl opens flat. The inner petals turn toward the centre.
    rng=m.rng
    f=facing.normalized();a=Z.cross(f).normalized();b=f.cross(a).normalized()
    for w in range(tier+1):
        count=(8,7,6,6)[w]
        for i in range(count):
            turn=(i+.312*w)*tau/count+rng.uniform(-.08,.08)
            out=a*cos(turn)+b*sin(turn);across=f.cross(out)
            d=length*(1.-w*.161)*rng.uniform(.896,1.063)
            def blade(t,u):
                radius=(.117+t*(1.-.19*w)-.137*u*u*t*t)*d
                wid=(.111+.481*sin(t*pi*.638))*d
                ht=(.073*w+(.153+.426*w)*t+.22*t*u*u+.071*sin(7*u+turn)*t*t)*d
                return base+out*radius+across*wid*u+f*ht
            m.patch(main if w<2 else edge,[[blade(t,u) for u in (-1,-.55,0.,.55,1.)] for t in (0,.421,.81,1.)],True,True)
    core=base+f*(length*(.462+.216*tier))
    m.melon('Burnished',core,length*.198,length*.198,length*.198,7,4)
    for j in range(6):
        p=core+(a*cos(tau*j/6)+b*sin(tau*j/6))*.206*length
        m.melon('Cream',p,.0032,.0032,.0032,6,3)
def ornament(m,d,e):
    order=e['order']
    rng=m.rng
    alt=-1 if (order//3)%2 else 1
    angle=pi*.5-alt*rng.uniform(.836,1.484)
    scale=rng.uniform(.848,1.24)
    kind=e['family']=='Goldpin'
    baseH=rng.uniform(.063,.085) if kind else rng.uniform(.037,.069)
    anchor=point(d,angle,baseH,-.01,True)
    direction=(ray(angle)+Z*.51).normalized()
    centre=point(d,angle,baseH,.012,False)+Z*.006
    stem='Burnished' if kind else 'Bamboo'
    m.part='Carved stem'
    m.rod(stem,anchor-ray(angle)*.037,centre,.0037,8,.0044)
    dye=BLOOM[(order+int(e['id'][1:]))%len(BLOOM)]
    metal='Brass' if order%2 else 'Burnished'
    if kind:
        # Tapered hairpin, split prongs, nested gold wire and droplets.
        m.part='Kingfisher pins'
        a=side(angle)
        for t in (-1,1):
            end=centre+Z*.035*scale+t*a*.036*scale+direction*.021
            m.rod(metal,anchor-ray(angle)*.053,end,.0026,7,.004)
            for q in (1,.71):
                arcpts=[centre+(Z*.036*scale+t*a*.035*scale)*u+direction*.007+
                       (Z*.009-a*.021*t)*sin(pi*u)*q for u in arc(0,1,9)]
                m.pipe(metal,arcpts,.0015,5)
            m.melon('DeepCeladon',end,.006,.005,.006,8,5)
        flower(m,centre+direction*.008,direction,.024*scale,'DeepCeladon' if order%3 else dye,metal,1)
        lower=centre+direction*.023
        m.cord(metal,centre,lower,.006,.0013,5)
        for i in range(2+order%3):
            off=(i-1)*.009
            a0=lower+a*off
            p=a0-Z*(.037+.011*cos(i*1.83)+.013*scale)
            m.pipe(metal,[lower,a0-Z*.004,p],.001,4)
            m.melon('Porcelain',p,.004,.004,.0071,7,5)
            m.melon(metal,p+Z*.009,.003,.003,.003,6,4)
    else:
        m.part='Flower and leaves'
        facing=(direction+.29*Y).normalized()
        for j in (-1,1):
            across=side(angle)
            end=centre+across*j*.057*scale+Z*rng.uniform(.016,.054)
            outer=Z*.015-j*across*.009
            m.patch('Verdure',[[centre.lerp(end,t)+outer*u*(.066+sin(pi*t))+.004*direction*sin(pi*t)
                   for u in (-1.,0.,1.)] for t in (0.,.246,.51,.714,1.)],True)
            m.rod('Bamboo',centre,end,.0015,5,.0004)
        flower(m,centre,facing,.039*scale,dye,('Peach','Lotus','Cream','Loquat')[order%4],1+order%2)
        if order%3==2:
            at=centre+side(angle)*.039*alt+Z*.033
            m.rod(stem,centre,at,.002)
            flower(m,at,facing,.022,'Cream',dye,1)
    return dict(dye=dye,thread=metal)
def wings(m,d,e):
    colours=wrap(m,d,e)
    c=V(d['centre'])
    a=e['order'];high=d['crown']+.019
    # A soft black cap with paired folds tucked into its back seam.
    aa=[tau*i/48 for i in range(49)]
    m.part='Folded cap'
    def tip(angle,t):
        radius=max(radial(d['envelope'],angle,.055),.11)+.011
        z=.035+(high-.038-.005*cos(angle*2.+.6))*t+.0037*sin(t*13+angle)
        # Fold inward above the hairline, reserve space behind the cap.
        slope=.012*max(0.,-sin(angle))
        r=radius*(.896+.113*sin(t*pi*1.57)-.179*t*t)+.005*sin(4.*angle+t)*t+slope*t
        r=max(radial(d['envelope'],angle,z)+.009+max(0.,sin(angle)*t*.012),r)
        return c+ray(angle)*r+Z*z-Y*t*.011
    def layer(t):
        return [tip(k,t) for k in aa]
    m.patch('Ink',[layer(t) for t in (0,.13,.225,.32,.56,.73,.84,.92,1.)],True)
    m.patch('Ink',[layer(1),[c+(p-c)*.61+Z*(.387*high) for p in layer(1)],
             [c+Z*high+ray(k)*.001 for k in aa]],True)
    m.melon('Ink',c+Z*high,.009,.009,.007)
    for t in (.019,.186):
        m.pipe('Cord',[tip(k,t)+ray(k)*.001 for k in aa[:-1]],.0026,5,Z,True)
    m.patch(colours['dye'],[[tip(k,t)+ray(k)*.0022 for k in aa] for t in (.028,.096,.144)],True)
    for j in range(5):
        angle=pi/2+tau*j/5
        m.pipe('Ink',[tip(angle-.176*t,t)+ray(angle)*.001 for t in arc(.31,.916,9)],.0034,5)
    for s in (-1,1):
        def fold(u,v):
            return c+X*(s*(.013+u*.059)+.014*v)+Y*(.058*v-.047*u-.026)+Z*(high-.017+.027*sin(pi*u)+.01*cos(pi*v))
        m.patch('Ink',[[fold(u,v) for v in arc(-1,1,6)] for u in arc(0,1,8)],True)
        m.pipe('Cord',[fold(u,1.) for u in arc(0,1,8)],.0024,4)
    m.part='Tied wings'
    length=(.175+a*.0054) if a in (2,3,6) else (.075+a*.004)
    for s in (-1,1):
        def tie(t,w):
            return c+(s*X)*(.038+t*length)+Y*(-.072-.064*t+.013*w*w)+Z*(high-.088+.016*sin(t*pi)+w*.019*(1.2-t*.56)-(.026 if a in (2,3,6) else .078)*t)
        u=[tie(t,1.) for t in arc(0,1,9)]
        m.patch('Ink',[[tie(t,w) for w in (-1.,-.56,0.,.56,1.)] for t in arc(0,1,9)],True,s<0)
        m.pipe('Cord',u,.0021,5)
        m.pipe('Ink',[tie(t,-.9) for t in arc(0,1,8)],.003,5)
    return colours
def author():
    allparts=[]
    orders=source.roster()
    focus=set(map(int,os.environ.get('BIAN_SAMPLE','').split()))
    for k,e in orders.items():
        if focus and k not in focus:continue
        m=Kit(e['mesh']);d=sections[e['skin']]
        make={'Kerchief':wrap,'Rind':wrap,'Blossom':ornament,'Goldpin':ornament,'Sedge':sedge,'Twinwing':wings}[e['family']]
        e.update(make(m,d,e))
        allparts.append(m)
    if not focus:
        records=[dict(id=e['id'],model=e['skin'],piece=e['mesh']) for e in orders.values()]
        (ROOT/'Design/millinery.json').write_text(json.dumps(list(orders.values()),indent=1),encoding='utf-8')
        (ROOT/'Content/River/Data/Millinery.json').write_text(json.dumps(dict(pieces=records),separators=(',',':')),encoding='utf-8')
    return allparts
