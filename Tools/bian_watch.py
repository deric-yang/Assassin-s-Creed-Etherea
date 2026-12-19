"""The High Watch. Original metre-scale assets for both Blender and Unreal.
Coordinates used here are those of watch.py. At export the pivots return to
the local joint or to a convenient survey point underneath the structure.
"""
from bian_mesh import *
from bian_goods import lamp,cask,crate,bundle,oil,weave,pitcher
from bian_roofs import roof,brackets
from bian_drapery import hang_chain
from bian_shops import lattice
from bian_wall import banner
import watch as w

def pivot(m):
    x,y,z=w.ANCHOR[m.name]
    m.v=[(i-x,j+y,k-z) for i,j,k in m.v]
    return m

def traveller():
    m=Kit('WatchTraveller')
    m.part='Fork'
    # A shared pivot at the point of contact. The fork takes the axle load.
    for s in (-1,1):
        j=s*.088
        m.rod('Iron',(.081,j,.109),(0,j,-.225),.027,8,.034)
        m.rod('Iron',(.03,j,.112),(.139,j,.112),.055,12)
        m.rod('Brass',(.085,j,.103),(.085,1.47*j,.103),.032,10)
        m.rod('Oak',(0,s*.443,-.244),(0,0,-.244),.038,10)
        for offset in [.037,.326,.404,.438]:
            m.rod('Brass',(0,(offset-.01)*s,-.244),(0,(offset+.01)*s,-.244),.045,9)
        m.rod('Charred',(.035,j,-.077),(0,.384*s,-.244),.016)
        m.ring('Brass',(0,s*.411,-.246),.047,.008,12,X)
        m.ring('Iron',(0,s*.411,-.252),.038,.007,12,Y)
    m.rod('Iron',(.085,-.155,.104),(.085,.155,.104),.017,12)
    # Roller rotates about local Y. A groove surrounds a 22 mm hemp line.
    a=Kit('WatchSheave')
    a.part='Pulley'
    a.rod('Oak',(0,-.047,0),(0,.047,0),.121,28)
    a.ring('Charred',(0,0,0),.118,.008,36,Y)
    for s in (-1,1):
        a.ring('Iron',(0,s*.035,0),.128,.018,36,Y)
        a.ring('Brass',(0,s*.047,0),.103,.006,32,Y)
        for f in arc(0.,tau,9)[:-1]:
            r=X*cos(f)+Z*sin(f)
            a.rod('Timber',r*.026+Y*(.048*s),r*.098+Y*(.048*s),.008,5)
        a.rod('Brass',(0,.044*s,0),(0,.071*s,0),.032,16)
    b=Kit('WatchDrop')
    b.part='Haul line'
    for i in range(3):
        b.pipe('Hemp' if i==1 else 'Straw',[V((.006*cos(18*pi*k+i*tau/3),
            .006*sin(18*pi*k+i*tau/3),k)) for k in arc(0,1,91)],.0059,5)
    g=Kit('WatchHandle')
    g.part='Grip'
    g.rod('Charred',(-.122,0,0),(.122,0,0),.0185,10)
    for s in [-1,1]:
        g.rod('Brass',(.106*s,0,0),(.124*s,0,0),.024,10)
        g.rod('Iron',(.098*s,0,0),(0,0,.086),.009,6)
    g.ring('Brass',(0,0,.092),.016,.0048,10,Y)
    g.pipe('Tabard',[V((k,.018*sin(k*339),.018*cos(k*339))) for k in arc(-.09,.09,112)],.004,5)
    return [m,a,b,g]

