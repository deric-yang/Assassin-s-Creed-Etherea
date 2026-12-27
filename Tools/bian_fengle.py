"""Hand-cut building kit for Fengle. Use the same section book as the steps.
The large pieces have their own pivots, to keep Nanite bounds, streaming
and texture density local. Small repeated elements use the arcade kit.
"""
from bian_mesh import *
import wine_lane as f
from bian_revet import bond,ashlar,block,grass
from bian_dusk import set_pivot
from math import atan2,ceil,degrees

def plank(m,tint,p,q,w,d,h=.007):
    # A squared soffit and a shallow worn chamfer along the edge seen at
    # eye level. Caps at both ends share the same metre-scale UV frame.
    p,q=V(p),V(q)
    axis=(q-p).normalized()
    if (p-q).length<.017:return
    side=Z.cross(axis).normalized()
    up=axis.cross(side)
    r=min(w*.31,d*.31,h)
    ring=[(-w*.5,-d),(w*.5,-d),(w*.5,-r),(w*.5-r,0.),(-w*.5+r,0.),(-w*.5,-r)]
    m.profile(tint,[[c+u*side+v*up for u,v in ring] for c in [p,q]])

def chip(m,tint,bounds,top,base,bev,wear=.001):
    # A clipped trapezoid with independently distressed arrises. The
    # bottom is buried in grout and can be left open.
    ring=[V((p[0],p[1],top+m.rng.uniform(-wear,wear))) for p in bounds]
    if (ring[1]-ring[0]).cross(ring[2]-ring[1]).z<0:ring.reverse()
    cap=[]
    for i,p in enumerate(ring):
        q=(ring[i-1]-p).normalized()+(ring[(i+1)%4]-p).normalized()
        cap.append(p+q*(bev*m.rng.uniform(.74,1.31)))
    faces=[[V((p.x,p.y,base)) for p in ring],[p-Z*bev for p in ring],cap]
    m.profile(tint,faces,closed=False)
    m.face(tint,m.ids(cap))

def paving(m,x0,x1,y0,y1,z,dx=1.24,dy=.756,w=.012):
    if x1-x0<.19 or y1-y0<.16:return
    a=max(1,round((x1-x0)/dx));b=max(1,round((y1-y0)/dy))
    for j in range(b):
        for u,v in bond(m,x0,x1,a,(j%2)*.514,.071):
            c=y0+(y1-y0)*j/b+.003
            d=y0+(y1-y0)*(j+1)/b-.003
            tone=m.rng.choice(['Stone','Stone','Grey','Gritstone','RiverFlag','Stone','Grey'])
            chip(m,tone,[(u+.004,c),(v-.004,c),(v-.004,d),(u+.004,d)],z+m.rng.uniform(-.005,.004),z-.118,w)

def rampart(m,A,B,z,h,facing,detail):
    d=(B-A).normalized()
    L=(B-A).length
    turn=atan2(facing.y,facing.x)
    m.beam('Brick',A+Z*(z-h*.5-.041)-facing*.135,B+Z*(z-h*.5-.041)-facing*.135,.271,h-.079)
    for i in range(5):
        for low,high in bond(m,0,L,max(2,round(L/(1.232 if detail else 1.94))),.49*(i%2),.104):
            tone=m.rng.choice(['Brick','Gritstone','Brick','Rill','Gritstone'])
            c=A+d*((low+high)*.5)+Z*(z-.518-.421*i)
            if detail:ashlar(m,tone,c,high-low-.014,.411,.018,.033,turn)
            else:m.box(tone,c,(.081,high-low-.019,.408),degrees(turn))
    for ht,dep,size,tone in [(.296,.193,.136,'Gritstone'),(.184,.262,.123,'Grey'),(.117,.198,.052,'Brick')]:
        m.beam(tone,A+Z*(z-ht),B+Z*(z-ht),dep,size)
    n=round(L/1.399)
    for j in range(n):
        c=A.lerp(B,(j+.5)/n)+Z*(z+.021)
        plank(m,'Gritstone',c-d*(L/n-.009)*.5,c+d*(L/n-.009)*.5,.432,.167,.018)

