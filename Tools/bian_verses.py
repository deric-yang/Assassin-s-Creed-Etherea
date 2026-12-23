"""A winding-cup party in three acts. Writing, warming and a last cup.
Set coordinates from cup_banks, shared with traversal and the floating relic.
"""
from bian_mesh import *
from bian_woodland import leaf,ray
from bian_ravine import slate
from bian_studio import painting,textleaf,vase,lamp,cup,tassel
from bian_college import kettle,brushpot,tea
import cup_banks as bank


def grass(m,p,k,tint='HermitageGrass'):
    u=m.rng.uniform
    for j in range(m.rng.randint(5,9)):
        d=ray(j*2.377)
        if tint=='HermitageGrass':
            h=u(.117,.319)*k
            w=Z.cross(d)*(.021*k)
            reach=d*u(.093,.237)*k
            crown=p+Z*h*.694+reach*.287
            tip=p+Z*h+reach
            idx=m.ids([p-w,p+w,crown+w*.692,crown-w*.763,tip])
            m.face(tint,idx[:4],[(0,0),(0,1),(.628,1),(.628,0)],True)
            m.face(tint,idx[2:],[(.628,1),(.628,0),(1.,.5)],True)
        else:
            leaf(m,tint,p,d*(u(.052,.181)*k)+Z*u(.16,.318)*k,u(-1.267,1.373),.081*k)


def edging(m,path,key='Grey'):
    # Each station is (water point, outward miter, bed thickness).
    # Path proceeds with the exposed inner face on its right.
    u=m.rng.uniform
    def ring(row):
        p,n,f=row
        return [p+n*w+Z*h for w,h in [(-.01,-f),(.179,-f),(.192,-.198),(.181,-.156),
                (.151,-.12),(.162,-.052),(.177,.025),(.154,.074),(.025,.073),(-.014,.042)]]
    m.profile(key,[ring(a) for a in path])
    for r,z,j in [(.162,-.097,.015),(.191,-.187,.014),(.181,.024,.009)]:
        m.pipe('CliffBand',[p+n*r+Z*z for p,n,_ in path],j,6)
    # Key stones and shallow chisel marks on the water lip.
    for i in range(0,len(path)-1,5):
        p,n,f=path[i]
        m.beam('Brick',p+n*.008+Z*.073,p+n*.164+Z*.073,.006,.003)
        if i and u(0,1)<.36:
            p2,n2,f2=path[i+1]
            t=p2+n2*.12+Z*.074
            m.melon('KilnMoss',t,.063,.056,.004,8,3)
        if u(0,1)<.72:
            c=p+n*.185-Z*(f-.057)
            slate(m,c,.181,.13,.123,u(0,pi),.128,7)
            grass(m,c+Z*.021,u(.524,1.19))