def bell():
    m=Kit('WatchBell')
    m.part='Suspension'
    for x in (-.112,.112):
        m.ring('Iron',(x,0,-.105),.125,.029,21,Y)
        m.melon('Brass',(x*1.21,0,-.19),.075,.095,.074,10)
    m.rod('Brass',(-.066,0,0),(.066,0,0),.061,10)
    m.part='Bronze'
    neck=[(-1.213,.501),(-1.273,.505),(-1.282,.544),(-1.261,.564),(-1.201,.552),
          (-1.124,.517),(-1.038,.512),(-.746,.487),(-.513,.447),(-.385,.418),
          (-.293,.373),(-.243,.298),(-.216,.193),(-.211,.104)]
    m.lathe('Iron',(0,0,0),neck,48)
    for h,r,d in [(-1.253,.553,.019),(-1.137,.524,.012),(-1.101,.521,.009),(-.88,.5,.014),(-.811,.5,.011),
                  (-.401,.43,.022),(-.454,.447,.007),(-.254,.315,.012)]:
        m.ring('Brass',(0,0,h),r,d,42)
    # Alternating thunder curls and water crests, cast into the waist and skirt.
    m.part='Thread of the river'
    for j in range(36):
        def foot(u,v,r=.528,h=-1.055):
            a=(j+u)*tau/36
            return V((cos(a)*r,sin(a)*r,h+v*.104))
        m.pipe('Brass',[foot(u,v,.516,-1.096) for u,v in [
            (0,.28),(.156,.28),(.156,.886),(.805,.886),(.805,.429),
            (.459,.429),(.459,.612)]],.0052,6)
        m.pipe('Brass',[foot(u,v,.516,-1.096) for u,v in [
            (.316,.291),(.916,.291),(.916,.887),(1.,.887)]],.0041,6)
        m.pipe('Brass',[foot(u,.5+.37*cos(u*tau),.501,-.889) for u in arc(0,1,12)],.0046,5)
        m.pipe('Brass',[foot(u,.5+.37*cos(u*tau+pi),.501,-.889) for u in arc(0,1,12)],.0041,5)
        m.melon('Brass',foot(.50,.461,.502,-.889),.008,.008,.008,8)
        for s in [-1,1]:
            m.pipe('Brass',[foot(.497+s*.458*sin(u*pi),.946*u,.556-.038*u,-1.209) for u in arc(0,1,14)],.0049,6)
    m.part='Pearls'
    for i in range(24):
        a=i*tau/24
        n=V((cos(a),sin(a),0))
        for h,r in [(-.51,.445),(-.597,.46),(-.685,.479),(-.759,.484)]:
            if i%6==0:continue
            m.rod('Brass',n*(r-.028)+Z*h,n*(r+.023)+Z*h,.034,10,.021)
            m.melon('Brass',n*(r+.021)+Z*h,.021,.021,.021,10,6)
        if i%6==0:
            m.pipe('Brass',[n*r+Z*h for h,r in neck[6:11]],.012,6)
        if i%6==0:
            c=n*.509-Z*.989
            m.rod('Brass',c-n*.014,c+n*.022,.092,16,.072)
            m.ring('Brass',c+n*.008,.106,.013,26,n)
    return m

def striker():
    """Paired hanger pins keep the wood level at the instant of impact."""
    m=Kit('WatchRam')
    m.part='Elm heart'
    m.rod('Elm',(0,-.54,0),(0,.421,0),.093,24,.105)
    m.rod('Oak',(0,.388,0),(0,.525,0),.107,24,.077)
    m.rod('Oak',(0,.506,0),(0,.539,0),.082,24,.044)
    m.part='Hoops'
    for a,r in [(-.474,.095),(-.336,.097),(.24,.105),(.386,.108)]:
        m.rod('Iron',(0,a-.027,0),(0,a+.027,0),r+.0034,24)
        for d in [-.021,.021]:
            m.ring('Brass',(0,a+d,0),r+.0048,.003,24,Y)
        for i in range(7):
            c=(X*cos(i*tau/7)+Z*sin(i*tau/7))*(r+.0033)+Y*a
            m.melon('Brass',c,.0075,.0075,.0075,7)
    for y,r in [(-.336,.098),(.24,.106)]:
        for j in range(-3,4):
            m.ring('Cord',(0,y+.062+j*.0096,0),r,.0056,26,Y)
        for s in [-1,1]:
            m.rod('Brass',(r*s*.937,y,0),((r+.029)*s,y,0),.023,12,.019)
            m.ring('Iron',(.121*s,y,.012),.032,.008,18,X)
    m.ring('Brass',(0,-.557,0),.045,.013,16,Z)
    m.rod('Cord',(0,-.592,.02),(0,-.612,-.113),.01)
    m.melon('Tabard',(0,-.611,-.121),.022,.022,.034,12)
    for a in arc(0,tau,12)[:-1]:
        m.rod('Tabard',(.019*cos(a),-.611+.019*sin(a),-.124),
              (.039*cos(a),-.61+.034*sin(a),-.268+.021*sin(a*3.)),.006,7,.011)
    h=Kit('WatchHangers')
    h.part='Paired plaited falls'
    # One mesh per transverse cross-pin. Rotating both pairs about the
    # same axis would shorten the leading line and lengthen the trailing one.
    for s in [-1,1]:
        c=V((.121*s,0,0))
        h.rod('Straw',c,c-Z*.975,.009,9)
        for theta in (0.,pi):
            h.pipe('Cord',[c+V((.007*cos(tau*t*26.+theta),.007*sin(tau*t*26.+theta),-.975*t)) for t in arc(0,1,148)],.0036,5)
        for k in range(6):
            h.ring('Tabard',c-Z*(.884+.0081*k),.012,.0047,9)
    return [m,h]

