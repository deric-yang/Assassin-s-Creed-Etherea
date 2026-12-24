"""Ground beyond the last walkable dykes and the high-town orchard.
Low vees on the slopes are gullies, not free-standing boulders. Project
the banks, coppices and foundations back to the actual triangle soup.
"""
from math import cos,sin,hypot,tau,pi,radians,atan2
from collections import Counter
from mathutils.bvhtree import BVHTree
from mathutils.noise import noise
from bian_mesh import Kit,V,X,Y,Z,each,arc,knot
from bian_woodland import ray,leaf
from bian_escarpment import surface,crown,ledge
from foothill import advance,terraces_for_display

def visible_piece(m,start=0,after=0):
    return BVHTree.FromPolygons(m.v[start:],[tuple(i-start for i in f) for f in m.f[after:]])

def cast(db,x,y,blender=False):
    p,n,*_=db.ray_cast(V((x,-y if blender else y,292.)),-Z,305.)
    if p is None:return None,None
    if blender:p.y=-p.y;n.y=-n.y
    if n.z<0.:n=-n
    return p,n

def bushes(m,p,r,tint):
    u=m.rng.uniform
    for j in range(4):
        direction=ray(tau*j/4+u(-.57,.57))
        base=p+direction*r*u(.07,.44)
        end=base+Z*u(.391,.792)*r+direction*r*u(.1,.28)
        m.rod('Bark',p-Z*.373*r,end,.027*r,4,.018*r)
        for k in range(8):
            v=ray(k*2.392+1.67*j)*u(.43,.84)
            v.z=u(-.28,.633)
            leaf(m,tint,end-.25*r*v,v*r,u(-1.3,1.3),r*u(.22,.41))

def edge(x,y):
    # Compact support outside the last playable paving. Do not cross a
    # branch of the river, nor move the source fields used for collision.
    return max(abs(x)-185.047,abs(y)-250.028)