def channel(m):
    m.part='Hewn'
    steps=144
    rows=[]
    for t in arc(0.,1.,steps):
        p=V(bank.run(t))
        f=ray(radians(bank.facing(t)))
        n=Z.cross(f)
        w=bank.width(t)
        rows.append((p,n,f,w))
    # A continuous water ribbon. The V coordinate remains continuous at
    # the two end caps, so the ripples don't break at a stone joint.
    stations=[m.ids([p-n*w,p+n*w]) for p,n,_,w in rows]
    for i,(a,b) in enumerate(each(stations)):
        v,v1=i/steps,(i+1)/steps
        m.face('CupRill',[a[0],b[0],b[1],a[1]],[(0,v),(0,v1),(1,v1),(1,v)],True)
    m.profile('CliffBand',[[p-n*w-Z*p.z,p+n*w-Z*p.z,p+n*w-Z*.02,p-n*w-Z*.02] for p,n,f,w in rows])
    for sign in [1,-1]:
        edge=[(p+n*(w*sign),n*sign,p.z) for p,n,f,w in rows]
        edging(m,edge[::sign])
    for side in [0,1]:
        p,n,f,w=rows[-1 if side else 0]
        d=.538 if side else .0
        if not side:f,n=-f,-n
        center=p+f*d
        r=hypot(w,d)
        a=atan2(w,-d)
        # Start on the left bank, turning clockwise around the retaining wall.
        def rim(t):return n*sin(t)+f*cos(t)
        loop=[rim(t) for t in arc(a,-a,42)]
        edge=[(center+j*r,j,center.z) for j in loop]
        edging(m,edge)
        cap=m.ids([q for q,j,h in edge])
        i0=m.ids([center])[0]
        def pair(q):
            return (.5+(q-p).dot(n)*(1 if side else -1)/w*.5,side+(q-p).dot(f)*(.104 if side else -.104))
        for i,(a1,b1) in enumerate(each(cap)):
            m.face('CupRill',[i0,b1,a1],[pair(center),pair(edge[i+1][0]),pair(edge[i][0])],True)
        if side:
            m.face('CupRill',[i0,cap[0],cap[-1]],[pair(center),pair(edge[0][0]),pair(edge[-1][0])],True)
            for i in range(5,36,7):
                q,j,h=edge[i]
                q-=j*m.rng.uniform(.079,.205)
                m.melon('LotusLeaf',q+Z*.006,.102,.089,.009,15,3)
                if i==26:
                    for k in range(11):
                        base=q+ray(k*tau/11)*.041
                        m.melon('Lotus',base+Z*.058,.021,.024,.05,6,4)
                    m.melon('Ochre',q+Z*.066,.024,.027,.021,9,4)
        # Small wedges close the filleted corners. The plinth stays below
        # the channel even at the larger catch basin at the far end.
        for j,s in ([(0,1),(-1,-1)] if side else []):
            pt,e,h=edge[j]
            m.profile('Grey',[[pt+n*w1+e*w2+Z*z for w1,w2 in [(0.,0.),(.175*s,0.),(0.,.171)][::s]] for z in [-h,.071]])
        m.rod('CliffBand',center-Z*center.z,center-Z*.019,r+.022,39)
    # Petals stranded along the edge rather than in the path of the cup.
    for i in [12,19,42,55,79,89,113,132]:
        p,n,f,w=rows[i]
        for j in range(m.rng.randint(1,4)):
            q=p+n*m.rng.uniform(w-.106,w-.04)*(-1 if i%2 else 1)+f*m.rng.uniform(-.068,.065)
            m.melon('Lotus',q+Z*.006,.018,.034,.006,7,3)