def brickwork():
    m=Kit('WatchKeep')
    m.part='Quoins'
    x,y=39.995,-26.69
    def section(k,z,wx,wy,h):m.box(k,(x,y,z+h/2),(wx,wy,h))
    section('Stone',-.125,8.291,9.155,.541)
    section('Brick',.35,8.028,8.896,12.91)
    rng=m.rng
    # Mortared courses, varying face depth and stagger, return around the
    # corners. Windows and the store door are independent joinery.
    for i in range(62):
        z=.475+i*.205
        for side in range(4):
            u=(-1 if side>1 else 1)
            across=side%2
            depth=4.56 if across else 4.125
            length=8.02 if across else 9.12
            at=-length/2
            while at<length/2-.01:
                w0=rng.uniform(.427,.672)
                if at==-length/2 and i%2:w0*=.54
                if length/2-at-w0<.193:w0=length/2-at
                gain=.091+rng.uniform(-.008,.012)
                p=(at+w0/2,u*(depth-.056)) if across else (u*(depth-.056),at+w0/2)
                key='Stone' if rng.random()<.036 else 'Brick'
                m.box(key,(x+p[0],y+p[1],z),(w0-.008,gain+.042,.196),0 if across else 90)
                at+=w0
    for z in [.351,3.788,7.942,11.785,13.181]:
        section('Stone',z-.084,8.344,9.214,.135)
        section('Brick',z+.056,8.315,9.19,.038)
    m.part='Louvres'
    for x0 in (37.308,40.02,42.677):
        for z in (5.26,9.424):
            m.box('Charred',(x0,-31.29,z),(.798,.091,1.551))
            m.box('Stone',(x0,-31.37,z+.816),(1.075,.264,.144))
            m.box('Stone',(x0,-31.37,z-.816),(1.075,.247,.15))
            m.box('Paper',(x0,-31.35,z),(.47,.051,1.211))
            for t in arc(-.317,.317,6):
                m.box('Oak' if abs(t)>.3 else 'Timber',(x0+t,-31.419,z),(.061,.112,1.557))
            for h in (-.672,.014,.674):
                m.box('Timber',(x0,-31.44,z+h),(.774,.082,.093))
    for y0 in (-29.11,-24.281):
        lattice(m,44.186,y0,8.812,1.389,2.31,'Oak',1,True,1)
        lattice(m,35.794,y0,6.483,1.32,2.26,'Oak',0,False,-1)
    for x0 in (36.892,40.01,43.316):
        m.box('Charred',(x0,-22.061,4.854),(.661,.139,1.142))
        for t in arc(-.287,.287,6):
            m.box('Timber',(x0+t,-21.964,4.854),(.056,.084,1.105))
        for h in (-.626,.626):m.box('Stone',(x0,-22.014,4.854+h),(.814,.313,.125))
    m.part='Store'
    for s in [-1,1]:
        m.post('Timber',40.02+1.36*s,-31.497,0,3.442,.164)
        m.box('Stone',(40.02+1.361*s,-31.506,.182),(.438,.425,.37))
        for j in range(6):
            xx=40.02+s*(j+.502)*.218
            m.box('OldLacquer',(xx,-31.366,1.56),(.212,.192,3.102))
            for h in [.577,1.559,2.687]:
                m.rod('Brass',(xx,-31.506,h),(xx,-31.557,h),.042,8,.025)
        for h in [.577,1.559,2.687]:
            m.box('Iron',(40.02+s*.651,-31.51,h),(1.301,.068,.132))
        m.ring('Brass',(40.02+s*.226,-31.599,1.355),.111,.021,16,Y)
    for j in range(11):
        m.box('Timber',(40.02+(j-5)*.34,-31.744,3.39),(.154,1.1,.156))
    m.box('Vermilion',(40.02,-31.545,3.177),(3.25,.415,.242))
    m.box('Tile',(40.02,-31.819,3.507),(3.743,1.211,.134))
    for x0 in arc(38.19,41.85,21):
        m.rod('Glaze',(x0,-31.253,3.599),(x0,-32.46,3.532),.064,8)
    return pivot(m)

def balustrade(m,a,b,z,raise_z=0,woven=False):
    m.part='Hand rails'
    first=V((a[0],a[1],z));last=V((b[0],b[1],z+raise_z))
    length=(last-first).length
    along=(last-first).normalized()
    for rise,key,d in [(.164,'OldLacquer',.071),(.754,'OldLacquer',.069),(.973,'Timber',.104)]:
        m.beam(key,first+Z*rise,last+Z*rise,d,.085)
    divisions=max(1,round(length/1.46))
    for i,t in enumerate(arc(0,1,divisions)):
        v=mid(first,last,t)
        m.post('Vermilion',v.x,v.y,v.z-.161,1.151,.074,10)
        m.post('Charred',v.x,v.y,v.z+.946,.118,.086,10)
        m.melon('Brass',v+Z*1.086,.067,.067,.09,9)
        if i==0:continue
        left=mid(first,last,(i-1)/divisions)
        for u in arc(.14,.86,4):
            j=mid(left,v,u)
            m.beam('Oak',j+Z*.165,j+Z*.746,.038,.038)
        if woven:
            for sign in [-1,1]:
                a=left+Z*(.465+sign*.281)
                b=v+Z*(.465-sign*.281)
                m.beam('Ochre',a,b,.044,.053)

