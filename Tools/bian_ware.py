"""Wheel-thrown vessels, serving furniture and heated water for Willow Court.
The pouring spout, palm contacts and bowl rim use the tea_motion.py coordinates.
Object space is forward, right, up after the shared Blender conversion.
"""
from bian_tea import *
from bian_goods import pitcher,crate,weave,bundle,cask,fruit
def turn(m,key,c,shape,n=48):
    ids=[]
    for z,r in shape:
        ids.append(m.ids([V(c)+V((r*cos(a),r*sin(a),z)) for a in arc(0,tau,n)[:-1]]))
    for j in range(len(shape)-1):
        for i in range(n):
            knots=[(i,j),(i+1,j),(i+1,j+1),(i,j+1)]
            m.face(key,[ids[h][k%n] for k,h in knots],[(k/n,shape[h][0]/.0825) for k,h in knots],True)
    m.face(key,ids[-1],[(.5+.16*cos(i*tau/n),.5+.16*sin(i*tau/n)) for i in range(n)])
    m.face(key,ids[0][::-1],[(.5+.16*cos(i*tau/n),.5+.16*sin(i*tau/n)) for i in reversed(range(n))])
def cup(m,x,y,z,s=1,n=40):
    c=V((x,y,z))
    m.lathe('Tea',c,[(z*s,r*s) for z,r in [(0,.022),(.002,.0235),(.011,.0235),(.015,.029),(.017,.0315)]],n)
    p=[(.013,.0285),(.019,.035),(.027,.043),(.035,.05),(.049,.061),(.063,.069),
       (.074,.074),(.08,.075),(.082,.0746),(.0825,.073),(.081,.0716),(.074,.0707),
       (.068,.068),(.052,.06),(.036,.048),(.022,.032),(.019,.024),(.018,.005)]
    turn(m,'Hare',c,[(z*s,r*s) for z,r in p],n)
    m.ring('Brass',c+.08177*s*Z,.0741*s,.00091*s,n)
def kettle():
    m=Kit('WaterEwer')
    m.part='Foot and shoulder'
    m.lathe('Celadon',(0,0,0),[(0,.048),(.005,.051),(.012,.049),(.016,.052),(.024,.063),
        (.044,.079),(.064,.086),(.087,.089),(.106,.087),(.124,.08),(.141,.066),(.156,.047),
        (.17,.038),(.184,.038),(.188,.044),(.192,.046),(.196,.042),(.195,.036)],48)
    for h,r,s in [(.016,.052,.0018),(.181,.039,.003),(.192,.044,.0021),(.07,.087,.0015)]:
        m.ring('Brass',(0.,0.,h),r,s,44)
    for j in range(10):
        d=X*cos(tau*j/10)+Y*sin(tau*j/10)
        m.pipe('Porcelain',[d*r+Z*h for h,r in [(.021,.057),(.041,.077),(.075,.088),
             (.101,.088),(.122,.081),(.14,.066),(.155,.048),(.171,.037)]],.002,6)
    m.part='Cover'
    m.lathe('Porcelain',(0,0,.192),[(0,.046),(.003,.048),(.013,.034),(.018,.018),(.019,.007),
          (.029,.006),(.033,.009),(.038,.007),(.04,.001)],30)
    m.ring('Brass',(0.,0.,.197),.045,.002,36)
    m.part='Ear'
    ear=[(-.029,.16),(-.056,.193),(-.083,.201),(-.109,.195),(-.126,.178),(-.135,.151),
        (-.136,.123),(-.132,.095),(-.125,.079),(-.113,.07),(-.085,.061)]
    m.pipe('Celadon',[(x,0,z) for x,z in ear],[.016,.012,.011,.011,.011,.011,.011,.012,.012,.013,.018],12,Y)
    for h,k in [(.068,-.107),(.192,-.057)]:
        m.ring('Brass',(k,0,h),.014,.003,14,X)
    m.part='Spout'
    profile=[(.055,.106),(.103,.121),(.129,.136),(.154,.155),(.176,.175),(.199,.196),
        (.223,.214),(.255,.231),(.276,.238),(.296,.241),(.317,.24),(.326,.239)]
    m.pipe('Celadon',[(x,0,z) for x,z in profile],[.027,.023,.019,.017,.015,.0125,.0115,.011,.01,.0085,.008,.0085],14,Y)
    m.ring('Brass',(.325,0,.239),.0083,.0014,19,X)
    m.rod('Ink',(.326,0,.239),(.327,0,.23895),.0063,14)
    m.ring('Porcelain',(.101,0,.12),.023,.0032,24,V((.96,0,.35)))
    return m