def pier(m,item):
    a,b,y0,y1,z=item.a[0],item.b[0],item.a[1],item.b[1],item.a[2]
    h,=item.size
    # Do not tile the underside of the next platform. Keep enough stone
    # beneath the apron to prevent light leaks on stairs.
    k=int(round(z/f.PLINTH))-1
    m.box('Brick',((a+b)/2,(y0+y1)/2,z-h*.5-.038),(b-a-.158,y1-y0-.158,h-.071))
    if k==2:
        paving(m,a+.221,b-.221,y0+.218,y1-.218,z,1.503,.939)
        u=b
    else:
        u=f.TIERS[k+1][1]
        paving(m,a+.219,u,y0+.222,y1-.222,z)
        for x in (y0+.217,y1-.812):paving(m,u,b-.206,x,x+.586,z)
        paving(m,b-.974,b-.214,y0+.788,y1-.789,z)
    for low,high in [(y0,y1)]:
        rampart(m,V((a,low,0)),V((a,high,0)),z,h,-X,True)
        rampart(m,V((b,low,0)),V((b,high,0)),z,h,X,False)
    for s,t in [(-1,y0),(1,y1)]:
        rampart(m,V((a,t,0)),V((b,t,0)),z,h,s*Y,False)
    # Thin charcoal and limestone borders frame the central avenue.
    for s in (-1,1):
        for d,w,slot in [(4.46,.14,'Brick'),(4.62,.118,'Grey'),(4.709,.033,'Brick')]:
            y=f.Y+s*d
            m.beam(slot,(a+.227,y,z+.001),(min(71.7,u)-.049,y,z+.001),w,.027)

def boards(m,item):
    a,b,y0,y1,z=item.a[0],item.b[0],item.a[1],item.b[1],item.a[2]
    h=item.size[0]
    m.box('Charred',((a+b)*.5,(y0+y1)*.5,z-.5*h-.03),(b-a-.014,y1-y0-.014,h-.065))
    n=max(1,round((y1-y0)/.296))
    w=(y1-y0)/n
    for i in range(n):
        for u,v in bond(m,a,b,max(1,round((b-a)/4.39)),.23*(i%3),.113):
            t=z+m.rng.uniform(-.002,.001)
            y=y0+w*(i+.5)
            tone='OldLacquer' if item.style=='stage' else m.rng.choice(['Deck','Elm','Deck','Deck','Timber'])
            plank(m,tone,(u+.004,y,t),(v-.004,y,t),w-.004,.081,.004)
            if i%3==1:
                for end in (u+.06,v-.06):m.post('Iron',end,y,z-.007,.008,.009,6)
    for x in (a+.072,b-.072):
        for dh,w,k in [(.073,.124,'Vermilion'),(.204,.146,'OldLacquer'),(.158,.162,'Burnished')]:
            m.beam(k,(x,y0,z-dh),(x,y1,z-dh),w,.159 if k!='Burnished' else .017)
    for y in (y0+.084,y1-.084):
        m.beam('OldLacquer',(a,y,z-.236),(b,y,z-.236),.175,.228)
        m.beam('Burnished',(a,y,z-.317),(b,y,z-.317),.189,.022)
    for i in range(round((b-a)/.646)):
        x=a+(i+.5)*(b-a)/round((b-a)/.646)
        m.beam('Timber',(x,y0+.067,z-h-.042),(x,y1-.067,z-h-.042),.121,.151)

def stone_step(m,a,b,width,n):
    d=V((b.x-a.x,b.y-a.y,0.)).normalized()
    L=f.through(a,b)/n
    turn=atan2(d.y,d.x);side=Z.cross(d)
    for i in range(n):
        p=a.lerp(b,(i+.5)/n)
        low=a.z-.123
        inner=V((p.x,p.y,(low+p.z)*.5-.032))
        m.box('Brick',inner,(L+.005,width-.043,p.z-low-.076),degrees(turn))
        for j,(u,v) in enumerate(bond(m,-width*.5+.317,width*.5-.317,max(2,round(width/1.21)),.394*(i%2),.113)):
            point=p+side*((u+v)*.5)
            tone=m.rng.choice(['Rill','Grey','Gritstone','Stone','Grey','RiverFlag'])
            block(m,tone,point,L-.006,v-u-.007,.275,.017,turn)
            if m.rng.random()<.14:
                for k in range(3):
                    o=p+side*(u+.01)+d*m.rng.uniform(.082,.176)
                    m.melon('KilnMoss',o,.056,.054,.019,6,3)
        for s in (-1,1):
            point=p+side*((width-.316)*s*.5)
            block(m,'Stone',point+Z*.146,L-.006,.312,.426,.023,turn)
            if i%4==2:grass(m,point-side*s*.148+Z*.015,.156,11)

