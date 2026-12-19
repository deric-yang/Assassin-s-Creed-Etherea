"""Small working boats. Longitudinal axis is X, water plane z=0. No rig on moored craft."""
from bian_mesh import *
from bian_goods import lamp,pitcher,weave,bundle
from bian_rigging import pole,lash,coil
from bian_carpentry import board

def station(t):
    # Swept gunwales, much narrower bow, raised transom.
    return 3.069*t,.826-.350*t*t-.184*t**4-.151*t**3,.393+.196*t*t+.056*t+.063*t**5

def hull(m):
    m.part='Planks and caulking'
    t=arc(-1.,1.,22)
    rings=[station(x) for x in t]
    slab=[]
    for x,w,z in rings:
        slab.append([(x,-w*.669,-.254),(x,w*.669,-.254),(x,w*.697,-.194),(x,-w*.697,-.194)])
    m.profile('Charred',slab)
    for s in (-1,1):
        for layer in range(5):
            rows=[]
            for x,w,z in rings:
                def p(a,d=0):
                    return (x,s*(w*(.687+.373*a-.06*a*a)-d),-.232+(z+.232)*a)
                pts=[p(layer/5.,.069),p(layer/5.),p((layer+1)/5.),p((layer+1)/5.,.069)]
                rows.append(pts if s>0 else pts[::-1])
            m.profile(['Charred','Timber','Oak','Charred','Timber'][layer],rows)
            line=[p[1 if s<0 else 2] for p in rows]
            m.pipe('Charred' if layer!=4 else 'Oak',line,.013 if layer!=4 else .032,6)
        for j in range(1,22,2):
            x,w,z=rings[j]
            m.beam('Timber',(x,s*w*.557,-.163),(x,s*(w-.075),z-.022),.065,.078)
        rail=[(x,s*w,z+.037) for x,w,z in rings]
        m.pipe('Cinnabar' if m.name=='WickerBoat' else 'Charred',rail,.035,7)
        for f in [-.78,-.18,.627]:
            x,w,z=station(f)
            lash(m,(x,s*w,z+.037),X,.041,8,.0069)
    for x,w,z in [rings[0],rings[-1]]:
        m.profile('Charred',[[(x+d,-w*.688,-.219),(x+d,w*.688,-.219),(x+d,w,z),(x+d,-w,z)] for d in (-.04,.038)])
        m.beam('Timber',(x,-w-.065,z),(x,w+.065,z),.084,.128)
    for y in range(-3,4):
        board(m,'Deck' if y%2 else 'Oak',(-2.48,y*.126,.123),(2.332,y*.126,.123),.119,.089)
    for j in range(-8,10):
        x,w,z=station(j/11)
        if j in (-8,-4,0,5,8):
            board(m,'Oak', (x,-w+.036,z-.047),(x,w-.036,z-.047),.283,.052)
        else:m.beam('Timber',(x,-.44,.056),(x,.44,.056),.077,.113)
    for j in range(3):
        x,w,z=station((8.832+j*.782)/11.)
        board(m,'Timber',(x,-w+.036,z-.012),(x,w-.036,z-.012),.213,.047)
    m.part='Sculling oar and thole pins'
    m.post('Charred',-2.796,.43,.184,.668,.049)
    a=V((-1.82,.199,1.178));b=V((-4.779,.626,-.152));d=(b-a).normalized()
    m.rod('Oak',a,b,.021,10,.047)
    m.beam('Timber',b-d*.416,b+d*.266,.159,.053)
    lash(m,a+d*.13,d,.027,11,.0064)
    lash(m,(-2.796,.43,.733),Z,.079,5,.0101)
    # Mooring cleat. Its eye is also the moving end of a line in RiverTraffic.cpp.
    m.post('Timber',1.264,-.674,.1,.515,.043)
    m.beam('Oak',(1.146,-.674,.576),(1.38,-.674,.576),.072,.041)
    lash(m,(1.264,-.674,.533),Z,.056,4,.009)
    coil(m,(1.807,-.213,.131),.187,5,.0113,.89)
    pole(m,(-2.894,.448,.678),(2.502,.545,.524),.028)

def awning(m):
    m.part='Split bamboo cover'
    def rail(x,t):
        k=1-.063*((x+.2)**2)
        return V((x,.852*k*cos(t),.415+sin(t)*k*1.037))
    for j,(u,v) in enumerate(each(arc(-1.696,.593,6))):
        k='ReedOil' if j%2 else 'Sedge'
        m.patch(k,[[rail(x,t) for t in arc(.014,pi-.014,20)] for x in (u,v)],True)
        m.patch('Reed',[[rail(x,t)-Z*.015 for t in arc(.014,pi-.014,20)] for x in (v,u)],True)
        for x in (u,v):
            m.pipe('Bamboo',[rail(x,t) for t in arc(-.061,pi+.032,19)],.019,7)
            if x==u:m.pipe('Oak',[rail(x,t)-.032*Z for t in arc(-.174,pi+.174,21)],.029,7)
        for x in arc(u+.024,v-.032,9):
            m.pipe('Straw' if j==3 else 'ReedOil',[rail(x,t)+Z*.005 for t in arc(.014,pi-.014,22)],.0076,4)
    for j,t in enumerate(arc(0.,pi,12)):
        m.pipe('Bamboo' if j%4==0 else 'Cord',[rail(x,t)+Z*.026 for x in arc(-1.768,.672,7)],.014 if j%4==0 else .009,6)
    for s in [-1,1]:
        m.pipe('Oak',[(x,w*s,z+.083) for x,w,z in [station(j) for j in arc(-.633,.261,9)]],.026,7)