def vessels():
    yield kettle()
    m=Kit('HareBowl')
    cup(m,0,0,0,1,64)
    yield m
    m=Kit('CloudTea')
    m.lathe('Whisk',(0,0,0),[(-.0061,.057),(-.004,.063),(-.0003,.0672),(.0009,.0667),(0,.064),(-.0006,.053),(.0,.002)],40)
    for j in range(53):
        a=m.rng.uniform(0,tau)
        rad=m.rng.uniform(.051,.065)
        size=m.rng.uniform(.0008,.0021)
        m.melon('Porcelain',(cos(a)*rad,sin(a)*rad,.0005),size,size,size*.46,6,3)
    yield m
    m=Kit('KettleStream')
    path=[(t,.0,.012*sin(pi*t)) for t in arc(0,1,27)]
    m.pipe('FreshWater',path,[.0054*(1-.37*i/27)+.00049*sin(i*.88) for i in range(28)],8,Y)
    for j in range(23):
        k=m.rng.uniform(.844,1.024)
        m.melon('FreshWater',(k,m.rng.uniform(-.012,.012),.012*sin(k*pi)+m.rng.uniform(-.018,.018)),
                .015,.0014,.0023,6,3)
    yield m

def caddy(m,x,y,z,s=1,key='Tea'):
    m.lathe(key,(x,y,z),[(h*s,r*s) for h,r in [(0,.073),(.016,.086),(.081,.098),(.145,.09),(.16,.073),
            (.167,.068),(.192,.068),(.197,.064)]],19)
    m.post('Oak',x,y,z+.198*s,.021*s,.076*s,16)
    m.post('Brass',x,y,z+.218*s,.018*s,.016*s,8)
    m.ring('Vermilion',(x,y,z+.176*s),.071*s,.007*s)
def furniture(m,x,y,z,w,d,h,seat=False,service=False):
    a,b=w*.5,d*.5
    key='Timber' if not seat else 'Oak'
    edge=.074 if not service else .038
    for s in [-1,1]:
        xi=x+s*(a-edge)
        for e in [-1,1]:
            yj=y+e*(b-edge)
            pt=V((xi,yj,z+h-.031))
            foot=V((s*.014+xi,e*.014+yj,z))
            m.beam('Timber',foot,pt,edge,edge)
            m.rod('Iron',foot,mid(foot,pt,.109),edge*.699,8)
            for r in (.815,.868):
                m.rod('Oak',mid(foot,pt,r),mid(foot,pt,r+.04),edge*.737,8)
            if service:continue
            m.beam('Oak',pt-Z*.145,pt-Z*.069-X*(s*.115),.026,.056)
            m.beam('Timber',pt-Z*.159,pt-Z*.061-Y*(e*.095),.043,.029)
        for v in (.811,.322):
            m.beam(key,(xi,y-b+edge,z+h*v),(xi,y+b-edge,z+h*v),edge*.597,edge*.751)
        yi=y+s*(b-edge)
        m.beam(key,(x-a+edge,yi,z+h-.101),(x+a-edge,yi,z+h-.101),edge*.68,edge*1.11)
        if not service:
            m.beam('Oak',(x-a+edge,yi,z+h-.144),(x+a-edge,yi,z+h-.144),.038,.011)
    m.box(key,(x,y,z+h-.041),(w,d,.058))
    m.box('Charred' if not seat else 'Deck',(x,y,z+h-.014),(w-.008,d-.008,.027))
    for s in (-1,1):
        m.beam('Oak',(x-a,y+s*b,z+h-.021),(x+a,y+s*b,z+h-.021),.017,.038)
        m.beam('Timber',(x+s*a,y-b,z+h-.021),(x+s*a,y+b,z+h-.021),.018,.032)
        for e in (-1,1):m.post('Brass',x+s*(a-.04),y+e*(b-.039),z+h-.009,.009,.008,8)
    if seat:
        m.box('Sedge',(x,y,z+h+.009),(w-.111,d-.073,.022))
        n=round((w-.127)/.027)
        for i in arc(x-a+.063,x+a-.063,n):
            m.rod('ReedOil',(i,y-b+.042,z+h+.017),(i,y+b-.042,z+h+.017),.005,5)
