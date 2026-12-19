"""The inclined dyers' lanes, built from individually laid stones and woodwork."""
from bian_mesh import *
from bian_carpentry import board
from bian_tea import pivot
import paper_walk as p
from math import ceil

ORIGIN=(-43.,-33.,0.)
WALKS=('Dais','Rack','Bobbin')

def chiseled(m,x,y,z,w,d,h=.19,eaten=1):
    """Irregular nosings with bevels and localised chips. First UV stores
    distance to the edge for growth, second UV the colour of this stone."""
    u=m.rng.uniform
    tone=u(.036,.837)
    shade=u(-.002,.006)
    drift=u(-.006,.006)
    low=z-h
    w=w/2-u(.001,.0027)
    d=d/2-u(.001,.0024)
    l=min(.0081,w*.084,d*.084)
    outline=[]
    for a,b,c,q in ((-w,-d,w,-d),(w,-d,w,d),(w,d,-w,d),(-w,d,-w,-d)):
        length=hypot(a-c,b-q)
        n=max(2,ceil(length/.171))
        for j in range(n+1):
            f=(j+1.17*u(-.221,.221))/n if j!=0 and j!=n else u(.22,1.49)*l/length
            if j==n:f=1-f
            A=a+(c-a)*f;B=b+(q-b)*f
            chip=eaten*(u(.007,.025) if u(0,1)<.126 else 0.)
            stroke=u(.0004,.0013)
            nx=-(q-b)/length;ny=(c-a)/length
            outline.append((A,B,nx,ny,stroke,chip))
    rings=[];rise=u(.010,.023)
    for layer in range(4):
        row=[]
        for A,B,nx,ny,sc,k in outline:
            bevel=[0,0,.004+.35*k,rise+.84*k][layer]
            ht=[low,z-rise-u(.001,.005)-k,z-.004-k*.22,z][layer]
            maxh=min(w,d)*.66
            shrink=min(bevel,maxh)
            # A small, homothetic bevel at the corners keeps facets convex.
            row.append((x+A*(1-shrink/w)+nx*sc,y+B*(1-shrink/d)+ny*sc,
                        ht+shade+drift*A+u(-.002,.0017)))
        rings.append(m.ids(row))
    spans=[.002,.004,.009,rise+.011]
    for j,(a,b) in enumerate(each(rings)):
        for i in range(len(a)):
            q=(i+1)%len(a)
            t0=tone+.137*i/len(a);t1=tone+.137*(i+1)/len(a)
            m.face('Gritstone',[a[i],a[q],b[q],b[i]],[(spans[j],t0),(spans[j],t1),(spans[j+1],t1),(spans[j+1],t0)])
    centre=m.ids([(x,y,z+shade+u(.0009,.004))])[0]
    for k,(i,j) in enumerate(each(rings[-1],True)):
        t0=tone+.137*k/len(outline);t1=tone+.137*(k+1)/len(outline)
        m.face('Gritstone',[i,j,centre],[(spans[-1],t0),(spans[-1],t1),(min(w,d)+.058,tone+.071)])
    # A solid bed under the pavers closes the underside.

def scatter(m,x,y,z,lean,amount=4):
    u=m.rng.uniform
    for j in range(amount):
        a=lean+u(-1.32,1.32)
        v=V((cos(a),sin(a),0));w=Z.cross(v)
        length=u(.039,.224);width=u(.005,.012)
        origin=V((x+u(-.045,.045),y+u(-.029,.029),z-.016))
        peak=u(.027,.16)
        base=origin+Z*peak*.47+v*length*.084
        mid=base+Z*peak*.43+v*length*.322
        tip=mid+v*length*.51+Z*peak*u(-.19,.42)
        a=m.ids([origin-width*w,origin+width*w,base+width*w,base-width*w,mid-width*w*.6,mid+width*w*.6,tip])
        m.face('Verdure',a[:4],[(0,0),(1,0),(1,.45),(0,.45)])
        m.face('Verdure',[a[3],a[2],a[5],a[4]],[(0,.45),(1,.45),(1,.78),(0,.78)])
        m.face('Verdure',[a[4],a[5],a[6]],[(0,.78),(1,.78),(.5,1)])