def deck(m,bounds,along=False):
    x0,x1,y0,y1,z=bounds
    m.part='Paving boards'
    width=x1-x0;depth=y1-y0
    x=(x1+x0)*.5;y=(y1+y0)*.5
    n=round((depth if along else width)/.222)
    for i in range(n):
        l=width if along else depth
        b=(depth if along else width)/n
        u=b*(i-(n-1)*.5)
        q=(x,y+u) if along else (x+u,y)
        m.box('Deck' if i%6!=1 else 'Oak',(*q,z-.043-m.rng.uniform(0,.009)),(l-.003,b-.007,.093),0 if along else 90)
        for offset in [-1,1]:
            p=(x+offset*(l*.5-.159),y+u) if along else (x+u,y+offset*(l*.5-.159))
            m.post('Iron',*p,z-.012,.018,.014,6)
    m.box('Timber',(x,y,z-.154),(width,depth,.157))
    for s in [-1,1]:
        m.box('OldLacquer',(x+(.5*width-.096)*s,y,z-.23),(.196,depth,.247))
        m.box('OldLacquer',(x,y+(.5*depth-.102)*s,z-.214),(width,.191,.209))

def steps():
    m=Kit('WatchFlights')
    for name,*s in w.PADS:
        deck(m,s,name in ('Plinth','Cradle','Hose'))
    for n,(a,b,z0,z1,width,count) in enumerate(w.STAIRS):
        v=V((*a,z0));u=V((*b,z1));delta=(u-v)/count
        step=hypot(delta.x,delta.y)
        x=V((delta.x,delta.y,0)).normalized()
        side=x.cross(Z)
        mat='Stone' if n==0 else 'Deck'
        m.part='Treads'
        for j in range(count):
            c=v+delta*(j+.5)
            thick=.29 if not n else .113
            end=side*(width*.5-.031)
            if n==0:
                middle=end*m.rng.uniform(-.484,.465)
                for h,k in [(-end,middle-side*.006),(middle+side*.006,end)]:
                    m.beam(mat,c+h-Z*thick*.5,c+k-Z*thick*.5,step+.013,thick)
                    m.beam('Grey',c+h-x*(step*.5)-Z*.024,c+k-x*(step*.5)-Z*.024,.036,.042)
            else:
                m.beam('Deck' if j%5 else 'Oak',c-end-Z*thick/2,c+end-Z*thick/2,step+.031,thick)
                m.beam('Timber',c-end+x*step*.39,c+end+x*step*.39,.064,delta.z*1.086)
                m.beam('Oak',c-end-x*(step*.5)-Z*.031,c+end-x*(step*.5)-Z*.031,.046,.057)
                for s in [-1,1]:
                    g=c+s*(end-side*.102)
                    m.post('Iron',g.x,g.y,g.z-.008,.017,.017,7)
        m.part='Stringers'
        for d in (-1,0,1):
            shift=side*(width*.5-.124)*d-Z*.296
            m.beam('Brick' if not n else 'Timber',v+shift,u+shift,.244,.318)
        side*=width*.5-.06
        balustrade(m,v+side,u+side,z0,z1-z0,n==0)
        for j in range(1,count+1,6):
            c=v+delta*(j+.16)
            if c.z<.19:continue
            for sign in [1,-1]:
                d=c+side*sign
                p=V((d.x,d.y,0))
                if (d-p).length>.43:
                    m.rod('Timber',p,d-Z*.321,.122,9,.106)
                    m.lathe('Grey',p,[(0,.218),(.13,.218),(.174,.183),(.251,.164)],8)
                    m.rod('Iron',d-Z*.519,d-Z*.444,.14,9)
                if j+6<count and c.z>1.4:
                    m.beam('OldLacquer',d-Z*1.137,d+delta*4-Z*.402,.131,.147)
                    m.beam('Oak',d-Z*1.137,d+delta*6-Z*1.137,.114,.129)
            m.beam('Timber',c-side-Z*.371,c+side-Z*.371,.194,.21)
    for a,b,z in [((46.56,-22.22),(46.56,-19.57),w.FIRST),
       ((33.24,-22.13),(33.24,-19.53),w.SECOND),
       ((33.3,-31.188),(44.038,-31.188),w.TOP),
       ((35.97,-22.201),(44.042,-22.201),w.TOP),
       ((44.044,-31.18),(44.044,-22.22),w.TOP)]:
        balustrade(m,a,b,z,0,True)
    m.part='Cantilevers'
    for x,y,h in [(46.33,-19.74,w.FIRST),(44.35,-19.738,w.FIRST),(33.42,-19.811,w.SECOND),
                  (35.544,-19.738,w.SECOND),(33.39,-30.891,w.TOP),(33.45,-28.537,w.TOP),
                  (35.57,-30.826,w.TOP),(35.49,-28.58,w.TOP)]:
        m.post('Timber',x,y,0,h-.165,.153,10,.133)
        m.lathe('Stone',(x,y,0),[(0,.217),(.112,.241),(.184,.207),(.294,.178)],8)
        for i in arc(.387,h-.425,round(h/2.4)):
            m.post('Iron',x,y,i,.062,.162,10)
        if x<35.:m.beam('Vermilion',(x,y,h-2.44),(35.992,y,h-.23),.205,.276)
        if y>-20.:m.beam('Vermilion',(x,y,h-2.053),(x,-21.967,h-.234),.196,.254)
    for y in [-30.354,-29.57,-28.775]:
        m.beam('Timber',(31.114,y,w.TOP-.387),(36.044,y,w.TOP-.387),.18,.203)
        m.beam('Vermilion',(31.34,y,w.TOP-.456),(33.547,y,w.TOP-2.36),.176,.195)
    return pivot(m)