def steps(m,item):
    a,b=V(item.a),V(item.b);w,n=item.size
    if item.style=='marble':return stone_step(m,a,b,w,n)
    d=V((b.x-a.x,b.y-a.y,0.)).normalized()
    side=Z.cross(d)
    for s in (-.46,.46,0.):
        offset=side*w*s-Z*.226
        m.beam('OldLacquer',a+offset,b+offset,.158,.336)
    L=f.through(a,b)/n
    for i in range(n):
        p=a.lerp(b,(i+.5)/n)
        plank(m,'Deck',p+side*w*.5,p-side*w*.5,L+.036,.078,.009)
        p1=p-d*(.5*L-.039)-Z*.117
        m.beam('Timber',p1+side*w*.49,p1-side*w*.49,.063,.196)
        for s in (-1,1):
            m.post('Iron',p.x,p.y+s*(.5*w-.257),p.z-.008,.011,.016,8)
            m.beam('Burnished',p-d*(L*.5+.011)-Z*.024+side*s*(w*.5-.126),
                 p-d*(L*.5+.011)-Z*.024+side*s*(w*.5-.323),.018,.064)

def diamond(m,p,q,side,L,finish='Vermilion'):
    c=(p+q)*.5
    e=(q-p).normalized()
    w=min(L*.37,.289)
    for j in (-1.,1.):
        m.beam(finish,c+w*e*j,c+Z*.21,.042)
        m.beam(finish,c+w*e*j,c-Z*.21,.042)
    m.rod('Burnished',c-side*.04,c+side*.04,.066,6)

def banister(m,item):
    a,b=V(item.a),V(item.b);d=(b-a).normalized()
    yaw=degrees(atan2(d.y,d.x))
    side=Z.cross(d).normalized()
    stone=item.style=='stone'
    ivory=item.style=='key'
    h=item.size[0]
    blocksize=1.77 if stone else 1.49
    count=max(1,round((b-a).length/blocksize))
    pole='Grey' if stone else 'Vermilion'
    frame='Gritstone' if stone else 'OldLacquer'
    trim='Rill' if stone else 'Burnished'
    if (a-b).length<.33:
        m.beam(frame,a+.56*Z,b+.56*Z,.099,.793)
        return
    for height,width,dz,shade in [(.17,.102,.164,frame),(.774,.119,.094,pole),(.864,.062,.032,trim),(.944,.129,.093,frame)]:
        m.beam(shade,a+Z*h*height,b+Z*h*height,width,dz)
    for i in range(count+1):
        p=a.lerp(b,i/count)
        m.box(pole,p+Z*(h*.473),(.144,.144,h*.979),yaw)
        m.box(frame,p+Z*.131,(.201,.201,.261),yaw)
        m.box(trim,p+Z*.934,(.166,.166,.044),yaw)
        if stone:
            m.lathe('Stone',p,[(.947,.124),(.971,.124),(.994,.081),(1.042,.114),(1.102,.078),(1.163,.011)],8,smooth=False)
        else:
            m.box(frame,p+Z*1.014,(.168,.168,.088),yaw)
            m.lathe('Burnished',p,[(1.058,.079),(1.101,.059),(1.113,.041),(1.149,.003)],6,smooth=False)
        if i==count:break
        q=a.lerp(b,(i+1)/count);l=(q-p).length
        if l<.547:continue
        if stone:
            m.beam('Stone',p+Z*.494,q+Z*.494,.086,.371)
            if l>.92:
                for s in [-1,1]:
                    for c in [.281,.719]:
                        u=p.lerp(q,c)+Z*.495
                        m.beam('Grey',u+side*.048*s-d*l*.133,u+side*.048*s+d*l*.133,.017,.21)
                    u=p.lerp(q,.5)+Z*.5+side*.065*s
                    m.rod('Rill',u,u+side*.031*s,.182,8,.147,smooth=False)
                    m.ring('Gritstone',u+side*.023*s,.118,.021,10,side)
        else:
            diamond(m,p+Z*.508,q+Z*.508,side,l,'Burnished' if ivory else 'Vermilion')
            for delta in [.171,.831]:
                x=p.lerp(q,delta)
                m.box(pole,x+Z*.494,(.05,.061,.496),yaw)
            if l>.99:
                for h0 in [.33,.672]:
                    m.beam('Vermilion',p+Z*h0,p.lerp(q,.17)+Z*h0,.039)
                    m.beam('Vermilion',q+Z*h0,q.lerp(p,.17)+Z*h0,.039)

