"""The firebird arch, eight-sided paper tower, shaded garden and street
canopies. Distances are in metres at the foot of each building."""
from bian_mesh import *
from bian_sunset import window
from bian_upper import post,beam,lattice
from bian_precincts import plaque
from bian_twilight import table
from bian_littoral import railing
from bian_goods import lamp
from bian_dusk import drape,hanging
from bian_revet import block
from bian_fengle import plank
import sunset_plan as p
import sys

def ray(t):return V((cos(t),sin(t),0.))

def arch():
    m=Kit('BlazeArch')
    for s in (-1,1):
        y=s*6.155
        for q in (-1,1):
            x=q*1.9815
            # The timbers spring from separate carved blue stone shoes.
            block(m,'Rill',(x,y,.451),1.491,1.486,.517,.042)
            block(m,'Grey',(x,y,.576),1.37,1.369,.138,.025)
            post(m,x,y,15.39,.346,.575)
            under=V((x,y,4.784))
            for i in range(4):
                a=under+Z*(2.999*i)
                for z,d,k in [(-.221,.799,'OldLacquer'),(-.159,.839,'Burnished'),
                              (.094,.849,'OldLacquer'),(.188,.87,'Jade')]:
                    m.box(k,a+Z*z,(d,d,.079))
                for u in [-1.,1.]:
                    m.beam('Vermilion',a+Z*.031,a-X*u*.762+Z*.499,.196,.154)
            for z in (3.511,14.946):
                m.beam('Jade',(x,y,z-1.451),(x,y-s*2.097,z),.266,.303)
                m.beam('Burnished',(x,y,z-1.254),(x,y-s*1.76,z+.054),.306,.048)
            for z in [3.878,14.736]:
                m.beam('Vermilion',(x,y,z-1.528),(x-1.38*q,y,z),.184,.281)
            # A run of short gilded brackets below the high beam.
            if s<0:
                for z,d,b,k in [(3.777,.476,.387,'OldLacquer'),(4.116,.515,.217,'Jade'),
                                (4.296,.566,.073,'Burnished'),(14.737,.46,.356,'OldLacquer'),
                                (15.087,.562,.232,'Vermilion'),(15.25,.531,.086,'Burnished')]:
                    m.box(k,(x,0,z),(d,14.143,b))
                for j in range(15):
                    c=V((x-q*.147,-6.305+.896*j,14.441))
                    m.beam('Jade',c,c-Z*.476,.102,.124)
                    m.box('Burnished',c-Z*.359,(.171,.179,.129))
                a,b=V((x,-6.24,3.544)),V((x,6.24,3.544))
                for j in range(4):
                    for position in [j/4.,(j+1)/4.]:
                        c=a.lerp(b,position)
                        m.box('Burnished',c,(.371,.269,.15))
                plaque(m,'绮霞台',(x+q*.312,0,3.923),0. if q>0 else 180.,.796)
        for height in (3.857,7.119,11.44,14.883):
            x=2.827
            m.beam('Vermilion',(-x,y,height),(x,y,height),.263,.314)
            m.beam('Burnished',(-x,y,height+.116),(x,y,height+.116),.277,.071)
            m.beam('Jade',(x-.991,y,height-.113),(-x+.991,y,height-.113),.29,.091)
            for e in (-1,1):
                r=V((x*e,y,height))
                hanging(m,r.x,r.y,height-.141,1.139,'JewelPaper' if height<8. else 'FlameSilk')
        for a,d in [(4.106,6.97),(7.213,11.319),(11.402,14.667)]:
            for i in (-1,1):
                m.beam('OldLacquer',(-1.873,y,a if i>0 else d),(1.873,y,d if i>0 else a),.178,.201)
            m.rod('Burnished',(0.,y-.177*s,(a+d)*.5),(0.,y+.177*s,(a+d)*.5),.213,12)
        m.box('Elm',(0,y,9.248),(.39,.391,11.014))
        m.rod('Burnished',(0,y,9.474),(0,4.267*s,9.474),.162,12)
        m.rod('Burnished',(0,y-s*.311,3.954),(0,y-s*.311,14.793),.079,10)
        for c in (-1,1):
            for j in range(12):
                a=V((1.113*c,y,4.448+.861*j))
                m.box('Burnished',a+Y*(s*.051),(.274,.459,.133))
                lamp(m,a.x,a.y+s*.368,a.z-.317,.878,'HoneySilk',True,.015)
        if s<0:m.rod('Brass',(0,0,15.122),(0,0,13.673),.061)
        for u in arc(.0,1.,16):
            m.ring('Burnished',(-.173+u*.346,s*.117,14.242+u*.709),.087,.021,9,X if u*16%2>.5 else Y)
        m.box('Vermilion',(0,y,3.998),(4.068,.219,.273))
        for j in range(6):m.rod('Brass',(0,s*(.89+j*.871),3.853),(0,s*(.89+j*.871),4.392),.116,9)
        for z in [4.324,14.775]:
            m.box('Jade',(0,s*2.99,z),(.413,6.454,.219))
    centre=V((.0,.0,9.474))
    for z,k,r,w in [(0.,'OldLacquer',4.887,.153),(-.126,'Burnished',4.831,.044),
                    (.107,'Jade',4.956,.106),(.0,'Burnished',5.114,.063)]:
        m.ring(k,centre+X*z,r,w,112,X)
    for i in range(48):
        t=tau*(i+.5)/48.
        v=Y*cos(t)+Z*sin(t)
        a=centre+v*5.048
        for s in [-1,1]:
            u=a+X*.136*s
            m.rod('Elm',u-X*s*.071,u+X*s*.15,.192,8,.161)
            m.melon('HoneySilk' if i%3 else 'FlameSilk',u+X*s*.179,.147,.155,.155,9,5)
            m.ring('Burnished',u+X*s*.159,.163,.021,10,X)
        if i%4==0:m.rod('Jade',a-v*.144,a-v*.71,.076,6,.137)
    return m

