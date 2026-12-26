"""Joinery, towers, gardens and eaves along the processional steps."""
from bian_mesh import *
from garden_plan import EAVES
from bian_revet import block,grass
from bian_littoral import railing
from bian_fengle import plank,panels,paving
from bian_dusk import drape
from bian_goods import pitcher,oil,weave,crate,fruit,cask,lamp,parasol
from bian_precincts import plaque
from bian_roofs import roof
from bian_studio import curtains
from precinct_frame import support
from bian_crowns import CYMAS,contact
from types import SimpleNamespace as Specs
import sys
CYMAS.update(EAVES)

def post(m,x,y,h,r=.177,base=0.):
    # The widths here are smaller than the upstairs banquet hall. Still
    # place the collars immediately below their own bearer.
    a=V((x,y,base))
    m.lathe('Gritstone',a,[(-.042,r*1.62),(.106,r*1.62),(.209,r*1.32),(.242,r*1.298)],12)
    m.rod('OldLacquer',a+Z*.239,a+Z*.391,r*1.129,13)
    m.rod('Vermilion',a+Z*.377,V((x,y,h)),r,15,r*.926)
    for z in (base+.393,base+.452,h-.434,h-.388):
        m.rod('Burnished',(x,y,z),(x,y,z+.024),r*1.07,12)
    for w,z in ((2.122,h-.305),(2.406,h-.233),(3.131,h-.112)):
        m.box('OldLacquer' if w<2.4 else 'Vermilion',(x,y,z),(r*w,r*w,.141))

def lattice(m,a,b,h,style='window'):
    panels(m,Specs(a=a,b=b,size=(h,.128),style=style))

def cap(name):
    width,depth,h,hip,span,run=EAVES[name]
    m=Kit(name)
    roof(m,0.,width,depth,h,hip,temple=True,rich=True)
    support(m,0.,width,depth,h,hip,span,run,True)
    for s in (-1,1):
        x=run*.5*s
        y=span*.5*s
        for colour,z,w,d in [('OldLacquer',-.209,.249,.197),('Jade',-.321,.203,.098),
                           ('Burnished',-.367,.216,.035),('Vermilion',-.463,.167,.177)]:
            m.box(colour,(x,0,z),(w,span+.424,d))
            m.box(colour,(0,y,z),(run+.403,w,d))
        if name in ('FeteGateTop','FeteTowerTop','FeteShopTop','FeteMoonTop'):
            for e in (-1.,1.):
                v=V((s*(depth*.5-.284),e*(width*.5-.267),-.097))
                m.beam('OldLacquer',(x,y*s*e,-.465),v,.16,.179)
                lamp(m,v.x,v.y,-.912,.945,'FlameSilk',True,.476)
    return m

def beam(m,a,b,h=.321,width=.267,red=True):
    m.beam('Vermilion' if red else 'Elm',a,b,width,h)
    for s in (-1.,1.):
        m.beam('Burnished',V(a)+Z*(h*s*.398),V(b)+Z*(h*s*.398),width+.019,.019)
    d=V(b)-V(a)
    for p,sign in ((V(a),1),(V(b),-1)):
        u=d.normalized()*sign
        anchor=p+u*.316-Z*.209
        m.beam('OldLacquer',anchor-u*.316-Z*.617,anchor+u*.551,.133,.158)
        m.ring('Brass',anchor+u*.091-Z*.168,.117,.028,12,u.cross(Z))

