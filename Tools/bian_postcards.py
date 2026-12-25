"""Furniture and loose leaves for the six tales.

The installations are static joinery with ordinary collision. Each loose
arrangement shares its base's pivot and is selected by the live narrative
state, including meeting the same witnesses after crossing an ending.
"""
from bian_mesh import Kit,V,X,Y,Z,tau,cos,sin,arc,pi,mid,each
from bian_studio import cup,saucer,lamp,tassel,vase
from bian_fixtures import glyph,scroll
from posts import notes


# A label must agree with the incised letters to the millimetre.
# Never let a flag's wind or a flying paper's world offset move it.
class PrintKit(Kit):
    FIXED={'Woad':'Reserve','Hemp':'Cream','Madder':'Cinnabar',
           'Petition':'Cloud','Mist':'Porcelain','FreshWater':'Celadon'}

    def face(self,key,idx,uv=None,smooth=False):
        super().face(self.FIXED.get(key,key),idx,uv,smooth)


def title(m,phrase,p,size,key='Ink',horizontal=False):
    for i,ch in enumerate(phrase):
        q=V(p)+(.5*(len(phrase)-1)-i)*size*1.092*(X if horizontal else Z)
        glyph(m,ch,q,X,Z,size,key)


def leaf(m,p,w,h,body='Petition',trim='Hemp',hook=True):
    q=V(p)
    m.box(body,q-Y*.008,(w,.016,h))
    for s in [-1,1]:
        m.box(trim,q+X*s*(w*.5-.022)+Y*.002,(.006,.003,h-.028))
        m.box(trim,q+Z*s*(h*.5-.018)+Y*.002,(w-.038,.003,.006))
        if hook:m.rod('Burnished',q+X*w*.405*s+Z*(h*.5-.038),
                       q+X*w*.405*s+Z*(h*.5-.038)+Y*.019,.011,8)


def seal(m,p,s=.074):
    q=V(p)
    m.box('SealingWax',q,(s,.008,s))
    for a in (-1.,1.):
        m.box('Peach',q+Y*.005+X*a*s*.387,(.05*s,.003,.813*s))
        m.box('Peach',q+Y*.005+Z*a*s*.391,(.857*s,.003,.051*s))
    glyph(m,'印',q+Y*.007,X,Z,s*.599,'Hemp')


def bow(m,p,s=.1,dye='Madder',ends=True):
    q=V(p)
    for f in (-1.,1.):
        m.pipe(dye,[q+X*f*s*(sin(t)*.85+.354*(sin(t)**3))+Y*.28*s*sin(3*t)+
                    Z*s*(.58*sin(t)+.277*sin(t*2)) for t in arc(0,pi,16)],s*.136,5)
        if ends:
            r=q+(X*f*.52-Z*1.33)*s
            m.beam(dye,q,r,s*.398,s*.079,Y)
            m.beam('Ochre',r-Z*s*.094,r+Z*s*.108,s*.409,s*.091,Y)
    m.melon('Cinnabar',q,s*.28,s*.268,s*.318)


def aprons(m,w,d,h,frame='Elm',inlay='Brass',top='OldLacquer',z=0.):
    for f in (-1.,1.):
        x=f*(w*.5-.102);y=f*(d*.5-.063)
        for g in (-1.,1.):
            t=V((x,y*g,z))
            m.box(frame,t+Z*h*.5,(.086,.083,h))
            for v in (.041,h*.34,h-.152):m.box(inlay,t+Z*v,(.097,.094,.029))
            m.box(frame,t+Z*(h-.18)-X*.078*f,(.181,.06,.082))
            m.rod(frame,t+Z*(h-.216)-X*.047*f,t+Z*(h-.108)-X*.219*f,.026)
        m.box(frame,(x,0,z+.248*h),(.081,d-.09,.048))
        m.box(frame,(0,y,z+h-.103),(w-.109,.056,.114))
        m.box(inlay,(0,y+f*.031,z+h-.137),(w-.257,.006,.008))
    m.box(top,(0,0,z+h-.031),(w+.04,d+.014,.062))
    m.box(inlay,(0,0,z+h-.048),(w+.044,d+.024,.013))


def coin(m,p,r=.062,dye='Brass',face=False):
    q=V(p)
    for i in range(12):
        def step(j,b):
            a=(j+.5)*tau/12
            x,y=cos(a),sin(a)
            n=r*.327/max(abs(x),abs(y)) if b else r
            return q+(x*X+y*(Z if face else -Y))*n
        n=(Y if face else Z)*r*.105
        m.profile(dye,[[step(j,False)-n,step(j,True)-n,step(j,True)+n,step(j,False)+n] for j in (i,i+1)])
    m.ring('Burnished',q+n,r*.907,r*.046,16,Y if face else Z)


def braid(m,a,b,n=9):
    t=V(b)-V(a)
    u=t.normalized()
    v=u.cross(X if abs(u.x)<.87 else Y).normalized()
    w=u.cross(v)
    m.rod('Straw',a,b,.017)
    for i in (1.,-1.):
        m.pipe('Hemp',[mid(a,b,k)+(v*cos(k*tau*n)+w*sin(k*tau*n))*i*.014
                       for k in arc(0,1,n*6)],.008,4)


def list_frame(m):
    for f in [-1.,1.]:
        x=f*1.321
        m.box('Gritstone',(x,0,.083),(.389,.586,.177))
        m.lathe('Grey',(x,0,.164),[(0,.186),(.07,.18),(.096,.136),(.101,.125),(.172,.105)],12)
        m.post('OldLacquer',x,0,.301,2.205,.103,12)
        for z in (.368,2.31):m.post('Burnished',x,0,z,.04,.111,14)
        for i in range(3):m.box('Vermilion',(x,0,2.222+i*.092),(.306+i*.139,.297+i*.174,.106))
        m.beam('Elm',(x-.391,0,2.403),(x+.391,0,2.403),.144,.102)
        m.ring('Brass',(x,.112,1.393),.081,.014,16,Y)
        tassel(m,(x,.154,1.36),.396,'Madder',.04)
        # Side notices circulate regardless of the candidates' names.
        scroll(m,(f*.927,-.02,1.397),X,.349,1.055,
               '明伦堂' if f>0 else '春课', 'OldLacquer','Hemp')
    m.box('Timber',(0,-.094,1.378),(2.662,.078,1.756))
    for i in range(18):
        m.box('Elm' if i%3 else 'Timber',((i-8.5)*.132,-.047,1.375),(.128,.016,1.748))
    for z in (.511,2.252):
        m.box('Vermilion',(0,-.023,z),(2.866,.159,.137))
        m.box('Brass',(0,.057,z),(2.853,.017,.029))
    # Two pitches of round tile, raised ends, three ridge beads.
    for side in (-1.,1.):
        for i in range(33):
            x=(i-16)*.101
            k=(i/16.-1.)**6
            a=(x,0,2.812+.086*k);b=(x,.484*side,2.612+.171*k)
            m.beam('Glaze',a,b,.113,.048)
            m.rod('Tile',a,b,.049,8)
            m.melon('Glaze',b,.051,.012,.051,10)
        for f in (-1.,1.):
            m.pipe('Tile',[(1.62*f,0,2.923),(1.62*f,.43*side,2.852),
                           (1.64*f,.5*side,2.903)],[.091,.077,.037])
    m.rod('Glaze',(-1.657,0,2.89),(1.657,0,2.89),.104,10)
    for x in (-1.541,0.,1.541):m.melon('Burnished',(x,0,3.015),.068,.068,.102)
    m.box('OldLacquer',(0,.148,2.411),(1.027,.097,.387))
    leaf(m,(0,.203,2.411),.987,.356,'Ink','Brass',False)
    title(m,'揭帖',(0,.212,2.403),.227,'Burnished',True)
    for x in (-.841,.841):bow(m,(x,.143,2.26),.133)