def eave(m,radius,ht,k=0):
    # Eight hipped facets. Sweep tile rows up from the low eave. The
    # transverse curl sits on the hip rather than the entire ring.
    def pt(i,u,v):
        a,b=ray((i-.5)*tau/8),ray((i+.5)*tau/8)
        rim=a.lerp(b,u)
        side=abs(2*u-1.)
        return rim*(radius-v*1.728)+Z*(ht+v*(.589+.74*v)+.421*(1.-v)**1.283*side**2.667)
    for i in range(8):
        shell=[[pt(i,u,v) for u in arc(0,1,22)] for v in arc(0,1,9)]
        m.patch('Tile',shell,True,flip=True)
        below=[[p-Z*.134 for p in row]for row in shell]
        m.patch('Elm',below,False)
        for j in range(21):
            path=[pt(i,j/21.,v)+Z*.025 for v in arc(0,1,7)]
            m.pipe('Glaze',path,.049,5)
            m.melon('Jade',path[0],.07,.064,.061)
        for gap,r,shade in [(.028,.075,'OldLacquer'),(.123,.064,'Burnished'),(.217,.084,'Vermilion')]:
            m.pipe(shade,[pt(i,u,.0)-Z*gap for u in arc(0,1,10)],r,6)
        a=pt(i,0.,0.)
        m.pipe('Jade',[pt(i,0.,v)+Z*.101 for v in arc(0,1,9)],.129,7)
        m.pipe('Glaze',[a+Z*.068,a+Z*.204+ray((i-.5)*tau/8)*.241,
                                         a+Z*.716+ray((i-.5)*tau/8)*.347],[.141,.126,.014],6)
        lamp(m,a.x,a.y,a.z-.893,.961,'FlameSilk' if (i+k)%2 else 'HoneySilk',True,.531)
        m.beam('Elm',a-Z*.14,ray((i-.5)*tau/8)*2.851+Z*(ht-.268),.184,.176)

