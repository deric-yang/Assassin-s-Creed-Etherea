"""Shop fronts and lights of the upper city.

Each bay has its own display, but shares a timber frame, lattice and
roof types with its neighbours. Size and pitch live in sunset_plan.
"""
from bian_mesh import *
from bian_goods import lamp,oil,cask,crate,fruit,pitcher,weave
from bian_crowns import capital,contact,CYMAS
from bian_upper import post,beam,lattice
from bian_twilight import table
from bian_dusk import drape,hanging
from bian_littoral import railing
from bian_revet import block,bond
from bian_precincts import plaque
from bian_fengle import plank
import sunset_plan as p
CYMAS.update(p.CAPS)
import sys

CUT=['Madder','Woad','Jade']
SCREEN=['Paper','HempPaper','Paper']
RED=['JewelPaper','FlameSilk','HoneySilk']
NAMES=dict(Gourds='瓜瓠',Eggshell='青瓷',Wares='香铺',Grass='花木',Moon='弦月',Horse='铜器',Pear='雪梨',
           Lantern='彩灯',Brocade='云锦',Peaches='甜果')

def window(m,u,v,z,h,style=0,closed=False):
    """Running sills with a different paper cut on each side."""
    a,b=V(u)+Z*z,V(v)+Z*z
    side=(b-a).normalized().cross(Z)
    n=max(2,round((a-b).length/(1.118 if style==1 else 1.664)))
    for j in range(n):
        P=a.lerp(b,j/n);Q=a.lerp(b,(j+1)/n)
        m.beam('OldLacquer',P+Z*.367,Q+Z*.367,.131,.746)
        m.beam('Elm',P+Z*(h-.238),Q+Z*(h-.238),.132,.486)
        m.beam('Lime' if closed else SCREEN[style],P+Z*(.5*h+.122),Q+Z*(.5*h+.122),.043,h-1.131)
        for y in [.134,.634,.768,.821,h-.594,h-.481]:
            sh='Burnished' if y in (.634,.821) else 'Elm'
            m.beam(sh,P+Z*y,Q+Z*y,.154,.024 if sh=='Burnished' else .083)
        for s in [0.,1.]:
            D=P.lerp(Q,s)
            m.beam('OldLacquer',D,D+Z*h,.121,.112)
        mid=P.lerp(Q,.5)+Z*(.5*h+.082)
        if closed:continue
        for k in range(1,5):
            d=P.lerp(Q,k*.2)
            m.beam('Elm',d+Z*.805,d+Z*(h-.54),.033,.109)
        for y in [1.026,1.24,h-.891]:
            m.beam('OldLacquer',P+Z*y,Q+Z*y,.107,.033)
        base=(Q-P).normalized()
        r=(Q-P).length*.27
        for s in (-1,1):
            c=mid+side*.069*s
            if style==1:
                for d in [-1.,1.]:
                    m.beam('Burnished',c-base*r,c+Z*(r*1.46*d),.04,.051)
                    m.beam('Burnished',c+base*r,c+Z*(r*1.46*d),.04,.051)
            else:
                m.ring('Elm',c,r,.037,12,side)
                if style==2:
                    m.ring('Burnished',c,r*.874,.017,12,side)
                    m.ring('Elm',c,r*.433,.039,8,side)