def filter_rock(m):
    # Hollowed meditation stone, offset against a much smaller upright,
    # with cut bamboo carrying water over a dark slate ledge.
    u=m.rng.uniform
    c=V(bank.ROCK)
    for i,(x,y,w,d,h,k) in enumerate([
            (0,0,.676,.718,.981,.031),(.238,-.047,.388,.612,1.8,.092),
            (.287,-.386,.298,.276,2.17,.337),(-.126,-.409,.524,.319,1.443,-.132),
            (-.299,.157,.326,.387,1.116,.174),(.163,.54,.421,.199,1.167,.363)]):
        slate(m,c+X*x+Y*y+Z*h,w,d,h+.039,.64,k)
    # Fine fissures, stone plants and a few bamboo culms from the top.
    for j in range(17):
        d=ray(tau*j/17.)
        p=c+d*u(.612,.799)
        slate(m,p+Z*.139,.188,.131,.194,u(0,pi),-.122,7)
        grass(m,p+Z*.124,.94,'ElmSpray' if j%2 else 'HermitageGrass')
    for j in range(8):
        c1=c+V((.244,-.283,1.56))+ray(j*2.388)*.139
        lean=ray(j*2.33)*u(.200,.491)
        end=c1+Z*u(.986,2.384)+lean
        m.rod('Willow' if j%3 else 'Reed',c1,end,.026,7,.013)
        for i in range(1,9):
            p=mid(c1,end,i/8)
            m.ring('Moss',p,.026-i*.0016,.004,7)
            if i<3:continue
            d=ray(2.3779*(i-j))
            a=p+d*u(.113,.431)+Z*u(.17,.349)
            m.pipe('Moss',[p,mid(p,a,.633)+Z*.023,a],[.012,.007,.004],5)
            for k in range(3):
                v=ray(atan2(d.y,d.x)+(k-1)*.773)*u(.185,.362)-Z*u(.059,.225)
                leaf(m,'ElmSpray',mid(p,a,.72+k*.126),v,u(-1.523,1.138),.096)
    mouth=V((-60.617,-111.019,1.287))
    origin=mouth+V((.816,-.667,.119))
    line=(mouth-origin).normalized()
    m.rod('Bamboo',origin,mouth,.087,17)
    m.rod('Charred',mouth,mouth+line*.002,.077,15)
    for t in [.055,.383,.669,.901,1.]:
        m.ring('Brass' if t==1. else 'Moss',mid(origin,mouth,t),.09,.008,15,line)
    source=mouth-Z*.024
    water=[source+line*(.195*t)-Z*(.489*t*t)+X*.002*sin(t*17.) for t in arc(0.,1.,32)]
    start=len(m.f)
    m.pipe('CupPour',water,[.039*(1.-.473*i/32)+.0014*sin(i*.821) for i in range(33)],14)
    # Encode fall fraction from the centreline rather than wall position.
    # The droplet index is constant across a bead, independent of vertices.
    uv=len(m.uv)-sum(len(face) for face in m.f[start:])
    for face in m.f[start:]:
        for idx in face:
            q=V(m.v[idx])
            m.uv[uv]=(.1,1.-min(1.,max(0.,(source.z-q.z)/.512))**.5)
            uv+=1
    for i in range(33):
        n=len(m.uv)
        e=water[-1]+Z*.035
        a=.0038+.0049*(i%7)/6.
        m.melon('CupPour',e,a,a,a*(1.1+.86*(i%6)/5.),7,4)
        m.uv[n:]=[(2.+(i+.5)/33.,.5)]*(len(m.uv)-n)
    # Preserve the small herb tufts seeded for this ledge.
    for _ in range(22):u(.045,.128)
    for j in range(3):
        p=mid(origin,mouth,.241)+X*(j-1)*.21
        grass(m,V((p.x,p.y,1.361)),1.21,'Kerria')


def basin_legs(m,q,w,d,h,tint):
    m.box(tint,q+Z*(h-.035),(w,d,.07))
    m.box('Elm',q+Z*(h-.086),(w-.032,d-.032,.036))
    m.box('Burnished',q+Z*(h-.066),(w+.006,d+.006,.008))
    for x in (-1,1):
        for y in (-1,1):
            r=q+X*(x*(w/2-.073))+Y*(y*(d/2-.074))
            m.lathe(tint,r,[(0,.042),(.046,.051),(.064,.038),(h*.46,.027),(h-.073,.049)],10)
            a=r+Z*(h-.084)
            m.beam('Elm',a-Z*h*.311,a-X*(.224*x),.033,.068)
            m.beam('Elm',a-Z*h*.311,a-Y*(.219*y),.033,.068)
            m.ring('Brass',r+Z*.036,.052,.005,12)
    return q+Z*h


def writing(m,idx):
    c=V(bank.SEATS[idx])
    a=1. if idx==1 else -1.
    # Splay a pair of reed mats away from the screen folds.
    pad=c+Y*a*.693+X*(.0 if idx==1 else -.769 if idx==0 else .76)
    m.box('Cord',pad+Z*.016,(.69,.558,.027))
    m.box('Straw',pad+Z*.033,(.674,.533,.018))
    for t in [-.298,-.271,.271,.298]:
        m.box('Madder' if idx!=1 else 'Indigo',pad+Z*.045+X*t,(.012,.549,.006))
    m.lathe(('Woad','Hemp','Madder')[idx],pad+Z*.039,[(.0,.24),(.018,.283),(.072,.271),(.092,.21),(.092,.012)],25,.847)
    p=basin_legs(m,c,.773,.671,.428,'Timber')
    m.box('Rag',p+Z*.008,(.363,.491,.014))
    # Keep the grain of written pages facing the seated poet.
    textleaf(m,[6,9,3][idx],p+Z*.021,a*X,-a*Y,.34,.467)
    if idx==0:brushpot(m,p+V((.273,.169,.0)),7)
    else:tea(m,p+V((.282,a*.143,0)),.623,idx==2)
    ink=p+V((-.288,.083*a,0))
    m.melon('Tile',ink+Z*.017,.073,.131,.027,14,5)
    m.melon('Ink',ink+Z*.039,.061,.094,.007,16,4)
    m.box('OldLacquer',p+V((.251,-a*.182,.034)),(.044,.057,.061),5.)
    m.box('Burnished',p+V((.251,-a*.182,.067)),(.04,.056,.012),5.)
    a=p+V((-.177,-a*.226,.047))
    b=p+V((.182,.061,.027))
    m.rod('Bamboo',a,b,.012,9)
    m.rod('Brass',mid(a,b,.94),b,.014,8)
    m.rod('Ink',b,b+(b-a)*.196,.013,8,.001)
    m.rod('Celadon',a-Z*.022-Y*.043,a-Z*.022+Y*.047,.018,8)


