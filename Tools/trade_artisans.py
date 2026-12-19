"""The joiner, comb carver, goldsmith and lamp makers."""
from trades import *

@pitch(24)
def baskets(m):
    for j,(x,y,s) in enumerate([(.123,-.93,.93),(-.203,-.427,.655),
                (.238,-.321,.749),(.104,.387,.96),(.051,1.038,.714)]):
        weave(m,x,y,DECK,s,j%2==0)
        for i in range(11):
            h=(.074+.031*i)*s
            m.ring('Bamboo' if i%3 else 'Oak',(x,y,DECK+h),.241*s+.134*h,.0065,12)
        if j==3:
            # A partly worked handle and untrimmed willow stakes.
            for i in range(12):
                a=i*tau/12
                p=V((x,y,DECK))
                d=X*cos(a)+Y*sin(a)
                m.pipe('Bamboo',[p+.241*d,p+.28*d+.42*Z,
                     p+.314*d+(.633+.05*cos(a*5))*Z],.006)
    for i in range(18):
        u=i%6*.021
        z=.879+.017*(i//6)
        m.pipe('Straw' if i%3 else 'Moss',[
            (-.452+u+.016*cos(i+j),-.064+.219*j,z+.021*sin(j+i*.066)) for j in range(7)],.01,5)
    for y in (0,.683,1.142):
        m.ring('Timber',(-.394,y,.9),.065,.008,10,Y)

def pin(m,a,b,key='Burnished',bud='Peach',simple=False):
    a=V(a);b=V(b)
    m.rod(key,a,b,.0038,7,.0076)
    m.melon('Brass',b,.024,.026,.021)
    if simple:return
    m.melon('Celadon',b+.021*Z,.018,.018,.015)
    for i in range(5):
        angle=i*tau/5
        m.melon(bud,b+V((.031*cos(angle),.031*sin(angle),.012)),.021,.022,.009,7)
    m.melon('Burnished',b+.034*Z,.009,.009,.006,7)

@pitch(74)
def hairpins(m):
    for i in [-1,1]:
        z=raised(m,-.093,.748*i,.429,.729,.164)
        m.box('Vermilion',(0,.748*i,z+.015),(.459,.731,.03))
        for j in range(6):
            y=.748*i+(j-2.5)*.112
            pin(m,(.156,y,z+.036),(-.137,y+.017,z+.054),'Burnished',
                ['Burnished','Celadon','Peach','Jade','Cream','Orange'][j])
        m.box('Charred',(.356,.748*i,.943),(.166,.706,.153))
        for j in range(7):
            c=V((.355,.748*i+(j-3)*.087,1.039))
            m.ring('Burnished',c,.036,.006,12,Y)
            m.melon('Jade' if j%2 else 'Peach',c+.037*Z,.011,.021,.014)
    z=slab(m,.058,-.002,.511,.663,'Charred')
    m.post('Iron',.089,-.033,z,.121,.086,13)
    m.rod('Oak',(.291,.151,z+.013),(.008,.132,z+.026),.013,7)
    m.rod('Iron',(.008,.07,z+.027),(.008,.202,z+.027),.025,9,.017)
    pin(m,(.199,-.226,z+.006),(-.081,-.219,z+.022))
    for k in range(3):m.ring('Brass',(.019,.259,z+.009+k*.013),.05,.006,18)
    m.post('Celadon',-.179,-1.094,1.061,.163,.067,11)
    for i in range(6):
        a=tau*i/6
        pin(m,(-.179,-1.094,1.162),(-.179+.073*cos(a),-1.094+.073*sin(a),1.388+.048*sin(a*3+.65)),
            'Burnished','Cloud')

def comb(m,x,y,z,key,n):
    for j in range(n):
        t=j/(n-1.)
        fork=y-.116+.232*t
        d=.102-.037*(t-.5)**2
        m.box(key,(x+.01,fork,z+.008),(d,.15/n,.014))
    m.box(key,(x-.052,y,z+.01),(.064,.249,.018))
    m.box('Timber',(x-.03,y,z+.02),(.004,.248,.002))
    for t in [-1,1]:m.melon('Burnished',(x-.055,y+t*.086,z+.021),.011,.011,.005,6,3)
    m.box('Burnished',(x-.056,y,z+.0195),(.005,.129,.002))

@pitch(78)
def carving(m):
    for i in [-1,1]:
        z=slab(m,.022,i*.803,.774,.898,'Woad')
        for j in range(3):
            for k in range(3):
                comb(m,.248*(k-1)+.031,.803*i+(j-1)*.283,z,
                  ['Bamboo','Cream','Oak'][(k+j)%3],13 if i==1 else 24)
    z=slab(m,.094,0,.579,.647,'Oak')
    for a in range(5):
        m.box('Bamboo',(-.087,-.033,z+.01+.021*a),(.172,.231,.021),7*sin(a*11))
    for a in range(4):
        y=.159+.032*a
        m.rod('Timber',(.032,y,z+.014),(.189,y,z+.014),.014)
        m.rod('Iron',(.176,y,z+.014),(.314,y,z+.006),.007,6,.003)
    comb(m,.24,-.112,z,'Bamboo',18)

@pitch(77)
def coiffure(m):
    for y,r in [(.867,.222),(-.735,.295)]:
        z=raised(m,.025,y,.429,.49,.086)
        c=V((0,y,z+r+.087))
        normal=V((.985,0,.171))
        m.rod('Brass',c-.026*normal,c+.008*normal,r,24)
        m.rod('Celadon',c,c+.015*normal,r*.903,24)
        m.ring('Burnished',c+.013*normal,r*.944,.015,24,normal)
        for a in [-1.,1.]:
            m.post('Timber',.018,y+a*(r+.022),z,.126+r,.023,9)
            m.rod('Oak',(0,y+a*r*.89,c.z),(0,y+a*(r+.071),c.z),.021)
        m.melon('Jade',c+Z*(r+.008),.031,.041,.046)
    z=slab(m,.089,.052,.51,.746)
    comb(m,.143,-.106,z,'Timber',26)
    comb(m,.143,.205,z,'Oak',18)
    for i in range(4):
        pin(m,(-.09,-.17+.111*i,z+.007),(.001,-.119+.109*i,z+.039),'Brass','Vermilion',i%2==0)
    for i in range(3):bowl(m,.354,-.985+.239*i,.112,key='Cloud',soup='Cinnabar')
    folded(m,.343,.871,.243,.544,['Cream','Cloud','Peach'])

@pitch(75)
def colours(m):
    for j,c in enumerate(['DeepCeladon','Jade','Celadon','Woad','Indigo','Vermilion']):
        y=(j-2.5)*.414
        top=bowl(m,.197,y,.198,key='Cloud')
        m.melon(c,(.197,y,top+.016),.169,.169,.09)
        for k in range(7):
            a=k*2.39996
            m.melon(c,(.197+.116*cos(a),y+.11*sin(a),top+.066),.038,.04,.043,6,3)
        m.lathe('Tea',(-.218,y,DECK),[(0,.089),(.198,.145),(.305,.094),(.348,.1)],12)
        m.post(c,-.218,y,1.204,.022,.099,12)
        m.box('Cloud',(-.079,y,1.032),(.009,.121,.103))
        m.box(c,(-.073,y,1.034),(.004,.089,.082))

@pitch(10)
def lanterns(m):
    # Split-bamboo skeleton, glued shell, finished light and a trimming wick.
    for j in range(5):
        y=-1.097+j*.548
        z=1.624+.302*abs(sin(3.6*j))
        lamp(m,.169,y,z,.538+.111*cos(4*j),['Cinnabar','Amber','Cream','Lamp','Celadon'][j],j%2==0,.012)
        m.rod('Cord',(.169,y,z+.162),(-.128,y,2.738),.005)
    for j in range(3):
        y=.892-.433*j
        for side in [-1,1]:
            m.ring('Oak',(-.096,y,1.085+side*.207),.096,.011)
        for i in range(11):
            a=tau*i/11
            d=V((cos(a),sin(a),0))
            m.pipe('Bamboo',[V((-.096,y,1.085+.207*t))+d*(.194-.098*t*t) for t in arc(-1.,1.,8)],.007,5)
        if j==0:
            m.lathe('Peach',(-.096,y,1.085),[(.205*t,.189-.097*t*t) for t in arc(-1.,1.,8)],14)
    shears(m,.215,-.873,DECK)
    oil(m,.174,-.524,DECK,.896)
    for i in range(7):m.ring('Bamboo',(-.196,-.925,.875+.008*i),.147,.0054,18)

@pitch(43)
def candles(m):
    def wax(x,y,h=.287,key='Cinnabar',burn=False):
        m.post(key,x,y,DECK,h,.028,9,.024)
        m.post('Cord',x,y,DECK+h,.018,.003,5)
        if burn:
            m.lathe('Wick',(x,y,DECK+h+.009),[(0,.006),(.027,.016),(.043,.014),(.087,0)],8)
            m.ring('Ochre',(x,y,DECK+h),.017,.003,8)
    for k in [-1.,1.]:
        for j in range(6):
            a=tau*j/6
            x,y=.189+.063*cos(a),k*.881+.063*sin(a)
            wax(x,y,.286+.016*cos(a*3),'Cream' if k==1 else 'Vermilion')
        wax(.189,k*.881,.299,'Peach')
        for h in [.069,.206]:
            m.ring('Straw',(.189,k*.881,DECK+h),.091,.006,14)
    wax(-.18,-.763,.289,'Cinnabar',True)
    wax(-.223,-.867,.217,'Cream')
    m.post('Bamboo',.339,.283,DECK,.941,.021)
    m.post('Bamboo',.339,1.213,DECK,.941,.021)
    m.rod('Bamboo',(.339,.248,1.798),(.339,1.266,1.798),.023)
    for j in range(10):
        y=.748+(j-4.5)*.088
        for s in (-1,1):
            h=1.389+.026*sin(j+s)
            m.post('Cream' if j<6 else 'Peach',.339+s*.042,y,h,.238,.024,9,.017)
            m.pipe('Cord',[(.339+s*.042,y,h+.237),(.339+s*.026,y,1.809),(.339,y,1.824)],.004,5)
    for i in range(10):
        y=-.466+.101*i
        m.rod('Cinnabar' if i%2 else 'Cream',(-.299,y,DECK+.036),(.184,y,DECK+.036),.036,10)
        m.rod('Hemp',(-.323,y,DECK+.036),(-.291,y,DECK+.036),.003,5)
    bowl(m,-.247,.893,.192,key='Iron',soup='Cream')

@pitch(86)
def wicks(m):
    for i in range(13):
        y=.205+.074*i
        roll(m,.023,y,DECK,'Cream' if i%3 else 'Cloud',.031,.721,'Reed')
    for j in range(4):
        x,y=-.216,-.592+.227*j
        for k in range(7):
            m.ring('Cloud' if j%2 else 'Cream',(x,y,.876+k*.016),.094,.009,13)
        m.box('Madder',(x+.098,y,.931),(.025,.026,.117))
    for x,y in ((.186,-.789),(.216,-1.112),(-.244,-.978)):
        oil(m,x,y,DECK,.904)
    z=slab(m,.146,-.232,.379,.56)
    shears(m,.137,-.24,z)
    for s in (-1.,1.):
        m.pipe('Cream',[(.128+.058*cos(i*.408),-.114+.057*sin(i*.408)+s*.037,z+.006)
                         for i in range(25)],.005,5)

@pitch(88)
def jars(m):
    for j in range(5):
        y=(j-2)*.495
        pitcher(m,-.166,y,DECK,.996,'Celadon' if j%2 else 'Tea',2)
        x=.246
        # A missing chip on the rim gives away the crock she warns about.
        open_rim=j==1
        def pt(i,h,r):
            a=tau*i/24
            if open_rim and i==2 and h>.26:h-=.067
            return (x+r*cos(a),y+r*sin(a),DECK+h)
        profile=[(0,.108),(.082,.142),(.168,.19),(.238,.17),(.282,.137),
                (.317,.119),(.346,.134),(.347,.114),(.258,.095),(.17,.16),(.107,.104)]
        m.patch('Glaze' if j%2 else 'DeepCeladon',[[pt(i,h,r) for h,r in profile] for i in range(25)],True)
        m.post('Tea',x,y,DECK+.084,.025,.119,15)
        if open_rim:m.pipe('ReedChar',[(x+.121,y+.068,1.147),(x+.158,y+.054,1.109),(x+.17,y+.068,1.071)],.0047,5)
    m.rod('Bamboo',(.474,-.264,.882),(.474,.42,.882),.013)
    m.rod('Straw',(.474,.31,.892),(.474,.438,.892),.029,8,.047)
