"""Geometric repairs to the wet tile run. A hole is absent from *both*
the contact mesh and the two skins. No decal or trigger swaps the player.
"""
from bian_mesh import *
from bian_goods import crate,cask,pitcher,lamp,bundle
from bian_roofs import half_rounds, fascia, brackets
from bian_shops import lattice
from town import Layout
import trusses as tr
import roof_returns
import json
A,B=tr.A,tr.B
lo,hi,left,right=tr.CUT

def lin(a,b,n):
    return [a+(b-a)*i/n for i in range(n+1)]
def grid(h,hole):
    _,_,hip,joins=h
    steps=sorted(set(tr.RUNS+(.087,.222,.612,.939,hip)))
    x=set(s*A*(1-u) for u in steps for s in [-1,1])
    y=set(s*B*u for u in (0,.25,.52,.64,.73,.82,.91,1.) for s in [-1,1])
    if hip:
        for u in steps:
            if u<hip or abs(u-hip)<.001:
                y.update([tr.R*u-B,B-tr.R*u])
    if hole:x.update([lo,hi]);y.update([left,right])
    return sorted(x),sorted(y)

def panels(m,h,hole,point,key,reverse=False):
    x,y=grid(h,hole)
    for a,b in each(x):
        for c,d in each(y):
            if hole and lo<(a+b)*.5<hi and left<(c+d)*.5<right:continue
            corners=[point(a,c),point(b,c),point(b,d),point(a,d)]
            if reverse:corners.reverse()
            ids=m.ids(corners)
            m.face(key,ids[:3])
            m.face(key,[ids[0],ids[2],ids[3]])

def contacts(t):
    m=Kit('SlopeContact')
    for i,q in tr.houses(t):
        if tr.prior(q):continue
        h=tr.shape(q,t.shops)
        m.part='Plot'+str(i)
        def top(x,y):
            # Tile crowns stand 7.3 cm above the deck. A narrow convex ridge
            # rolls over the coping rather than introducing a vertical step.
            z=tr.height(h,x,y)+.075
            if abs(y)<B-tr.R*h[2]+.04:
                z+=max(0.,1.-abs(x)/.334)*(.227+.075*(abs(y)/B)**6)
            return V(tr.site(q,x,roof_returns.fit(q,y),z))
        panels(m,h,tr.open_bay(q),top,'Tile')
        # Closed eaves catch a wall grab from underneath.
        for s in [-1,1]:
            for c,d in each(grid(h,False)[1]):
                p=top(s*A,c);b=top(s*A,d)
                line=[p,p-Z*.298,b-Z*.298,b]
                m.face('Tile',m.ids(line if s==1 else line[::-1]))
    extra_contacts(m)
    return m


def extra_contacts(m):
    import tower_forms as towers
    from sutra_plan import COURTS, PLINTH, LIFT
    from precincts import PINNACLE, BASE
    from chambers import S
    m.part='Drying pavilion'
    # Use the same bend and yaw as SnowRoof in bian_college.
    x=.5*3.477
    y=.5*5.68
    def height(t,v):
        tip=knot((abs(v)-.64*y)/(.36*y))
        return S+2.996+1.02*(.47*t+.53*t*t)+(1.-t)**1.8*tip*tip*.235+.061
    def cover(a,b):
        t=1-abs(a)/x
        return (min(t,(y-abs(b))/x) if abs(b)>y-.36*x else t)
    us=[0.,.135,.30,.36,.48,.70,.88,1.]
    lx=sorted(set(s*x*(1-t) for t in us for s in (-1,1)))
    ly=sorted(set(s*b for b in (0.,y*.64,y*.73,y*.83,y-.36*x,y-.30*x,y-.135*x,y) for s in (-1,1)))
    def tile(a,b):
        z=height(cover(a,b),b)
        if abs(b)<y-.36*x+.01:z+=.196*knot(1-abs(a)/.345)
        return V((-77.813-b,-93.504+a,z))
    for a,b in each(lx):
        for c,d in each(ly):
            ids=m.ids([tile(a,c),tile(b,c),tile(b,d),tile(a,d)])
            m.face('Tile',ids[:3])
            m.face('Tile',[ids[0],ids[2],ids[3]])
    for i,site in enumerate((*COURTS,PINNACLE)):
        for j in range(7):
            m.part='Gallery '+str(i)+' tier '+str(j)
            z=PLINTH+LIFT*j+(BASE if i==3 else 0.)
            if j==6:
                c=V((site[0],site[1],z))
                for n,band in towers.coronet(i):
                    course=[]
                    for a,r in band:
                        course.append([c+V(towers.point((0,0,site[2]),
                            (r*cos(pi/n*(k*2+1))/cos(pi/n),r*sin(pi/n*(k*2+1))/cos(pi/n),a))) for k in range(n)])
                    m.profile('Tile',course)
            for ledge in towers.ledges(i,j):
                for k in range(ledge[0]):
                    def q(t,u):
                        p=towers.point(site,towers.sector(ledge,k,t,u))
                        return V((p[0],p[1],z+p[2]+.067))
                    grid=[[q(t,u) for u in arc(0,1,12)] for t in arc(0,1,8 if j==6 else 5)]
                    m.patch('Tile',grid)
                    m.patch('Tile',[grid[0],[v-Z*.211 for v in grid[0]]],False,True)


