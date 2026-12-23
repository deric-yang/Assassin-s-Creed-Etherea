"""Two work tables, laid out from what the monks actually tell visitors.
The spice steward is facing north (world +Y). Notes face people in the
aisle. A shallow incense seal keeps the ember at the boundary of the ash.
The archive is seen from the opposite side of the missing name.
"""
from bian_fixtures import (V,X,Y,Z,arc,sin,cos,tau,pi,ray,saucer,cup,
                          lamp,glyph,rolls,stack,tassel,textleaf)

def tray(m,p,w,d,dye='OldLacquer'):
    m.box(dye,p+Z*.017,(w,d,.034))
    for s in (-1,1):
        m.box(dye,p+X*(w*.5-.013)*s+Z*.038,(.026,d,.062))
        m.box('Burnished',p+X*(w*.5-.013)*s+Z*.07,(.022,d,.004))
        m.box(dye,p+Y*(d*.5-.013)*s+Z*.038,(w-.052,.026,.062))
        m.box('Burnished',p+Y*(d*.5-.013)*s+Z*.07,(w-.042,.019,.004))
    return p+Z*.034

def copper_cup(m,p):
    # Shallow tripod with a bed of pale ash. Two handles rise beside
    # the rim and the copper bands are picked out on the turned wall.
    for i in range(3):
        v=ray(tau*i/3+.56)
        m.rod('Brass',p+v*.208,p+v*.159+Z*.061,.021,9,.029)
    m.lathe('Brass',p,[(.051,.011),(.051,.211),(.066,.265),(.096,.296),(.147,.301),
                        (.153,.282),(.076,.268),(.072,.01)],48)
    for h,r in ((.072,.275),(.125,.299),(.149,.301)):
        m.ring('Burnished',p+Z*h,r,.005,41)
    m.lathe('Haze',p,[(.094,.271),(.12,.286),(.12,.012)],39)
    m.melon('Haze',p+Z*.116,.189,.188,.004,16,4)
    for s in (-1,1):
        d=p+X*s*.274
        m.pipe('Brass',[d+Y*.094*cos(a)+X*s*.108*sin(a)+Z*(.105+.062*sin(a))
                        for a in arc(0,pi,12)],.012,7,X)
    # The square path winds inwards. Its very first corner is glowing.
    corners=[(-.145,.139),(-.145,-.139),(.142,-.139),(.142,.139),(-.092,.139),
             (-.092,-.087),(.091,-.087),(.091,.089),(-.043,.089),(-.043,-.04),
             (.041,-.04),(.041,.035),(.0,.035),(.0,.0)]
    for i,((a,b),(c,d)) in enumerate(zip(corners,corners[1:])):
        k='Grey' if i<1 else 'Ochre'
        v=p+V((a,b,.126))
        w=p+V((c,d,.126))
        m.rod(k,v,w,.009,8)
        m.melon(k,w,.009,.009,.009,9,5)
    # The act of setting the stencil down left one corner of the ash raked.
    for n in range(6):
        o=p+V((-.186-.008*n,.013,.12))
        m.rod('Grey',o-Y*.049,o+Y*.042+X*.019,.0018,6)
    for s in (-1,1):
        for i in range(17):
            d=ray((i-8)*.144+(pi/2)*s)
            m.melon('Jade',p+Z*.098+d*.296,.009,.01,.009,6,4)

def peel(m,p,a,r,h):
    # A twisted strip exposes both the white pith and the orange skin.
    for b,k in ((1.,'Orange'),(-1.,'Hemp')):
        pairs=[]
        for t in arc(.0,1.,18):
            d=ray(a+t*4.89)
            centre=p+d*(r+b*.002-.012*t)+Z*(h*t+.017)
            pairs.append((centre-Z*.019-d*.005,centre+Z*.019+d*.005))
        for u,v in zip(pairs,pairs[1:]):
            pts=[u[0],v[0],v[1],u[1]]
            m.face(k,m.ids(pts if b>0 else pts[::-1]),smooth=True)