def shelf(m,x,y,z,w,d,h):
    u=m.rng.uniform
    for s in (-1,1):
        for e in (-1,1):
            m.box('Timber',(x+s*(w/2-.043),y+e*(d/2-.043),z+h/2),(.084,.082,h))
    m.box('Timber',(x+w/2-.042,y,z+h/2),(.045,d,h))
    for j,t in enumerate(arc(.187,h,5)):
        top=z+t
        m.box('Deck',(x,y,top-.032),(w,d,.061))
        m.box('Oak',(x-w/2-.012,y,top-.039),(.037,d+.008,.069))
        if j==5:break
        for i in range(5):
            yy=y+(i-2)*d*.175+u(-.021,.021)
            xx=x+u(-.093,.042)
            s=u(.53,.743)
            if j in (1,3) and i<3:
                caddy(m,xx,yy,top,u(1.,1.531),m.rng.choice(['Celadon','Tea','Porcelain']))
            elif m.rng.random()<.3:
                for n in range(m.rng.randrange(1,4)):
                    pitcher(m,xx,yy,top+n*.048,s+.099,'Porcelain',3)
            else:pitcher(m,xx,yy,top,s,m.rng.choice(['Celadon','Tea','Iron']),m.rng.choice([0,2]))
def set_tea(m,x,y,z):
    # Woven mat, whisk, covered caddies, a small celadon bottle and date cakes.
    w=.521;d=.28
    m.box('Sedge',(x,y,z+.002),(w,d,.004))
    for i in range(46):
        u=x-w*.49+i*w*.0214
        m.rod('ReedOil' if i%7 else 'Straw',(u,y-d*.49,z+.004),(u,y+d*.49,z+.004),.005,5)
    cup(m,x-.103,y-.012,z+.007,.924,22)
    caddy(m,x+.163,y+.032,z+.007,.776,'Celadon')
    m.rod('Bamboo',(x-.184,y+.095,z+.013),(x+.065,y+.095,z+.013),.005,7)
    m.rod('Straw',(x-.196,y+.095,z+.014),(x-.102,y+.095,z+.017),.015,9,.007)
    dx,dy=(.535,-.314) if z<2 else (-.425,-.063)
    pitcher(m,x+dx,y+dy,z+.001,.849,'Porcelain',1)
    for j in range(6):
        p=(x+dx+.068*cos(j*tau/6),y+dy+.074*sin(j*tau/6),z+.097)
        m.lathe('Ochre',p,[(0,.029),(.01,.032),(.027,.034),(.039,.029),(.041,.018)],11)
        m.ring('Russet',V(p)+Z*.039,.022,.003,9)
    pitcher(m,x+.553,y+.034,z,.851,'Celadon',0)
    for j in range(4):
        a=tau*j/4
        v=cos(a)*X+sin(a)*Y
        start=V((x+.553,y+.034,z+.226))
        end=start+.139*v+Z*(.328+.093*sin(a))
        m.rod('Bark',start,end,.0031,5)
        for k in range(6):
            p=mid(start,end,.62+.074*k)
            q=p+Z*.051+v*.048
            s=v.cross(Z)*.013
            m.face('Laurel',m.ids([p,p+s+Z*.034,q,p-s+Z*.026]))
            m.melon('Lotus',q,.011,.011,.015,6,4)

def interior():
    m=Kit('TeaShop')
    for name,(x,y),w,d,h,z in EXTRA:
        m.part=name
        if name in ('Table','Seat','Service'):
            furniture(m,x,y,z,w,d,h,name=='Seat',name=='Service')
            if name=='Table':set_tea(m,x,y+.139,z+h)
        elif name=='Shelf':shelf(m,x,y,z,w,d,h)
        elif name=='Stove':
            m.box('Brick',(x,y,z+h*.5),(w,d,h))
            for v in (.176,.757,h):
                m.box('Stone',(x,y,z+v-.047),(w+.032,d+.038,.094))
            m.box('Charred',(x,y+d*.5,z+.576),(.717,.047,.32))
            for j in (-.146,0,.146):oil(m,x+j,y+d*.5+.016,z+.417,.48)
            for i in [-.374,.33]:
                m.lathe('Iron',(x+i,y,z+h),[(0,.19),(.068,.275),(.183,.308),(.203,.301),(.193,.271),(.078,.197)],24)
                m.post('Tea',x+i,y,z+h+.173,.006,.274,24)
        else:
            m.box('Deck',(x,y,z+h*.5),(w,d,h))
            m.box('Timber',(x,y,z+h-.047),(w+.053,d+.052,.094))
            for e in (-1,1):
                m.box('Timber',(x+e*.353,y+d*.5,z+.449),(.677,.054,.613))
                m.ring('Brass',(x+e*.091,y+d*.5+.042,z+.514),.047,.008,10,Y)
            for j in range(4):
                caddy(m,x-.549+.343*j,y-.041,z+h,1.436,'Celadon' if j==1 else 'Tea')
    cupboards(m)
    m.part='Service tray'
    x,y,z=BOWL
    m.lathe('Vermilion',(x,y,z-.008),[(0,.071),(.006,.081),(.016,.089),(.019,.087),(.007,.043)],30)
    m.ring('Brass',(x,y,z+.006),.087,.0024,23)
    return pivot(m)