def hole_side(m,sign):
    # Split rafters inside the break, irregular noses and a patch of old wattle.
    def P(a,b):return V((a,b,tr.height((3.797,1.962,0.,()),a,b)))
    y=left if sign<0 else right
    m.beam('Bark',P(lo-.12,y)-.081*Z,P(hi+.17,y)-.094*Z,.168,.237)
    for j in range(7):
        x=lo+(j+.35)*.349
        a=P(x,y)+Y*sign*.31-Z*.11
        b=P(x,y)-Y*sign*m.rng.uniform(.025,.216)-Z*m.rng.uniform(.064,.191)
        m.beam('Oak' if j%3 else 'Timber',a,b,.123,.092)
        for s in range(3):
            e=V((s*.031-.032,-sign*m.rng.uniform(.036,.122),m.rng.uniform(-.041,.026)))
            m.rod('Straw' if s==2 else 'Oak',b+V((e.x,0,0)),b+e,.021,4,.003)

def seep(m,j,at,torn):
    # The damp follows several tile channels at once. Build a shallow,
    # irregular mat with buried edges and a ragged fringe of stonecrop.
    # Use its own seed so previously placed battens never move.
    r=random.Random('Kiln runnels '+str(j))
    rain=r.uniform
    for k in range(5+j%4):
        sign=(-1 if (j+k)%2 else 1)
        centre=sign*rain(1.49,4.04)
        line=round(rain(-3.79,3.79)/.206)*.206
        spread=rain(.56,1.22)
        for j2 in range(r.randint(2,4)):
            a=centre+rain(-.327,.26)
            b=line+.206*(j2-1)+rain(-.034,.042)
            reach=spread*rain(.41,1.04)
            if abs(b)>4.14 or abs(a)+reach>5.253 or abs(a)-reach<.19:continue
            if any(torn(a+e*reach,b) for e in (-1.,-.5,0.,.5,1.)):continue
            strips=[]
            hue=r.choice(('Moss','Moss','KilnMoss','Laurel'))
            for n in range(8):
                f=n/7
                x=a+(2*f-1)*reach
                y=b+rain(-.037,.037)
                extent=(.296+.704*sin(f*pi))*rain(.069,.155)
                mid=rain(.067,.098)*(.64+.36*sin(f*pi))
                row=[at(x,y-extent,.035),at(x,y,mid),at(x,y+extent*rain(.74,1.22),.033)]
                strips.append(m.ids(row))
            for n,(a0,a1) in enumerate(each(strips)):
                for e in range(2):
                    tone=r.choice((hue,'KilnMoss',hue,'Moss')) if n%3==0 else hue
                    m.face(tone,[a0[e],a1[e],a1[e+1],a0[e+1]],smooth=True)
            if j2!=1 or k%2:continue
            origin=at(a,b,.07)
            for i in range(7):
                theta=tau*i/7+rain(-.31,.31)
                stem=V((cos(theta),sin(theta),0.))
                side=Z.cross(stem)*rain(.012,.028)
                root=origin+stem*rain(0.,.067)
                tip=root+Z*rain(.058,.142)+stem*rain(.053,.154)
                l=root.lerp(tip,.62)+Z*rain(.022,.061)
                fan=m.ids([root,l-side,l+side,tip])
                shade=r.choice(('Moss','Willow','Laurel'))
                for tri in ((0,1,2),(2,1,3)):
                    side0=[fan[idx] for idx in tri]
                    m.face(shade,side0)
                    m.face('Laurel',side0[::-1])

