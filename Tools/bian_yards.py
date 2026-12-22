"""An open village silk reel, bamboo reed maker, pitch-pot and kite field.
Fixed joinery only. The working parts live in RiverSpringGear.cpp.
"""
from bian_mesh import Kit, X, Y, Z, V, sin, cos, pi, tau, tr
from bian_woodland import leaf, ray
from yardwork import stalls, STATIONS


def curtain(m,key,top,wide,fall,axis,off,notch=.033):
    """A cloth panel, with a stripe in the weft and an uneven hem."""
    def cloth(a,b):
        return top+wide*(a-.5)*axis-Z*fall*b+off*(.031*sin(14.6*a+b)+
            .042*b*b*cos(3.31*a+b*1.2)) + Z*(notch*b*b*sin(12.73*a+.32)+.011*cos(27.*a)*b)
    for low,high,fabric in [(0.,.814,key),(.814,.856,'Hemp'),(.856,1.,key)]:
        panel=[[cloth(j/18.,low+(high-low)*i/4.) for j in range(19)] for i in range(5)]
        for sign in (-1,1):
            m.patch(fabric,[[p+off*.003*sign for p in row] for row in panel],True,sign<0)
    for end in (0.,1.):
        m.pipe('Cord',[cloth(end,t/6.) for t in range(7)],.006,5)
    for j in range(10):
        v=cloth(m.rng.uniform(0.,1.),1.)
        m.rod('Hemp',v,v-Z*m.rng.uniform(.018,.074),.004,4,.002)


def shade(m,key,tint):
    m.part='Footings'
    x,y,angle,h,w=next(stalls(key))
    p=tr(x,y,0.,angle)
    r=h*.5-.09
    back,side=(p(1,0,0)-p(0,0,0)),(p(0,1,0)-p(0,0,0))
    for d in (-1,1):
        for k in (-1,1):
            a=p(d*r,k*(w*.5-.09),0)
            m.post('Timber',a.x,a.y,-.073,3.131,.092,10)
            m.lathe('Gritstone',a,[(-.108,.19),(.051,.193),(.098,.146),(.199,.113)],n=9,smooth=False)
            for z in (.29,2.556,2.689,2.988):
                m.ring('Hemp',a+Z*z,.092,.019,10)
            m.beam('Oak',a+Z*2.231,a+Z*2.751-side*k*.46,.067,.085)
        m.rod('Timber',p(d*r,-w*.5-.39,2.806),p(d*r,w*.5+.39,2.806),.097,10)
        m.beam('Timber',p(-r-.15,d*(w*.5-.084),2.813),p(r+.15,d*(w*.5-.084),2.813),.142,.173)
        m.beam('Timber',p(0,d*(w*.5-.084),2.83),p(0,d*(w*.5-.084),3.53),.109,.102)
    m.part='Woven canopy'
    m.rod('Elm',p(0,-w*.5-.36,3.54),p(0,w*.5+.36,3.54),.09,11)
    for d in (-1,1):
        for i in range(13):
            v=(w+.509)*(i/12.-.5)
            m.beam('Bamboo',p(0,v,3.591),p(d*(r+.422),v,2.804),.064,.074)
        for g in range(9):
            t=g/8.
            m.rod('Oak',p(d*(r+.384)*t,-w*.5-.325,3.61-.778*t),
                  p(d*(r+.384)*t,w*.5+.325,3.61-.778*t),.029,8)
        def q(a,b):
            return p(d*(r+.411)*a,(w+.606)*b,3.666-.788*a-.025*sin(a*pi*4.)**2-.018*cos(b*13.)**2)
        for j in range(9):
            t=j/9.-.5
            tint0=tint if j%3 and key!='Mulberry' else 'Straw'
            sheet=[[q(i/16.,t+l/45.) for i in range(17)] for l in range(6)]
            for k in (-1,1):
                m.patch(tint0,[[v+Z*(.008*k) for v in row] for row in sheet],True,k*d<0)
            m.pipe('Hemp',[v+Z*.017 for v in sheet[0]],.009,5)
            curtain(m,tint if j%2==0 else 'Cream',q(1.,t+1./18.),(w+.61)/9.-.011,.242,
                    side,d*back,.007)
    m.part='Tied lantern'
    for k in (-1,1):
        hang=p(-r-.083,k*(w/2.+.228),2.811)
        lamp(m,hang)
    return p