def partition(m):
    for i in range(4):
        x,y,b=bank.screen(i)
        u=ray(radians(b))
        n=Z.cross(u)
        c=V((x,y,bank.S))
        m.box('OldLacquer',c+Z*1.246,(.744,.059,2.153),b)
        m.box('Straw',c+n*.033+Z*1.27,(.699,.01,2.036),b)
        painting(m,'Egrets',c+n*.044+Z*1.27,u,Z,.668,1.938,i*.25,(i+1)*.25)
        for j in (-1,1):
            p=c+u*j*.352
            m.beam('Elm',p,p+Z*2.359,.053,.063)
            m.beam('Burnished',p+n*.051+Z*.179,p+n*.051+Z*2.316,.004,.005)
            for h in [.061,.436,1.217,2.102,2.318]:
                m.box('Brass',p+Z*h,(.058,.073,.055),b)
            m.box('Elm',c+Z*(1.254+j*1.091),(.739,.079,.035),b)
            m.box('Hemp',c-n*.049+Z*(1.25+j*.719),(.648,.023,.504),b)
        for y0 in [.285,2.258]:
            m.box('Vermilion',c+n*.048+Z*y0,(.699,.021,.016),b)
        for t in (-1,0,1):
            p=c+n*.063+u*.185*t+Z*.201
            m.melon('Brass',p,.014,.011,.014)
            m.melon('Brass',p+Z*2.111,.014,.011,.014)
        if i in (0,3):
            a=c+u*(-.23 if i==0 else .23)
            m.beam('Elm',a-n*.161+Z*.037,a+n*.179+Z*.037,.113,.063)
            tassel(m,a+n*.106+Z*2.34,.57,'Madder',.019)
            m.rod('Brass',a+Z*2.34,a+n*.115+Z*2.34,.014,8)


def warmer(m):
    c=V(bank.WINE)
    table=basin_legs(m,c,2.145,.887,.783,'OldLacquer')
    # A ewer standing in its own deep hot-water bowl. The ash pan,
    # bronze brazier, tongs and charcoal are separately visible.
    a=table-X*.557+Y*.028
    m.lathe('Iron',a,[(.0,.267),(.033,.332),(.049,.283),(.073,.254),(.163,.217),
        (.202,.273),(.249,.241),(.25,.218),(.154,.187),(.14,.016)],28)
    for h,r in [(.039,.323),(.088,.253),(.195,.278),(.224,.259)]:m.ring('Brass',a+Z*h,r,.007,25)
    for j in range(11):
        d=ray(j*tau/11)
        p=a+d*.234+Z*.147
        m.melon('Charred',p,.028,.026,.043,8,4)
        m.melon('EmberPaper',p+d*.013,.019,.015,.032,7,4)
    m.lathe('Celadon',a+Z*.24,[(0,.173),(.037,.232),(.113,.282),(.218,.302),(.219,.29),
              (.176,.273),(.044,.207),(.032,.131)],26)
    m.melon('VesselSpring',a+Z*.414,.274,.276,.007,24,3)
    kettle(m,a+Z*.323,.452,'Porcelain')
    m.ring('Burnished',a+Z*.455,.300,.006,28)
    b=table+X*.141
    m.box('Bamboo',b,(.567,.682,.033))
    for i in (-1,1):
        m.box('Elm',b+Y*.312*i+Z*.033,(.566,.039,.049))
        for j in range(3):
            cup(m,b+X*i*.131+Y*(j-1)*.188+Z*.023,.081,'Hare' if j%2 else 'Celadon','')
    lamp(m,table+V((.817,-.19,0)),.882,True)
    vase(m,table+V((.625,.211,.0)),.379,'Hare',True)
    for i in range(3):
        p=table+X*m.rng.uniform(.891,.979)+Y*.344+Z*.015
        m.rod('Iron',p,p-Y*.464,.013,7)
    for i in range(2):
        p=c+Y*.014+X*(-.594+.637*i)
        vase(m,p,.651 if i else .542,'Hare',True)
        q=p+Z*(.652 if i else .539)
        m.lathe('Madder',q,[(-.054,.162),(.027,.129),(.041,.046)],12)
        m.ring('Straw',q,.153,.013,16)