def crown():
    from bian_drapery import curtain
    m=Kit('WatchChamber')
    floor=w.TOP
    m.part='Pillars'
    for x,y in w.POSTS:
        m.lathe('Stone',(x,y,floor),[(0,.251),(.097,.248),(.141,.203),(.196,.189),(.214,.201)],12)
        m.post('OldLacquer',x,y,floor+.185,2.721,.154,16,.13)
        for h,r in [(.219,.174),(.296,.162),(2.331,.151),(2.735,.16),(2.792,.158)]:
            m.post('Brass',x,y,floor+h,.027,r,16)
        for c in [-1,1]:
            m.beam('Vermilion',(x,y,floor+2.27),(x+.583*c,y,floor+2.791),.115,.205)
        brackets(m,x,y,floor+2.623,1 if x>40 else -1,1.115,True)
    for i,(x,y) in enumerate([(36.6,-26.68),(43.4,-26.68)]):
        m.post('Vermilion',x,y,floor,2.884,.16,14)
        m.post('Grey',x,y,floor,.239,.214,11)
        brackets(m,x,y,floor+2.623,1 if i else -1,1.115,True)
    for y in [-30.47,-22.91]:
        m.box('Vermilion',(39.98,y,floor+2.736),(8.277,.214,.229))
        m.box('Jade',(39.98,y,floor+2.89),(8.341,.275,.062))
        m.box('OldLacquer',(39.91,y,floor+3.344),(10.014,.249,.276))
        for x in [36.54,38.246,40.027,41.753,43.448]:
            s=1 if y>-26.68 else -1
            m.beam('Vermilion',(x,y-.418*s,floor+3.07),(x,y+1.087*s,floor+3.442),.216,.167)
            m.box('Jade',(x,y+.832*s,floor+3.24),(.831,.173,.171))
            m.box('Brass',(x,y+.98*s,floor+3.371),(.25,.077,.093))
        for x in [38.33,41.72]:
            curtain(m,'OldLacquer',(x,y,floor+2.66),2.837,.471,.16,.041,pi*.5,False,32,.15)
    for x in [36.6,43.4]:
        m.box('Vermilion',(x,-26.69,16.377),(.227,8.112,.256))
        m.box('Woad',(x,-26.69,16.569),(.276,8.184,.103))
        m.box('OldLacquer',(x,-26.69,16.951),(.271,9.894,.232))
        s=1 if x>40 else -1
        for y in [-28.591,-24.799]:
            brackets(m,x,y,16.378,s,.98,True)
            m.box('Jade',(x+s*.527,y,16.557),(.264,1.036,.142))
        for y in arc(-30.38,-22.98,18):
            m.beam('Oak',(x-.895*s,y,17.202),(x+1.756*s,y,17.359),.095,.147)
    # A coffered soffit, open around the main ridge.
    for x in arc(36.86,43.16,10):
        m.box('Deck',(x,-26.685,17.316),(.618,8.861,.125))
    for y in arc(-30.64,-22.731,6):
        m.box('Timber',(39.942,y,17.155),(9.727,.186,.201))
    # Gable decorations also give a useful silhouette against the wet sky.
    for x,y,z,count,k in w.CHAINS:
        m.part='Night lanterns'
        m.beam('OldLacquer',(x,y,z),(x+(.689 if x<40 else -.689),y,z+.113),.087,.115)
        m.rod('Iron',(x,y,z),(x,y,17.342),.018)
        hang_chain(m,x,y,z,count,k,'Lamp',.139)
    for y,s in [(-31.214,-1),(-22.12,1)]:
        for x in [36.42,43.033]:
            m.box('Timber',(x,y+s*.27,17.11),(.157,1.023,.187))
            curtain(m,'Tabard',(x,y+s*.74,17.132),.861,3.422,.018,.112,pi*.5*s,True,22,.289)
    for y in [-30.242,-23.33]:
        banner(m,44.486,y,16.781,.935,4.67,'Tabard',1)
        m.beam('Vermilion',(43.392,y,16.887),(44.595,y,16.781),.112)
    m.part='Sounding frame'
    for x in [33.741,35.263]:
        m.post('Vermilion',x,-30.84,floor,3.454,.102,10)
        for h in [.125,.287,2.886,3.037]:
            m.post('Brass',x,-30.84,floor+h,.068,.119,12)
        m.beam('Oak',(x,-30.84,16.216),(mid((x,-30.84,16.858),(34.5,-30.84,16.858),.65)),.101)
    m.beam('Timber',(33.449,-30.84,16.894),(36.619,-30.84,16.894),.241,.202)
    m.ring('Brass',(34.5,-30.84,16.897),.135,.027,16,X)
    # Cantilevered striker. The four suspension points share a level beam.
    m.beam('Oak',(34.5,-30.64,16.986),(34.5,-32.472,16.986),.119,.145)
    for y in (-32.246,-31.67):
        m.beam('Oak',(34.282,y,16.947),(34.718,y,16.947),.115,.13)
        m.rod('Iron',(34.291,y,16.858),(34.709,y,16.858),.022,12)
        for s in [-1,1]:
            m.ring('Brass',(34.50+s*.116,y,16.852),.043,.012,16,X)
    for s in [-1,1]:
        m.beam('Vermilion',(34.5+.743*s,-30.84,16.519),(34.5+.04*s,-32.113,16.997),.067,.085)
    # Bronze time-keeper and lantern oil rest within the east railing.
    m.part='Desk'
    for x in [42.846,43.464]:
        for y in [-27.951,-26.91]:
            m.post('Vermilion',x,y,floor,.933,.065,8)
    m.box('Timber',(43.164,-27.427,floor+.947),(.916,1.315,.115))
    for n in range(4):
        y=-27.79+n*.107
        m.rod('Cream',(42.876,y,floor+1.047),(43.44,y,floor+1.047),.049,8)
        m.rod('Tabard',(43.14,y,floor+1.047),(43.21,y,floor+1.047),.052,8)
    oil(m,42.996,-27.113,floor+1,.731)
    pitcher(m,43.323,-27.197,floor+1.002,.571,'Brass',2)
    return pivot(m)

