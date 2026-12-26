"""Lantern courts. Shops have the same setting-out dimensions as the stalls
in moon_trade, with free floor between the table and the front posts.
"""
from bian_dusk import *
from bian_precincts import lattice,lantern,book
from bian_silent import link

def candles(m,origin,count=5):
    c=V(origin)
    u=m.rng.uniform
    for i in range(count):
        p=c+ray(i*2.4)*(.086*sqrt(i))
        h=u(.123,.437)
        a=u(.033,.063)
        m.post('WickWax',p.x,p.y,p.z,h,a,8,.92*a)
        m.post('ReedChar',p.x,p.y,p.z+h-.021,.052,.008,5)
        m.melon('WickCore',p+Z*(h+.043),a*.463,a*.49,.061,6,4)
        for k in range(2):
            m.melon('WickWax',p+ray(2.39*k+u(-.34,.34))*.913*a+Z*(h*.793),a*.18,a*.19,h*.211,5,3)

def join(m,x,y,top,key='Vermilion',r=.128):
    m.box('KilnMoss',(x,y,.036),(r*2.67,r*2.67,.198))
    m.lathe('Gritstone',(x,y,0),[(.128,1.346*r),(.192,1.413*r),(.23,1.24*r),(.31,1.31*r),(.367,.91*r)],10)
    m.post(key,x,y,.319,top-.296,r,12,r*.971)
    for z in [.443,top-.437]:
        m.post('Charred',x,y,z-.043,.091,r*1.066,12)
        m.ring('Brass',(x,y,z+.046),r*1.072,.012,12)

def slit(m,x,y,z,w,h,dye,wood='OldLacquer',repeat=5):
    m.part='Pierced silk'
    m.box(dye,(x,y,z),(.066,w,h))
    for k in (-1,1):
        m.box(wood,(x,y+k*w*.496,z),(.138,.117,h+.116))
        m.box('Oak',(x,y+k*(w*.5-.118),z),(.105,.036,h))
        for s,a,b,t in [(1.,.116,.139,wood),(.832,.031,.111,'Oak'),(.752,.031,.111,'Oak')]:
            m.box(t,(x,y,z+s*h*.5*k),(b,w,a))
    dx=(w-.186)/repeat
    for j in range(repeat):
        l=y+dx*(j-(repeat-1)*.5)
        m.box(wood,(x,l,z),(.104,.053,h))
        for s in (-1,1):
            for side in [-1,1]:
                m.beam('Elm',(x+.051*side,l,z+h*.233*s),(x+.051*side,l+dx*.5,z+h*.385*s),.021,.022)
                m.beam('Elm',(x+.051*side,l,z+h*.233*s),(x+.051*side,l-dx*.5,z+h*.385*s),.021,.022)

def screen(m,front,y,z,w,h,tint):
    m.part='Silk doors'
    m.box('OldLacquer',(front,y,z+.5*h),(.213,w,h))
    slit(m,front+.097,y,z+h*.61,w-.156,h*.527,tint,repeat=7)
    for a in (-1,1):
        l=y+a*w*.25
        m.box('Charred',(front+.12,l,z+h*.18),(.077,w*.397,h*.172))
        m.box('Vermilion',(front+.17,l,z+h*.18),(.069,w*.353,h*.133))
        m.box('Burnished',(front+.141,l,z+h*.916),(.061,w*.36,.033))

def shutter(m,c,w,h,s=-1):
    x,y,z=c
    for i in range(3):
        v=x+(i-1)*w/3.
        m.box('Elm',(v,y,z+.5*h),(w/3.-.009,.129,h))
        m.box('Timber',(v,y+s*.073,z+.5*h),(w/3.-.138,.058,h-.21))
        m.box('Charred',(v,y-s*.073,z+.5*h),(w/3.-.138,.058,h-.22))
        for t in [.267,1.,2.381]:
            if t<h:m.box('OldLacquer',(v,y-s*.134,z+t),(w/3.-.021,.096,.086))