def lamp(m,hang):
    b=hang-Z*.392
    m.rod('Cord',b,hang,.011,6)
    m.lathe('Lamp',b,[(-.182,.071),(-.145,.126),(-.079,.153),(.072,.153),(.154,.118),(.186,.064)],n=16)
    for i in range(11):
        z=(i-5)*.028
        m.ring('Madder',b+Z*z,.1542-max(0.,abs(z)-.07)*.335,.005,14)
    for d in (-1,1):
        m.post('DrySilk',b.x,b.y,b.z+.178*d-.023,.041,.101,12)
    m.rod('GoldCord',b-Z*.172,b-Z*.255,.014,6)
    m.rod('Madder',b-Z*.229,b-Z*.359,.02,9,.032)


def table(m,p,w,d,h):
    m.part='Pegged table'
    x,y,z=p
    def at(a,b,t):return V((x+w*a,y+d*b,z+t))
    for j in (-1,1):
        for k in (-1,1):
            q=at(j*.394,k*.421,.0)
            m.post('Elm',q.x,q.y,q.z,h-.054,.046,8,.066)
            m.ring('Brass',q+Z*.077,.052,.008,9)
        m.beam('Timber',at(.432,j*.421,.231),at(-.432,j*.421,.231),.077)
        m.beam('Timber',at(j*.406,-.46,h-.139),at(j*.406,.46,h-.139),.076,.135)
        m.beam('Oak',at(-.447,j*.448,h-.116),at(.447,j*.448,h-.116),.067,.103)
    for j in range(5):
        m.box('Oak',at(0.,(j-2)*.2,h-.037),(w,d*.2-.003,.074))


def skein(m,p,key):
    m.post('Bamboo',p.x,p.y,p.z,.229,.033,8)
    m.lathe(key,p,[(.035,.051),(.048,.073),(.171,.079),(.194,.054)],12)
    for q in range(8):m.ring(key,p+Z*(.053+q*.017),.077,.007,12)
    m.ring('Hemp',p+Z*.091,.083,.008,12)


def bolt(m,p,tint,length):
    m.rod(tint,p,p+Y*length,.106,14)
    for end in (-1,1):
        c=p+Y*(length if end==1 else 0.)
        m.rod('Bamboo',c,c+Y*end*.046,.041,8)
        m.ring('Hemp',c-Y*end*.136,.106,.012,12,Y)


def baskets(m,p,h,silk):
    m.part='Baskets'
    m.lathe('Straw',p,[(-.021,.196),(.09*h,.224),(h*.82,.287),(h,.267)],n=15,smooth=False)
    for i in range(11):
        r=.211+i*.008 if i<9 else .282-(i-9)*.013
        m.ring('Bamboo',p+Z*(h*i*.1),r,.012,14)
    m.ring('Elm',p+Z*h,.275,.021,16)
    for i in range(12):
        d=ray(i*tau/12)
        m.pipe('Hemp',[p+d*.217,p+Z*(h*.832)+d*.296,p+d*.277+Z*h],.011,4)
    if silk:
        for j in range(52):
            a=j*2.4
            r=m.rng.uniform(.0,.222)
            pos=p+ray(a)*r+Z*(h+.1-.37*r+m.rng.uniform(-.022,.032))
            m.melon('Cream' if j%4 else 'Lime',pos,.054,.039,.042,n=8,t=4)
    else:
        for j in range(16):
            a=j*2.4
            q=p+ray(a)*m.rng.uniform(.022,.16)
            m.rod('Bamboo',q,q+Z*m.rng.uniform(.74,1.74)+ray(a)*.137,.019,6,.015)