def fish(m,p,turn,size=1.,shade=0):
    p=V(p)
    d=V((cos(turn),sin(turn),0))*size
    w=Z.cross(d)
    u=Z*size
    def at(a,b,c):return p+d*a+w*b+u*c
    r=[]
    for l,y,h in [(-.181,.006,.003),(-.142,.017,.014),(-.071,.039,.031),(.002,.058,.039),(.091,.049,.036),(.128,.031,.021),(.166,.003,.003)]:
        r.append([at(l,y*cos(t),h*sin(t)) for t in arc(0.,tau,9)[:-1]])
    m.profile(['Cloud','Celadon','Grey'][shade%3],r,smooth=True)
    v=[(-.14,0),(-.221,.044),(-.206,-.006),(-.225,-.053)]
    m.face('Ochre',m.ids([at(a,b,.001) for a,b in v]))
    m.face('Ochre',m.ids([at(a,b,0.) for a,b in v[::-1]]))
    m.pipe('Jade',[at(l,y,h) for l,y,h in [(-.137,.008,.011),(.02,.021,.038),(.139,.011,.014)]],.005*size,5)
    m.melon('Ink',at(.114,-.01,.029),.008*size,.008*size,.006*size,6,3)
    for j in range(3):
        a=.027*j-.045
        m.rod('Cream',at(a,-.033,.027),at(a+.01,.011,.039),.002*size,4)

def catch(m,c,size=1.,filled=True):
    c=V(c)
    def at(x,y,h):return c+V((x,y,h))*size
    m.lathe('ReedOil',c,[(0,.281*size),(.016*size,.27*size),(.128*size,.379*size),(.15*size,.376*size),(.15*size,.362*size),(.037*size,.255*size)],20,.894)
    m.post('Sedge',c.x,c.y,c.z+.016*size,.021*size,.284*size,18)
    for k in range(14):
        t=tau*k/14
        m.rod('Bamboo',at(.28*cos(t),.244*sin(t),.018),at(.377*cos(t),.337*sin(t),.153),.009*size,4)
    for j in range(5):
        r=.311+.017*j
        m.pipe('Straw' if j<4 else 'Oak',[at(r*cos(t),r*.898*sin(t),.071+.021*j) for t in arc(0,tau,23)],size*.009,4)
    if filled:
        for j in range(6):
            x=.076*(j%2)*(-1)**(j//2)
            y=(j%3-1)*.118
            fish(m,at(x,y,.078+.061*(j//3)),j*pi+.283*(j-1),size*.932,j)

def craft(name):
    m=Kit(name)
    hull(m)
    if name=='WickerBoat':
        awning(m)
        pitcher(m,1.023,.073,.126,.811,'Tea')
        weave(m,-1.972,-.073,.124,.691)
        lamp(m,.691,.383,1.018,.583,'Amber',False,.176)
    else:
        m.part='Creel and keep net'
        catch(m,(-.542,-.016,.128))
        catch(m,(-1.701,.041,.126),1.045,False)
        weave(m,(.694),-.151,.126,1.051)
        pitcher(m,.933,.229,.126,.639)
        pole(m,(-1.641,-.716,.362),(1.934,-.721,.541),.022)
        coil(m,(1.806,.213,.133),.193,5,.014,.98)
        m.post('Timber',-2.42,-.414,.376,1.027,.043)
        pole(m,(-2.451,-.532,1.307),(-2.474,.226,1.34),.023)
        lamp(m,-2.465,.078,1.025,.518,'Amber',False,.172)
    return m

def bollard():
    m=Kit('Hitch')
    m.post('Charred',0,0,-1.09,1.981,.102,10,.091)
    m.post('Deck',0,0,.872,.024,.093,10)
    for z in (.351,.621,.709):
        lash(m,(0,0,z),Z,.099,4,.009)
    m.ring('Iron',V((0.,.107,.607)),.07,.014,13,X)
    return m

def tie():
    m=Kit('Painter')
    m.cord('Straw',(0.,0.,0.),(1.,0.,.0),.108,.018,17)
    return m

def fish_market():
    m=Kit('FishStand')
    for y in [-.324,.349]:
        for x in (-.691,.691):
            m.post('Timber',x,y,-.061,.582,.039,8)
        m.beam('Oak',(-.777,y,.472),(.777,y,.472),.079,.10)
    for j in range(9):
        x=(j-4)*.178
        board(m,'Deck',(x,-.42,.564),(x,.42,.564),.174,.064)
    catch(m,(-.373,.01,.573),.975)
    catch(m,(.383,.05,.571),1.041)
    catch(m,(.207,-.692,.009),.809)
    weave(m,-.483,-.625,0.,.817)
    pitcher(m,.607,-.529,.003,.659,'Tea')
    coil(m,(-.164,.121,.0),.17,4,.012)
    return m

def author():
    yield craft('WickerBoat')
    yield craft('FishingDory')
    yield bollard()
    yield tie()
    yield fish_market()