def growth(m,x,y,z,dx,dy,n):
    u=m.rng.uniform
    for i in range(n):
        a=x+u(-.5,.5)*dx;b=y+u(-.5,.5)*dy
        if u(0,1)<.33:scatter(m,a,b,z,1.,m.rng.randint(3,10))
        for j in range(m.rng.randint(2,7)):
            d=u(.008,.054)
            m.melon('Moss',(a+u(-.126,.126),b+u(-.081,.081),z+.002),1.33*d,.93*d,d*.41,6,3)

def slates(m,x,y,z,w,d,side=False,land=False):
    u=m.rng.uniform
    span=d if side else w
    num=max(1,round(span/(1.13 if land else 1.312)))
    ends=[-.5*span]+[(i/num-.5)*span+u(-.31,.32)*span/num for i in range(1,num)]+[span*.5]
    for l,r in each(ends):
        ctr=(l+r)/2;flat=(r-l)
        z0=z+u(-.007,.002)
        if side:chiseled(m,x,y+ctr,z0,w,flat,.145 if land else .281)
        else:chiseled(m,x+ctr,y,z0,flat,d,.145 if land else .281)

def stone(m,north):
    u=m.rng.uniform
    for k,x1,x2,y1,y2,z,timber in p.LANDINGS:
        if timber or ((k in ('Yard','Salt'))!=north):continue
        m.part='Court_'+k
        w=x2-x1;d=y2-y1
        m.box('Brick',((x2+x1)/2,(y2+y1)/2,(z-.053)*.5-.031),(w,d,z+.006))
        n=round(d/.491)
        for i in range(n):
            slates(m,(x1+x2)*.5,y1+(i+.5)*d/n,z,w,d/n,False,True)
        for side in [-1,1]:
            x,y=(x1+.163 if side==-1 else x2-.163,(y2+y1)/2) if north else ((x2+x1)/2,y1+.145 if side==-1 else y2-.145)
            growth(m,x,y,z,.22 if north else w,d if north else .21,max(4,int(w*d*.241)))
    for k,j,x,y,z,w,d in p.treads():
        if k in WALKS or ((w>d)!=north):continue
        m.part='Nosing_'+k
        span=w if not north else d
        m.box('Brick',(x,y,z*.5-.064),(w-.051,d-.051,z+.005))
        slates(m,x,y,z,w,d,not north)
        for s in (-1,1):
            a=x+s*(w*.5-.167) if north else x
            b=y if north else y+s*(d*.5-.177)
            if u(0,1)<.72:growth(m,a,b,z,.183,.149,m.rng.randint(1,3))
            if j%3==0:
                for i in range(4):
                    m.melon('Charred' if u(0,1)>.3 else 'Straw',
                        (a+u(-.102,.128),b+u(-.138,.124),z+.011),u(.013,.046),.014,u(.005,.012),6,2)
    # Continuous cap and trough along the main stepped street.
    for k,(x,y,z),(a,b,h),width,n in p.STAIRS[:6]:
        if (x==a)!=north:continue
        axis=V((a-x,b-y,0)).normalized()
        cross=Z.cross(axis)
        for sign in (-1,1):
            m.part='Scupper_'+k
            start=V((x,y,z))+cross*sign*(width*.5-.147)
            end=V((a,b,h))+cross*sign*(width*.5-.147)
            for i in range(3):
                lo=start.lerp(end,i/3);hi=start.lerp(end,(i+1)/3)
                m.beam('Stone',lo+Z*.134,hi+Z*.134,.294,.312)
                m.beam('Brick',lo+Z*.273,hi+Z*.273,.267,.092)
                for q in (-1,1):
                    shift=cross*q*.096
                    m.beam('Stone',lo+Z*.338+shift,hi+Z*.338+shift,.087,.065)
                if i==0:
                    for v in arc(.13,.85,6):
                        t=lo.lerp(hi,v)+Z*.333
                        m.beam('Charred',t-.125*cross,t+.125*cross,.023,.017)
    return pivot(m,ORIGIN)