def light_stand(m):
    a=V(bank.LAMP)
    m.lathe('CliffBand',a,[(0,.481),(.115,.473),(.14,.398),(.25,.389),(.325,.32),(.34,.384),
                  (.394,.359),(.426,.272)],8)
    m.lathe('Iron',a,[(.426,.232),(.591,.169),(.644,.087),(.864,.061),(.91,.095),
                  (.945,.067),(1.123,.073),(1.208,.143),(1.218,.107),(1.276,.228)],16)
    for i in range(8):
        n=ray(i*pi*.25)
        pts=[a+n*r+Z*z for r,z in [(.125,1.227),(.293,1.281),(.296,1.841),(.047,1.959)]]
        m.pipe('Brass',pts,.016,7)
        # The silhouette of a reed against a translucent paper lantern.
        b=a+Z*1.303+ray(i*pi*.25+.38)*.26
        p=b+Z.cross(n)*.019-Z*.02
        m.pipe('Cord',[p,b+Z*.143,b+Z*.234+Z.cross(n)*.089],.006,6)
        for j in range(3):
            c=b+Z*j*.081
            m.rod('Cord',c,c+Z.cross(n)*(-.08 if j%2 else .083)+Z*.171,.018,6,.001)
    m.lathe('Paper',a,[(1.28,.283),(1.848,.283)],8)
    m.lathe('Vermilion',a,[(1.221,.248),(1.26,.343),(1.294,.327)],8)
    m.lathe('OldLacquer',a,[(1.827,.26),(1.869,.425),(1.903,.414),(1.911,.317),(2.045,.079)],8)
    for z,r in [(1.28,.36),(1.868,.435),(2.041,.066),(.556,.187),(.899,.09)]:m.ring('Brass',a+Z*z,r,.014,8)
    m.melon('Burnished',a+Z*2.11,.068,.068,.121)


def blossom(m,p,f,scale):
    u=m.rng.uniform
    d,y,z=frame(p,p+f)
    tint=m.rng.choice(['Lotus','Cloud','Lotus','HempPaper','Lotus','Cloud'])
    # Five small cupped petals around a single amber centre.
    for j in range(5):
        r=(cos(j*tau/5)*y+sin(j*tau/5)*z)*scale
        w=d.cross(r)
        tip=p+r*.048+d*(scale*u(.01,.036))
        pts=[p,p+r*.034-w*.021,tip-w*.013,tip+w*.013,p+r*.034+w*.021]
        idx=m.ids(pts)
        m.face(tint,idx)
        m.face(tint,idx[::-1])
    m.melon('Ochre',p+d*.011*scale,.013*scale,.013*scale,.014*scale,6,3)