def body(i,raised=False):
    m=Kit(('BlazeBalcony' if raised else 'BlazeStreet')+str(i))
    w=2.385
    d=p.HALF
    h=p.FLOOR
    top=h-.281
    for s in [-1.,1.]:
        y=w*s
        # Leave a small joint between the gables of two adjacent shops.
        window(m,(-d,y,0.),(d,y,0.),.0,top,i,not raised and i!=1)
        for x in [-d,d]:
            post(m,x,y,top,.145)
        beam(m,(-d-.748,y,top),(d+.531,y,top),.302,.243,bool(i))
        for x in (-1.416,.015,1.417):
            m.beam('Elm',(x,y-.059,top-.219),(x,y*.624,top+.153),.141,.126)
    window(m,(d,-w,0.),(d,w,0.),0.,top,i,not raised)
    for x in (-d,d):
        beam(m,(x,-w,top),(x,w,top),.282,.306,bool(i))
        for z,dy,ht,mat in [(3.416,.181,.275,CUT[i]),(3.567,.22,.061,'Burnished'),
                            (3.616,.203,.127,'Elm')]:
            m.box(mat,(x,0.,z),(dy,2*w-.049,ht))
    if raised:
        m.box('Elm',(-.361,.0,-.104),(5.99,5.068,.243))
        window(m,(-1.691,-w,.0),(-1.691,w,.0),0.,top,i)
        # Parlour floor projects over the lower lane like a little stage.
        for y in [-2.115,-1.58,-.486,.486,1.58,2.115]:
            m.beam('OldLacquer',(-3.539,y,-.182),(-.187,y,-.182),.136,.168)
            m.beam('Burnished',(-3.563,y,-.199),(-3.475,y,-.199),.154,.127)
        for j,k in enumerate(['Elm','Burnished','OldLacquer']):
            m.box(k,(-3.363,.0,-.227+.08*j),(.136,5.06,.079))
        for t in [-1.,1.]:
            railing(m,(-3.233,2.341*t,.019),(-2.4,2.341*t,.019),Y*t,.902,'OldLacquer',False,False)
        railing(m,(-3.237,-w,.019),(-3.237,w,.019),-X,.953,'Vermilion',False,True)
        for j in [0,1]:
            a=V((-3.211,-w+j*w,3.873));c=a+Y*w
            drape(m,a,c,.27,.241,'MountedHemp' if i==2 else 'Mounted'+CUT[i],1.316*j)
        for j in [-1.,1.]:
            hanging(m,-3.141,j*1.891,3.674,.774,RED[i])
            lamp(m,-2.87,j*.725,2.695,.715,'HoneySilk',True,1.075)
    else:
        m.box('Brick',(.0,.0,-.056),(5.2,5.076,.214))
        for j in range(6):
            for k in range(5):
                block(m,'Stone' if (j+k)%3 else 'Grey',(-2.442+j*.879,-2.014+k*1.007,.126),
                      .869,.999,.104,.009)
        for s in [-1.,1.]:
            t=s*w
            # Very shallow open shutters, unblocked aisle and back counter.
            m.box('Elm',(-d,t*.945,1.661),(.275,.306,3.238))
            for j in range(5):
                m.box('Burnished',(-d-.127,t*.945,.437+.538*j),(.052,.344,.042))
            hanging(m,-2.901,t*.834,3.756,.739,RED[i])
            m.box('OldLacquer',(-2.81,t*.834,3.761),(.692,.109,.14))
        table(m,(-.125,.0,.126),3.29,.957,.74,'Elm')
        for s in [-1.,1.]:
            m.box('Madder' if not i else CUT[i],(-.642,s*.936,.524),(.028,.749,.619))
            for y in (-.327,.327):m.box('Burnished',(-.658,s*.936+y,.514),(.014,.02,.524))
        # Rows of shallow drawers and an open upper shelf.
        m.box('Elm',(2.003,.0,.555),(.67,4.452,.854))
        for j in range(8):
            for k in range(3):
                z=.276+k*.271;y=-1.932+j*.551
                m.box('Oak',(1.644,y,z),(.06,.517,.251))
                m.ring('Burnished',(1.581,y,z),.05,.011,9,X)
                m.rod('Brass',(1.618,y,z+.049),(1.563,y,z+.049),.019)
        for y in [-2.125,-.529,.718,2.125]:
            m.box('OldLacquer',(2.008,y,2.009),(.507,.08,2.046))
        for z in [.985,1.708,2.398,3.037]:
            m.box('Deck',(2.011,.0,z),(.748,4.468,.059))
            m.box('Burnished',(1.641,.0,z),(.028,4.521,.027))
        for i0 in [-1.,1.]:lamp(m,.877,i0*1.108,2.751,.926,'HoneySilk',False,1.068)
    m.box('Timber',(.0,.0,4.085),(5.04,5.087,.143))
    for k in range(9):
        y=(k-4)*.534
        m.beam('Jade' if i==2 else 'Elm',(-2.62,y,3.955),(2.517,y,3.955),.109,.115)
    return m

def stock(key):
    m=Kit('BlazeMerch'+key)
    opt=list(NAMES).index(key)
    m.rng.seed(opt*347)
    plaque(m,NAMES[key],(-2.601,.0,3.355),180.,.551)
    cols=['Tea','Celadon','Cloud','DeepCeladon','Hemp','Burnished','Jade']
    for j,z in enumerate([1.018,1.743,2.43]):
        for i in range(9):
            y=-1.761+i*.441
            if i in (3,6) or m.rng.random()<.136:continue
            if key in ['Brocade','Wares','Horse','Lantern'] and (j+i)%4:
                if key=='Lantern':
                    # Lanterns stand on little feet on the rear shelf.
                    u=.575 if j==0 else .541
                    lamp(m,1.943,y,z+u*.399,u,['HoneySilk','FlameSilk','FrostSilk'][i%3],True)
                    m.ring('Brass',(1.943,y,z+.018),.114,.017,9)
                else:
                    for l in range(2+(i+j)%2):
                        c=V((1.954,y,z+.069+l*.129))
                        k=CUT[(j+i+l)%3] if key=='Brocade' else 'Oak'
                        m.box(k,c,(.394,.333,.12))
                        m.box('Burnished',c-X*.203,(.024,.079,.067))
                continue
            pitcher(m,1.956,y,z,m.rng.uniform(.748,1.09),cols[(opt+j+i)%7],(2*j+i)%3)
    oil(m,-.258,-1.382,.868,1.074)
    if key=='Lantern':
        for i in range(5):
            y=(i-2)*.59
            hanging(m,-1.114,y,3.859,.821-.061*(i%2),['HoneySilk','FlameSilk','FrostSilk'][i%3])
    if key in ['Eggshell','Wares','Horse','Moon']:
        for i in range(4):
            pitcher(m,-.176,-1.023+i*.293,.87,.701,cols[(opt+i*2)%7],(i+opt)%4)
    if key in ['Gourds','Grass','Peaches','Pear']:
        weave(m,.039,-.772,.871,.625)
        fruit(m,-.061,-.184,.877,'Pear' if key in ['Grass','Pear'] else 'Peach',.849)
    if key=='Brocade':
        for j in range(6):
            c=V((-.061,-.638,.958+j*.15))
            m.rod(['Jade','Madder','Celadon','Hemp','Woad','Orange'][j],c-Y*.501,c+Y*.501,.08,12)
            for s in [-1.,1.]:m.ring('Burnished',c+Y*.294*s,.078,.008,12,Y)
    return m

def author():
    items={}
    for k in p.CAPS:
        items[k]=(capital,k)
        items[k+'Walk']=(contact,k)
    for j in range(3):
        for high in [True,False]:items[('BlazeBalcony' if high else 'BlazeStreet')+str(j)]=(body,j,high)
    for k in NAMES:items['BlazeMerch'+k]=(stock,k)
    for k,(fn,*args) in items.items():
        if '--only' in sys.argv and k not in sys.argv:continue
        m=fn(*args)
        assert m.name==k
        yield m