def herbs(m,p):
    q=tray(m,p,1.295,.762,'Vermilion')
    for j,title in enumerate(('白芷','橘皮','桂皮')):
        d=q+X*(.407*(j-1))-Y*.092
        saucer(m,d,.185,'Hare' if j==0 else 'Celadon')
        # Tied labels on the inside of the tray.
        k=d+Y*.32+Z*.006
        m.box('Hemp',k,(.272,.112,.009))
        m.rod('Vermilion',k-X*.12-Y*.039+Z*.006,k+X*.12-Y*.039+Z*.006,.003,6)
        for n,ch in enumerate(title):glyph(m,ch,k+X*(.046-.092*n)+Z*.008,X,-Y,.063)
        if j==0:
            for i in range(11):
                u=d+ray(i*2.37)*(.103 if i<7 else .06)+Z*(.044+i//7*.019)
                m.rod('DrySilk',u-Z*.009,u+Z*.009,.047,13,.041)
                m.rod('Cream',u+Z*.009,u+Z*.011,.037,12)
                m.melon('Straw',u+Z*.011,.008,.007,.002,7,3)
        elif j==1:
            for i in range(6):peel(m,d+ray(i*2.39)*.081+Z*(.037+i//4*.044),i*.81,.056,.058)
        else:
            for i in range(6):
                u=d+Y*((i%4-1.5)*.043)+Z*(.064+.036*(i//4))+X*(i*.012-.039)
                h=ray(.10+i*.015)*.108
                m.rod('Russet',u-h,u+h,.022,12)
                for sign in (-1,1):
                    m.rod('Bark',u+h*sign,u+h*sign*1.01,.015,11)
                    m.ring('Bamboo',u+h*sign*1.01,.012,.002,12,X)

def powderbox(m,p,dye='OldLacquer',opened=False):
    m.lathe(dye,p,[(0,.091),(.024,.142),(.064,.155),(.108,.154),(.104,.137),
                 (.049,.123),(.041,.009)],23)
    for w in (.071,.101):m.ring('Burnished',p+Z*w,.155,.004,26)
    if opened:
        m.melon('Ochre',p+Z*.076,.128,.132,.023,14,5)
        p+=X*.271+Y*.164-Z*.105
    m.lathe(dye,p,[(.106,.151),(.125,.155),(.148,.14),(.17,.052),(.172,.003)],28)
    m.ring('Burnished',p+Z*.136,.148,.0037,24)
    m.ring('Burnished',p+Z*.162,.09,.004,22)
    for i in range(7):
        u=ray(tau*i/7)
        m.rod('Burnished',p+u*.011+Z*.174,p+u*.079+Z*.166,.004,5,.002)

def spice(m,p):
    m.part='Powders and ash'
    # Centre of the glowing turn is shared with RiverOfferings.cpp
    # x -155.78, y -54.162, z 7.751 measured in metres.
    copper_cup(m,p+X*.465+Y*.247)
    herbs(m,p-X*.692+Y*.158)
    # A narrow porcelain bottle holds the long bronze chopsticks.
    q=p+X*.917-Y*.201
    m.lathe('Celadon',q,[(0,.071),(.046,.083),(.119,.089),(.249,.051),(.304,.039),
              (.328,.051),(.331,.031),(.181,.03)],21)
    for i in (-1,1):
        m.ring('Burnished',q+Z*(.24+.009*i),.054,.003,20)
        m.rod('Brass',q+Z*.219,q+Z*.539+X*(i*.023+.014)+Y*.036,.006,7,.009)
    powderbox(m,p+X*.166-Y*.292,opened=True)
    powderbox(m,p+X*1.047+Y*.254,'Jade')
    powderbox(m,p+X*1.432+Y*.324,'Vermilion')
    for s in (-1,1):
        b=p-X*.751-Y*(.355+.061*s)
        m.rod('Timber',b-X*.521,b+X*.494,.012,8,.008)
        if s==1:m.melon('Brass',b+X*.488,.069,.033,.008,12,5)
        else:m.box('Brass',b+X*.512,(.126,.046,.026))
    # Long granite channel, rolling wheel, spindle and hand grips.
    q=p-X*2.034+Y*.105
    m.box('Stone',q+Z*.082,(.992,.272,.161))
    for s in (-1,1):
        m.box('Gritstone',q+Z*.114+Y*.118*s,(1.007,.063,.22))
        m.box('Stone',q+Z*.101+X*.492*s,(.057,.219,.197))
    d=q-X*.146+Z*.349
    m.rod('Gritstone',d-Y*.042,d+Y*.042,.193,30)
    m.rod('Timber',d-Y*.344,d+Y*.344,.028,11)
    for s in (-1,1):
        m.rod('Burnished',d+Y*.041*s,d+Y*.075*s,.061,16)
        m.rod('Oak',d+Y*.194*s,d+Y*.373*s,.041,11,.034)
    for i in range(16):
        m.melon('Hemp' if i%4 else 'Orange',q+V((.048+.024*i,.038*cos(i),.164)),.015,.012,.014,7,4)
    for i in range(2):
        c=p+X*(1.342+i*.34)-Y*.19
        cup(m,c,.131,'Hare' if i else 'Glaze','Tea',not i)
    for i,x in enumerate((-1.726,2.249)):
        lamp(m,p+X*x-Y*.368,1.32,True)
    # Stacked woven baskets covered against damp.
    d=p+X*2.222+Y*.141
    for i in range(2):
        b=d+Z*.176*i
        m.lathe('Straw',b,[(.0,.225),(.02,.296),(.144,.302),(.167,.302),(.169,.009)],26)
        for a in range(24):
            u=ray(tau*a/24.)
            m.rod('Bamboo',b+u*.289+Z*.02,b+u*.295+Z*.165,.01,7)
        for j in (1,4,7):m.ring('Bamboo',b+Z*(.021*j),.305,.008,28)
    m.ring('Timber',d+Z*.35,.07,.012,16,Y)

def register(m,p):
    m.part='Record of travellers'
    # The current opening has been held flat with bronze weights. The
    # sculptor’s family name appears in the margin, but the given name
    # has been left blank. This is what the reader can piece together.
    o=p+Y*.186
    m.box('OldLacquer',o+Z*.018,(1.31,.917,.038))
    for s in (-1,1):
        b=o+X*.298*s
        m.box('Indigo',b+Z*.054,(.596,.837,.038))
        for j in range(8):
            m.box('Hemp' if j%3 else 'Cream',b+Z*(.078+.01*j),(.564-.0022*j,.805,.011))
        for j in range(7):
            u=b+X*(j-3)*.0751+Z*.156
            m.rod('Russet',u-Y*.35,u+Y*.349,.0017,6)
        for j in (-1,1):
            u=b+Y*.35*j+Z*.156
            m.rod('Russet',u-X*.228,u+X*.228,.002,6)
        lines=(('本寺十方善信','灯油三斛','麦一囊','陈州王氏','舟人无名','施茶百盏') if s>0 else
               ('刻天王像','石姓','携子寓云水寮','所酬尽施','作束脩',''))
        # The smudged half of the entry can still be read under the lamp.
        for j,col in enumerate(lines):
            for t,ch in enumerate(col):
                u=b+X*(2.5-j)*.0751-Y*(.288-t*.084)+Z*.16
                glyph(m,ch,u,X,-Y,.051,'Russet' if j==0 else 'Ink')
        m.box('Brass',b+X*.244*s+Z*.174,(.04,.649,.031))
        for h in (-.284,.284):
            m.melon('Burnished',b+X*.244*s+Y*h+Z*.191,.022,.021,.024,9,6)
    m.box('Madder',o+Y*.278+Z*.154,(.032,.433,.013))
    tassel(m,o+Y*.607+Z*.063,.281,'Madder',.018)
    m.pipe('Madder',[o+Y*.311+Z*.164,o+Y*.409+Z*.16,
           o+Y*.456+Z*.105,o+Y*.608+Z*.061],.015,8,X)
    # Ruled index slips, ink stone, a narrow seal and one tied parcel.
    q=p+X*.901+Y*.309
    m.lathe('Ink',q,[(0.,.128),(.021,.156),(.066,.159),(.083,.149),(.078,.123),(.059,.117),(.053,.008)],26,.766)
    m.melon('ReedOil',q+Z*.061,.106,.081,.012,21,4)
    for j in range(3):
        u=p+X*(.791+.081*j)-Y*.137
        m.box('Bamboo',u+Z*.007,(.076,.48,.015))
        for t,ch in enumerate(('乙册','甲册','寮名')[j]):glyph(m,ch,u+Y*(t*.092-.129)+Z*.019,X,-Y,.051)
    d=p+X*1.184+Y*.21
    m.box('SealingWax',d+Z*.035,(.13,.132,.067))
    m.box('Jade',d+Z*.135,(.114,.113,.137))
    m.melon('Jade',d+Z*.225,.066,.061,.075,11,7)
    m.ring('Burnished',d+Z*.282,.05,.01,15,Y)
    stack(m,p+X*1.643-Y*.16,5,6.,1.34)
    c=tray(m,p-X*1.319+Y*.027,1.084,1.126,'Elm')
    rolls(m,c-Y*.287,7,90.,1.168)
    rolls(m,c+Y*.271,8,90.,1.086)
    for sign in (-1,1):
        m.box('OldLacquer',c+X*.508*sign+Z*.119,(.052,1.041,.224))
        for j in range(3):
            m.melon('Brass',c+X*.508*sign+Y*.38*(j-1)+Z*.232,.019,.019,.027,9,5)
    for j in range(2):
        lamp(m,p+V(((-2.191,2.182)[j],(-.214,.27)[j],0)),1.109+j*.273,True)
    for i in range(4):
        b=p+X*1.712+Y*(i-1.36)*.07+Y*.366
        m.rod('Bamboo',b+X*.29+Z*.021,b-X*.21+Z*.021,.017,8,.014)
        m.rod('Iron',b-X*.243+Z*.021,b-X*.209+Z*.021,.016,10)
        m.rod('Ink',b-X*.326+Z*.021,b-X*.242+Z*.021,.002,9,.017)

def addition(m):
    """A note in the unused sixth column and an old print in the other leaf.
    Origin is the middle of the two-page spread, on top of the final leaf.
    RiverOfferings places the ink when the visitor adds the missing credit.
    """
    m.part='A freehand note'
    for i,ch in enumerate('造像石师赠子一卷'):
        u=V((-.298-2.5*.0751+.0011*sin(i*2.),-.288+i*.083,.002))
        glyph(m,ch,u,X,-Y,.049,'Ink')
    # Through the thin paper, a child's palm on the next leaf. Compute
    # the union of the pads and the negative creases before tessellating.
    # An ink stamp has neither the curved normals nor the contact shadows
    # of the small raised seals used elsewhere.
    def pressure(x,y):
        def oval(u,v,w,h):
            return ((x-u)/w)**2+((y-v)/h)**2<1.
        for a,b,y0,y1,r in ((-26,-34,-23,-55,5.9),(-10,-15,-25,-68,6.6),
                             (7,7,-26,-77,7.1),(24,30,-23,-67,6.8),(30,56,14,-19,8.1)):
            t=min(1.,max(0.,((x-a)*(b-a)+(y-y0)*(y1-y0))/((b-a)**2+(y1-y0)**2)))
            if (x-a-t*(b-a))**2+(y-y0-t*(y1-y0))**2<(r*(.93+.105*cos(t*13)))**2:
                if abs(t-.68)<.018 or (abs(t-.342)<.017 and x<a+t*(b-a)+2):continue
                return True
        if -27<x<17 and abs(y+17-.235*x+.005*x*x)<1.:return False
        if -14<x<25 and abs(y-6+.23*x+.026*x*x)<.93:return False
        if -2<y<29 and abs(x-8-((y-17)**2)*.035)<.78:return False
        return (oval(0,-16,33,15) or oval(-15,5,17,28) or
                oval(5,15,27,18) or oval(21,5,14,23))
    from random import Random
    rng=Random(78)
    o=V((.255,.2,-.0041))
    for j in range(-89,37):
        start=None
        for i in range(-44,71):
            wet=pressure(i+rng.uniform(-.47,.47),j+rng.uniform(-.38,.38))
            if wet and rng.random()>.016:
                if start is None:start=i
            elif start is not None:
                a=o+V((start,j,0))*.00116
                dx=X*(i-start)*.00116
                dy=Y*.00116
                m.face('Madder' if rng.random()<.73 else 'Russet',m.ids([a,a+dx,a+dx+dy,a+dy]))
                start=None
    return m

def replace_service(m,t):
    x,y,z,w,d,h=t
    p=V((x,y,z+h+.001))
    if x==-156.1:
        spice(m,p)
        return True
    if x==-118.:
        register(m,p)
        return True
    return False