def carve_rail(m,a,b):
    a,b=V(a),V(b)
    u=m.rng.uniform
    span=(b-a).length
    n=max(1,round(span/1.64))
    m.part='Balusters'
    for h,w,key in [(1.032,.116,'Timber'),(.924,.052,'Oak'),(.787,.044,'Oak'),(.532,.045,'Timber'),(.187,.09,'Timber')]:
        m.beam(key,a+Z*h,b+Z*h,w,w*.83)
    for f in arc(0.,1.,n):
        x,y,z=mid(a,b,f)
        m.box('Timber',(x,y,z+.524),(.139,.139,1.129))
        m.box('Oak',(x,y,z+1.119),(.192,.191,.056))
        m.post('Charred',x,y,z+1.148,.083,.083,8,.048)
        m.post('Brass',x,y,z+1.211,.042,.049,8,.021)
    for i in range(n):
        f=round(span/n/.243)
        for j in range(f):
            s=mid(a,b,(i+j/f)/n)
            e=mid(a,b,(i+(j+1)/f)/n)
            m.beam('Oak',mid(s,e,.5)+Z*.199,mid(s,e,.5)+Z*.789,.034)
            m.beam('Timber',s+Z*.531,e+Z*.791,.036)
            m.beam('Timber',s+Z*.791,e+Z*.531,.036)

def timber():
    m=Kit('PaperBridge')
    u=m.rng.uniform
    for k,x1,x2,y1,y2,z,f in p.LANDINGS:
        if not f:continue
        m.part='Crossing_'+k
        n=round((y2-y1)/.218)
        for j in range(n):
            y=y1+(y2-y1)*(j+.5)/n
            board(m,m.rng.choice(['Timber','Deck','Deck','Oak']),(x1,y,z),(x2,y,z),(y2-y1)/n-.007,.118)
        m.box('Charred',((x1+x2)*.5,(y1+y2)*.5,z-.156),(x2-x1,y2-y1,.114))
        for x in arc(x1+.148,x2-.148,max(1,round((x2-x1)/.661))):
            m.beam('Timber',(x,y1,z-.326),(x,y2,z-.326),.222,.258)
        for y in arc(y1+.078,y2-.078,max(1,round((y2-y1)/1.314))):
            m.beam('Oak',(x1-.17,y,z-.204),(x2+.17,y,z-.204),.137,.152)
    for k,j,x,y,z,w,d in p.treads():
        if k not in WALKS:continue
        m.part='Passage_'+k
        a,b=(V((w*.5,0,0)),d) if w>d else (V((0,d*.5,0)),w)
        c=V((x,y,z))
        board(m,'Deck' if j%4 else 'Oak',c-a,c+a,b+.018,.112)
        m.box('Timber',(x,y,z-.176),(w,d,.173))
        for s in [-.716,.716]:
            for t in (-1,1):
                r=Z.cross(a.normalized())*b*.314*t
                m.post('Iron',*(c+s*a+r-Z*.013),.019,.013,7)
    for a,b,z in p.FENCES:
        if z>1.82:carve_rail(m,(*a,z),(*b,z))
        else:
            x,y=a;u,v=b
            m.box('Brick',(x,(v+y)*.5,z*.5+.476),(.231,abs(v-y),z+.984))
            m.box('Stone',(x,(v+y)*.5,z+.987),(.301,abs(v-y),.141))
    for k,a,b,w,n in p.STAIRS[-3:]:
        left=Z.cross((V(b)-V(a))).normalized()
        for s in (-1,1):
            x=V(a)+left*s*(w*.5)
            y=V(b)+left*s*(w*.5)
            m.beam('Timber',x-Z*.175,y-Z*.175,.203,.357)
            if k!='Dais' or s==1:carve_rail(m,x,y)
    for x in (-43.53,-41.27,-39.19):
        for y in (-18.515,-16.926):
            m.post('Stone',x,y,-.041,.49,.241,8,.181)
            m.post('Timber',x,y,.369,3.409,.146)
            for s in (-1,1):
                m.beam('Oak',(x,y,3.041),(x+.691*s,y,3.737),.099,.153)
    return pivot(m,ORIGIN)

def author():
    return [stone(Kit('PaperSteps'),False),stone(Kit('LowerSteps'),True),timber()]