def silks(m,bells):
    m.part='Stretcher'
    for v in (-1,1):
        m.beam('Elm',(3.17,v*1.847,0),(3.17,v*1.847,2.738),.126)
    for t in (.146,.373,2.076,2.586):
        m.rod('Oak',(3.17,-2.,t),(3.17,2.,t),.061,9)
    for i in range(24):
        a=3.264
        m.rod('Bamboo',(a,-1.764+i*.154,.192),(a,-1.764+i*.154,2.604),.027,6)
    if bells:
        for i in range(34):
            v=i*.109-1.78
            h=1.199+.422*sin(i*.622)+.192*cos(i*.521)
            m.rod('Cord',(3.039,v,h),(3.04,v,2.079),.006,5)
            m.post('Bamboo' if i%3 else 'Oak',3.038,v,h-.438,.526,.036,10)
            for z in (h+.054,h-.199,h-.394):
                m.ring('Timber',(3.038,v,z),.039,.005,8)
            if i%4==0:
                m.post('Madder',3.035,v,h-.617,.218,.024,7,.01)
    else:
        for i,col in enumerate(['DyedHide','Woad','Cream','Madder','Hemp','Jade']):
            curtain(m,col,V((3.025,-1.526+.611*i,2.137)),.547,1.576+.207*cos(i*2.234),Y,X,.013)
    for d in (-1.,1.):
        m.part='Back stack'
        for i in range(3):
            for j in range(3-i):
                p=V((3.811+.32*j+i*.152,1.732*d-.568,.183+i*.314))
                if bells:
                    for a,b in ((0.,0.),(.142,0.),(.067,.126)):
                        m.rod('Bamboo',p+X*a+Z*b,p+X*a+Z*b+Y*1.34,.071,10)
                else:bolt(m,p,'Cream' if i==0 else 'Woad' if i==2 else 'DrySilk',1.24)
        baskets(m,V((3.65,2.163*d,.0)),.598,not bells)
    table(m,(.868,0,0),.884,1.433,.751)
    for k in (-1.,1.):
        baskets(m,V((2.797,k*1.623,0.)),.597,not bells)
    if not bells:
        for i,key in enumerate(['Woad','Madder','Hemp','Cream']):
            skein(m,V((1.176,.536-.218*i,.751)),key)


def vane(m,q,high,c):
    m.part='Pennon'
    m.rod('Timber',q-Z*.061,q+Z*(high+.337),.069,10,.047)
    m.lathe('Gritstone',q,[(-.117,.161),(.091,.157),(.217,.109)],8)
    side=Y if q.y>0. else -Y
    m.rod('Bamboo',q+Z*high-side*.182,q+Z*high+side*.841,.034,7)
    m.melon('Burnished',q+Z*(high+.266),.072,.072,.107)
    curtain(m,c,q+Z*high+side*.412,.656,1.074,side,X,.024)
    for i in range(4):
        t=q+Z*(high+.04*i-.061)
        m.ring('Hemp',t,.071,.011,10)
    lamp(m,q+side*.783+Z*high)


def pitchpot(m):
    m.part='Arrow court'
    q=V((4.288,0.,0.))
    m.lathe('Gritstone',q,[(-.042,.427),(.04,.399),(.091,.361)],12)
    # The narrow neck is open. Wind a meander on the belly in brass.
    m.lathe('Glaze',q,[(.086,.155),(.114,.18),(.147,.174),(.179,.203),(.268,.238),
            (.375,.212),(.423,.141),(.496,.112),(.764,.105),(.793,.124),(.831,.121),
            (.831,.093),(.72,.091),(.559,.091),(.211,.089),(.205,.023)],26)
    for t,r in ((.16,.195),(.312,.236),(.441,.144),(.463,.133),(.692,.111),(.807,.128)):
        m.ring('Brass',q+Z*t,r,.008,24)
    for j in range(18):
        a=j*tau/18.
        m.pipe('Brass',[q+ray(a-.121)*.233+Z*.29,q+ray(a)*.225+Z*.351,q+ray(a+.119)*.231+Z*.29],.009,4)
    for k in (-1.,1.):
        m.ring('Brass',q+Y*k*.137+Z*.553,.061,.014,11,X)
        if k>0.:m.ring('Madder',q+Z*.057,.391,.017,19)
        vane(m,V((4.29,2.474*k,.0)),2.247,'Madder' if k<0 else 'DyedHide')
        for i in range(7):
            m.rod('Hemp',(.187+i*.557,k*1.224,.009),(.565+i*.557,k*1.224,.012),.011,5)
    table(m,(2.07,-2.708,.0),2.421,.78,.961)
    table(m,(.92,2.641,.0),2.311,.512,.49)
    for i in range(4):
        p=V((1.307+i*.503,-2.677,.961))
        if i%2:skein(m,p,'DrySilk' if i<2 else 'Cream')
        else:
            m.lathe('Glaze',p,[(0.,.071),(.08,.118),(.122,.132),(.188,.125),(.222,.096),
                                (.25,.044),(.299,.042),(.304,.068),(.32,.074)],18)
            m.ring('Burnished',p+Z*.092,.134,.012)
    baskets(m,V((3.826,-3.251,0.)),.626,False)