def split_laths(m,p):
    # Oak lath ends and slipped half-pans hug the sides of a real
    # opening. Keep the central two metres clear, including loose slats.
    r=m.rng
    for corner,s in [(left,-1.),(right,1.)]:
        for k in range(3):
            y=corner+s*(.143+k*.126)
            start=lo-r.uniform(.17,.44)
            end=hi+r.uniform(.046,.472)-.344*k
            height=.081+.016*k
            m.beam('Bark' if k==2 else 'Oak',p(start,y)+Z*height,
                   p(end,y+s*.054)+Z*(height+.038),.119,.069)
            for i in range(3):
                a=p(end,y+i*.027)+Z*(height+.047)
                m.rod('Timber',a,a+X*r.uniform(.04,.21)+Z*r.uniform(-.02,.04),.018,5,.003)
        for x in [lo+.316,hi-.417]:
            m.beam('Timber',p(x,corner+.045*s)+Z*.159,p(x+.067,corner+.618*s)+Z*.14,.084,.041)
            a=p(x,corner+.229*s)+Z*.187
            m.rod('Iron',a-Z*.025,a+Z*.022,.018,7)
        for k in range(5):
            x=r.uniform(lo+.129,hi-.225)
            y=corner+s*r.uniform(.58,.93)
            width=r.uniform(.074,.155)
            # A broken terracotta core shows beneath the grey glazed top.
            rim=[(x,y),(x+width*.34,y-.075),(x+width*1.42,y-.11),(x+width*1.9,y+.054),(x+width*.39,y+.063)]
            top=[p(u,v)+Z*r.uniform(.136,.169) for u,v in rim]
            under=[u-Z*.054 for u in top]
            ia=m.ids(under);ib=m.ids(top)
            m.face('Glaze' if k%2 else 'Tile',ib)
            m.face('Bark',ia[::-1])
            for n in range(len(rim)):
                l=(n+1)%len(rim)
                m.face('FiredClay',[ia[n],ia[l],ib[l],ib[n]])

def loft(key,meeting=''):
    m=Kit(key)
    fancy=key=='SundryLoft'
    trim='Timber' if fancy else 'Vermilion'
    m.box('Brick',(-.076,0,.145),(8.017,8.27,.29))
    for i in range(32):
        m.box('Deck',(-3.94+.249*i,0,.3),(.246,8.1,.034))
    for s in [-1,1]:
        m.box('Lime',(0,s*4.039,1.979),(8.09,.181,3.62))
        m.box('Brick',(0,s*4.06,.52),(8.12,.228,.441))
        for x in [-3.93,-2.21,0.,2.21,3.93]:
            m.post(trim,x,3.95*s,.31,3.46,.112,10)
        for x,n,r in [(3.531,1.344,2.721),(-3.967,1.042,2.56)]:
            m.box('Lime',(x,s*r,1.986),(.17,2.*(r-n),3.59))
            m.box('Timber',(x+.044,s*r,1.04),(.16,2.*(r-n)+.07,.192))
            m.box('Timber',(x,0,3.221),(.2,n*2+.055,1.023))
            m.post(trim,x,n*s,.322,3.459,.117,10)
            lattice(m,x+.134,s*r,1.17,2.31,1.535,'Oak',1,True,1)
            lattice(m,x-.119,s*r,1.17,2.31,1.535,'Timber',3,False,-1)
        m.box('Timber',(0,s*4.026,3.65),(8.725,.26,.216))
        for x in [-3.956,4.044]:
            for y in (s*1.46,s*3.963):
                m.post(trim,x,y,.07,3.345,.122,12)
                m.post('Stone',x,y,0,.261,.24,9,.151)
                brackets(m,x,y,2.946,1 if x>0 else -1,.985)
            m.box('Timber',(x,0,3.58),(.23,8.516,.237))
        # Hollow triangular return with visible ties from inside.
        for x in lin(-4.067,4.067,26):
            z=tr.height((3.797,1.962,0.,()),x,0)-.122
            m.box('Oak',(x,s*4.045,(z+3.582)*.5),(.319,.118,z-3.58))
        lamp(m,3.881,1.906*s,2.887,.821,'Amber',True,.156)
        m.box('Oak',(-1.722,3.37*s,.709),(3.,.941,.788))
        for k in range(6):
            x=-2.977+k*.505
            if fancy:
                pitcher(m,x,3.372*s,1.105,.999 if k%2 else 1.34,'Tea' if k%2 else 'Celadon')
            else:
                bundle(m,x,3.369*s,1.11,.66,('Cream','Indigo','Straw','Woad')[k%4])
        for i in range(3):
            z=1.452+i*.451
            m.box('Timber',(.873,3.688*s,z),(1.51,.551,.066))
            for j in range(4):pitcher(m,.386+j*.321,3.641*s,z+.037,.694,'Porcelain',2 if j%2 else 1)
    m.box(trim,(3.81,0,2.813),(.25,8.35,.219))
    m.box('Oak',(3.816,0,3.346),(.285,2.34,.556))
    for x in (-3.59,.14,2.174):
        m.box('Timber',(x,0,3.687),(.17,8.729,.179))
    m.part='Torn eaves'
    h=3.797,1.962,0.,()
    def p(x,y):return V((x,y,tr.height(h,x,y)))
    edge=len(m.v)
    panels(m,h,True,p,'Tile')
    panels(m,h,True,lambda x,y:p(x,y)-Z*.087,'Timber',True)
    for s in [-1,1]:
        fascia(m,[p(s*A,y) for y in lin(-B,B,16)],True,'Oak')
        for j,y in enumerate(lin(-B,B,44)):
            spans=[(s*A,0.)]
            if s<0 and left<y<right:
                spans=[(-A,lo+m.rng.uniform(-.06,.162)),(hi+m.rng.uniform(-.064,.15),0.)]
            for a,b in spans:
                pts=[p(x,y)+Z*.016 for x in lin(a,b,max(2,round(abs(b-a)/.636)))]
                half_rounds(m,'Tile' if j%4 else 'Glaze',pts,.053,.206,False)
                if not j%2:
                    m.pipe('Timber',[q-.173*Z for q in pts],.055,5,Y)
        hole_side(m,s)
    for x in (lo,hi):
        m.beam('Bark',p(x,-1.63)-Z*.061,p(x,1.63)-Z*.061,.178,.173)
        for j in range(4):
            y=m.rng.uniform(-1.,1.)
            a=p(x,y)+Z*.018
            m.beam('Oak',a,a-X*(.14 if x==hi else -.119)-Z*.066,.157,.074)
    split_laths(m,p)
    m.box('Tile',(0,0,5.86),(.263,9.17,.24))
    m.pipe('Glaze',[V((0,y,5.984+.188*(abs(y)/B)**8)) for y in lin(-B,B,18)],.098,9,X)
    if meeting:roof_returns.verge(m,edge,meeting)
    return m