def canopy():
    m=Kit('WatchEaves')
    roof(m,0.,10.649,10.722,1.746,.48,temple=True)
    return m

def cable():
    m=Kit('WatchCable')
    m.part='Bearing line'
    start=V(w.OUT);end=V(w.LOW)
    d=end-start
    f=V((d.x,d.y,0)).normalized()
    right=Z.cross(f)
    def at(t):return start+t*d+f*.15+Z*(3.053-1.348*t*(1.-t))
    l=(end-start).xy.length
    begin=-(1.374+.15)/l
    finish=1+(.995-.15)/l
    high=at(begin);low=at(finish)
    chain=[at(u) for u in arc(begin,finish,79)]
    m.pipe('Straw',chain,.011,9)
    for t in [0.,pi]:
        def strand(v):
            axis=(d+Z*(-1.348+2.696*v)).normalized()
            return (right*cos(v*tau*151.+t)+axis.cross(right)*sin(v*tau*151.+t))*.009
        m.pipe('Cord',[at(u)+strand(u) for u in arc(begin,finish,1152)],.003,5)
    for p0,down,z in [(high,-1,w.TOP),(low,1,0.)]:
        m.part='Bent'
        # Entry remains open beneath the cap. The rear of the bent is tied
        # to the tower, while the quayside one rises from stone plinths.
        q=V((p0.x,p0.y,z))
        for side in [-1,1]:
            p=q+right*side*1.026
            cap=p0+right*side*1.026
            m.rod('OldLacquer',p-Z*.072,cap+Z*.24,.11,12,.091)
            m.lathe('Grey',p,[(0,.212),(.097,.212),(.164,.177),(.232,.149)],10)
            for u in [.773,.822,.941]:
                c=mid(p,cap,u)
                m.rod('Iron',c-Z*.023,c+Z*.023,.109,12)
            m.rod('Oak',cap-Z*.57,p0+right*side*.452,.071)
            m.melon('Brass',cap+Z*.297,.087,.086,.143,9)
            if down<0:
                m.beam('Timber',cap-Z*.579,cap-f*1.681-Z*1.451,.143,.131)
                m.beam('Timber',cap-Z*.882,cap-f*1.825-Z*.874,.097,.129)
                for j in range(3):
                    m.ring('Straw',cap-Z*(.784+.025*j),.115,.015,12)
        m.rod('Timber',p0-right*1.445,p0+right*1.445,.11,12)
        for i in range(-2,3):
            m.ring('Hemp',p0+right*.026*i,.119,.016,18,right)
        if down>0:
            lamp(m,p0.x+right.x*1.322,p0.y+right.y*1.322,p0.z-.419,.721,'Amber',True,.184)
            for s in [-1,1]:
                v=p0+right*s*.952
                m.rod('Brass',v-right*.101,v+right*.101,.119,11)
    return pivot(m)