def paper(m,x,y,z,tint):
    m.part='Dried swallow'
    c=V((x,y,z))
    m.rod('Bamboo',c-Z*.52,c+Z*.437,.017,7)
    m.rod('Bamboo',c-X*.649+Z*.31,c+X*.649+Z*.31,.014,7)
    for s in (-1.,1.):
        def p(a,b):return c+Z*b+X*(s*a)+Y*(.224-.316*a)
        for a,b,v,d,k in ((.0,.125,.441,.578,'Ink'),(.125,.315,.224,.479,tint),
                          (.315,.662,.083,.417,'Ink'),(.483,.728,.146,.411,'Hemp'),
                          (.662,.798,.225,.372,'Ink')):
            m.profile(k,[[p(a,v),p(b,v+.037),p(b,d),p(a,d-.054)],
                         [p(a,v)+Y*.008,p(b,v+.037)+Y*.008,p(b,d)+Y*.008,p(a,d-.054)+Y*.008]][::int(-s)])
        m.rod('Bamboo',c,p(.311,-.68),.012,6)
        for d in (-1,1):
            mesh=[[p(0.,-.023),p(.342,-.719),p(.135,.338)]]
            v=mesh[0]
            m.face(tint,m.ids([q+Y*d*.007 for q in v][::int(d)]))
        m.melon('Cream',p(.065,.48)+Y*.024,.072,.026,.061)
        m.melon('Ink',p(.069,.487)+Y*.047,.037,.018,.039)
        m.pipe('Madder',[p(.31,-.651),p(.263,-.907),p(.41,-1.133)],.015,4)


def paperhouse(m):
    table(m,(.963,2.719,.0),2.37,.818,.843)
    for j,col in enumerate(['DrySilk','Cream','Madder','DyedHide','Woad']):
        skein(m,V((.254+j*.33,2.772,.843)),col)
        m.rod('Bamboo',(.51,2.423+j*.025,.858),(2.09,2.573+j*.012,.86),.01,7)
    start=len(m.v)
    for i in (2.71,5.419):
        m.post('Timber',i,-2.58,-.072,3.379,.089,9,.063)
        m.melon('GoldCord',(i,-2.58,3.257),.09,.09,.137)
    for z in (.313,2.998,3.18):
        m.rod('Bamboo',(2.528,-2.58,z),(5.734,-2.58,z),.045,8)
    for i,tint in enumerate(['Madder','DyedHide']):
        x=3.36+i*1.486
        m.post('Hemp',x,-2.58,2.217,.818,.012,5)
        paper(m,x,-2.58,1.983-i*.314,tint)
    # Turn the rack into the approaching wind and the line of sight from the path.
    rotate=tr(4.06,-3.721,0.,44.)
    for j in range(start,len(m.v)):
        x,v,z=m.v[j]
        a,b,z=rotate(x-4.0645,-v+2.58,z)
        m.v[j]=(a,-b,z)
    baskets(m,V((2.249,3.161,.0)),.653,False)


def bamboo():
    m=Kit('RiverCane')
    u=m.rng.uniform
    for i in range(11):
        m.part='Culms %02d'%i
        a=i*2.39996
        offset=ray(a)*u(.16,1.18)
        h=u(4.765,7.812)
        lean=ray(a+.188)*u(.567,1.421)
        def centre(t):return offset+lean*(.58*t+.42*t*t)+Z*h*t
        r=u(.046,.078)
        def radius(t):return r*(1.-.5*t*t)
        m.pipe('Laurel' if i%4 else 'Reed',[centre(t*.1) for t in range(-2,11)],
               [radius(t*.1) for t in range(-2,11)],8)
        for j in range(14):
            q=(j+u(.41,.57))/14.
            m.rod('Reed',centre(q-.0031),centre(q+.0047),radius(q)*1.19,7)
            if j<6:continue
            d=ray(j*2.4+a)*u(.778,1.39)
            pivot=centre(q)
            p=pivot+d+Z*u(.281,.874)
            m.pipe('Laurel',[pivot,pivot+d*.43+Z*.492,p],[r*.34,.016,.007],4)
            for l in range(11):
                unit=ray(a+j*2.4+u(-1.18,1.23))
                q0=p.lerp(pivot,u(-.12,.432))+Z*.087
                v=unit*u(.32,.783)+Z*u(-.436,.277)
                leaf(m,'FirSpray' if l%4 else 'ElmSpray',q0,v,u(-1.02,1.31),v.length*.193)
    return m


def author():
    for i,(key,name) in enumerate(zip(STATIONS,['SilkBower','HollowReed','FeatherPitch','LarkRest'])):
        m=Kit(name)
        shade(m,key,['DyedHide','Laurel','Madder','Woad'][i])
        if i<2:silks(m,i==1)
        elif i==2:pitchpot(m)
        else:paperhouse(m)
        yield m
    yield bamboo()