def drum():
    m=Kit('BlazeDrum')
    h=4.171
    # Two tiers of hot paper and muted mulberry paper with brass mullions.
    for i in range(8):
        u=ray((i-.5)*tau/8);v=ray((i+.5)*tau/8)
        a=u*2.678;b=v*2.678
        m.beam('OldLacquer',a+Z*.277,b+Z*.277,.367,.634)
        m.beam('Burnished',a+Z*.579,b+Z*.579,.417,.071)
        post(m,a.x,a.y,h,.171)
        window(m,a,b,.323,h-.378,i%3)
        m.beam('Elm',a+Z*(h-.131),b+Z*(h-.131),.232,.181)
        for c in [a.lerp(b,.269),a.lerp(b,.722)]:
            f=(c.normalized()*.277+c)
            hanging(m,f.x,f.y,h-.398,.825,'HoneySilk' if i%2 else 'FlameSilk')
        for r,z,w,k in [(3.764,.239,.143,'Glaze'),(3.566,.514,.231,'Vermilion'),(3.017,.665,.138,'Burnished')]:
            m.beam(k,u*r+Z*z,v*r+Z*z,w,.132)
    eave(m,4.288,3.412)
    return m

def base():
    m=Kit('BlazePlinth')
    # A colonnade surrounds the stone footing.
    for i in range(8):
        u=ray((i-.5)*tau/8);v=ray((i+.5)*tau/8)
        a=3.719*u;b=3.719*v
        for z,w,k,r in [(.043,.164,'Brick',3.098),(.237,.24,'Rill',3.041),(.514,.295,'Gritstone',3.021),(.701,.134,'Grey',3.076)]:
            m.beam(k,u*r+Z*z,v*r+Z*z,.362,w)
        post(m,a.x,a.y,4.209,.227)
        window(m,2.815*u,2.815*v,.706,3.667,2)
        m.beam('OldLacquer',a+Z*4.197,b+Z*4.197,.249,.296)
        m.beam('Burnished',a+Z*4.101,b+Z*4.101,.264,.041)
        drape(m,a+Z*3.951,b+Z*3.951,.314,.244,'MountedWoad',i,.172)
        c=3.621*u.lerp(v,.5)
        lamp(m,c.x,c.y,3.042,.968,'HoneySilk',False,.698)
    eave(m,4.713,4.047)
    return m

def shade():
    m=Kit('BlazeBower')
    for s in [-1,1]:
        for t in [-1,1]:
            post(m,s*2.274,t*3.593,4.995,.212)
            for j in [2.038,2.921]:
                m.beam('OldLacquer',(s*2.274,t*j,1.303),(s*2.274,t*j,4.766),.101)
            lattice(m,(s*2.274,t*1.817,.0),(s*2.274,t*3.493,.0),4.818)
        lattice(m,(-2.274,s*3.593,0.),(2.274,s*3.593,0.),4.775)
        beam(m,(s*2.274,-3.593,4.814),(s*2.274,3.593,4.814))
        beam(m,(-2.274,s*3.593,4.814),(2.274,s*3.593,4.814))
        a=V((-2.471,s*3.583,4.669));d=V((-2.471,0.,4.218))
        drape(m,a,d,.431,.323,'MountedMadder',s)
        hanging(m,-2.687,s*3.289,4.311,1.14,'HoneySilk')
        table(m,(.103,2.612*s,0.),2.347,1.028,.713,'OldLacquer')
        lamp(m,.127,s*1.711,3.647,1.366,'JewelPaper',True,.649)
    plaque(m,'听雪',(-2.618,.0,4.226),180.,.61)
    return m

