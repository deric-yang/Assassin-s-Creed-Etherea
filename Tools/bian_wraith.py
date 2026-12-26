"""Smoked walnut stalls and the furnishings of the market."""
from bian_twilight import *
from bian_precincts import candle
from moon_trade import LOTS

def sign(key,line):
    m=Kit('Dusk'+key+'Sign')
    plaque(m,line,(0,0,0),0,.386,'WovenGold','Sealed')
    for s in [-1,1]:
        y=s*(len(line)*.201+.17)
        m.box('OldLacquer',(.056,y,0),(.179,.124,.636))
        for t in [-1,1]:
            m.lathe('Burnished',(.052,y,t*.258),[(t*.014,.098),(t*.091,.065),(t*.148,.051)],9)
        m.ring('Brass',(.059,y,.473),.076,.013,9,X)
        m.rod('Cord',(.059,y,.543),(.033,y,.659),.019,6)
    return m

def market(code):
    m=Kit('DuskHood'+str(code))
    u=m.rng.uniform
    trim=['MountedMadder','MountedHemp','MountedWoad'][code]
    m.part='Canopy'
    for s in (-1,1):
        for f in (-1,1):
            x=f*1.161
            y=s*2.229
            m.post('Timber',x,y,-.078,3.183,.087,9,.091)
            for h in [.203,2.49,2.778]:
                for a in range(4):
                    m.ring('Cord',(x,y,h+a*.032),.094,.017,8)
            m.beam('Oak',(x,y,1.816),(x,y-s*.697,2.66),.093)
        m.box('Elm',(0,s*2.229,2.748),(3.391,.182,.131))
        m.box('Timber',(1.161*s,0,2.692),(.158,4.923,.129))
        for j in [-1,1]:m.beam('Bamboo',(-1.357,s*1.76+j*.08,3.214),(1.812,s*1.911+j*.081,2.591),.077)
        if code==2:m.box('Lime',(-1.146,s*1.119,1.314),(.109,2.238,2.628))
    for j in range(7):
        m.beam('Elm',(-1.173,(j-3)*.746,2.84),(1.049,(j-3)*.746,2.84),.1,.128)
    for i in range(2):
        def cloth(x,y):
            return V((x,y,(2.831+.236*(1.25-x)/1.5+.042*cos(9.53*y+.27*x)+.13*(y/2.5)**4+.337*x*x*.36)))
        p=[[cloth(x,y)-Z*(.027*i)for y in arc(-2.567,2.567,48)]for x in arc(-1.456,1.676,16)]
        m.patch(trim,p,True,not i)
    for s in [-1,1]:
        m.pipe('Cord',[cloth(x,s*2.571) for x in arc(-1.456,1.676,16)],.032,7,Y)
    for j in range(10):
        a=-2.566+j*.512
        ys=arc(a,a+.503,6)
        m.patch(trim,[[cloth(1.672,t)+X*.064*f-Z*f*(.252+.194*sin(f*.736+j*.681)+.082*sin((t-a)*6.241))for t in ys] for f in arc(0,1,4)],True,True)
    # Attached cords and shades hang from the same edge as the front scallop.
    for j in range(3):
        y=-1.866+1.816*j
        c=cloth(1.696,y)
        if j==1:continue
        lantern(m,c,.756,.727,['FlameSilk','HoneySilk','LagoonSilk'][code])
        m.rod('Vermilion',c+X*.167,c-X*1.037,.044)
    m.part='Boards'
    for i in range(4):
        m.box('Oak',(-1.19,0,1.041+.423*i),(.107,4.556,.091))
    for i in range(15):m.box('Timber',(-1.223,(i-7)*.311,.526),(.096,.308,1.04))
    if code==0:
        for s in [-1,1]:
            p=V((.928,s*1.667,1.949))
            m.rod('Oak',p-X*.844,p+X*.527,.062)
            for j in range(8):m.ring('Cord',p+X*.019*j,.073,.014,8,X)
    return m