def main_gate():
    m=Kit('FeteArch')
    m.part='Red threshold'
    for x in (-1.244,1.244):
        for s in (-1,1):
            # Ashlar plinth and a polished brass band where a visitor
            # leans against the red column.
            for a,h,r in [(4.213,6.36,.224),(7.797,4.331,.189)]:
                post(m,x,s*a,h,r)
                block(m,'Gritstone',(x,s*a,.272),1.12,1.083,.384)
                block(m,'Grey',(x,s*a,.345),.887,.847,.084,.027)
            beam(m,(x,s*4.211,3.798),(x,s*7.8,3.798))
            drape(m,(x,s*4.334,3.536),(x,s*7.697,3.536),.526,.413,'MountedMadder',x*s)
            lamp(m,x,s*6.071,2.839,.728,'JewelPaper',True,.943)
        beam(m,(x,-4.228,5.928),(x,4.228,5.928),.474,.374)
        dark='Jade' if x<0 else 'OldLacquer'
        m.box(dark,(x,0.,5.365),(.142,8.294,.721))
        for top in (5.037,5.642):
            m.beam('GoldCord',(x,-4.221,top),(x,4.221,top),.179,.034)
        m.box('OldLacquer',(x,0.,4.885),(.229,8.623,.295))
        for j in [-1,1]:
            y=1.944*j
            m.beam('Jade',(x,y,4.746),(x,y,5.87),.252,.194,X)
            for a in arc(2.231,3.905,6):
                v=V((x,j*a,5.343))
                for i in (-1,1):
                    m.beam('Burnished',v+Z*.213*i,v+Y*.132,.054,.18,X)
                    m.beam('Burnished',v+Z*.213*i,v-Y*.132,.054,.18,X)
            drape(m,(x,j*4.083,4.758),(x,j*.018,4.786),.597,.667,'MountedMadder',x*j,.077)
            lamp(m,x,j*2.771,3.625,1.143,'FlameSilk',True,.589)
        plaque(m,'丰乐楼' if x<0 else '人间好',(x+(-.234 if x<0 else .232),0.,5.331),180 if x<0 else 0.,.841)
    for s in (-1,1):
        for z in [3.825,4.68,5.9]:
            beam(m,(-1.25,s*4.21,z),(1.25,s*4.21,z))
        plaque(m,'杯底千家月' if s>0 else '帘前三里灯',(-1.491,s*4.21,2.31),180,.472,vertical=True)
        for j in range(3):
            lamp(m,-1.557,s*7.771,1.741+j*.693,.741,'HoneySilk' if j==1 else 'FlameSilk',True,.296)
    return m

def shop(fruit_shop):
    m=Kit('FeteFruit' if fruit_shop else 'FeteTea')
    m.part='Pear and tea counters'
    for s in (-1.,1.):
        x=1.558*s
        for j in (-1.,1.):
            post(m,x,j*4.923,4.493)
            post(m,x,j*1.641,4.493)
        beam(m,(x,-4.942,3.96),(x,4.942,3.96))
        lattice(m,(-1.487,s*4.931,0.),(1.527,s*4.931,0.),3.941,'gauze')
        # The leave-through bay on the left gives the keeper a way in.
        m.box('OldLacquer',(-1.101,s*2.5,.391),(.824,3.667,.793))
        plank(m,'Deck',(-1.11,s*.657,.858),(-1.11,s*4.34,.858),.925,.104)
        for y in arc(.784,4.151,7):
            m.box('Vermilion',(-1.539,s*y,.391),(.071,.066,.786))
        for z in (.077,.711):
            m.box('Brass',(-1.548,s*2.49,z),(.091,3.681,.051))
        plank(m,'Vermilion',(.939,s*.3,.297),(.939,s*4.897,.297),.972,.284)
        for i in range(3):
            z=1.234+.806*i
            plank(m,'Timber',(1.166,s*.217,z),(1.166,s*4.875,z),.633,.092)
            for j,y in enumerate(arc(.443,4.601,8)):
                u=m.rng.uniform(.571,1.263)
                pitcher(m,1.17,y*s,z,u,m.rng.choice(['Porcelain','Celadon','Tea']),j%3)
            for j in range(3):
                y=(j*1.937+.446)*s
                m.beam('Brass',(.877,y,z-.088),(1.447,y,z-.509),.089,.063)
        beam(m,(-1.558,s*4.885,3.82),(1.558,s*4.885,3.82))
        lamp(m,-.233,s*3.338,3.201,.984,'Amber',False,.887)
    for j in range(3):
        y=-3.282+j*3.282
        drape(m,(-1.639,y-1.56,3.63),(-1.639,y+1.56,3.63),.378,.413,
              'MountedWoad' if fruit_shop else 'MountedMadder')
        if j==1:continue
        for v in [-.878,0.,.878]:lamp(m,-1.843,y+v,2.86,.819,'FlameSilk',True,.599)
    for a,b in each(arc(-4.927,4.927,3)):
        lattice(m,(1.56,a,.0),(1.56,b,.0),3.742,'gauze')
    plaque(m,'玉露果子' if fruit_shop else '一枝春',(-1.871,0.,3.515),180.,.567)
    return m