def dry():
    from bian_drapery import curtain
    m=Kit('WatchDrying')
    for key,*bounds in w.HIGHWAY:
        if key=='Drying':deck(m,bounds,True)
    m.part='King posts'
    for x in [18.656,22.952]:
        for y in [-14.15,-9.106]:
            m.post('Elm',x,y,0,5.163,.115,9)
            m.post('Stone',x,y,0,.352,.193,9)
            for z in [.412,2.974,4.34]:
                for i in range(4):m.ring('Hemp',(x,y,z+i*.029),.12,.016,9)
            m.beam('Oak',(x,y,3.687),(x+(-1.31 if x>21 else 1.31),y,4.976),.127,.179)
            m.beam('Oak',(x,y,3.687),(x,y+(-1.31 if y>-11 else 1.31),4.976),.127,.179)
    for y in [-13.977,-11.649,-9.098]:
        m.beam('OldLacquer',(18.4,y,4.84),(23.237,y,4.84),.21,.261)
    for z in [5.366,5.846]:
        m.box('Elm',(18.435,-11.63,z),(.135,5.595,.092))
    for y in arc(-14.29,-8.971,8):
        m.post('Oak',18.442,y,5.136,.758,.057,9)
    for y,tint,h in [(-13.2,'Madder',2.011),(-11.666,'Cream',1.67),(-10.23,'Woad',2.87)]:
        m.rod('Bamboo',(18.34,y-.694,4.762),(18.34,y+.694,4.762),.039,9)
        curtain(m,tint,(18.332,y,4.752),1.247,h,.05,.055,pi,False,24,.131)
    for y in [-9.778,-13.197]:
        cask(m,19.394,y,0.,1.413,'Timber')
        bundle(m,20.051,y,.008,1.133)
        weave(m,20.544,y,0,.837)
    # Back stop for the lower stack of crates. A lower rail lets the courier
    # read the change in height from the roof.
    for x in [21.58,22.478,23.341]:
        m.post('Elm',x,-5.627,0.,4.399,.086,10)
    for z in [2.245,3.58,4.317]:
        m.box('Timber',(22.45,-5.626,z),(2.009,.154,.141))
    curtain(m,'Reserve',(22.429,-5.532,4.246),1.717,1.812,.033,.045,pi/2,True,21,.059)
    m.beam('Elm',(20.952,-9.207,4.918),(20.952,-8.347,4.926),.093)
    lamp(m,20.961,-8.504,4.464,.934,'Amber',True,.118)
    return pivot(m)