def hangings():
    m=Kit('DuskVeil')
    # The strings pass through a brass-bound lintel rather than ending
    # below the roof or floating in the shared entrance.
    m.box('OldLacquer',(.021,0,3.41),(.208,6.192,.163))
    m.box('Brass',(.123,0,3.362),(.013,6.039,.037))
    for j in [-1,0,1]:
        m.rod('Burnished',(.02,j*2.671,3.436),(.02,j*2.671,3.967),.038,8)
    for s in (-1,1):
        # The centre lane is clear. The beads gather at the sides.
        for i in range(37):
            f=i/36.
            end=.711+2.07*f
            c=V((0.,2.96*f*s,3.396))
            d=V((.296,end*s,1.41-1.343*f))
            points=[c.lerp(d,v)+V((.017*sin(i*1.9+.57*v),s*1.287*v*(1.-v),-.376*v*(1.-v)))for v in arc(0.,1.,9)]
            m.pipe('Burnished',points,.006,4,X)
            for j in range(9):
                p=points[j].lerp(points[j+1],.576)
                m.melon('Brass' if j%4 else 'MoonScale',p,.019,.019,.024,5,3)
            m.rod('Madder',d-Z*.083,d+Z*.041,.017,5)
        for k in range(4):
            v=V((.187,s*(2.277+.171*k),3.407))
            m.pipe('MountedMadder',[v,v+Y*.03*s-Z*1.52,v+Y*.39*s-Z*2.25,v+Y*.28*s-Z*3.21],[.16,.162,.067,.12],8,X)
    return m

def cabinet(code):
    m=Kit('DuskWard'+str(code))
    u=m.rng.uniform
    m.part='Stock'
    for s in [-1,1]:
        m.box('Elm',(0,s*1.657,1.22),(.642,.129,2.442))
    m.box('Charred',(-.276,0,1.168),(.058,3.227,2.35))
    for j in range(5):
        h=.083+j*.59
        m.box('Elm',(0,0,h),(.714,3.562,.098))
        m.box('Oak',(.362,0,h),(.052,3.547,.039))
        if j==4:break
        d=h+.049
        if code==0 and j%2==1:
            for i in range(14):
                y=(i-6.52)*.214
                z=u(.223,.469)
                m.box(m.rng.choice(['Cream','HempPaper','Madder','Jade','Timber','Woad']),(.03,y,d+.5*z),(.46,.186,z))
                m.box('GoldCord',(.263,y,d+.19),(.012,.187,.017))
                m.box('Hemp',(.267,y,d+.06),(.013,.129,.053))
        elif code==1 and j%2==0:
            for i in range(8):
                y=(i-3.5)*.381
                m.box('OldLacquer',(0,y,d+.235),(.578,.362,.448))
                m.box('Burnished',(.287,y,d+.237),(.024,.129,.146))
                m.ring('Iron',(.312,y,d+.191),.058,.011,7,X)
        else:
            for i in range(8):
                y=(i-3.5)*.39+u(-.03,.03)
                if (j+i)%3!=1:pot(m,(.077+u(-.049,.092),y,d),u(.293,.485),m.rng.choice(['Ochre','Ink','Celadon','Glaze','Jade','Porcelain']),m.rng.randrange(3))
    m.box('Timber',(0,0,2.541),(.795,3.671,.09))
    return m

def metal():
    m=Kit('DuskIron')
    for s in [-1,1]:
        block(m,'Grey',(0,s*.972,.096),.693,.537,.129,.031)
        m.post('Elm',0,s*.972,0.,1.813,.084,8)
        m.ring('Burnished',(0,s*.972,1.773),.091,.014,8)
    for z in (.197,1.356,1.631):
        m.box('OldLacquer',(0,0,z),(.139,2.431,.165))
        m.box('Brass',(.071,0,z),(.018,2.184,.022))
    for i in range(6):
        y=(i-2.5)*.314
        h=1.713+.146*cos(i*2.32)
        m.box('Iron',(.138,y,h*.4+.217),(.092,.087,h*.8))
        m.box('Brass',(.138,y,h*.8+.239),(.119,.22,.043))
        m.box('Charred',(.138,y,h*.898+.275),(.067,.062,h*.212))
        for j in range(7):m.ring('Cord',(.138,y,h*.8+.316+j*.036),.051,.010,7)
        m.post('Burnished',.138,y,h+.261,.064,.062,8)
        for z in [.225,.392,1.253]:
            m.box('Burnished',(.138,y,z),(.103,.109,.05))
    return m