def stage(red):
    m=Kit('FeteDawn' if red else 'FeteSunset')
    for s in [-1.,1.]:
        y=s*4.062
        x=s*1.558
        for j in (-1.,1.):post(m,x,j*4.062,4.297,.173)
        beam(m,(x,-4.071,3.788),(x,4.071,3.788))
        beam(m,(-1.56,y,3.743),(1.56,y,3.743))
        railing(m,(-1.616,y,.017),(1.628,y,.017),Y)
        lamp(m,-1.792,s*3.417,2.427,1.024,'FlameSilk' if red else 'HoneySilk',False,.965)
        # Low benches behind the tasting table.
        plank(m,'Vermilion',(.844,s*.611,.435),(.844,s*3.661,.435),.494,.122)
        for v in (.852,2.1,3.32):
            m.box('OldLacquer',(.844,s*v,.173),(.369,.144,.387))
        drape(m,(-1.508,.032*s,3.672),(-1.508,3.936*s,3.672),.487,.477,'MountedMadder',s)
        for j in (-1.,1.):
            lamp(m,.378,s*(2.31+j*.935),2.683,.81,'Amber',False,1.026)
    lattice(m,(1.56,-4.,0),(1.56,4.,0),3.81,'window')
    curtains(m,(1.311,.0,3.614),Y,7.752,3.541,'Madder' if red else 'Woad',.318,False)
    return m

def tower():
    m=Kit('FeteWatch')
    # Two stacked, differently-sized light boxes. The timber returns
    # continue into the open eaves above the clerestory.
    for u in (-1.,1.):
        x=u*2.568
        y=u*3.092
        for v in (-1.,1.):post(m,x,v*3.092,4.331,.18)
        beam(m,(x,-3.093,3.811),(x,3.093,3.811))
        beam(m,(-2.568,y,3.811),(2.568,y,3.811))
        lattice(m,(x,-3.028,0.),(x,3.028,0.),3.822)
        lattice(m,(-2.49,y,0.),(2.49,y,0.),3.822)
        x=u*2.412
        y=u*2.709
        for v in (-1.,1.):post(m,x,v*2.709,9.932,.191,4.381)
        beam(m,(x,-2.709,9.422),(x,2.709,9.422))
        beam(m,(-2.412,y,9.422),(2.412,y,9.422))
        lattice(m,(x,-2.629,5.714),(x,2.629,5.714),3.72)
        lattice(m,(-2.41,y,5.714),(2.41,y,5.714),3.72)
        # A shuttered base to keep the rafter ends from floating.
        for z,d,l,k in [(5.257,1.744,.197,'Vermilion'),(6.046,.181,.227,'Burnished'),(6.16,.168,.324,'OldLacquer')]:
            m.box(k,(x,0.,z),(l,5.488,d))
            m.box(k,(0.,y,z),(4.931,l,d))
        for j in (-1.,1.):
            m.box('GoldCord',(2.523*j,y,7.735),(.037,.067,3.412))
            lamp(m,2.717*j,y,8.757,.697,'FlameSilk',True,.664)
            for h in [7.338,8.046]:
                lamp(m,2.717*j,y,h,.677,'JewelPaper',True,.642)
        for j in range(4):
            t=1.229*j-1.84
            lamp(m,x*1.22,t,3.144,.889,'Amber' if j%3 else 'HoneySilk',True,.587)
    return m

def moon_house():
    m=Kit('FeteMoon')
    for s in (-1.,1.):
        x=1.836*s
        y=2.664*s
        for v in (-1.,1.):post(m,x,2.664*v,4.401,.181)
        beam(m,(x,-2.674,3.843),(x,2.674,3.843))
        beam(m,(-1.84,y,3.843),(1.84,y,3.843))
        railing(m,(-1.794,y,0),(1.794,y,0),Y,wood='OldLacquer')
        drape(m,(-1.909,0.,3.667),(-1.909,y,3.667),.425,.523,'MountedWoad')
        lamp(m,-1.97,s*2.043,2.701,.761,'HoneySilk',False,.913)
        plank(m,'Elm',(-1.49,s*2.191,.479),(1.482,s*2.191,.479),.533,.158)
        for v in [-1,0,1]:
            m.box('OldLacquer',(1.129*v,s*2.191,.178),(.146,.468,.441))
    lattice(m,(1.836,-2.661,0.),(1.836,2.661,0.),3.85)
    curtains(m,(1.49,0.,3.728),Y,4.904,3.702,'Madder',.247,False)
    plaque(m,'有余香',(-1.996,0,3.662),180,.584)
    return m