def kite(red):
    """The same kite pennant marks the lodge and the eastern ridge.
    Y spans the outer rail. The two lights are suspended from bronze
    pinions. A swallow with a long split tail sits inside the sun ring.
    """
    m=Kit('BlazeCoral' if red else 'BlazeMint')
    silk='FlameSilk' if red else 'LagoonSilk'
    m.part='Saddle'
    m.post('Elm',0.,0.,.02,2.239,.06,10,.048)
    m.lathe('Burnished',(0.,0.,0.),[(.0,.124),(.057,.126),(.079,.097),(.137,.093),
               (.171,.118),(.214,.118),(.236,.081),(.345,.064)])
    m.post('OldLacquer',.0,.0,1.056,.974,.072,8)
    for a in [.781,.903,1.063,1.103,2.037,2.17,2.204]:
        m.post('Burnished',.0,.0,a,.032,.087)
    m.part='Pennants'
    for i in [-1,1]:
        m.beam('Elm',(0.,0.,2.093),(0.,i*.633,2.226),.078)
        m.rod('Burnished',(0.,0.,1.921),(0.,i*.651,2.206),.017)
        m.rod('Jade',(0.,0.,2.197),(0.,i*.706,2.324),.031,8,.009)
        m.ring('Burnished',(0.,i*.614,2.19),.056,.014,9,X)
        lamp(m,.0,i*.614,1.841,.555,silk,True,.155)
        for d in [.208,.336,.417,.5]:
            m.rod('Burnished',(0.,d*i,1.928+d*.421),(0.,d*i,2.195+d*.18),.013,6)
        m.rod('GoldCord',(0.,0.,2.244),(0.,i*.305,2.431),.012)
    m.part='Sun'
    for r,y in [(.422,.014),(.376,.008)]:m.ring('Burnished',(.0,.0,2.602),r,y,42,X)
    for k in range(20):
        t=tau*k/20.
        m.melon('Brass',(.0,.398*sin(t),2.602+.398*cos(t)),.017,.021,.021,6,3)
    m.part='Swallow'
    m.melon('Burnished',(.0,.0,2.619),.041,.058,.139,12,6)
    m.melon('Brass',(.0,.0,2.754),.041,.046,.048,9,5)
    m.post('Burnished',.0,.0,2.793,.053,.016,7,.002)
    for s in [-1,1]:
        m.beam('Brass',(.0,.011*s,2.562),(.0,.131*s,2.289),.027,.022)
        p=[(.0,s*a,b) for a,b in [(.024,2.659),(.119,2.702),(.213,2.747),(.354,2.669),(.411,2.56)]]
        m.pipe('Burnished',p,[.044,.049,.041,.023,.004],8,X)
        for j in range(5):
            a=.089+.047*j
            m.rod('Brass',(.0,s*a,2.691+.051*sin(j*.733)),
                  (.0,s*(a+.071),2.553-.047*sin(.671*j)),.03,7,.005)
    return m

def festoon(style):
    m=Kit('BlazeSpan'+str(style))
    width=8.23 if style==0 else 5.217
    h=5.237 if not style else 4.302
    for s in [-1.,1.]:
        c=V((0.,s*width*.5,0.))
        m.lathe('Gritstone',c,[(-.025,.299),(.349,.299),(.412,.203),(.479,.183)],10)
        m.rod('Vermilion',c+Z*.436,c+Z*(h+.336),.107,12,.079,True)
        for y in [.447,1.062,h-.661,h-.079,h+.205]:
            m.lathe('Burnished',c+Z*y,[(.0,.121),(.052,.129),(.081,.117)],9)
        m.melon('Brass',c+Z*(h+.381),.143,.143,.174,10)
        m.beam('OldLacquer',c-X*.881+Z*h,c+X*.868+Z*h,.123,.118)
        hanging(m,c.x-.721,c.y,h-.109,1.031 if not style else .816,'FlameSilk')
    a=V((.0,-width*.5,h));b=V((.0,width*.5,h))
    for j in [0,1,2]:
        off=X*.378*(j-1)
        n=12 if not style else 8
        dip=.692+.188*j
        m.cord('Cord',a+off,b+off,dip,.021,18)
        for k in range(n):
            t=(k+.5)/n
            c=a.lerp(b,t)+off-Z*(t*(1.-t)*4*dip)
            lamp(m,c.x,c.y,c.z-.212,.404 if j!=1 else .541,
                 ('JewelPaper','Amber','FlameSilk','HoneySilk')[(k//2+2*j)%4],True,.131)
    return m

def author():
    parts={'BlazeArch':(arch,),'BlazeDrum':(drum,),'BlazePlinth':(base,),
           'BlazeBower':(shade,),'BlazeCoral':(kite,True),'BlazeMint':(kite,False),
           'BlazeSpan0':(festoon,0),'BlazeSpan1':(festoon,1)}
    for k,(fn,*args) in parts.items():
        if '--only' in sys.argv and k not in sys.argv:continue
        m=fn(*args)
        assert k==m.name
        yield m