def votive():
    m=Kit('DuskWall')
    lattice(m,(0,0,0),0,5.44,3.163,True,'Belfry')
    for s in [-1,1]:
        join(m,.211,s*2.48,3.13)
        lantern(m,(.386,s*2.018,3.11),.973,.837,'HoneySilk')
    m.box('Vermilion',(.12,0,2.983),(.66,5.813,.219))
    m.box('Vermilion',(0,0,.263),(.391,5.813,.49))
    drape(m,(.443,-2.37,2.863),(.443,2.379,2.859),.331,.169)
    plaque(m,'出井还面',(.236,0,1.948),0,.353,'GoldCord','Ink')
    table(m,(.527,0,0),3.149,.608,.773)
    candles(m,(.576,.828,.776))
    candles(m,(.523,-.911,.776),4)
    # Offer the same three choices the gatekeeper lends out. The posts
    # go inside the masks. Four wax sticks leave the outer stand clear.
    for i,label in enumerate(('赤狐','花神','判官')):
        y=(i-1)*.493
        m.lathe('Charred',(.503,y,.772),[(0,.166),(.03,.166),(.046,.143),(.073,.123),(.079,.096)],12)
        m.ring('Burnished',(.503,y,.805),.153,.012,12)
        m.post('Elm',.47,y,.827,.327,.033,8)
        m.rod('Oak',(.466,y,1.056),(.598,y,1.055),.029,9)
        plaque(m,label,(.766,y,.779),0,.095,'GoldCord','OldLacquer')
        m.pipe('MountedMadder',[(.479,y,1.163),(.361,y+.146,1.074),(.428,y+.183,.951),(.447,y+.168,.86)],.017,6)
    for s in [-1,1]:
        # Small tied red slips beneath smoke-blackened eaves.
        for i in range(8):
            y=s*(1.621+.093*i)
            q=.09*sin((i+3)*2.19)
            m.rod('Cord',(.263,y,2.706),(.28,y,2.382+q),.006,5)
            m.box('GoldCord' if i%3==0 else 'MountedMadder',(.292,y,2.215+q),(.018,.061,.349),q*65)
            m.ring('Burnished',(.307,y,2.374+q),.016,.005,8,X)
    roof(m,3.157,6.16,1.84,.716,.219,rich=True)
    return m

def torch_stand():
    m=Kit('DuskStandard')
    m.part='Posts'
    join(m,0,0,5.788,'OldLacquer',.115)
    for i in range(7):m.ring('Cord',(0,0,5.533+.031*i),.133,.019,9)
    m.lathe('Burnished',(0,0,5.746),[(0,.152),(.054,.171),(.141,.093),(.208,.14),(.38,.012)],10)
    m.rod('Iron',(-.157,0,3.343),(.53,0,3.343),.043,7)
    m.beam('Oak',(.463,0,3.343),(.028,0,2.906),.054)
    hanging(m,.47,0,3.31,.411,'FlameSilk')
    for j in range(4):m.ring('Cord',(0,0,.933+j*.039),.124,.02,9)
    return m

def cascade():
    m=Kit('DuskPennants')
    drape(m,(0,-5,0),(0,5,0),1.126,.588,'MountedMadder',.47,.377)
    drape(m,(.013,-5,-.116),(.113,.308,-1.29),1.073,.211,'MountedHemp',.672,.306)
    for j in range(2):
        x=.048+j*.041;y=-2.761+.599*j
        m.rod('Cord',(x,y,-1.121),(x+.219,y,-.991),.016,5)
        hanging(m,x,y,-1.118,.513,'FlameSilk')
    return m

def author():
    yield torch_stand()
    yield cascade()
    yield votive()
    for i in range(3):yield market(i)
    yield hangings()
    for i in range(2):yield cabinet(i)
    yield metal()
    for k,label,*_ in LOTS:yield sign(k,label)