def scree(db,s):
    m=Kit('ScreeEast' if s>0 else 'ScreeWest')
    m.part='Exposed margins'
    def contour(x,y):
        def n(i,j,k):return noise((x*i,y*j,k),noise_basis='PERLIN_NEW')
        dist=edge(x,y)
        a=n(.026,.037,19.21)
        b=n(.083,.108,32.17)
        c=n(.227,.314,6.78)
        ridge=x*.048+y*.047+.877*a+.487*b
        spur=sin(ridge*2.)*.531+cos(ridge*1.448+.121*b+.111*y)*.482
        raw=3.392+3.817*a+1.98*b+1.323*spur+.7*c
        w=knot(dist/5.33)
        height=-.267+w*(.892+.749*b+.352*c)+(raw+.341)*advance(1.28,35.,dist)
        height*=advance(19.,36.,abs(x))
        toe=1.-(1.-advance(18.,34.,abs(x)))*(1.-advance(254.,318.,abs(y)))
        return -2.945+(height+2.945)*toe-10.*advance(102.,128.,dist)
    # Square the corners of the contact along the two bank axes, and
    # share the same vertex strip there to avoid a diagonal crack.
    xx=arc(18.3,185.047,123)+arc(185.047,314.,87)[1:]
    yy=arc(-377.,-250.028,97)+arc(-250.028,250.028,336)[1:]+arc(250.028,377.,97)[1:]
    nodes={}
    def node(i,j):
        if (i,j) not in nodes:
            x,y=s*xx[i],yy[j]
            nodes[i,j]=m.ids([V((x,y,contour(x,y)))])[0]
        return nodes[i,j]
    for i in range(len(xx)-1):
        for j in range(len(yy)-1):
            if i<123 and 97<=j<433:continue
            cells=[(i,j),(i+1,j),(i+1,j+1),(i,j+1)][::s]
            m.face('Moss',[node(*ij) for ij in cells],[(4.+.22*xx[a],.22*yy[b])for a,b in cells],True)
    model=visible_piece(m)
    stats=Counter()
    def hit(x,y):
        if abs(x)<32.5 or not 1.2<edge(x,y)<96.:return None,None
        p,n=cast(model,x,y,True)
        if p is None:return None,None
        q,k=cast(db,x,y)
        return (q,k) if q is not None and q.z>p.z else (p,n)
    u=m.rng.uniform
    m.part='Pine and exposed joint'
    for a in range(32,285,6):
        for b in range(-337,339,6):
            x,y=s*(a+u(-2.5,2.5)),b+u(-2.5,2.5)
            d=edge(x,y)
            if d<4.4 or d>81.:continue
            p,n=hit(x,y)
            if p is None or p.z>15.:continue
            # Wind-scoured passes surrounded by scattered groves.
            woods=.52+.36*cos(x*.172-y*.127)+.19*cos(y*.244+.56*p.z)
            if u(0,1)>woods+(.19 if d<22 else 0.):continue
            direction=atan2(-y,-x)+u(-.773,.553)
            f=ray(direction);l=f.cross(Z)
            if n.z<.952 or u(0,1)<.33:
                for j in range(m.rng.randint(2,4)):
                    r=u(.516,1.992)
                    q,k=hit(x+l.x*j*1.213,y+l.y*j*1.213)
                    if q is None or edge(q.x,q.y)<r*4.21+.64:continue
                    ledge(m,q,l,f,r,r*u(.32,1.063),.23,.11)
                    stats['stone']+=1
            if n.z<.563 or u(0,1)>.593:continue
            for j in range(m.rng.randint(2,4)):
                q,k=hit(x+u(-2.6,2.97),y+u(-3.1,3.2))
                if q is None or k.z<.61 or edge(q.x,q.y)<7.13:continue
                if j==0 or (j==1 and woods>.68):
                    crown(m,q,direction,u(2.512,5.901),q.z>5.321 or u(0.,1.)>.51)
                    stats['tree']+=1
                else:
                    bushes(m,q,u(.961,2.72),'ElmSpray')
                    stats['brush']+=1
    # Fractures that continue obliquely across a bluff rather than
    # isolated pebbles. Only work on outward, elevated terrain faces.
    # Preserve the shrine's existing screened western view and shelf.
    m.part='Shelves below the tree line'
    def exposed(q,r):
        return (q is not None and edge(q.x,q.y)>4.37*r+1.66
                and not (-247.-r<q.x< -189.+r and 49.-r<q.y<141.+r))
    for a in range(39,312,10):
        for b in range(-367,368,10):
            x,y=s*(a+u(-4.88,4.88)),b+u(-4.88,4.88)
            if not 9.<edge(x,y)<107.:continue
            p,n=cast(db,x,y)
            if not exposed(p,1.) or not 15.<p.z<72. or n.z<.18:continue
            eye=V((15.-x,-y,0.)).normalized()
            if n.dot(eye)<-.07:continue
            field=.49+.26*sin(.119*x+.067*y+.113*p.z)+.24*cos(.091*x-.083*y)
            if field<.23 or u(0,1)>field+.07:continue
            fl=V((n.x,n.y,0.))+.23*eye
            direction=atan2(fl.y,fl.x)+u(-.23,.23)
            f=ray(direction);l=f.cross(Z)
            r=u(2.16,4.587)
            tilt=u(.23,.63)
            skew=u(-.24,.18)
            if n.z<.91:
                for i in [0,-1,1,-2,2]:
                    t=p+l*(i*r*.857)+f*u(-.1,.21)*r
                    q,k=cast(db,t.x,t.y)
                    radius=r*u(.891,1.128)/(1.+.36*abs(i))
                    if not exposed(q,radius) or abs(q.z-p.z)>4.6:continue
                    lip=ledge(m,q,l,f,radius,radius*u(.715,1.429),tilt,skew)
                    stats['bedding']+=1
                    if i==0 and u(.0,1.)<.23:
                        crown(m,lip,direction,u(2.19,4.17),True)
                        stats['junipers']+=1
            if n.z>.594:
                for i in range(m.rng.randint(2,5)):
                    t=p+l*u(-4.2,4.1)+f*u(-2.68,2.68)
                    q,k=cast(db,t.x,t.y)
                    if not exposed(q,1.7) or k.z<.531 or abs(q.z-p.z)>4.6:continue
                    crown(m,q,direction,u(3.153,6.452)/(1.+.18*i),True)
                    stats['junipers']+=1
    worst=min((edge(x,y),x,y,z) for x,y,z in m.v)
    assert worst[0]>-.001,worst
    print('Scree',s,dict(stats),len(m.v),flush=True)
    return m