def walks(t):
    m=Kit('StreetCrossings')
    for j,rope,nodes in tr.walks(t):
        m.part='Path'+str(j)
        half=tr.width(j)*.5
        axis=(V(nodes[-1])-V(nodes[0])).normalized()
        side=Z.cross(axis).normalized()
        for a,b in each(nodes):
            w=V(a);v=V(b)
            if rope:
                d=(v-w).normalized()
                for i in [-1,0,1]:
                    e=side*.053*i-Z*.053
                    m.rod('Cord' if i else 'Straw',w+e-d*.012,v+e+d*.012,.047,9)
                m.rod('Hemp',w-d*.026-Z*.064,w+d*.031-Z*.064,.119,10)
                m.rod('Sealed',w-d*.056-Z*.064,w-d*.023-Z*.064,.114,10)
            else:
                for s in (-1,1):
                    e=side*(half-.163)*s-Z*.142
                    m.beam('Timber',w+e,v+e,.125,.159)
                for l,r in each(lin(0,1,max(2,round((v-w).length/.201)))):
                    along=(v-w)
                    u=w+along*(l+.01)
                    tip=w+along*(r-.01)
                    m.beam(m.rng.choice(['Oak','Deck','Timber','Deck']),u-Z*.043,tip-Z*.043,tr.width(j)+m.rng.uniform(-.026,.065),.086)
                    for s in (-1,1):
                        dot=.5*(tip+u)+side*(half-.163)*s
                        m.rod('Iron',dot-X*.014,dot+X*.014,.012,5)
                if j%2==0:
                    for s in (-1,1):
                        e=side*(half-.013)*s
                        m.rod('Oak',w+e-.15*Z,w+e+.53*Z,.056,7)
                        m.beam('Timber',w+e+.451*Z,v+e+.451*Z,.076,.075)
        for end,p in enumerate([V(nodes[0]),V(nodes[-1])]):
            for k in [-1,1]:
                peg=p+side*(.341 if rope else half-.04)*k
                m.rod('Bark',peg-.73*Z,peg+.283*Z,.071,8)
                for h in range(4):m.ring('Hemp',peg+Z*(h*.037+.051),.085,.021,9)
                m.rod('Sealed',peg+Z*.22,peg+Z*.29,.075,9)
                if rope:m.rod('Straw',peg,p-Z*.061,.048,7)
                elif j in tr.SEATS:
                    m.beam('Timber',peg-Z*.281,p+side*.135*k-Z*.122,.152,.134)
                    m.ring('Hemp',peg-Z*.092,.083,.017,9)
    return m
