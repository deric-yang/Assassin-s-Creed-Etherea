"""The steps of dyeing are visible in the floor plan.
Showroom at the street, wet vats in the middle, winding and sunning by the leat.
Coordinates use the trial's six solid footprints. Wet work stays clear of the aisle.
"""
from bian_mesh import *
from bian_indigo import spar
from bian_tea import pivot
from bian_carpentry import board
from bian_goods import bundle,weave,pitcher,cask,crate
from bian_ware import cup
from bian_leat import volumes
from bian_rigging import coil,lash
from dye_yard import AX,HALL,LOFT,RILL
from math import ceil
THREAD=('Hemp','Cloud','Woad','Madder','Woad','Reserve','Ink','Cream','Laurel','Ochre')
ORIGIN=(AX,18.,2.)
H=HALL+.003
def vat(m,c,r=.636,h=1.09,key='Elm',dye='MotherVat',ladle=True):
    # Separate tulip staves. Split two ends as handles. Recess the lining and iron hoops.
    c=V(c);u=m.rng.uniform
    n=max(12,round(tau*r/.122))
    def at(z,a,off=0.):return c+(X*cos(a)+Y*sin(a))*((.841+.154*z+.054*sin(pi*z))*r+off)+Z*z*h
    for i in range(n):
        a=i*tau/n+.133;b=a+tau/n-.0034
        profile=[]
        top=1+u(-.006,.006)+(0.103 if i==2 or i==2+n//2 else 0.)
        for t,d in [(0,0),(.511,0),(top-.017,0),(top,-.009)]:
            profile.append([at(t,a+.003,d),at(t,b-.003,d),at(t,b,d-.01),at(t,b,-.034-d),
                            at(t,b-.009,-.043-d),at(t,a+.009,-.043-d),at(t,a,-.034-d),at(t,a,d-.01)])
        m.profile(key if u(0,1)<.742 else 'Charred',profile)
        if i==2 or i==2+n//2:m.rod('Iron',at(1.052,(a+b)*.5,-.048),at(1.052,(a+b)*.5,.007),.014,10)
    for j,(z,w) in enumerate(((.113,.049),(.635,.037),(.892,.052))):
        def band(z):return [at(z,i*tau/n+.133,.011) for i in range(n)]
        m.profile('Iron',[band(z),band(z+w)],False)
        for i in range(0,n,2):
            a=i*tau/n+.133
            m.rod('Iron',at(z+w/2,a,.002),at(z+w/2,a,.019),.016,8,.009)
        m.ring('Charred',c+Z*(z*h),r*(.841+.154*z+.054*sin(pi*z))+.002,.009,n)
    fill=u(.827,.92)
    m.post(dye,c.x,c.y,c.z+h*(fill-.017),h*.017,r*.961,n)
    if not ladle:return
    ends=[at(.46,-.376,-.297*r),at(1.302,2.247,.119*r)]
    a,b=ends
    m.rod('Bamboo',a,b,.023,10,.017)
    m.rod('Timber',a,mid(a,b,.357),.084,10,.061)
    lash(m,mid(a,b,.946),b-a,.021,5,.0045)
    m.ring('Cord',b+Z*.021,.033,.005,10,Y)
    # A small raft of pale flowers around the stick.
    centre=mid(a,b,(fill-.46)/.842)
    for j in range(37):
        q=u(0,tau)
        loc=centre+V((cos(q),sin(q),0))*u(.036,.197)*r
        rad=u(.004,.018)
        m.melon('Woad',loc,rad,rad,.004,5,2)
def bolt(m,base,axis,w=.812,r=.103,key='Reserve',tied=True):
    # A wooden core and a pair of concentric selvages at each cut end.
    o=V(base)+Z*r;axis=V(axis).normalized()
    a=o-axis*w*.5;b=o+axis*w*.5
    m.rod(key,a,b,r,22,r*.982)
    m.rod('Straw',a-.035*axis,b+.027*axis,.023,10,.021)
    for sign,c in [(-1,a),(1,b)]:
        for j in (.31,.56,.79,.963):m.ring(key,c+sign*.0006*axis,r*j,.0021,17,axis)
        if tied:
            d=c-sign*axis*w*.228
            m.rod('Cream' if key!='Cream' else 'Bamboo',d-axis*.009,d+axis*.01,r+.002,18)
            m.cord('Cord',d+Z*r,d+Y*(r*sign)-Z*.042,.012,.0036,5)
def bobbin(m,c,s=1,key='Madder'):
    x,y,z=c
    m.post('Oak',x,y,z,s*.203,s*.018,10)
    m.lathe(key,c,[(a*s,b*s) for a,b in [(.013,.037),(.034,.049),(.116,.046),(.153,.033),(.182,.029)]],12)
    for t in [.002,.18]:m.post('Bamboo',x,y,z+t*s,s*.016,.053*s,12)
    for i in range(9):m.ring(key,V(c)+Z*(.036+.011*i)*s,(.049-.0004*i)*s,.0033*s,12)
def folded(m,c,w,d,h=.092,turn=.11,k='Hemp'):
    # Soft, folded rectangle. The top end is tucked back into the stack.
    o=V(c);a=X*cos(turn)+Y*sin(turn);b=Z.cross(a)
    u=m.rng.uniform
    for tier in range(3):
        rows=[]
        for t in [-.5,-.476,-.26,.094,.475,.5]:
            x=t*(w-.022*tier)
            pup=o+a*x+Z*(h*(tier+.512)/3.+.0026*sin(t*9.))+b*tier*.008
            r=h/6*(.74 if abs(t)>.479 else 1)
            rows.append([pup+b*(d*sign*.477+cos(ang)*r)+Z*(r*sin(ang)) for sign in (1,-1)
                         for ang in arc(-pi/2 if sign==1 else pi/2,pi/2 if sign==1 else 3*pi/2,5)])
        m.profile(k,rows,True,True)
def drop(m,c,w,drape,reach,mat,side,fall=.012):
    # Cloth runs over a worn counter edge. UV follows the fold, in metres.
    o=V(c);u=m.rng.uniform
    track=[(-reach,.003),(-.137,.006),(.033,.009),(.082,-.001),(.094,-.026)]
    track.extend([(.111+fall*sin(2.1*t),-drape*t) for t in arc(.092,1.,9)])
    rows=[]
    skew=u(-.041,.012)
    for v,(d,z) in enumerate(track):
        row=[]
        f=knot(-z/drape)
        for k in arc(-.5,.5,28):
            wave=sin(k*19.6+f*.57)+.42*sin(k*47.991+f*1.2)+.125*sin(k*96.)
            row.append(o+X*side*(d+(.006+.021*f)*wave)+Y*(k*w+skew*f)+
                       Z*(z+wave*.0033+.021*sin(k*7.)*f**4+.008*k))
        rows.append(row)
    m.patch(mat,rows,True,side>0)
def counter(m,x,y,w,d,h,sgn):
    # Base cupboards, brass pulls, small drawer labels, shelf with broken chamfers.
    u=m.rng.uniform;key='Elm'
    front=x+sgn*w*.5
    steps=round(d/.62)
    for i in [-1,1]:
        xx=x+i*(w*.5-.087)
        for yy in (y-d*.5+.081,y+d*.5-.081):
            spar(m,key,(xx,yy,H-.013),(xx,yy,H+h),.111,.117)
            m.post('Iron',xx,yy,H+.038,.056,.084,10)
        for z in [.147,h-.319,h-.147]:
            spar(m,'Timber',(xx,y-d*.5,H+z),(xx,y+d*.5,H+z),.071,.098)
        m.box('Charred',(xx,y,H+(h+.101)*.5),(.059,d-.117,h-.193))
    for i in [-1,1]:
        yy=y+i*(d*.5-.077)
        for j in (.157,h-.134):spar(m,key,(x-w*.5,yy,H+j),(x+w*.5,yy,H+j),.097,.119)
        m.box('Elm',(x,yy,H+h*.455),(w-.211,.057,h-.244))
    for a,b in each(arc(y-d*.5+.054,y+d*.5-.054,steps)):
        p=V((front,(a+b)*.5,H+h-.244));length=b-a
        spar(m,key,p-Y*(length*.5-.014),p+Y*(length*.5-.014),.042,.161)
        if m.rng.random()<.751:
            q=p+X*sgn*.024
            m.rod('Brass',q,q+X*sgn*.032,.027,10,.019)
            m.ring('Brass',q+X*sgn*.032-Z*.027,.033,.004,11,X)
        for lo,hi in each(arc(a,b,3)):
            xx=front-sgn*.018;yy=(lo+hi)*.5
            spar(m,key,(xx,yy,H+.211),(xx,yy,H+h-.373),hi-lo-.006,.037,.005,up=X)
        for yy in (a,b):m.box('Timber',(front,yy,H+(h-.176)*.5),(.043,.038,h-.557))
    for a,b in each(arc(x-w/2,x+w/2,ceil(w/.28))):
        board(m,m.rng.choice(('Elm','Timber','Oak')),((a+b)/2,y-d/2-.056,H+h),((a+b)/2,y+d/2+.056,H+h),b-a,.105)
    board(m,'Elm',(front+sgn*.024,y-d/2-.051,H+h+.001),(front+sgn*.024,y+d/2+.051,H+h+.001),.122,.106)
    for i in (-1,1):
        m.box('Bamboo',(x,y+i*(d/2+.051),H+h-.041),(w+.017,.042,.063))
def cabinet(m,x,y,z,side,n,depth=.379,pitch=.477):
    # Sliding ledger bins alternate with open cubbies. x is the tall back panel.
    key='Elm'
    for i in range(n+1):
        yy=y+(i-n/2)*pitch
        for xx in (x,x+side*(depth-.03)):m.box(key,(xx,yy,z+.48),(.04,.04,.979))
    for i in range(4):
        m.box(key,(x+side*depth/2,y,z+i*.321+.013),(depth+.049,n*pitch+.093,.039))
    m.box('Timber',(x,y,z+.481),(.03,n*pitch,.954))
    for i in range(n):
        yy=y+(i-(n-1)/2.)*pitch
        for j in range(3):
            zz=z+j*.321+.034
            t=m.rng.random()
            if t>.67:
                p=V((x+side*(depth+.007),yy,zz+.145))
                spar(m,'OldLacquer',p-Y*(pitch/2-.032),p+Y*(pitch/2-.032),.044,.269)
                m.box('Hemp',p+X*(side*.024)+Z*.038,(.005,.142,.069))
                m.rod('Brass',p-Z*.058,p-Z*.058+side*X*.053,.018,10,.022)
            elif t>.41:
                for k in range(3):
                    folded(m,(x+side*depth*.54,yy,zz+.071*k),depth*.849,pitch*.801,.068,.02*k,m.rng.choice(THREAD))
            elif t>.231:
                pitcher(m,x+side*depth*.49,yy,zz,.529,m.rng.choice(('Tea','Celadon','Ink')),m.rng.choice((0,2)))
            elif t>.061:
                for k in (-1,0,1):bobbin(m,(x+side*depth*.515,yy+k*.125,zz),.818,m.rng.choice(THREAD))

def goods():
    m=Kit('IndigoTrade');u=m.rng.uniform
    for i,v in enumerate(volumes('Vats')):
        x,y,_=v['p'];w,d,h=v['size'];side=1 if x<AX else -1
        z=H+h;front=x+side*w*.5;back=x-side*w*.5
        if i==0:
            m.part='Counter and small wares'
            w=1.699;x-=.061;front=x+side*w*.5;back=x-side*w*.5
            counter(m,x,y,w,d-.142,h,side)
            cabinet(m,back+.001,y+.414,z,side,3,.412)
            drop(m,(front,y-.418,z+.006),.724,.758,1.173,'Reserve',side)
            drop(m,(front,y-.826,z+.013),.373,.546,.944,'Madder',side)
            for j in range(3):
                bolt(m,(x+u(-.04,.04),y-1.044+.201*j,z+.021),X+Y*u(-.073,.073),1.122,.094,('Woad','Hemp','Reserve')[j])
            bolt(m,(x,y-.742,z+.187),X-Y*.011,1.067,.093,'Madder')
            for j in range(5):folded(m,(x-.221,y+.726,z+.092*j),.704,.527,.092,u(-.056,.121),m.rng.choice(THREAD))
            for j in range(4):bobbin(m,(x-.153,y-.172+j*.143,z+.021),u(.841,1.014),m.rng.choice(THREAD))
            coil(m,(x-.532,y+.122,z+.014),.144,4,.009,.774,'Hemp')
            pitcher(m,x+.417,y-.596,z,.898,'Celadon')
        elif i==1:
            m.part='Bolt rack and wrapping table'
            counter(m,x,y+.03,w,d-.124,h*.833,side)
            z=H+h*.833
            cabinet(m,back+.116,y+.426,z,side,4,.423)
            drop(m,(front,y+.052,z+.006),.838,.678,.73,'Reserve',side)
            for j in range(4):
                folded(m,(x+.296,y+.099,z+j*.093+.021),.579,.683,.092,u(-.116,.033),('Woad','Madder','Reserve','Cloud')[j])
            pitcher(m,x+.382,y-.912,z,1.17,'Tea')
            pitcher(m,x+.077,y-.714,z,.939,'Celadon')
            cup(m,x+.541,y-.571,z+.007,.924,22)
            weave(m,x+.341,y+.934,z+.006,.914,False)
            for k in range(9):
                a=k*tau/9
                bobbin(m,(x+.341+.159*cos(a),y+.934+.159*sin(a),z+.251+u(0,.11)),1.,m.rng.choice(THREAD))
            for j in range(4):
                bolt(m,(x+.018,y-1.337,z+.168*j),X+.03*Y,1.091,.091,('Hemp','Madder','Reserve','Woad')[j])
            for j in range(4):
                for k in range(2):bobbin(m,(back+.341+k*.12,y-.438+j*.473,z+.999),.927,m.rng.choice(THREAD))
        elif i in (2,3):
            m.part='Fermentation and rinse vats'
            vat(m,(x,y-.177,H),w*.466,h,'Elm' if i==2 else 'Charred','MotherVat' if i==2 else 'Tea',False)
            vat(m,(x-.024,y+.982,H),.431,.69 if i==2 else .727,'Timber','MotherVat',False)
            pitcher(m,x,y-1.291,H,1.823 if i==2 else 1.42,'Tea',2)
            pitcher(m,front-side*.224,y-.987,H,.812,'Celadon')
            if i==2:
                weave(m,x+.447,y+1.534,H,.617,True)
                pitcher(m,x-.427,y+.478,H,.986,'Hare',2)
                coil(m,(x+.402,y+.612,H),.223,5,.014,.685)
            else:
                bundle(m,x+.409,y+.436,H,.992)
                pitcher(m,x-.423,y+1.346,H,.814,'Ink',1)
                coil(m,(x+.466,y-.797,H),.173,5,.012,.711)
        elif i==4:
            m.part='Prepared dyestuff and cargo'
            crate(m,x,y+.464,H,1.23,1.017,.892,'Timber')
            for j in range(2):bundle(m,x+.241-.523*j,y+.674,H+.892,1.015,'Hemp')
            for j in range(2):
                for k in range(2):bundle(m,x-.342+k*.6,y-.851+j*.532,H,u(.859,1.092),m.rng.choice(('Straw','Hemp','Woad')))
            pitcher(m,x+.309,y+.224,H+.892,.62,'Ink',2)
            pitcher(m,x-.273,y+.213,H+.892,.873,'Hare',1)
            coil(m,(x-.098,y-.637,H+.614),.218,5,.014)
        else:
            m.part='Return counter and waiting parcels'
            counter(m,x,y,w,d-.101,h-.143,side)
            z-=.143
            spar(m,'Elm',(-44.566,28.079,z-.031),(-44.566,28.745,z-.031),.279,.062,.012)
            folded(m,(-44.536,28.414,z+.001),.337,.586,.043,.006,'Cloud')
            drop(m,(front,y+.279,z+.012),.98,.681,.851,'Madder',side)
            for k in range(2):
                for j in range(5-k):
                    bolt(m,(x+u(-.106,.166),y+.051+.231*j+k*.11,z+.198*k+.018),
                         X+Y*u(-.034,.037),u(.839,1.191),.113,m.rng.choice(THREAD))
            for j in range(5):folded(m,(x-.214,y-.575,z+.091*j),.823,.64,.091,u(-.16,.061),m.rng.choice(THREAD))
            weave(m,x+.417,y-.657,z+.01,.924,True)
            bundle(m,x+.417,y-.657,z+.15,.767,'Hemp')
    return pivot(m,ORIGIN)

def author():
    yield goods()