def highroad():
    m=Kit('WatchTrestle')
    from bian_drapery import curtain
    for key,*bounds in w.HIGHWAY:
        if key in ('Drying','OuterStop'):continue
        x0,x1,y0,y1,z=bounds
        deck(m,bounds,key in ('Turn','Cask','Tub'))
        if key=='Apron':continue
        m.part='Scaffold'
        for x in [x0+.147,x1-.147]:
            for y in [y0+.161,y1-.161]:
                m.post('Timber',x,y,.04,z-.221,.102,8)
                for j in arc(.266,z-.338,3):
                    m.post('Brass',x,y,j,.064,.108,9)
                m.lathe('Stone',(x,y,0),[(0,.16),(.17,.163),(.223,.144)],8)
            m.beam('Oak',(x,y0+.16,1.),(x,y1-.16,z-.332),.114,.137)
            m.beam('Elm',(x,y0+.16,z-.351),(x,y1-.16,1.),.128,.157)
            for h in [.22,z-1.98]:
                m.beam('Timber',(x,y0+.1,h),(x,y1-.1,h),.086,.168)
        for y in [y0+.127,y1-.152]:
            for h in [1.12,z-.38]:
                m.beam('Elm',(x0+.152,y,h),(x1-.152,y,h),.16,.145)
        if key=='Turn':
            crate(m,45.53,-8.235,0.,1.457,1.314,1.041)
            for i in [0,1]:bundle(m,45.344+i*.624,-8.209,1.053,.85)
        elif key=='Cask':
            m.rod('Bamboo',(x1,y0+.125,z-.432),(x1,y1-.125,z-.432),.047,9)
            curtain(m,'Tabard',(x1,(y0+y1)*.5,z-.436),y1-y0-.391,1.66,.16,.181,0.,True,42,.169)
            for y in [y0+.86,y1-.871]:
                cask(m,x0+.894,y,.04,1.712,'Oak')
                cask(m,x0+.894,y,1.432,1.383,'Oak')
    for x,y,z in [(46.754,-20.452,w.FIRST),(33.127,-19.581,w.SECOND)]:
        m.post('Vermilion',x,y,z-.277,1.818,.061,9)
        m.rod('Oak',(x-.396,y,z+1.504),(x+.374,y,z+1.504),.057)
        lamp(m,x+.248,y,z+1.086,.761,'Amber',True,.152)
    return pivot(m)

def water_store():
    m=Kit('WatchYard')
    m.part='Buckets'
    def bucket(x,y,z,k):
        m.lathe('Oak',(x,y,z),[(0,.217*k),(.644*k,.303*k),(.645*k,.274*k),(.062*k,.206*k)],16,smooth=False)
        for h,r in [(.118,.238),(.55,.298)]:
            # Forged open hoops, not a cylinder across the mouth of the pail.
            profile=[(-.024,-.016),(-.024,0),(.024,.006),(.024,-.012),(-.024,-.016)]
            m.profile('Iron',[[(x+cos(a)*(r+s)*k,y+sin(a)*(r+s)*k,z+(h+b)*k)
                for a in arc(0,tau,16)[:-1]] for b,s in profile],False,False)
        for a in arc(0,tau,16)[:-1]:
            i=V((cos(a),sin(a),0))*k
            m.beam('Elm',V((x,y,z))+i*.218,V((x,y,z+.639*k))+i*.302,.014,.018)
        water=.493+.053*sin(3.548*x+2.812*y)
        depth=z+water*k
        m.post('Pond',x,y,depth-.012,.012,(.203+water*.127)*k,32)
        m.ring('Pond',(x,y,depth),(.201+water*.117)*k,.0041,32)
        m.pipe('Bamboo',[V((x+.315*k*cos(a),y+.134*k*sin(a),z+(.574+.392*sin(a))*k)) for a in arc(0,pi,14)],.018*k,7)
    for i in range(4):
        bucket(36.232+i*.694,-32.49,.012,.916)
    for i in range(3):bucket(36.576+i*.694,-31.798,.011,.968)
    m.post('Timber',35.965,-31.614,0.,3.64,.107)
    m.post('Timber',38.457,-31.614,0.,3.64,.107)
    for x in [35.965,38.457]:
        m.beam('Oak',(x,-31.539,2.417),(x,-32.917,3.013),.114,.125)
        m.beam('Oak',(x,-31.417,3.387),(x,-32.973,3.02),.124,.139)
    m.beam('Vermilion',(35.831,-32.926,3.016),(38.574,-32.926,3.016),.107,.168)
    for x in arc(35.818,38.645,14):
        m.rod('Bamboo',(x,-31.373,3.491),(x,-33.069,3.068),.104,9)
    m.part='Ladders'
    for x in [41.997,42.969]:
        p=V((x,-32.683,0))
        d=V((0,1.21,6.464))
        for v in [-.374,.374]:m.rod('Bamboo',p+v*X,p+v*X+d,.059,11,.044)
        for k in arc(.233,6.124,20):
            y=p+d*(k/6.464)
            m.rod('Oak',y-X*.421,y+X*.421,.036,9)
            for s in [-.374,.374]:
                m.ring('Cord',y+X*s,.067,.014,10,d.normalized())
    for k in [0,1,2]:
        x,y,z=43.473,-32.361,.096+.146*k
        for j in range(4):m.ring('Hemp',(x,y,z),.209+.041*j,.046,30)
    lamp(m,40.01,-32.147,2.757,.92,'Lamp',True,.121)
    return pivot(m)

def author():
    parts=[brickwork(),steps(),crown(),canopy(),cable(),water_store(),dry(),highroad(),bell()]+traveller()+striker()
    assert set(w.ANCHOR)<=set(m.name for m in parts)
    assert max(p[2] for m in parts for p in m.v if m.name=='WatchEaves')+w.ANCHOR['WatchEaves'][2]<20.426
    return parts