def lantern_rod():
    m=Kit('FetePeaches')
    m.lathe('Grey',(0.,0.,0.),[(-.13,.414),(.188,.409),(.231,.359),(.255,.278),(.361,.255),(.442,.212)],8)
    m.post('OldLacquer',0.,0.,.41,3.428,.101,12,.079)
    for h in [.441,.618,2.857,3.648]:
        m.post('Burnished',0,0,h,.087,.123,11)
    m.melon('Brass',(0.,0.,3.818),.131,.131,.182,10,6)
    m.beam('Vermilion',(0.,-.699,3.433),(0.,.699,3.433),.123,.131)
    for s in (-1.,1.):
        m.beam('Brass',(0.,0.,2.923),(0.,s*.484,3.404),.054,.043)
        lamp(m,0.,s*.593,2.792,.857,'FlameSilk' if s<0. else 'HoneySilk',True,.321)
        lamp(m,0.,s*.593,1.989,.737,'JewelPaper',True,.624)
    return m

def crossing():
    m=Kit('FeteGarland')
    # A span over the middle flight. The outer cords show the same
    # catenary as the paper lamps, without overlapping the stair rails.
    for s in (-1.,1.):
        p=V((0.,s*5.072,.0))
        for j in (-1.,1.):
            m.beam('Vermilion',p+X*(j*.495),p+Z*1.532,.11,.142)
        block(m,'Stone',p+Z*.247,.688,.713,.321)
        m.rod('OldLacquer',p,p+Z*5.294,.125,10,.084)
        m.beam('Elm',p-X*.699+Z*4.694,p+X*.699+Z*4.694,.107,.132)
        m.melon('Burnished',p+Z*5.302,.131,.131,.165,10,5)
        for i in range(3):lamp(m,-.538,s*5.073,4.101-i*.78,.857,'JewelPaper',True,.398)
    for i,z,hue,dip in [(-.326,4.689,'HoneySilk',.526),(.273,5.144,'FlameSilk',1.583)]:
        for y in [-5.072,5.072]:
            m.beam('Elm',(0.,y,z),(i,y,z),.098,.102)
        m.cord('Cord',(i,-5.072,z),(i,5.072,z),dip,.017,24)
        for j in range(1,16):
            u=j/16.;k=.729 if j%2 else .507
            lamp(m,i,(u-.5)*10.144,z-4*u*(1.-u)*dip-k*.728,k,hue,(i>.0),.349)
    return m

def sampan():
    m=Kit('FetePaper')
    # Seven ribs hold the paper carp, with a separate head cast on
    # the street side. Lacquer shingles catch the light differently.
    for y in [-1.17,1.17]:
        block(m,'Stone',(0.,y,.122),.517,.577,.188)
        m.post('Vermilion',0.,y,.121,3.947,.068,8)
        m.rod('Burnished',(0.,y,3.813),(0.,y,4.327),.104,8,.018)
        m.box('Jade',(0.,y,2.16),(.156,.202,1.953))
        for z in arc(1.34,2.941,6):
            m.melon('Amber',(-.093,y,z),.079,.082,.101,9,4)
        m.beam('Brass',(0.,y,.442),(0.,y*.672,.893),.054,.071)
    m.beam('OldLacquer',(0.,-1.373,3.828),(0.,1.373,3.828),.138,.198)
    m.beam('OldLacquer',(0.,-1.154,.951),(0.,1.154,.951),.187,.089)
    drape(m,(0.,-1.164,1.13),(0.,1.164,1.13),.081,.633,'MountedMadder')
    m.rod('Brass',(0.,0.,3.881),(0.,0.,2.997),.024,7)
    return m

def urn():
    m=Kit('FetePlanter')
    profile=[(-.117,1.216),(.126,1.216),(.16,1.179),(.237,1.142),
             (.255,1.091),(.312,1.227),(.379,1.227),(.392,1.187),(.392,1.076),(.201,.991)]
    m.lathe('Gritstone',(0.,0.,0.),profile,16,smooth=False)
    m.lathe('ClayField',(0.,0.,0.),[(.331,1.081),(.323,.767),(.376,.007)],24)
    m.ring('Stone',(0.,0.,.214),1.16,.026,16)
    for i in range(42):
        a=i*2.398
        v=V((cos(a),sin(a),0.))
        r=m.rng.uniform(.483,1.)
        grass(m,v*r+Z*.332,.223,13)
        if i%2:m.melon('Moss',v*r+Z*.32,.163,.253,.081,8)
    return m