def spit(m,x,y,floor,w,d,key,scale,yaw,height):
    """Keep each little shelf just below the house threshold."""
    f=ray(radians(yaw));l=Z.cross(f)
    u=m.rng.uniform
    origin=V((x,y,floor))
    def at(a,b,z):return origin+(f*a+l*b+Z*z)*scale
    def beam(k,p,q,w,h):m.beam(k,at(*p),at(*q),w*scale,h*scale)
    def box(k,p,w,d,h):m.box(k,at(*p),(scale*w,scale*d,scale*h),yaw)
    front=5.039
    m.part='Retaining walls and foundation'
    box('BeddedStone',(.421,0,-.813),(front+4.197),8.051,1.532)
    for course in range(3):
        z=-.982+.378*course
        ends=sorted([-4.23,4.23]+[(j-3)*1.19-.47+.579*(course%2)+u(-.186,.168) for j in range(1,7)])
        for v,b in each(ends):
            box('CliffBand' if course<2 else 'Gritstone',(5.037+u(-.036,.03),(v+b)*.5,z),.438,b-v-.023,.366)
        for side in (-1,1):
            beam('BeddedStone',(-4.13,side*4.096,z),(5.,side*4.096,z),.373,.362)
    box('Stone',(.43,0,-.071),9.777,8.637,.117)
    for side in (-1,1):
        for k in range(5):
            base=(1.262+.718*k)*side
            box('Elm',(5.174,base,.54),.105,.105,1.076)
            box('Stone',(5.174,base,.135),.179,.163,.271)
            if k<4:
                for z in (.434,.86):
                    beam('Timber',(5.174,base,z),(5.174,base+.718*side,z),.086,.091)
        beam('Timber',(4.21,4.131*side,.842),(5.174,4.131*side,.842),.113,.108)
    if y<=10.:
        for j in range(5):
            box('Gritstone',(5.335+.289*j,0,-.137-.19*j),.347,2.29-.094*j,.279)
    for j in [-1,1]:
        p=at(4.714,j*3.748,0.)
        m.post('Stone',p.x,p.y,p.z,.57*scale,.352*scale,9)
        bushes(m,p+Z*(.521*scale),scale*.806,'ElmSpray')
    if key in ('FlaxCourt','InkCourt','MealCourt'):
        for j in range(6):
            q=.719*j-3.87
            beam('Charred',(2.824,q,-.365),(5.187,q,-.365),.166,.238)
        for i in range(3):
            beam('Timber',(4.221,-3.854,.462+.118*i),(4.969,-3.854,.462+.118*i),.096,.096)

def orchard(db):
    m=Kit('ScreeCourt')
    rows=list(terraces_for_display())
    u=m.rng.uniform
    for row in rows:
        if row[5].endswith('Court') and (row[1]>10. or row[0]<-199.):spit(m,*row)
    from bian_hillwalk import lanes
    crossing=lanes(m,db,rows,cast,bushes)
    stats=Counter()
    def clear(p,r,front=True):
        if crossing(p,r):return False
        if not (-260.<p.x<-147. and 18.<p.y<166.):return False
        if -172<p.x and p.y<39.:return False
        return all(abs(p.x-x)>w+r+(.84 if front else 0) or abs(p.y-y)>d+r+.23 for x,y,z,w,d,*_ in rows)
    m.part='Moss along the outer ledges'
    for x in range(-247,-146,3):
        for y in range(18,167,3):
            a,b=x+u(-1.378,1.378),y+u(-1.378,1.378)
            p,n=cast(db,a,b)
            if p is None or p.z<.052 or not clear(p,.21):continue
            mix=.5+.29*cos(.271*p.x+.213*p.y)+.204*sin(.43*p.y-.157*p.z)
            angle=atan2(n.y,n.x) if n.z<.963 else u(-1.27,1.27)
            f=ray(angle);l=f.cross(Z)
            # Follow the same fracture across a short run.
            if n.z<.837 or u(0.,1.)<.24+.312*mix:
                slope=u(.146,.481)
                for j in range(m.rng.randint(2,6)):
                    t=p+u(.29,.913)*l*(j-2)+f*u(-.47,.607)
                    q,k=cast(db,t.x,t.y)
                    if q is None or q.z<.044 or abs(q.z-p.z)>3.21:continue
                    r=u(.432,1.235)*(1.36-k.z*.456)
                    if not clear(q,r*.894,False):continue
                    height=r*u(.418,1.58)
                    tip=ledge(m,q,l,f,r,height,slope,-.159,True)
                    stats['rocks']+=1
                    if u(0,1)<.213:
                        bushes(m,tip,r*u(.421,.837),'FirSpray')
                        stats['tufts']+=1
            if n.z>.492 and u(0.,1.)<mix+.117:
                if clear(p,1.447) and u(0,1)<.716:
                    crown(m,p,angle,u(2.891,6.73),u(.0,1.)<.65)
                    stats['tree']+=1
                else:
                    bushes(m,p,u(.663,1.753),'Kerria' if mix>.853 else 'ElmSpray')
                    stats['brush']+=1
    print('ScreeCourt',dict(stats),len(m.v),flush=True)
    return m

def author():
    db=surface()
    yield orchard(db)
    for side in (1,-1):
        yield scree(db,side)