def deposits(t,west):
    m=Kit('WestLichen' if west else 'EastLichen')
    rng=m.rng;u=rng.uniform
    for j,q in tr.houses(t):
        if (q['x']<0)!=west:continue
        m.part='Rain'+str(j)
        h=tr.shape(q,t.shops)
        def at(x,y,add=0.):
            return V(tr.site(q,x,roof_returns.fit(q,y),tr.height(h,x,y)+add))
        def torn(x,y):
            return tr.open_bay(q) and lo-.23<x<hi+.23 and left-.24<y<right+.24
        seep(m,j,at,torn)
        # Clusters spread along the tile courses, with smaller satellites on
        # either side. Tones and size change with the catchment at the verge.
        for k in range(7+int(h[2]>0.)*3):
            s=1 if rng.random()<.41 else -1
            a=s*u(1.11,5.04);b=u(-3.91,3.91)
            for i in range(4 if k%3 else 9):
                x=a+u(-.641,.641);y=b+u(-.334,.334)
                if abs(x)>5.245 or abs(y)>4.41 or torn(x,y):continue
                tongue=u(.12,.338)
                deep=u(.053,.201)
                c=at(x,y,.087)
                ring=[]
                for e in lin(0,tau,7)[:-1]:
                    l=u(.67,1.31)
                    ring.append(at(x+tongue*cos(e)*l,y+deep*sin(e)*l,u(.014,.074)))
                ids=m.ids(ring+[c+Z*u(.005,.03)])
                tone=rng.choice(('KilnMoss','Moss','Moss','KilnMoss','Laurel'))
                for u0 in range(7):
                    m.face(tone,[ids[-1],ids[u0],ids[(u0+1)%7]],smooth=True)
                if rng.random()>.81:
                    for k2 in range(4):
                        d=V((u(-.084,.084),u(-.077,.077),u(.064,.161)))
                        m.rod('Willow' if k2==0 else 'Moss',c,c+d,.015,4,.002)
        # Two local slip repairs. A few loose pans remain on top of the battens.
        for i in range(1+(j%3==1)):
            x=(-1 if (j+i)%2 else 1)*u(1.61,4.11)
            y=(-1 if j%4<2 else 1)*u(1.09,2.77)
            if torn(x,y):continue
            for k in range(3+(j%3)):
                a=x+u(-.26,.18)
                b=y+k*.114-.147
                m.beam('Oak' if k%3 else 'Bark',at(a-.311,b,.089),at(a+u(.582,1.07),b,.078),.112,.049)
                if k==1 or k==3:
                    m.rod('Tile',at(a-.284,b,.165),at(a+.223,b+.066,.166),.075,8,.071)
            m.beam('Timber',at(x-.074,y-.336,.131),at(x-.074,y+.481,.131),.061,.066)
    return m
def caches(t):
    m=Kit('TrussCaches')
    for i,at,a,sz in tr.covers(t):
        theta=radians(a)
        c=V(at)
        f=V((cos(theta),sin(theta),0))
        side=Z.cross(f)
        o=c-Z*.646
        for k in [-1,1]:
            for s in [-1,1]:
                p=o+.436*s*f+.686*k*side
                m.post('Bark',p.x,p.y,p.z-.38,1.743,.052,8)
        for j in range(7):
            p=o+Z*(.247+j*.158)
            m.beam('Timber' if j%3 else 'Oak',p-.789*side,p+.792*side,.949,.143)
        for k in (-1,1):
            p=c+.475*k*side
            m.ring('Hemp',p+.102*Z,.727,.035,12,side)
            for j in range(2):
                p1=o+side*.673*k+f*(j-.5)*.588
                m.rod('Cord',p1,p1+Z*1.31,.037,6)
        for j in range(5):
            p1=o+Z*1.365+f*(j-2)*.163
            m.rod('Glaze',p1-.744*side,p1+.743*side,.087,9,.094)
    return m
def author():
    town=Layout()
    (ROOT/'Content/River/Data/Lofts.json').write_text(json.dumps(tr.survey(town),separators=(',',':'))+'\n')
    yield contacts(town)
    for k in ('SundryLoft','CottonLoft'):yield loft(k)
    yield walks(town)
    yield caches(town)
    for w in [True,False]:yield deposits(town,w)