def bill(m,k):
    if k=='start':
        leaf(m,(0,.012,1.393),1.394,1.395,trim='Straw')
        title(m,'候榜',(0,.024,1.511),.237,'Glaze')
        for v in (-1,1):
            for i in range(3):
                m.box('Straw',(v*(.239+.154*i),.022,1.392),(.006,.004,1.296))
        for i in range(6):m.melon('Porcelain',(.35+i*.022,.023,1.858),.014,.016,.022-i*.002)
        title(m,'芸窗东',(-.445,.024,.849),.086,'Russet',True)
        q=V((-.312,.036,.753))
        m.pipe('Ink',[q+V((0,0,.016)),q-X*.237,q-X*.255+Z*.237,q-X*.189+Z*.283,q-X*.149+Z*.237],
                 [.001,.004,.003,.006,.002],4)
        for i in range(4):
            dot=q+V((-.154+.014*cos(i),0,.243+.01*sin(i)))
            m.melon('Paper' if i%2 else 'Cloud',dot,.015,.014,.02,6,4)
        seal(m,(.544,.022,.864))
    if k=='his':
        leaf(m,(0,.007,1.386),1.355,1.417,'Madder','Burnished')
        title(m,'卢纶',(.154,.019,1.437),.372,'Paper')
        title(m,'春试第一',(.477,.019,1.625),.173,'Burnished')
        title(m,'卢纶之妹',(-.326,.019,1.244),.138,'Paper')
        glyph(m,'纟',V((-.326,.019,.872)),X,Z,.131,'Vermilion')
        for i in range(16):
            m.melon('DrySilk',(-.337+sin(i*1.2)*.057,.018+i*.00021,.852+i*.009),.041,.012,.022,8,3)
        # Print ridges in successive arcs obscure the left radical. No
        # moving particles, so they stay attached at inspection distance.
        for i in range(6):
            top=V((-.337+.014*i,.039+i*.00027,.914))+Z*(i*.114)
            for j in range(4):
                r=.017+j*.007+i*.002
                m.pipe('Glaze' if i<3 else 'Vermilion',
                       [top+X*cos(t)*r+Z*sin(t)*r*1.36 for t in arc(-.73,2.81+i*.2,13)],.0014,4)
        seal(m,(.472,.021,.873),.144)
        for f in (-1,1):bow(m,(.567*f,.08,1.941),.109)
    if k=='her':
        leaf(m,(-.412,.041,1.39),.421,1.397)
        title(m,'新生',(-.411,.051,1.874),.139,'Russet')
        title(m,'卢绣',(-.411,.051,1.268),.243)
        seal(m,(-.411,.054,.874),.138)
        leaf(m,(.26,.022,1.387),.797,1.139,'Cloud','Vermilion')
        title(m,'二',(.258,.031,1.419),.349)
        m.pipe('SealingWax',[(.257+.316*sin(t),.036,1.408+.349*cos(t)+.012*t)
                            for t in arc(0,6.61,41)],[.008+.004*sin(t) for t in arc(0,5,41)])
        title(m,'好',(.517,.034,.984),.117,'Cinnabar')
    if k=='both':
        leaf(m,(0,.016,1.762),1.333,.602,'Hemp')
        title(m,'夜课传书',(0,.023,1.818),.234,'Ink',True)
        title(m,'学钱一枣',(.016,.024,1.568),.095,'Russet',True)
        m.box('Elm',(0,.194,.921),(1.108,.437,.107))
        for s in (-1,1):
            m.box('Oak',(.527*s,.194,1.118),(.069,.437,.329))
            m.box('Timber',(0,.213+s*.179,1.093),(1.073,.069,.292))
        for i in range(6):
            q=V(((i%3-1)*.299,.103+i//3*.095,1.233+sin(i*4)*.061))
            leaf(m,q,.311,.261,'Cloud' if i%2 else 'Petition','Oak',False)
            if i!=4:seal(m,q+Y*.009,.043)
        for i in range(7):
            p=V(((i-3)*.106,.244,.957))
            m.melon('Madder',p,.043,.053,.042)
        leaf(m,(.102,.264,1.358),.316,.202,'Cloud','Hemp',False)
        m.pipe('Straw',[(-.044,.271,1.43),(.08,.273,1.312),(.251,.271,1.428)],.004)
        for i in (0,1):m.melon('Russet',(.086+i*.042,.274,1.324+i*.01),.013,.006,.024)
        bow(m,(.01,.454,1.089),.094,'Woad')


def stele_frame(m):
    m.box('Gritstone',(0,0,.104),(1.764,.608,.208))
    m.box('Grey',(0,0,.218),(1.638,.517,.05))
    m.box('Gritstone',(0,0,.331),(1.58,.458,.18))
    m.box('Stone',(0,0,.46),(1.746,.606,.084))
    m.box('Rill',(0,0,.508),(1.268,.393,.023))
    for x in (-.739,.739):
        m.lathe('Bark',(x,0,.495),[(0,.133),(.026,.128),(.048,.08),(.144,.064),(.283,.053),(.369,.086),(.39,.119)],10)
        lamp(m,(x,0,.874),.431)
    for i in range(14):
        m.melon('Glaze',((i-6.5)*.098,.239,.326),.02,.012,.029,7,3)


def last_tally():
    """Pivot at the centre of the brass spindle. +Y faces the visitor."""
    m=PrintKit('CharcoalTally')
    m.part='Pale offcut'
    outline=[(-.036,-.093),(-.030,-.1),(.021,-.1),(.035,-.096),(.035,-.067),
             (.032,-.063),(.030,-.053),(.033,-.049),(.035,-.045),(.035,.079),
             (.029,.097),(-.024,.097),(-.036,.087)]
    m.profile('Cream',[[V((x,y,z)) for x,z in outline] for y in (.008,-.008)])
    for side in (-1.,1.):
        for dx in (-.029,.029):
            m.box('ReedOil',(dx,.00825*side,.021),(.0016,.001,.124))
        m.box('Brass',(0,.00815*side,.081),(.057,.0017,.004))
        m.box('Brass',(0,.00815*side,-.088),(.052,.0017,.004))
    title(m,'无闻',(0,.009,.001),.042,'Ink')
    for z in (-.102,.10):m.ring('Brass',(0,0,z),.007,.0026,9,Z)
    m.part='Print under the grain'
    # A thumbprint with interrupted curved ridges and a shallow nail nick.
    # Use fixed surfaces on the reverse. Even a small WPO detaches the ink.
    m.melon('SealingWax',(.001,-.0081,.002),.021,.0015,.035,19,8)
    for j in range(12):
        w=.003+.00136*j;h=.004+.00241*j
        def ridge(t):
            a=.003+.008*sin(3*t)
            return (.001+w*(cos(t)+a)+.002*sin(t),-.00979,.004+h*sin(t)-.0026*cos(2*t))
        m.pipe('Cinnabar',[ridge(t) for t in arc(.21+j*.07,4.94+.72*sin(j),24)],.00073,4)
        if j%3:m.pipe('Russet',[ridge(t) for t in arc(5.93,6.43+j*.042,7)],.00081,4)
    for shift in (-.001,.001):
        m.pipe('Oak' if shift>0 else 'Hemp',[(.031+.012*cos(t),-.00851,-.055+shift+.009*sin(t))
               for t in arc(pi*.59,pi*1.48,11)],.00121,5)
    return m


def charcoal(m):
    q=V((-.086,.015,.525))
    m.part='Wicker'
    m.lathe('Straw',q,[(0,.327),(.081,.35),(.363,.479),(.371,.461),(.217,.361)],22,.546)
    for i in range(22):
        x=cos(tau*i/22);y=sin(tau*i/22)
        m.rod('Oak',q+V((.323*x,.182*y,0)),q+V((.47*x,.254*y,.39)),.011)
    for j in range(9):
        m.pipe('Hemp' if j%3 else 'Straw',[q+V(((.35+.016*j+.008*cos(11*t+pi*j))*cos(t),
               (.195+.0092*j+.008*cos(11*t+pi*j))*sin(t),.064+j*.039))
               for t in arc(0,tau,66)],.0148,6)
    for j in (-1,1):
        m.pipe('Oak',[q+V(((.476+.007*cos(t*41))*cos(t),(.261+.007*sin(t*41))*sin(t),
                      .386+j*.007*sin(41*t))) for t in arc(0,tau,164)],.009,5)
    m.part='Charcoal and ash'
    for i in range(27):
        w=.327*(1.-i/29.)**.5
        p=q+V((w*cos(2.4*i),w*.49*sin(2.4*i),.305+i*.006))
        end=p+V((.048*sin(i),.035*cos(i),m.rng.uniform(.085,.149)))
        # Split charcoal into thin, irregular flaked layers with a pale
        # fracture on the short end and darker splits running down its grain.
        axis=(end-p).normalized()
        u=Y.cross(axis).normalized();v=axis.cross(u)
        bark=[(.048+.015*sin(4.61*j+i)+.009*cos(j*1.87+i*.8))*
              (u*cos(j*tau/10.+i)+v*sin(j*tau/10.+i)) for j in range(10)]
        stages=[]
        for length,r in ((0,1.19),(.31,1.22),(.73,1.06),(.96,1.),(1.,.88)):
            base=p.lerp(end,length)
            stages.append([base+delta*r*(1.+.071*sin(length*9.+j+i))
                           +axis*(length*.014*sin(j*1.03+i*2.23)) for j,delta in enumerate(bark)])
        m.profile('Ink' if i%6 else 'Charred',stages)
        for j in range(0,10,2):
            edge=[row[j] for row in stages[1:]]
            m.pipe('Ink' if (j+i)%4 else 'FiredClay',edge,.0027,4)
            a=stages[-1][j]
            m.rod('FiredClay' if j%3 else 'Ink',a,end.lerp(a,.13)+axis*.002,.0031,4,.0007)
        if i%3!=1:
            for j in range(5):
                e=stages[-1][(3*j)%10]
                m.melon('Gritstone' if j%4 else 'Grey',e,m.rng.uniform(.002,.005),.005,.003,5,3)

    m.part='Eleven receipts'
    m.box('Oak',(.012,-.112,1.092),(1.176,.068,.491))
    m.box('Timber',(.012,-.072,1.333),(1.201,.037,.024))
    m.box('Timber',(.012,-.072,1.08),(1.201,.037,.021))
    for i in range(11):
        x=(i-5.5)*.089
        z=1.206+m.rng.uniform(-.008,.006)
        m.box('Charred' if i%3 else 'Bark',(x,-.061,z),(.067,.04,.191))
        m.melon('Brass',(x,-.034,z+.07),.011,.008,.011)
        # The household tally is incised rather than painted on the backing.
        title(m,'一二三四五六七八九十'[i] if i!=10 else '十一',(x,-.039,z-.006),.042,'Hemp')
        m.melon('SealingWax',(x,-.04,z-.069),.011,.002,.017,9,5)
    for x in (-.489,.487):m.box('Elm',(x,-.13,.839),(.078,.068,.635))
    # A clear axis for the movable twelfth token. Radius 37 mm with a
    # 55 mm standoff. The two brackets stop outside its sweep.
    for s in (-1.,1.):
        m.box('Brass',(.4895,-.048,1.206+s*.116),(.032,.078,.009))
        m.rod('Iron',(.4895,-.021,1.206+s*.084),(.4895,-.021,1.206+s*.125),.0045,7)
    m.rod('Iron',(-.547,-.076,1.24),(-.547,.017,1.24),.011,7)
    for i in range(2):
        m.pipe('Straw',[(-.547+(.026+i*.014)*cos(t),.006+i*.014,1.108+.141*sin(t))
                        for t in arc(0,tau,27)],.008,5)


def oath(m,k):
    if k=='keep':
        charcoal(m)
        return
    m.box('Stone',(0,-.032,1.177),(1.031,.309,1.332))
    m.box('Lime',(0,.117,1.18),(.814,.024,1.216))
    for s in (-1,1):
        m.box('Grey',(.465*s,.134,1.168),(.091,.051,1.326))
        m.box('Haze',(s*.419,.138,1.166),(.018,.051,1.32))
    m.box('Gritstone',(0,-.004,1.862),(1.121,.417,.122))
    m.melon('Stone',(0,.012,1.907),.505,.194,.239,22,7)
    for j in range(3):
        m.ring('Haze',((j-1)*.256,.185,1.957),.061,.02,16,Y)
    if k=='start':
        title(m,'义士',(.228,.139,1.397),.206)
        title(m,'救下十二户',(.018,.139,1.286),.117)
        title(m,'无一人遇难',(-.183,.139,1.286),.119,'Russet')
        for x in (-.319,-.102,.119,.351):m.box('Grey',(x,.133,1.231),(.004,.004,.959))
        for i in range(12):
            x=.269-i*.05
            m.box('Russet',(x,.134,.728),(.041,.006,.063))
            if i!=11:m.melon('Cinnabar',(x,.142,.726),.014,.004,.021,8,3)
        braid(m,(-.539,.217,.541),(.214,.238,.536))
        for i in range(3):m.ring('Straw',(.19+i*.032,.242,.551),.045,.017,13,X)
        braid(m,(.282,.244,.545),(.399,.392,.229),4)
        m.melon('Ink',(.419,.393,.239),.019,.023,.048)
        # The tag can be read once the braid is turned towards the viewer.
        leaf(m,(-.083,.384,.353),.557,.163,'Hemp','Russet',False)
        title(m,'佛窟侧龛',(-.084,.399,.351),.091,'Ink',True)
        m.rod('Straw',(-.323,.395,.412),(-.304,.241,.55),.009)
        for i in range(4):
            m.pipe('Straw',[(.36,.336,.354),(.403,.392,.266),(.404+i*.015,.414,.214),
                            (.396+i*.015,.419,.182-.009*sin(i))],.005,5)
        m.melon('Straw',(.42,.414,.241),.009,.005,.024)
    if k=='break':
        # On the chisel bed only two strokes and a powdered vertical trough
        # remain. Keep all twelve bindings in view around the point of loss.
        title(m,'义士',(.246,.14,1.493),.139,'Grey')
        title(m,'十二户联名',(-.319,.14,1.19),.061,'Ink')
        m.part='Ground inscription'
        m.box('Cloud',(.041,.13,1.217),(.304,.003,.829))
        for i in range(48):
            z=.824+i*.01624
            a=-.074+.024*sin(i*1.39)+m.rng.uniform(-.039,.035)
            b=.105+.032*cos(i*1.4)+m.rng.uniform(-.042,.035)
            # Broken, shallow strokes, some with a clean upper lip.
            centre=.026+.024*sin(i*2.73)
            dz=.017*sin(i*3.83)
            m.rod('Lime' if i%3 else 'Cloud',(a,.132,z),(centre,.132,z+dz),.0059,5,.002)
            m.rod('Cloud' if i%5 else 'Haze',(centre,.132,z+dz),(b,.132,z+.018*cos(i)),.0031,4,.001)
            if not i%4:
                m.melon('Lime',(a,.133,z),.018,.004,.012,7,3)
        m.part='Mallet and warrant'
        m.rod('Elm',(-.228,.198,.819),(.238,.199,1.64),.036,12,.029)
        m.rod('Oak',(.064,.209,1.701),(.386,.209,1.529),.091,12,.092)
        for t in (.08,.93):
            p=V((.064,.209,1.701)).lerp(V((.386,.209,1.529)),t)
            m.ring('Iron',p,.093,.007,19,V((.322,0.,-.172)))
        m.rod('Cream',(-.43,.189,.767),(-.16,.188,.842),.042,11)
        for a in (.16,.63,.78):
            m.ring('Russet',V((-.43,.189,.767)).lerp(V((-.16,.188,.842)),a),.043,.006,12,V((.27,0.,.075)))
        m.box('Cinnabar',(-.271,.228,.806),(.051,.006,.051))
        m.part='Twelve knots'
        # Each lashing continues around both rear corners. Its six real
        # cross ties lie ON the twisted main line rather than in mid-air.
        for row in range(2):
            h=.908+.561*row
            def knot_x(x):
                y=.265-.053*(abs(x)/.544)**2
                return V((x,y,h+x*(.179 if not row else -.141)))
            pts=[knot_x(t) for t in arc(-.526,.526,83)]
            for i in range(3):
                stem=[p+V((0,.009*cos(2.09*i+67*p.x),.009*sin(2.09*i+67*p.x))) for p in pts]
                m.pipe('Hemp' if i==0 else 'Straw',stem,.0118,6)
            p=pts[0];q=pts[-1]
            m.pipe('Straw',[p,(-.546,.172,p.z),(-.554,-.197,p.z),(-.513,-.218,p.z),(.511,-.218,q.z),
                           (.551,-.182,q.z),(.549,.151,q.z),q],.0216,8)
            if not row:
                # Bind the folded order to the lower line and stop the
                # haft from sliding under the rope.
                for t in (.16,.78):
                    a=V((-.43,.189,.767)).lerp(V((-.16,.188,.842)),t)
                    b=knot_x(a.x)
                    for dx in (-.003,.003):
                        m.pipe('Russet',[a+V((dx,-.041,.0)),b+V((dx,-.022,.008)),
                            b+V((dx,.0,.024)),b+V((dx,.025,.006)),a+V((dx,.043,.0)),
                            a+V((dx,.02,-.041)),a+V((dx,-.025,-.038)),a+V((dx,-.041,.0))],.0037,5)
            for col in range(6):
                c=knot_x(-.443+.176*col)
                a=m.rng.uniform(0,tau)
                for shift in (-1,1):
                    key='Hemp' if (col+row)%4==1 else 'Straw'
                    m.pipe(key,[c+V((.018*shift*cos(t+a),.039*cos(t),.038*sin(t)+.003*cos(2.*t)))
                                for t in arc(0,tau,20)],.0087,6)
                # The short, parted, frayed ends fall outside the turns.
                d=.036*m.rng.uniform(.51,1.13)
                for s in (-1,1):
                    end=c+V((s*d,.053,-m.rng.uniform(.042,.083)))
                    m.pipe('Hemp',[c+V((0,.034,.012)),c+V((s*.008,.051,-.013)),end],.006,5)
                    for j in range(3):
                        m.rod('Straw',end,end+V((.004*(j-1),.004*sin(j),-.014)),.002,4,.0006)
        m.ring('Brass',(-.226,.213,.816),.033,.007,16,Y)
        for i in range(60):
            m.melon('Cloud' if i%4 else 'Porcelain',(m.rng.uniform(-.196,.289),m.rng.uniform(.148,.272),.526),
                    m.rng.uniform(.009,.029),.012,.011,6,3)
    if k=='named':
        title(m,'阿秀',(.251,.14,1.485),.156)
        title(m,'小满',(.064,.14,1.485),.151)
        title(m,'买瓜十二斤',(-.118,.14,1.427),.086)
        title(m,'欠三文',(-.245,.14,1.442),.083,'SealingWax')
        for x in (-.321,-.184,-.048,.159,.347):m.box('Russet',(x,.133,1.408),(.004,.004,.58))
        m.box('Russet',(0,.132,1.086),(.678,.005,.006))
        # The later reply runs in the reader's familiar left-to-right
        # direction. Leave the vertical names and the original debt intact.
        title(m,'小满给无闻留一片'[::-1],(-.008,.14,.978),.073,'Ink',True)
        title(m,'别挑有籽的'[::-1],(-.095,.14,.853),.074,'Ink',True)
        title(m,'这回换我记得你们'[::-1],(0,.14,.704),.068,'Russet',True)
        seal(m,(.195,.141,.852),.061)
        for i in range(3):
            # Thin square-holed cash rests flat on the projecting stone.
            shelf=.522
            c=V((-.19+.184*i,.214+.016*cos(2*i),shelf))
            coin(m,c,.062)
            for side in (-1,1):
                m.box('Burnished',c+V((side*.022,0,.007)),(.0025,.043,.0017))
                m.box('Burnished',c+V((0,side*.022,.007)),(.047,.0025,.0017))
        m.rod('Bamboo',(.302,.163,.529),(.52,.195,1.197),.017)
        m.rod('Cream',(.31,.173,.568),(.295,.163,.505),.02,7,.002)


def vanity_frame(m):
    aprons(m,1.64,.707,.871,'DrySilk')
    m.box('Timber',(0,0,.633),(1.58,.596,.319))
    for f in (-1.,1.):
        x=.378*f
        leaf(m,(x,.313,.618),.733,.252,'OldLacquer','Burnished',False)
        m.rod('Brass',(x,.312,.667),(x,.347,.667),.013)
        m.ring('Burnished',(x,.348,.631),.04,.008,11,Y)
        p=V((.651*f,-.158,.874))
        vase(m,p,.317 if f<0 else .276,'Glaze' if f<0 else 'Celadon',True)
        for k,dye in enumerate(('SealingWax','Reserve','Brass')):
            q=V((x*1.649,.114,.874+.062*k))
            m.rod(dye,q,q+Z*.059,.111,17)
            m.ring('Burnished',q+Z*.033,.111,.003,18)
        m.post('Bamboo',x*1.65,.116,1.055,.041,.031)
    m.box('Burnished',(0,-.133,.923),(.534,.177,.077))
    m.box('DrySilk',(0,.039,.877),(.936,.524,.008))


def rosette(m,p,r):
    for j in range(9):
        a=j*tau/9
        b=p+(X*sin(a)+Z*cos(a))*r*.695
        m.melon('Peach' if j%2 else 'Madder',b,r*.374,r*.214,r*.45)
    m.melon('Burnished',p+Y*.022,r*.486,r*.22,r*.48)


def vanity(m,k):
    p=V((0,-.069,1.362))
    if k=='meal':
        for i in range(3):
            q=V((.296*(i-1),.166 if i==1 else .077,.883))
            cup(m,q,.115 if i!=1 else .091,'Celadon' if i!=1 else 'Porcelain',None)
            if i==1:
                for j in range(14):
                    m.melon('Cloud',q+V((.029*sin(j*1.96),.019*cos(j*1.96),.046+j*.0011)),.009,.005,.011)
            for j in range(2):
                a=q+V((.114+j*.025,.158,0))
                b=a+V((.024,-.241-j*.094-i*.011,.041))
                m.rod('OldLacquer',a,b,.006)
                m.rod('Bamboo',mid(a,b,.811),b,.007)
        return
    m.box('OldLacquer',(0,-.156,1.139),(.142,.104,.555))
    if k=='leave':
        leaf(m,(0,.039,1.288),.814,.624,'Timber','Brass')
        title(m,'今日',(0,.053,1.291),.288,'Burnished',True)
        seal(m,(-.289,.051,1.069),.104)
        m.melon('Ink',(.146,.058,1.277),.029,.009,.02)
        vase(m,(-.295,.176,.885),.159,'Vermilion')
        m.rod('Bamboo',(-.302,.182,1.),(-.165,.161,1.248),.009)
        return
    m.rod('Brass',p,p+Y*.045,.342,40)
    m.rod('Celadon',p+Y*.033,p+Y*.061,.305,40)
    for i in range(3):m.ring('Burnished' if i%2 else 'Brass',p+Y*.055,.369-.021*i,.017,44,Y)
    m.box('Elm',(0,-.024,1.011),(.556,.138,.084))
    m.rod('Brass',(-.474,-.014,1.35),(.467,-.014,1.35),.027)
    for s in (-1,1):
        x=.419*s
        m.post('OldLacquer',x,-.013,.888,.523,.036)
        tassel(m,(x,.027,1.354),.297,'Madder')
    if k=='start':
        # A translucent-looking pleat in real curved cross sections.
        for j in range(21):
            m.pipe('Madder' if j%7 else 'GoldCord',
                [(-.353+j*.017+.036*t,.036+.009*sin(j*1.462)+.074*t*t,
                  1.682-.01*(j-14)**2*.031-t*(.593+.069*sin(j*.146))) for t in arc(0,1,9)],.014)
        rosette(m,V((.133,.098,1.318)),.107)
        m.pipe('Laurel',[(.131,.102,1.314),(.216,.106,1.208),(.194,.11,1.019),(.246,.104,.884),(.477,.093,.886)],.009)
        for i in (-1,1):
            m.pipe('Laurel',[(.207,.111,1.158),(.204+i*.049,.131,1.181),
                                                      (.197+i*.105,.15,1.241)],[.008,.031,.001])
        m.box('Petition',(.055,.131,.893),(.503,.25,.012),11)
        for j in range(6):m.box('Ink',(-.047,.065+j*.02,.9),(.135+j*.028,.006,.003))
    if k=='young':
        for i in range(17):
            a=(i-8)*.311
            m.melon('Cinnabar',p+Y*.071+(X*sin(a)+Z*cos(a))*.241,.017,.009,.021)
        for i in (-1,1):
            for j in range(4):
                m.pipe('Burnished',[(i*.122+t,.185,1.031+t*.21+.019*sin(j*.91+t*61)) for t in arc(-.022,.024,8)],.0015,4)
        for j in (1,-1):
            m.pipe('Ink',[(j*(.051+.139*t),.036,1.398+.031*sin(t*pi)) for t in arc(0,1,8)],
                    [.003+.013*sin(pi*t) for t in arc(0,1,8)])
        rosette(m,V((-.317,.148,1.061)),.084)
        m.pipe('OldLacquer',[(t,.146,1.044-.061*(t/.261)**2) for t in arc(-.247,.247,16)],.038)
        for i in range(-10,11):
            a=i*.022
            m.rod('Bamboo',(a,.151,1.044-.061*(a/.261)**2),(a,.232,.885),.008)


def riverside(m):
    # A stake battered in the current, a woven creel and oilskin cap pegs.
    for f in (-1,1):
        x=.799*f
        m.post('Timber',x,-.057,-.054,2.123,.074,11,.063)
        for z in (.22,.74,1.49,1.86,1.893):
            m.ring('Straw',(x,-.057,z),.077,.016,11)
        m.rod('Iron',(x,-.057,1.201),(x,.173,1.201),.019)
        m.ring('Brass',(x,.159,1.148),.059,.013,12,Y)
        m.box('Elm',(x,0,.081),(.192,.621,.139))
        m.beam('Timber',(x,.225,.058),(x,-.044,.663),.069)
    m.box('Elm',(0,-.124,1.852),(1.868,.126,.142))
    m.box('Oak',(0,-.086,.74),(1.845,.49,.074))
    m.box('Timber',(0,-.106,.421),(1.589,.069,.158))
    m.box('Oak',(0,-.077,1.497),(1.831,.07,.099))
    m.box('Burnished',(0,-.038,1.492),(1.794,.011,.016))
    leaf(m,(0,-.032,1.839),1.088,.359,'Woad','Hemp')
    title(m,'南埠渡钱',(0,-.019,1.841),.201,'Cloud',True)
    for i in range(3):
        a=(i-1)*.304
        m.rod('Iron',(a,-.092,1.495),(a,.121,1.495),.014)
        m.melon('Burnished',(a,.121,1.492),.023,.022,.023)
    for i in (-1,1):
        p=V((i*.487,-.069,.039))
        m.lathe('Bamboo',p,[(0,.173),(.076,.189),(.382,.22),(.453,.241),(.458,.21),(.068,.146)],22)
        for j in range(18):
            a=tau*j/18
            u=X*cos(a)+Y*sin(a)
            m.rod('Straw',p+u*.175,p+u*.232+Z*.472,.012)
        for j in range(9):m.ring('Hemp',p+Z*(j*.048+.02),.193+j*.007,.01,16)
    for i in range(5):m.ring('Straw',(-.763,.169+i*.029,.894),.247-.007*i,.024,24,Y)
    braid(m,(-.659,.218,.68),(-.554,.259,.062),11)
    # A notched tally on each upright.
    for x in (-.626,.626):
        m.rod('Bamboo',(x,-.077,1.22),(x,-.077,1.515),.013)
        m.lathe('Madder',(x,-.071,1.042),[(0,.044),(.04,.084),(.152,.086),(.188,.043)],14)
        for z in (1.067,1.199):m.ring('Burnished',(x,-.071,z),.081,.011)
        tassel(m,(x,-.071,1.034),.218,'DrySilk',.02)


def ferry(m,k):
    if k=='start':
        for i in range(3):
            p=V(((i-1)*.304,.088,1.206))
            leaf(m,p,.198,.384,'Hemp','Oak',False)
            title(m,'末席',p+Y*.009,.122)
            for f in (-1.,1.):m.rod('Cord',p+X*f*.075+Z*.18,p+Z*.292,.009)
            for n in (-1,1):m.ring('Straw',p+Z*.224+X*.021*n,.035,.009,8,Y)
            seal(m,p+Y*.008+Z*(-.144),.046)
        for i in range(3):coin(m,(.257+i*.092,.006,.788),.043)
    if k=='guest':
        m.melon('Madder',(0,.077,1.138),.209,.141,.211,22,12)
        m.ring('DrySilk',(0,.071,1.062),.185,.043,22)
        m.melon('Burnished',(0,.081,1.343),.038,.039,.038)
        m.rod('Madder',(0,.088,1.344),(0,.088,1.516),.018)
        for f in (-1,1):
            m.pipe('Burnished',[(.19*f*sin(a),.071+.132*cos(a),1.236+.096*cos(a*.72))
                                 for a in arc(0,pi,16)],.013)
            tassel(m,(.187*f,.124,1.071),.293,'Madder',.018)
        title(m,'安',(0,.224,1.152),.089,'Burnished')
        for j in range(8):
            # Loose hair stitched into a folded cap.
            x=-.077+j*.013
            m.pipe('Cloud' if j<4 else 'Ink',[(x,.176,1.226),(x-.03,.19,1.26),
                             (x-.044,.164,1.324),(x-.07,.155,1.341-.017*sin(j*2))],.0035,4)
        for j in range(5):
            m.pipe('Madder' if j%2 else 'SealingWax',[(.164,.142,1.049),(.167-j*.008,.165,1.122),
                        (.185-j*.011,.149+.007*cos(j),1.201),(.081,.154,1.31),
                        (.079,.15,1.339)],[.011,.014,.016,.013,.004])
    if k=='smith':
        m.box('Timber',(-.317,.046,.838),(.26,.207,.122))
        m.rod('Bamboo',(-.271,.074,.921),(.489,.127,.802),.032,13,.045)
        for i in range(5):
            q=V((.237+i*.028,.105,.846-.0042*i))
            m.ring('Cord',q,.043,.007,10,X)
        m.box('Iron',(-.173,.094,.92),(.161,.474,.151),-9.)
        m.box('Grey',(-.146,.302,.919),(.167,.089,.14),-9.)
        leaf(m,(.091,.161,.928),.186,.09,'Bamboo','Oak',False)
        for j,ch in enumerate('十六'):glyph(m,ch,V((.126-.071*j,.168,.928)),X,Z,.066,'Ink')
        leaf(m,(.102,.173,.836),.246,.072,'Paper','Hemp',False)
        title(m,'拾得者暂存',(.102,.182,.837),.038,'Ink',True)
        m.lathe('Haze',(.582,.01,.778),[(0,.073),(.017,.09),(.094,.076),(.102,.108),(.105,.063)],9,.67)
    if k=='rower':
        # The empty ferrule points up. A stack of narrow name slips
        # protrudes from a slit cut just above the hand-worn second joint.
        a=V((-.639,.233,.015));b=V((.687,.128,2.09));u=(b-a).normalized()
        m.rod('Bamboo',a,b,.058,14,.047)
        m.rod('Iron',a,mid(a,b,.103),.063,12)
        for i in range(7):
            p=mid(a,b,.109+i*.141)
            for f in (-1,1):m.ring('Oak' if f<0 else 'Straw',p+u*f*.009,.059,.009,12,u)
        m.rod('Celadon',mid(a,b,.561),mid(a,b,.668),.06,13)
        for j,ch in enumerate('桑槐桃李'):
            p=mid(a,b,.548-j*.034)+V((.094+j*.137,.082+.02*j,.11+.037*j))
            leaf(m,p,.106,.233,'Petition','Straw',False)
            title(m,ch,p+Y*.006,.073)
        braid(m,(.136,.18,1.242),(.218,.334,1.106),2)
        m.pipe('Hemp',[(.203,.335,1.107),(.281,.335,1.069),(.424,.325,1.055),(.481,.229,1.122)],.006)
    if k=='empty':
        for f in (-1,1):
            for j in range(21):
                def pt(i,r):
                    t=i*pi/21
                    return V((f*(.054+r*sin(t)),.094,1.142+r*cos(t)))
                m.beam('Brass',pt(j,.154),pt(j+1,.154),.095,.187,Y)
                m.rod('Burnished',pt(j,.252),pt(j+1,.252),.009)
            m.rod('Charred',(.194*f,-.097,1.49),(.194*f,.081,1.139),.026)
            m.melon('Glaze',(.189*f,.161,1.139),.017,.026,.015)
        m.box('Elm',(0,-.027,.792),(.566,.306,.027))
        for i in (-1,1):cup(m,(.112*i,.023,.806),.078,'Celadon')


def stage_seat(m):
    # An empty chair between dressing chests. Keep clear sight to the stage.
    aprons(m,.799,.748,.605,'Elm','Brass','OldLacquer')
    m.box('DrySilk',(0,-.015,.622),(.686,.637,.042))
    m.box('Burnished',(0,-.015,.645),(.616,.594,.007))
    m.box('Madder',(0,-.015,.653),(.588,.572,.014))
    for x in (-.337,.337):
        m.post('OldLacquer',x,-.287,.60,1.009,.041)
        m.post('OldLacquer',x,.297,.598,.327,.042)
        m.melon('Burnished',(x,.297,.928),.052,.051,.042)
        m.rod('Elm',(x,-.319,.994),(x,.393,.936),.044)
        for i in range(12):
            y=.122+.022*i
            m.rod('Hemp' if i<10 else 'Brass',(x-.032,y,.955),(x+.029,y,.972),.004,4)
    m.pipe('Elm',[(x,-.304,1.504+.634*x*x)for x in arc(-.556,.556,28)],.061)
    m.beam('DrySilk',(0,-.269,.65),(0,-.272,1.537),.275,.051,Y)
    m.ring('Burnished',(0,-.246,1.245),.183,.021,28,Y)
    title(m,'留',(0,-.221,1.242),.25,'Hemp')
    for f in (-1,1):
        p=V((f*.917,-.024,0.))
        m.box('Reserve' if f>0 else 'Timber',p+Z*.231,(.559,.758,.462))
        m.box('DrySilk',p+Z*.485,(.598,.806,.07))
        for i in (-1,1):
            m.box('Oak',p+X*.193*i+Z*.265,(.048,.811,.53))
            for k in range(5):m.melon('Burnished',p+X*.195*i+Y*.421+Z*(.091*k+.105),.014,.019,.017)
            m.rod('Bamboo',p+X*.168*i+Y*(-.266)+Z*.506,p+X*.184*i+Y*(-.31)+Z*1.712,.025)
        m.rod('Elm',p+V((-.28,-.313,1.662)),p+V((.28,-.313,1.662)),.034)
        scroll(m,p+V((0,-.26,1.284)),X,.427,.758,
               '梨园' if f<0 else '三更','Madder' if f<0 else 'Woad','Cream')
        for i in (-1,1):tassel(m,p+V((.195*i,-.204,1.071)),.359,'Madder',.031)
        m.box('Burnished',p+V((0,.401,.402)),(.133,.034,.137))
        m.ring('Brass',p+V((0,.439,.337)),.068,.011,14,Y)
        # A gold fitted coronet on the right, box of hairpins on the left.
        if f==1:
            q=p+Y*.071+Z*.519
            m.lathe('Reserve',q,[(0,.204),(.057,.211),(.192,.179),(.226,.056),(.268,.02)],20,.794)
            for i in range(11):
                t=pi*i/10.
                b=q+V((.187*cos(t),.16*sin(t),.124+.014*sin(t*4)))
                r=.045+.017*sin(t)
                m.melon('Madder',b+Z*.078,r,r,r)
                m.melon('Burnished',b+Y*.027,.028,.028,.047)
            m.ring('Brass',q+Z*.034,.209,.011)
            for j in (-1,1):tassel(m,q+V((.122*j,.17,.136)),.216,'Woad',.023)
        else:
            m.box('Elm',p+Y*.103+Z*.548,(.484,.371,.056))
            for j in range(4):
                t=p+V((-.17,.21-.076*j,.598))
                m.rod('Burnished',t,t+X*.324,.009)
                m.melon('Jade',t+X*.347,.057,.034,.027)


def seat(m,k):
    if k=='start':
        for i in range(4):m.box('Petition' if i%2 else 'Hemp',(.003,.069,.678+i*.018),(.328,.213,.016),i*9.)
        m.pipe('Cloud',[(.361,.192,.969),(.304,.213,.984),(.228,.196,.923),(.165,.169,.807),(.007,.122,.752)],.005)
        bow(m,(.29,.214,.988),.074,'Madder',False)
        for i in range(11):
            y=.097+i*.026
            z=1.039-(y+.319)*.08146
            m.pipe('Bamboo' if i<10 else 'Hemp',
                   [(.308+i*.0017,y,z-.009),(.336,y+.003,z+.002),
                    (.362-i*.001,y,z-.005)],.0039,5)
    if k=='loop':
        for j in (0,1):
            m.box('Timber',(0,.456-j*.163,.085+.16*j),(.701,.221,.165))
            m.box('Oak',(0,.461-j*.163,.183+.16*j),(.767,.241,.041))
            for f in (-1,1):
                q=V((.11*f,.501-j*.162,.206+.16*j))
                m.melon('ClayField',q,.046,.077,.005)
                for a in range(4):m.melon('ClayField',q+V((.012*a-.022,.064+.006*sin(a),0)),.006,.011,.004)
                for i in range(3):
                    t=V((f*(.194+i*.061),.412,.374))
                    m.pipe('Bamboo',[t+V((.017*u,.023*sin(u*5),.021*cos(u*5))) for u in arc(-1.4,1.4,17)],.006)
    if k=='gong':
        p=V((0.,.002,1.191))
        for s in (1.,-1.):braid(m,p+V((.174*s,.05,.229)),(.341*s,-.294,1.612),5)
        m.rod('Brass',p-Y*.041,p+Y*.021,.319,38)
        m.melon('Ochre',p+Y*.033,.252,.021,.252,26,13)
        m.melon('Burnished',p+Y*.057,.106,.019,.106,26,11)
        m.ring('Burnished',p+Y*.021,.314,.021,32,Y)
        m.ring('Brass',p+Y*.059,.146,.011,28,Y)
        m.rod('Elm',(-.296,.069,.676),(.25,.124,.702),.021)
        m.melon('Madder',(.214,.122,.724),.062,.054,.066,17)
    if k=='still':
        m.box('Hemp',(0,-.108,.677),(.426,.218,.031),7.)
        # Two palms crossing at the wrist behind the paper shoes.
        for f in (-1,1):
            q=V((.03*f,-.157,.695))
            m.melon('Russet',q,.043,.032,.004,10,4)
            for j in range(4 if f<0 else 5):
                m.rod('Russet',q+V((.019*f,(j-2)*.009,0)),
                      q+V(((.077+.009*sin(j))*f,(j-2)*.015,0)),.004,5)
            m.rod('Russet',q-X*.024*f,q-X*.054*f+Y*.046,.013,8)
        for f in (-1,1):
            q=V((.118*f,.094,.697))
            m.lathe('Cloud',q,[(0,.089),(.014,.092),(.068,.086),(.084,.072),(.062,.068),(.034,.049)],20,1.994)
            m.melon('Hemp',q+Y*.121+Z*.071,.073,.061,.034)
            m.pipe('DrySilk',[q+Y*.131+V((t,0,.099-.028*(t/.066)**2))for t in arc(-.067,.067,11)],.009)
            for i in range(4):m.rod('Ochre',q-X*.067+Z*.076-Y*i*.019,q+X*.067+Z*.076-Y*i*.019,.004)
            bow(m,q+Y*.027+Z*.095,.037,'Madder',False)
    if k=='twice':
        leaf(m,(0,-.106,1.242),.622,.338,'Hemp','Cinnabar')
        title(m,'两个小丫头',(0,-.092,1.281),.103,'Ink',True)
        seal(m,(-.198,-.093,1.148),.069)
        for f in (-1,1):
            q=V((f*.149,.082,.784))
            m.melon('Ink',q,.151,.181,.123,17,9)
            braid(m,q+Y*.138,q+V((.025*f,.332,-.295)),7)
            for j in range(3):
                m.pipe('Ink' if j!=2 or f<0 else 'Grey',
                       [q+V((f*.032*sin(22*t+j*2.088),.113+t*.232,.069-.321*t**3))for t in arc(0,1,19)],.029)
            bow(m,q+Y*.361-Z*.191,.081,'Madder')
            if f>0:m.pipe('Cloud',[q+V((.033*sin(t*20),.141+.238*t,.084-.327*t**3))
                                   for t in arc(0,1.07,30)],.004,5)


def field(m):
    aprons(m,2.01,.748,.748,'Timber','Bamboo','Elm')
    for f,dye in ((-1.,'Madder'),(1.,'Reserve')):
        x=.878*f
        m.post('Bamboo',x,-.249,.709,1.296,.05)
        for h in (.964,1.373,1.756):m.ring('Oak',(x,-.249,h),.054,.009)
        m.rod('Bamboo',(x,-.25,1.974),(x,.193,1.974),.044)
        tassel(m,(x,.191,1.944),.49,dye,.041)
        # Team colours, one banner per goal.
        scroll(m,(.674*f,-.194,1.298),X,.353,.754,
               '朱衣' if f<0 else '青衣',dye,'Hemp')
        # Ordinary wagers left behind, marked with counting rod bundles.
        p=V((x*.911,.057,.754))
        m.lathe('Bamboo',p,[(0,.074),(.028,.08),(.179,.099),(.203,.104),(.217,.087),(.084,.036)],11)
        for i in range(12):
            a=i*2.386
            m.rod(dye,p+V((.025*cos(a),.03*sin(a),.08)),
                  p+V((.096*cos(a),.111*sin(a),.303+.047*sin(a*3))),.009)
        for s in range(2):m.ring('Burnished',p+Z*(.021+s*.167),.079+s*.025,.006,15)
    m.rod('Elm',(-1.126,-.214,1.851),(1.126,-.214,1.851),.064)
    leaf(m,(0,-.081,1.824),1.026,.283,'OldLacquer','Brass')
    title(m,'风流眼',(0,-.069,1.828),.186,'Paper',True)
    m.rod('Iron',(0,-.204,1.864),(0,.079,1.815),.016)
    m.rod('Brass',(0,.079,1.815),(0,.079,1.601),.012)
    m.ring('Brass',(0,.08,1.587),.031,.006,11,Y)
    # A miniature of the open circular goal. Split scoring ropes run beside it.
    for j in range(4):
        m.rod('Oak',(-.629,.294,.385+j*.061),(.656,.294,.385+j*.061),.011)
        for i in range(13):
            m.melon('Madder' if i<7 else 'Reserve',
                    ((i-6.)*.049+(-.265 if i<7 else .265),.294,.385+j*.061),.022,.033,.032,10)
    for x in (-.644,.674):m.box('Elm',(x,.294,.521),(.037,.071,.348))


def gourd(m,p,h,half=False):
    profile=[(0,.069),(.021,.144),(.094,.223),(.214,.267),(.325,.256),(.404,.208),(.506,.111),
             (.558,.096),(.621,.129),(.69,.165),(.756,.177),(.843,.133),(.912,.062),(.968,.057),(.99,.069)]
    if half:
        for f in (-1,1):
            for inner in (False,True):
                c=p+X*f*h*.253
                m.profile('Hemp' if inner else 'Ochre',
                          [[c+V((r*h*sin(t),s*h*.801,r*h*cos(t))) for t in
                            arc(-pi*.611,pi*.3,16)[::(-1 if inner else 1)]]
                           for s,r in ((a,b*(.826 if inner else 1.))for a,b in profile)],False)
        return
    m.lathe('Ochre',p,[(s*h,r*h)for s,r in profile]+[(h,.052*h),(.986*h,.046*h),(.81*h,.041*h)],28)
    m.ring('Bamboo',p+Z*h*.568,.104*h,.018*h,22)
    for s in (0,1):m.ring('SealingWax',p+Z*h*(.864+.061*s),(.126-.05*s)*h,.013*h,18)


def cricket(m,k):
    if k=='start':
        q=V((0,.011,.871))
        for i in (0,1):
            u=q+Z*.605*i
            if i:m.ring('Bamboo',u,.294,.024,27)
            else:m.rod('Oak',q,q+Z*.042,.316,28)
            for j in (0,1):m.ring('Straw',u+Z*(j*.04-.023*i),.303,.009,31)
        for i in range(26):
            a=tau*i/26
            u=X*sin(a)+Y*cos(a)
            m.rod('Bamboo',q+u*.296,q+u*.296+Z*.611,.008)
            if i%2==0:m.rod('Cord',q+u*.296+Z*.605,(0,.079,1.6),.007)
        gourd(m,q+Z*.042,.53)
        for i in range(8):coin(m,((i-3.5)*.149,.163+.054*sin(i*2),.756),.063)
    if k=='dry':
        gourd(m,V((0,.064,.894)),.598)
        m.rod('Cord',(0,.063,1.477),(0,.063,1.594),.019)
        m.melon('FreshWater',(.019,.056,.75),.218,.111,.009,20)
        m.melon('Mist',(0,.062,.849),.011,.011,.034)
    if k=='free':
        q=V((0.,.031,1.109))
        m.melon('BallHide',q,.201,.201,.201,24,13)
        for i in range(6):
            u=X*cos(i*pi/6)+Y*sin(i*pi/6)
            m.ring('Timber',q,.201,.005,26,u)
        m.ring('Madder',q,.207,.012,31,Y)
        m.rod('Madder',(0,.079,1.596),(0,.064,1.297),.013)
        m.ring('Vermilion',q,.21,.019,33,(-X*.75+Z).normalized())
        m.ring('Hemp',q,.21,.009,33,(X+Z*.53).normalized())
        bow(m,(-.179,.141,1.25),.079)
        m.pipe('Ink',[q+V((t,.201-.028*(t/.098)**2,-.077+t*.42)) for t in arc(-.096,.096,11)],.006)
        m.melon('Cloud',(-.212,.137,.756),.068,.145,.005)
        for i in range(5):m.melon('Cloud',(-.247+.029*i,.261,.758),.011,.022,.004)
    if k=='loud':
        m.box('Oak',(0,0,.767),(1.064,.593,.031))
        gourd(m,V((-.147,-.141,.887)),.415,True)
        leaf(m,(.294,.161,1.032),.38,.49,'Petition','Oak')
        m.rod('Timber',(.366,.07,.779),(.368,.113,1.262),.031)
        title(m,'门面半间',(.385,.173,1.053),.087)
        title(m,'灶屋一间',(.254,.174,1.146),.056)
        m.box('Peach',(.248,.177,.911),(.071,.006,.137))
        title(m,'尺二',(.244,.181,.911),.037,'Ink')
        seal(m,(.216,.169,.915),.128)
        for i in range(12):coin(m,((i%6-2.5)*.113,.186+.111*(i//6),.799),.046)
    if k=='pass':
        for i in (-1,1):
            a=(i*.826,-.216,1.865);b=(0,.088,1.273)
            m.cord('Madder' if i<0 else 'Reserve',a,b,.073,.033,19)
        bow(m,(0,.09,1.408),.113,'Madder',False)
        leaf(m,(0,.117,1.129),.933,.421,'Glaze','Bamboo')
        title(m,'九十七',(0,.128,1.142),.227,'Cloud',True)
        title(m,'左',(-.371,.129,1.009),.102,'Cloud')
        for i in range(19):
            x=(i-9)*.044
            m.box('Bamboo',(x,.114,.76),(.013,.287 if i%5 else .323,.018),i%3*4)



FACTORY={'Byline':(list_frame,bill),'Clay':(stele_frame,oath),'Glass':(vanity_frame,vanity),
         'Ferry':(riverside,ferry),'Curtain':(stage_seat,seat),'Cricket':(field,cricket)}


def author():
    yield last_tally()
    for key,record in notes().items():
        frame,decorate=FACTORY[key]
        m=PrintKit(record['body'])
        frame(m)
        yield m
        for state,note in record['leaves'].items():
            m=PrintKit(note['mesh'])
            decorate(m,state)
            yield m