def table(m,c,w,d,h,key='OldLacquer'):
    x,y,z=c
    for t in [-1,1]:
        for s in [-1,1]:
            m.box(key,(x+t*(d*.5-.089),y+s*(w*.5-.112),z+h*.47),(.097,.092,h*.94))
            m.box('Brass',(x+t*(d*.5-.089),y+s*(w*.5-.112),z+.082),(.105,.096,.066))
        for k in [.193,h-.191]:m.box('Elm',(x+t*(d*.5-.089),y,z+k),(.051,w-.157,.066))
        m.box(key,(x,y+t*(w*.5-.113),z+h-.181),(d-.137,.073,.134))
    m.box('Elm',(x,y,z+h-.153),(d-.099,w-.126,.153))
    m.box('Oak',(x,y,z+h-.094),(d+.021,w+.034,.038))
    m.box(key,(x,y,z+h-.043),(d,w,.086))

def pot(m,c,h,key,shape=0):
    shapes=[[(0,.176),(.061,.185),(.21,.294),(.56,.34),(.876,.259),(.931,.18),(1.,.211)],
            [(0,.263),(.101,.292),(.759,.351),(.866,.339),(.871,.387),(.921,.342),(1.,.097)],
            [(0,.19),(.062,.246),(.143,.233),(.611,.361),(.769,.192),(.87,.123),(.978,.114),(1.,.148)]]
    m.lathe(key,c,[(e*h,r*h)for e,r in shapes[shape]],12)
    m.ring('Burnished',V(c)+Z*h*.777,h*shapes[shape][-3][1],.009,12)
    if shape==0:
        m.post('Madder',c[0],c[1],c[2]+h*.934,.069,h*.217,9)
        m.ring('Cord',V(c)+Z*h*.981,h*.217,.017,9)

def desk():
    m=Kit('DuskDesk')
    table(m,(0,0,0),3.152,.934,.886)
    m.box('Timber',(.381,0,.412),(.066,2.862,.531))
    for j in range(3):
        y=.94*(j-1)
        m.box('Charred',(.424,y,.433),(.042,.864,.437))
        m.box('Vermilion',(.451,y,.433),(.039,.789,.368))
        for s in [-1,1]:
            m.box('Burnished',(.478,y+s*.373,.433),(.018,.017,.346))
    m.box('MountedMadder',(.031,.579,.89),(1.,.731,.009))
    m.box('MountedMadder',(.491,.579,.638),(.013,.731,.516))
    for t in [-1,1]:m.box('GoldCord',(.499,.579+t*.314,.638),(.007,.011,.516))
    for i in range(17):m.rod('GoldCord',(.498,.262+i*.039,.387),(.521,.265+i*.039,.307+.017*cos(i)),.008,5)
    candles(m,(0.,-1.301,.886),3)
    return m

