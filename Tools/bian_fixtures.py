"""Small objects in the two schools. Millimetres matter on close shots.
Fillets, inlay, bent cloth and ink are actual mesh, the screen uses six
adjacent UV ranges from one landscape.
"""
from bian_mesh import *
from bian_studio import textleaf,lamp,saucer,cup,curtains,painting,tassel,vase
from bian_precincts import book,paper,candle,hanging,plaque,letter,base,lantern
from bian_woodland import ray,crown,leaf
from chambers import BENCH,VOWS,S

def loc(key):
    x,y,z,w,d,h=BENCH[key] if key in BENCH else VOWS[key]
    return V((x,y,z+h))

def table(m,key,colour='Elm',inlay=False):
    x,y,z,w,d,h=BENCH[key] if key in BENCH else VOWS[key]
    c=V((x,y,z))
    top=c+Z*h
    m.part=key
    m.box(colour,top-Z*.053,(w,d,.106))
    m.box('Brass' if inlay else 'Oak',top-Z*.071,(w+.016,d+.016,.012))
    inset=.067
    for side in (1.,-1.):
        for hand in (-1,1):
            low=c+X*side*(w*.5-inset)+Y*hand*(d*.5-inset)
            foot=low+Z*.042
            knee=low-X*.027*side-Y*.021*hand+Z*(h-.236)
            m.beam(colour,foot-Z*.023,knee,.074)
            m.box('Brass' if inlay else 'Timber',low+Z*.024,(.086,.086,.041))
            m.box(colour,knee+Z*.084,(.099,.099,.171))
            m.box('Oak',knee,(.104,.104,.017))
            if w>.69:m.beam(colour,knee-Z*.128,knee+Z*.066-X*side*.181,.032,.044)
        p=c+X*side*(w*.5-inset-.006)
        m.beam(colour,p+Y*(d*.5-.11)+Z*.206,p-Y*(d*.5-.11)+Z*.206,.048,.066)
        m.beam(colour,p+Y*(d*.5-.078)+Z*(h-.144),p-Y*(d*.5-.078)+Z*(h-.144),.061,.113)
        m.box(colour,c+Y*side*(d*.5-inset-.011)+Z*(h-.161),(w-.128,.043,.112))
        if inlay:
            m.box('Brass',c+Y*side*(d*.5-inset+.014)+Z*(h-.161),(w-.127,.009,.016))
    if w>1.21:
        m.box('Timber',c+Z*.233,(w-.136,.056,.073))
    return top

def glyph(m,ch,p,u,v,size,dye='Ink'):
    # Coordinates are defined in the reader's frame (up cross right).
    pts,tris=letter(ch)
    vtx=[p+u*(a*size)+v*(b*size) for a,b in pts]
    idx=m.ids(vtx);face=v.cross(u)
    for i,j,k in tris:
        if (vtx[j]-vtx[i]).cross(vtx[k]-vtx[i]).dot(face)<0:j,k=k,j
        m.face(dye,[idx[i],idx[j],idx[k]])

def scroll(m,o,u,w,h,phrase,dye='Reserve',light='Hemp',back=False):
    o=V(o);n=Z.cross(u)
    a=Z*h*.5
    m.beam(dye,o-u*w*.5,o+u*w*.5,.029,h)
    m.beam(light,o+n*.019-u*w*.446,o+n*.019+u*w*.446,.016,h*.804)
    for s in (-1.,1.):
        m.rod('Oak',o+s*a-u*w*.575,o+s*a+u*w*.575,.03,9)
        for r in (-1,1):m.rod('Brass',o+s*a+u*r*.534*w,o+s*a+u*r*w*.596,.034,8)
    m.box('SealingWax',o+n*.034-Z*.342*h-u*w*.247,(.061,.061,.089))
    if not phrase:return
    size=min(.692*w,.697*h/len(phrase))
    for j,ch in enumerate(phrase):
        glyph(m,ch,o+n*.031+Z*(.5*(len(phrase)-1)-j)*size*1.119,u,Z,.965*size,
              'Hemp' if light=='Ink' else 'Ink')

def mat(m,c,w,d,edge='Reserve',body='Straw',a=0):
    o=tr(*c,a)
    m.box(body,o(0,0,.018),(w,d,.026),a)
    for s in (1,-1):
        m.box(edge,o(s*(w*.5-.038),0,.025),(.071,d+.011,.03),a)
        m.box('Burnished',o(s*(w*.5-.057),0,.042),(.007,d,.006),a)
        m.box(edge,o(0,s*(d*.5-.026),.019),(w-.104,.049,.029),a)
    for j in range(int(w/.039)):
        m.box('Bamboo',o((j+.5)*.039-w*.5,0,.03),(.005,d-.096,.005),a)

def stool(m,c,r=.31,tint='DrySilk'):
    m.lathe('Elm',c,[(0.,.77*r),(.061,.788*r),(.166,.681*r),(.306,.68*r),(.356,.837*r),(.418,.925*r)],12)
    m.lathe(tint,V(c)+Z*.411,[(0.,r),(.048,1.03*r),(.088,.853*r),(.091,.08*r)],20)
    m.ring('Brass',V(c)+Z*.399,r*.904,.009,20)
    for i in range(12):
        q=V(c)+ray(tau*i/12)*.72*r
        m.rod('Oak',q+Z*.073,q+Z*.338,.019,6)