def trees():
    from bian_woodland import crown,ray
    m=Kit('FeteBlossom')
    rng=m.rng
    trunk=[V((x,y,z)) for x,y,z in [(0.,0.,-.266),(-.206,.139,.082),(-.31,.164,.767),
        (.081,.05,1.697),(.493,-.385,2.885),(.623,-.676,4.195),(.732,-.204,5.545)]]
    m.pipe('Bark',trunk,[.561,.491,.314,.265,.213,.179,.104],13)
    for i in range(13):
        d=ray(i*2.398+.8)
        tilt=d.cross(Z)
        if i%2==0:
            m.pipe('Bark',[trunk[2],d*.62+Z*.294,d*1.34-Z*.099],[.101,.087,.043],7)
        root=trunk[3+i%4]
        node=root+d*rng.uniform(.832,1.728)+Z*rng.uniform(.345,1.263)
        tip=node+d*rng.uniform(.643,1.717)+Z*rng.uniform(.37,1.019)
        m.pipe('Bark',[root,node,node.lerp(tip,.433)+tilt*.216,tip],[.14,.092,.076,.043],9)
        if i%3==1:
            p=node.lerp(tip,.5)+tilt*.171
            k=rng.uniform(.591,.879)
            lamp(m,p.x,p.y,p.z-k*1.376,k,'HoneySilk' if i%2 else 'FlameSilk',True,.994)
        for j in range(5):
            seed=tip+tilt*rng.uniform(-1.108,1.18)+Z*rng.uniform(-.224,.924)+d*rng.uniform(-.491,.572)
            m.rod('Bark',node.lerp(tip,.576),seed,.044,6,.014)
            crown(m,4431+i*173+j,seed,rng.uniform(.523,.974),'ElmSpray',7)
            for v in range(11):
                p=seed+d*rng.uniform(-.283,.291)+tilt*rng.uniform(-.439,.471)+Z*rng.uniform(-.347,.423)
                m.rod('Bark',seed,p,.017,5,.008)
                for q in range(3):
                    color=m.rng.choice(['Lotus','Lotus','PaperAsh','Peach'])
                    a=(i+q)*2.098+v*1.12
                    u=ray(a)
                    c=p+u*.074
                    # Small faceted petals set at differing angles.
                    m.melon(color,c,.071,.063,.061,5,3)
    return m

def pond():
    m=Kit('FetePool')
    for s in (-1.,1.):
        for x in [-2.2,-1.1,.0,1.1,2.2]:
            block(m,'Grey',(x,s*1.717,.292),1.092,.283,.419)
            block(m,'Stone',(x,s*1.717,.361),1.105,.325,.107)
        for y in arc(-1.277,1.277,4):
            block(m,'RiverFlag',(s*2.895,y,.349),.287,.631,.441)
        for i in range(9):
            x=m.rng.uniform(-2.632,2.657);y=s*m.rng.uniform(.807,1.448)
            m.melon('LotusLeaf',(x,y,.29),.215,.211,.034,9)
            if i%3==1:
                m.post('Bud',x,y,.194,.433,.014,6)
                for j in range(7):
                    p=V((x,y,.702))+V((cos(j*.899),sin(j*.899),0.))*.077
                    m.melon('Lotus',p,.056,.058,.121,7,3)
        for x in [-2.734,-2.292,-1.797]:
            grass(m,(x,s*1.453,.282),.214,11)
    m.box('Pond',(0,0.,.097),(5.776,3.412,.346))
    # Eroded island for the pine rock. Press the edges under the water.
    for x,y,h in [(-1.166,-.205,.43),(-1.622,-.282,.398),(-1.256,.292,.387)]:
        m.melon('Gritstone',(x,y,.214),.812,.56,h*.607,12)
    return m

def author():
    makers={n:(cap,n) for n in EAVES}
    makers.update({n+'Walk':(contact,n) for n in EAVES})
    makers.update(FeteArch=(main_gate,),FeteFruit=(shop,True),FeteTea=(shop,False),
                  FeteDawn=(stage,True),FeteSunset=(stage,False))
    makers.update(FeteWatch=(tower,),FeteMoon=(moon_house,),FetePeaches=(lantern_rod,),
                  FeteGarland=(crossing,),FetePaper=(sampan,),FetePlanter=(urn,),FeteBlossom=(trees,),FetePool=(pond,))
    for n,(fn,*args) in makers.items():
        if '--only' in sys.argv and n not in sys.argv:continue
        k=fn(*args)
        assert k.name==n
        yield k