def shop(code):
    m=Kit('DuskManor'+str(code))
    wood=['Vermilion','Elm','OldLacquer'][code]
    shade=['Paper','HoneySilk','BambooWhite'][code]
    high=code==2
    z=3.745
    e=6.68 if code!=1 else 6.25
    m.part='Lower hall'
    m.box('Deck',(0,0,.013),(5.388,8.586,.041))
    for y in [-4.16,-1.575,1.575,4.16]:
        for x in [-2.48,2.48]:
            join(m,x,y,z+.066,wood,.14)
            if x>0:brackets(m,x,y,z-.692,1,.93,False)
        m.box('Timber',(0,y,z-.136),(6.958,.212,.271))
    for s in (-1,1):
        x=s*2.469
        m.box('Charred',(x,0,z-.172),(.234,8.546,.326))
        m.box('Brass',(x+.122,0,z-.296),(.015,8.515,.024))
        for j in [-1,0,1]:
            shutter(m,(1.72*j,s*4.181,0),1.72,z,s)
            shutter(m,(1.72*j,s*4.181,z),1.72,e-z,s)
        # Inset panels allow the rear shelf to stand 44cm from the wall.
        for j in range(3):
            y=j*1.273+.647
            lattice(m,(-2.437,s*y,.041),0,1.32,z-.024,False,['Library','Dormitory','Belfry'][code])
    for k in range(20):
        m.beam('Elm',(-2.472,(k-9.5)*.432,z-.123),(3.18,(k-9.5)*.432,z-.123),.097,.168)
    # Four full-height doorways around a shared public counter.
    for s in [-1,1]:
        screen(m,2.443,s*3.533,.061,1.076,3.211,'Paper')
        m.box('Timber',(2.514,s*2.054,3.19),(.16,4.22,.484))
        for n in range(11):
            m.box('Vermilion',(2.62,s*(.22+n*.37),3.199),(.066,.271,.331))
        for y in [.76,2.27]:
            lantern(m,(2.341,s*y,z-.361),.584,.64,'HoneySilk' if code else 'FlameSilk')
    m.part='Above'
    m.box('Elm',(.247,0,z),(5.98,8.613,.221))
    m.box('Oak',(.281,0,z+.119),(6.091,8.591,.117))
    m.box('Timber',(-2.521,0,(z+e)*.5),(.164,8.62,e-z))
    # Back windows open directly to the high walk. The grille hides
    # the join with the solid wall and leaves the roof silhouette intact.
    for j in range(3):
        y=(j-1)*2.71
        slit(m,-2.658,y,z+.5*(e-z),2.362,(e-z)*.731,'HoneySilk' if j==1 else 'FlameSilk','OldLacquer',10)
        m.box('Oak',(-2.691,y,z+.271),(.413,2.594,.132))
    for j in range(5):
        y=(j-2)*1.68
        screen(m,1.738,y,z+.162,1.673,e-z-.112,shade if (j+code)%3!=1 else 'Hemp')
    for s in (-1,1):
        railing(m,(3.156,0,z+.167),(3.156,4.238*s,z+.167),-1,3)
        railing(m,(1.691,s*4.199,z+.164),(3.156,s*4.199,z+.164),1,1)
        for y in (1.399,4.168):
            m.post(wood,2.953,y*s,z+.128,e-z,.102,10)
            m.box('Elm',(2.438,y*s,e-.273),(2.628,.146,.161))
            m.beam('Timber',(2.952,y*s,e-.876),(3.561,y*s,e-.292),.098)
            m.ring('Brass',(2.953,y*s,z+1.194),.112,.016,10)
            if y<4.:hanging(m,3.719,y*s,e-.181,.513,'FlameSilk')
        drape(m,(3.181,1.411*s,e-.414),(3.153,4.151*s,e-.318),.47,.276,['MountedMadder','MountedWoad','MountedHemp'][code],code)
    if code!=1:drape(m,(3.043,-1.52,e-.373),(3.012,1.574,e-.293),.486,.268)
    m.box('Elm',(.092,0,e-.198),(5.491,8.641,.224))
    if high:
        # A third, shallow lantern gallery with silk louvers.
        m.box('Charred',(-.023,0,e+.923),(4.112,7.524,2.176))
        for i in range(5):
            y=(i-2)*1.462
            slit(m,2.068,y,e+1.113,1.311,1.278,'MoonScale',wood,5)
        m.box('Vermilion',(2.12,0,e+.194),(.71,7.692,.184))
        for s in (-1,1):
            m.box('Elm',(0,s*3.761,e+.911),(4.34,.235,2.022))
            hanging(m,2.753,s*3.353,e+1.743,.579,'HoneySilk')
        roof(m,e+2.09,8.938,6.123,1.038,.281,rich=False)
        m.box('Tile',(2.66,0,e+.057),(1.897,8.783,.228))
    else:
        roof(m,e,9.079,7.672,1.323 if code else 1.529,.463,rich=False)
    m.part='Doorway'
    for s in (-1,1):
        drape(m,(2.853,s*1.507,3.221),(2.854,s*4.13,3.179),.381,.209)
        m.box('Vermilion',(2.918,s*3.823,3.307),(1.774,.167,.16))
        hanging(m,3.677,s*3.823,3.214,.698 if code==0 else .58,'FlameSilk' if code!=2 else 'HoneySilk')
    return m

def author():
    yield desk()
    for j in range(3):yield shop(j)