def fold(m,key,painting_name=None,n=6,dye='Woad',positive=False,verse=(),medallion=None):
    x,y,z,w,d,h=BENCH[key] if key in BENCH else VOWS[key]
    m.part=key
    wider=w>d
    left=V((x,y,z))+(-X*w*.5 if wider else -Y*d*.5)
    length=max(w,d)
    dep=min(d,w)
    for i in range(n):
        def foot(k):return left+(X if wider else Y)*(length*k/n)+(Y if wider else X)*(-.5+k%2)*dep*.746
        a=foot(i);b=foot(i+1)
        v=(b-a).normalized()
        u=v if positive==wider else -v
        normal=Z.cross(u)
        e=(a+b)*.5+Z*h*.553
        size=(a-b).length
        frame=Z*(h*.432)
        m.beam('OldLacquer',a+Z*h*.526,b+Z*h*.526,.084,h*.946)
        for s in (1,-1):
            m.beam('Brass',e-u*size*.5+s*frame,e+u*size*.5+s*frame,.102,.021)
            p=e+u*(size*.5-.014)*s
            m.beam('Elm',p-Z*h*.552,p+Z*h*.456,.076)
            m.rod('Brass',p-Z*h*.553,p-Z*h*.502,.061,9)
        if painting_name:
            j=i if u.dot(v)>0 else n-i-1
            painting(m,painting_name,e+normal*.049,u,Z,size-.077,h*.791,j/n,(j+1)/n)
        else:
            m.beam(dye,e+normal*.044-u*(size*.5-.057),e+normal*.044+u*(size*.5-.057),.019,h*.798)
            for k in range(10):
                p=e+normal*.063+u*(k-4.5)*(size-.126)*.092
                m.beam('Oak',p-Z*h*.367,p+Z*h*.367,.018)
        if medallion:medallion(m,i,e+normal*.095,u,normal,size,h)
        back=e-normal*.056
        m.beam('Sealed',back-u*(size*.5-.057),back+u*(size*.5-.057),.011,h*.776)
        if verse and i<len(verse):
            scroll(m,back-normal*.029,-u,size*.763,h*.662,verse[i],'Woad')
        for p in (a,b):m.melon('Brass',p+Z*(h+.015),.041,.041,.071)

def rolls(m,q,n=7,wall=0.,k=1.0):
    p=tr(*q,wall)
    for j in range(n):
        h=m.rng.uniform(.301,.543)*k
        v=(j-(n-1)/2)*.093*k
        m.rod('Cream' if j%4 else 'Hemp',p(-h*.5,v,.047*k),p(h*.5,v,.047*k),.045*k,12)
        m.rod('Bamboo',p(-h*.5-.023,v,.047*k),p(h*.5+.023,v,.047*k),.012*k,8)
        for u in (-.113,.146):
            m.rod('Madder' if j%5 else 'Woad',p((u-.01)*h,v,.047*k),p((u+.03)*h,v,.047*k),.047*k,10)

def stack(m,c,n=4,angle=0,k=.938):
    for j in range(n):
        book(m,*(V(c)+Z*(j*k*.042)),angle+m.rng.uniform(-4.87,3.11),k)

def leaves(m,q,n=3,angle=0,phrase='',sealed=False,k=1.):
    # Drafts lie in the local reading direction. Real character outlines are
    # reserved for the short lines a visitor can reasonably decipher.
    u=ray(radians(angle));v=ray(radians(angle-90.))
    for j in range(n):
        m.box('Hemp' if j%2 else 'Cream',V(q)+Z*j*.005,(.287*k,.429*k,.005),angle+(m.rng.uniform(-16,14) if j!=n-1 else 0.))
    o=V(q)+Z*(n*.005+.002)
    width=.171 if phrase else .26
    side=-.05 if phrase else 0.
    textleaf(m,(int(abs(o.x)*30.)+int(o.z*100))%10,o+u*side*k+Z*.003,u,v,width*k,.411*k)
    if sealed:m.box('SealingWax',o+u*.053*k-v*.14*k,(.055*k,.055*k,.003),angle-2.4)
    for i,ch in enumerate(phrase):
        glyph(m,ch,o+u*.063*k+v*k*(.152-i*.059),u,v,.043*k)

def lattice(m,c,w,h,a=0.,inner='DrySilk'):
    # Book cupboards. Two closed doors below the shelves, no spines in
    # the pull-out drawers, and provision for an identifying tablet.
    p=tr(*c,a)
    m.box('Elm',p(0,-.227,h*.5),(w,.052,h),a)
    for i in (-1,1):
        m.box('Timber',p(i*(w/2-.034),0,h*.5),(.068,.497,h+.017),a)
        m.box(inner,p(i*(.25*w-.017),.208,h*.165),(w*.5-.059,.066,h*.293),a)
        m.box('Brass',p(i*.093,.244,h*.183),(.092,.017,.145),a)
        m.ring('Brass',p(i*.093,.282,h*.183),.033,.008,10,ray(radians(a+90)))
    n=max(2,int(h/.427))
    for i in range(n+1):
        z=.32*h+i*.68*h/n
        m.box('Oak',p(0,0,z),(w+.061,.529,.048),a)
        if i==n:continue
        for j in range(1,int(w/.429)+1):
            x=-w*.5+j*w/(int(w/.429)+1)
            if (j+i)%3:stack(m,p(x,-.006,z+.024),int(.56*h/n/.041),a,.913)
            else:rolls(m,p(x,0,z+.025),4,a+90.,.689)