def blossom_tree(m):
    u=m.rng.uniform
    q=V(bank.BRANCH)
    m.box('Brick',q+Z*.231,(2.364,1.735,.463))
    m.box('Sedge',q+Z*.438,(2.354,1.667,.084))
    for side in (-1,1):
        m.box('Grey',q+Y*.82*side+Z*.492,(2.466,.162,.12))
        m.box('Grey',q+X*1.146*side+Z*.492,(.164,1.479,.12))
        for k in range(5):
            m.box('CliffBand',q+Y*.881*side+X*(k-2)*.443+Z*.271,(.369,.045,.203))
    for i in range(43):
        p=q+V((u(-1.,1.),u(-.699,.699),.471))
        if i%3==0:slate(m,p+Z*.156,.189,.139,.153,u(0,pi),.269,7)
        else:grass(m,p,1.046,'ElmSpray' if i%2 else 'HermitageGrass')
    trunk=[q+V(v) for v in [(0,0,.413),(.167,.118,.883),(.035,.157,1.427),(-.212,-.143,2.313),
           (-.117,-.277,2.734),(.167,-.234,3.42),(.292,-.444,4.145),(.744,-.396,4.855)]]
    m.pipe('Bark',trunk,[.398,.26,.222,.217,.16,.132,.092,.034],13)
    for j in range(9):
        p=q+Z*.489+ray(j*2.408)*u(.425,.712)
        m.pipe('Bark',[trunk[1],mid(trunk[0],p,.649)+Z*.118,p],[.185,.121,.035],8)
    for i in range(14):
        d=ray(i*2.38)
        a=trunk[3+i%5]
        b=a+d*u(.539,.926)+Z*u(.19,.488)
        c=b+d*u(.394,.997)+Z*u(.077,.645)+Z.cross(d)*u(-.451,.581)
        e=c+d*u(.538,.95)+Z*u(.139,.819)
        m.pipe('Bark',[a,b,c,e],[.102,.078,.049,.018],9)
        for j in range(7):
            p=mid(b,c,j/3.) if j<4 else mid(c,e,(j-3.)/3)
            across=Z.cross(d)*(-1 if j%2 else 1)
            p1=p+across*u(.327,.526)+Z*u(.071,.417)
            p2=p1+d*u(.017,.611)+Z*u(.061,.581)
            m.pipe('Bark',[p,p1,p2],[.038,.017,.006],6)
            leaf(m,'ElmSpray',p,across*.462+Z*.167,u(-1,1),.206)
            for k in range(4):
                point=mid(p1,p2,k/3.)
                tip=point+ray((k+j)*2.399)*u(.192,.428)+Z*u(-.17,.28)
                m.rod('Bark',point,tip,.014,5,.004)
                leaf(m,'ElmSpray',point,tip-point,u(-1,1),.113)
                for step in range(4):
                    f=(ray(u(0,tau))+Z*u(-1,.641)).normalized()
                    base=mid(point,tip,.39+step*.201)+f*.017
                    blossom(m,base,f,u(.596,1.457))
            if i==2 and j==3:
                h=V((-78.97,-107.31,2.859))
                m.cord('Cord',c,h+Z*.277,.118,.009)
                m.lathe('Madder',h,[(-.242,.093),(-.206,.166),(.212,.166),(.261,.097)],10)
                m.lathe('Paper',h,[(-.177,.169),(.168,.169)],10)
                for k in range(10):
                    delta=ray(k*tau/10)*.175
                    m.rod('Elm',h+delta-Z*.209,h+delta+Z*.213,.006,5)
                m.ring('Brass',h+Z*.226,.157,.013)
                tassel(m,h-Z*.224,.389,'Madder',.022)
    # The sweepings on the paving point toward the caretaker.
    for j in range(119):
        d=ray(u(0,tau))*.521 if j<=28 else ray(u(0,tau))*u(1.18,2.6)
        a=q+d+Z*u(.007,.014)
        if j<=28:
            a+=X*1.489-Y*2.785
        else:
            a+=X*.321-Y*.561
        if abs(a.x-q.x)<1.241 and abs(a.y-q.y)<.919:continue
        m.melon('Lotus' if j%3 else 'Cloud',a,.023,.038,.007,6,3)


def author():
    rill=FittedKit('CupStream')
    channel(rill)
    yield rill
    screen=FittedKit('CupStudio')
    partition(screen)
    warmer(screen)
    for j in range(3):writing(screen,j)
    yield screen
    tree=FittedKit('Apricots')
    blossom_tree(tree)
    yield tree
    judge=FittedKit('WaterJudge')
    filter_rock(judge)
    light_stand(judge)
    yield judge