def author():
    yield from vessels()
    yield interior()

def cupboards(m):
    """Tea chests fit fully inside the solid stair mass in both versions of the level."""
    m.part='Tea chests under the stair'
    edge=STAIR_X+WIDTH*.5-.039
    u=m.rng.uniform
    # The sliding fronts stop short of the stringer. Two open bays display stored tea.
    for j in range(8):
        a=STAIR_Y+STEP*(2+2*j)+.009
        b=a+STEP*2-.017
        z=LOW+.128
        h=(2*j+2)*(HIGH-LOW)/STEPS-.281
        if h<.166:continue
        x=edge-.557
        y=(a+b)*.5
        w=b-a
        m.box('Charred',(x-.014,y,LOW+(h+.096)*.5),(.193,w,h+.096))
        m.box('Timber',(edge-.345,y,LOW+.064),(.623,w,.126))
        for yy in (a+.013,b-.013):
            m.box('Timber',(edge-.306,yy,z+h*.5),(.617,.033,h))
        spans=max(1,round(h/.398))
        for i in range(spans):
            l=z+i*h/spans
            t=l+h/spans
            mid_z=(l+t)*.5
            ht=t-l
            m.box('Deck',(edge-.283,y,l),(.596,w,.042))
            face=edge-.016
            if (j,i) in [(4,1),(5,2),(6,2),(6,3),(7,3),(7,4),(7,5)]:
                if i in [1,4]:
                    for k in range(3):
                        xx=face-.178-.144*(k%2)
                        yy=y+(.102 if k==1 else -.122)
                        height=l+.024+(.161 if k==2 else 0.)
                        m.lathe('Sedge',(xx,yy,height),[(0,.109),(.145,.102),(.16,.081)],15)
                        for z1 in (.018,.124,.134):
                            m.ring('Hemp',(xx,yy,height+z1),.111-.067*z1,.005,15)
                        m.box('SealingWax',(xx+.107,yy,height+.096),(.008,.043,.066))
                elif i==3:
                    for k in range(2):
                        pitcher(m,face-.212,y+(-.117 if k==1 else .112),l+.023,.563,'Celadon' if j==7 else 'Tea',3)
                else:
                    for k in range(2):
                        caddy(m,face-u(.15,.26),y+(k-.5)*.216,l+.021,u(1.12,1.417),m.rng.choice(['Ink','Tea','Porcelain']))
            else:
                face+=u(-.023,.0)
                shade=m.rng.choice(['Timber','Timber','Timber','Deck'])
                m.box(shade,(face-.037,y,mid_z),(.065,w-.078,ht-.033))
                for s in (-1,1):
                    m.box('Timber',(face,y+s*(w/2-.063),mid_z),(.033,.042,ht-.048))
                    m.box('Timber',(face,y,mid_z+s*(ht/2-.045)),(.034,w-.07,.047))
                m.rod('Iron',(face-.007,y,mid_z+.016),(face+.029,y,mid_z+.016),.032,8,.012)
                m.ring('Brass',(face+.033,y,mid_z-.017),.037,.0058,14,X)
        m.box('Charred',(edge-.297,y,z+h+.016),(.618,w,.042))
    # Woodwork on the tall plaster side of the stair.
    m.part='Stair wall trim'
    x=W+.13
    for y in (F+.26,8.87,11.064,12.77,B-.175):
        m.box('Timber',(x,y,3.636),(.087,.154,6.696))
        for z in (3.043,6.286):
            m.box('Oak',(x+.004,y,z),(.094,.16,.065))
    for z in (3.181,6.407):
        m.box('Timber',(x,(F+B)*.5,z),(.098,B-F,.127))
    for y,z in ((7.692,2.406),(9.952,3.93),(11.888,5.237),(13.304,5.491)):
        x=W+.226
        r=.362
        m.ring('Timber',(x,y,z),r,.021,45,X)
        m.ring('Oak',(x+.006,y,z),r-.057,.01,40,X)
        m.ring('Timber',(x+.021,y,z),.115,.015,22,X)
        for i in range(8):
            a=tau*i/8
            f=V((0,cos(a),sin(a)))
            side=X.cross(f)
            p=V((x+.023,y,z))
            line=[p+f*(.094+.21*sin(t*.5))+side*.059*sin(t) for t in arc(0,tau,17)]
            m.pipe('Timber',line,.012,5)
        for h in range(2):
            m.rod('Charred',(x-.132,y,z+(2*h-1)*r),(x,y,z+(2*h-1)*r),.014,7)