def pillar(m,item):
    a,b=V(item.a),V(item.b);r=item.size[0]
    h=(b-a).length
    if item.style=='transfer':
        m.part='Transfer girder above the listeners'
        for k,z,d,w in [('Timber',.296,.514,.244),('Burnished',.426,.549,.021),
                        ('Vermilion',.48,.527,.091),('OldLacquer',.556,.572,.066)]:
            m.box(k,a-Z*z,(8.539,d,w))
        for s in (-1.,1.):
            p=a+X*(4.26*s)
            for k,u in [('Timber',0.),('Burnished',.11),('Burnished',-.11)]:
                m.beam(k,p+Y*u-Z*1.404,p+Y*u-X*(1.131*s)-Z*.542,.046 if u else .242,.192 if not u else .043)
            for j in range(7):
                for side in (-1.,1.):
                    m.melon('Burnished',p-X*s*(.281+.569*j)+Y*side*.258-Z*.313,.053,.026,.053,8,4)
        m.part='post'
    m.lathe('Gritstone',a,[(-.057,r*1.62),(.163,r*1.62),(.214,r*1.33),(.28,r*1.318),(.31,r*1.208)],10)
    m.lathe('Grey',a,[(.268,r*1.082),(.341,r*1.284),(.388,r*1.27),(.435,r*1.06)],14)
    m.rod('Vermilion',a+Z*.421,b,r,13,r*.92)
    for j in range(max(1,round(h/f.RISE))):
        top=a+Z*((j+1)*f.RISE)
        for z,w,shade in [(.531,.077,'OldLacquer'),(.49,.018,'Burnished'),(.374,.054,'Burnished'),(.296,.071,'OldLacquer')]:
            m.rod(shade,top-Z*z,top-Z*(z-w),r*1.061,12)
        for v,s,depth,colour in [(.222,1.074,.142,'Timber'),(.143,1.34,.113,'OldLacquer'),(.072,1.64,.071,'Vermilion')]:
            m.box(colour,top-Z*v,(2*r*s,2*r*s,depth))
    for z,shade in [(.449,'Burnished'),(.48,'OldLacquer'),(.553,'Burnished')]:
        m.rod(shade,a+Z*z,a+Z*(z+.034),r*1.036,12)

def panels(m,item):
    a,b=V(item.a),V(item.b)
    span=(a-b).length
    n=max(1,round(span/1.23))
    h,deep=item.size;d=(b-a).normalized()
    angle=degrees(atan2(d.y,d.x));side=Z.cross(d)
    for j in range(n):
        p=a.lerp(b,j/n);q=a.lerp(b,(j+1)/n)
        m.beam('Timber',p+Z*.414,q+Z*.414,deep,.83)
        m.beam('OldLacquer',p+Z*(h-.281),q+Z*(h-.281),deep,.567)
        m.beam('Paper',p+Z*(h*.5+.142),q+Z*(h*.5+.142),.048,h-1.375)
        for k in range(7):
            loc=p.lerp(q,k/7)
            w=.074 if not k else .029
            m.box('Vermilion' if k else 'OldLacquer',loc+Z*h*.5,(w,w+.056,h),angle)
        for e in [.14,.703,.844,1.188,2.481,2.86,3.391]:
            if e<h:m.beam('OldLacquer' if e>.151 else 'Burnished',p+Z*e,q+Z*e,deep,.052)
        diamond(m,p+Z*2.053,q+Z*2.053,side,span/n)
        for sign in (-1,1):
            u=(p+q)*.5+side*.096*sign+Z*.42
            m.beam('Elm',u-d*span/n*.344,u+d*span/n*.344,.082,.439)

def author():
    import sys
    g=f.draw()
    for name,items in g.objects.items():
        if '--only' in sys.argv and name not in sys.argv:continue
        m=Kit(name)
        for item in items:
            m.part=item.kind
            if item.kind=='deck':
                if item.style=='pier':pier(m,item)
                else:boards(m,item)
            elif item.kind=='post':pillar(m,item)
            elif item.kind=='rail':banister(m,item)
            elif item.kind=='flight':steps(m,item)
            elif item.kind=='wall':panels(m,item)
            elif item.kind=='bar':
                import bian_wine_tables
                bian_wine_tables.serving(m,item)
            else:raise ValueError(item)
        yield set_pivot(m,f.pivot(items))
