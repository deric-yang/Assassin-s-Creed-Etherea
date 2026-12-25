"""Carved ferry bridges, waterworn landing flights and stone riverbanks."""
from bian_mesh import *
import forks as f
from bank_mitre import Mason
from bian_roofs import roof
from bian_goods import bundle,cask,pitcher,crate,weave
from bian_apron import table,board,words,matwork,stems
from bian_fixtures import stool,lattice,scroll,rolls
from bian_precincts import lantern
from bian_studio import vase,cup,tassel
from bian_shops import lattice as door
from math import ceil, degrees

def sill(m,p,q,k,low,high,w=.214):
    a,b=V((*p,0)),V((*q,0))
    m.beam(k,a+(low+high)*Z*.5,b+(low+high)*Z*.5,w,high-low)

def quay(m,a,b,mason):
    p=V((*a,0.));q=V((*b,0.))
    side=(q-p).cross(Z).normalized()
    n=max(1,round((q-p).length/.719))
    for i in range(n):
        u=p.lerp(q,i/n);v=p.lerp(q,(i+1)/n)
        r=side*.101
        m.beam('Brick',u-r*.29-Z*1.232,v-r*.29-Z*1.232,.248,2.284)
        # Separate coping stones. At turns, cut back against the last
        # arm instead of drawing two flat cap faces through each other.
        shape=crown_cut(tuple(u[:2]),tuple(v[:2]))
        colour='Grey' if i%4 else 'Stone'
        for part in mason.pieces(shape):
            hi=[(x,y,.0355) for x,y in part]
            lo=[(x,y,-.1575) for x,y in part]
            m.face(colour,m.ids(hi))
            m.face(colour,m.ids(lo[::-1]))
            for j in range(len(hi)):
                m.face(colour,m.ids([lo[j-1],lo[j],hi[j],hi[j-1]]))
        if i%2==0:m.beam('Moss',u-r*1.54-Z*1.638,v-r*1.54-Z*1.641,.041,.168)
        if i%3==1:
            c=v-r*1.597
            m.rod('Iron',c-Z*.274,c-Z*.289-side*.098,.036,7)
            m.ring('Iron',c-Z*.386-side*.094,.098,.019,10,side)
        if i%5==2:
            t=u-r*1.668-Z*.108
            for e in range(5):
                a1=t.lerp(v-r*1.72-Z*.11,.168*e+.056)
                a2=a1-Z*m.rng.uniform(.13,.686)-side*.014
                m.rod('Moss',a1,a2,.011,4)
                for j in range(3):m.melon('Laurel',a1.lerp(a2,.145+.368*j),.038,.041,.056,5,3)

def crown_cut(a,b):
    d=V((*b,0.))-V((*a,0.))
    side=d.cross(Z).normalized()
    lo,hi=-.17583,.27017
    return [V((*p,0.))+side*k for p,k in ((a,lo),(a,hi),(b,hi),(b,lo))]


def edge_runs():
    for a,b in each(f.SOUNDINGS):
        x,u,r,s,v=a
        X,U,R,S,V=b
        yield (x,u),(X,U)
        yield (X,V),(x,v)
        if s>r or S>R:
            yield (X,R),(x,r)
            yield (x,s),(X,S)
        if X==f.SOUNDINGS[-1][0]:yield (X,U),(X,V)
        if x==13.:
            for k,h in [(128.9,u),(r,s),(v,f.HI+.61)]:yield (x,h),(x,k)


def edges():
    m=FittedKit('QuayBlocks')
    mason=Mason()
    for a,b in edge_runs():
        quay(m,a,b,mason)
        mason.mark(crown_cut(a,b))
    return m

def railing(m,a,b,side,height=.84,wood='Vermilion',foot=True,posts=True):
    a=V(a);b=V(b);d=(b-a).normalized()
    N=max(1,ceil((b-a).length/1.69))
    for i in range(N):
        p=a.lerp(b,i/N);q=a.lerp(b,(i+1)/N)
        if (foot or i) and (posts or 0<i<N):
            m.rod(wood,p-Z*.126,p+Z*(height+.125),.068,9,.059)
            m.rod('Burnished',p+Z*(height+.031),p+Z*(height+.116),.078,8)
            m.melon('Glaze',p+Z*(height+.168),.071,.071,.094,9,5)
        for k in (.17,.253,height-.176,height):
            m.beam('Oak' if k==height else wood,p+Z*k,q+Z*k,.112 if k==height else .062,.064 if k==height else .05)
        c=p.lerp(q,.5)
        width=min(.21,.22*(q-p).length)
        for j in (-1,1):m.beam(wood,c+d*j*(width+.091)+Z*.185,c+d*j*(width+.091)+Z*(height-.135),.052,.049)
        for v in (-1,1):
            for j in (-1,1):
                m.beam('OldLacquer',c+d*j*width+Z*(.411+(height-.84)*.5),c+Z*(.411+(height-.84)*.5+v*.171),.049,.048)
        m.ring('Brass',c+Z*(.417+(height-.84)*.5),.075,.013,12,side)
    if not posts:return
    m.rod(wood,b-Z*.063,b+Z*(height+.109),.068,8,.059)
    m.melon('Glaze',b+Z*(height+.153),.066,.066,.101,9,5)

def bridge(m,a,b,w,arch=0,stairs=False,one=False,rails=True,wood='Oak',loft=False):
    m.part='Flight' if stairs else 'Viaduct'
    axis=(V(b)-V(a));axis.z=0.;axis.normalize()
    side=Z.cross(axis);rim=w/2
    angle=degrees(atan2(axis.y,axis.x))
    h=6 if arch else 1
    for i,(p,q) in enumerate(f.segments(a,b,arch,h)):
        p=V(p);q=V(q)
        m.beam('Timber',p-Z*.149,q-Z*.149,w-.16,.134)
        depth=(q-p).dot(axis)
        count=max(1,round(max(abs(p.z-q.z)/.158,depth/.405) if stairs else depth/.288))
        for j in range(count):
            lo=p.lerp(q,j/count);hi=p.lerp(q,(j+1)/count)
            color=('Deck','Oak','Deck','Elm','Oak')[j%5]
            if stairs:
                m.box(color,lo.lerp(hi,.5)-Z*.051,(depth/count+.019,w,.173),angle)
                if j%2==0:
                    for d in (-1,1):m.box('Brass',lo.lerp(hi,.5)+side*d*(rim-.116)+Z*.035,(.204,.067,.009),angle)
            else:
                m.beam(color,lo-Z*.044+.002*axis,hi-Z*.044-.002*axis,w,.087)
                for d in (-1,1):m.post('Iron',*(lo.lerp(hi,.5)+side*d*(rim-.117)),.007,.021,7)
        for k in (-1,1):
            t=side*(rim-.055)*k
            m.beam(wood,p+t-Z*.19,q+t-Z*.19,.166,.36)
            m.beam('Burnished',p+t*1.038-Z*.16,q+t*1.038-Z*.16,.105,.068)
            if not loft and rails and (not one or k<0) and not (arch and i in (0,5)):
                railing(m,p+t,q+t,side,.832,wood,not arch or i==1)
            if arch and i in (1,4):
                t0=(p if i==1 else q)+t
                m.rod('Bark',t0-Z*2.777,t0-Z*.16,.159,10,.142)
                if arch>.51:
                    s=t0+Z*1.446
                    m.rod('OldLacquer',t0+Z*.801,s,.051)
                    m.post('Burnished',*(s-Z*.057),.077,.218,8)
                    m.post('Paper',*s,.373,.155,8)
                    for z,r in ((.36,.244),(.425,.192),(.492,.11)):m.post('Glaze',*(s+Z*z),.072,r,8)

def links():
    m=FittedKit('SailBridges')
    for name,a,b,w,arch in f.BRIDGES:
        bridge(m,a,b,w,arch,wood='Vermilion' if name in ('Fox','Willow') else 'Timber')
    for a,b,w in f.LANDINGS:
        bridge(m,a,b,w,stairs=True,rails=False)
        side=Z.cross((V(b)-V(a)).normalized()).normalized()
        for i in (-1,1):
            p=V(b)+side*i*(w*.5-.061)
            m.post('Bark',*(p-1.927*Z),2.444,.084)
            for j in range(5):m.ring('Straw',p+Z*(.177+j*.033),.097,.014,10)
    for p,q in f.ACCESS:bridge(m,p,q,1.83,stairs=True)
    bridge(m,*f.LOFT,2.18,wood='OldLacquer',loft=True)
    # Waist rails and collision share the exact west openings.
    for a,b in f.loft_edges():
        railing(m,V(a),V(b),X,.832,'OldLacquer',posts=False)
    for i,t,p in f.loft_railposts():
        p=V(p)
        m.post('Vermilion',*p,2.664,.081,9,.072)
        m.ring('Brass',p+.138*Z,.09,.012,9)
        if t==.504:lantern(m,p+Z*2.53+X*.269,.683,.632,'Lamp')
    for u in (-1.,1.):
        m.beam('Timber',V(f.LOFT[0])+X*1.05*u+Z*2.44,V(f.LOFT[1])+X*1.05*u+Z*2.44,.166,.18)
    # The deck is already continuous under the south landing. A former
    # patch at 3.689 m over the planks flashed between two top faces.
    for (_,q) in f.ACCESS:
        p=V(q)
        m.beam('Elm',p-Z*.287-X*.51,p-Z*.287+X*.74,1.884,.209)
    return m
def walk_roof():
    m=FittedKit('GullCanopy')
    roof(m,2.649,13.57,3.324,.843,.357,rich=True)
    return m

def boat():
    m=FittedKit('PuntAwning')
    # Lapped sheer and gunwales are ebonised above the water line.
    def rim(t,h=0.,scale=1.):
        return V((t*2.517,scale*(1.-.739*abs(t)**2.56)*.733,.321+.387*t**4+h))
    for sign in (-1,1):
        ribs=[[rim(t,a,b*sign) for a,b in [(-.556,.677),(-.242,.94),(.0,1.),(.007,.944),(-.27,.89)]] for t in arc(-1,1,24)]
        m.patch('Timber',ribs,False,sign<0)
        m.pipe('Elm',[rim(t,.0,sign) for t in arc(-1,1,32)],.034,7)
        m.pipe('Vermilion',[rim(t,-.113,sign) for t in arc(-1,1,32)],.024,6)
    for i in arc(-.97,.97,18):
        a=rim(i,-.163,.897)
        m.box('Oak',(a.x,0,a.z),(.284,2*a.y,.062))
    for j in range(3):
        a=-1.44+j*.777
        def rib(t,u):return V((u,.701*cos(t),.35+1.22*sin(t)))
        for flip in (False,True):
            m.patch('Straw',[[rib(t,u) for t in arc(-.014,pi+.014,20)] for u in (a,a+.774)],False,flip)
        for u in (a,a+.737):
            m.pipe('Bamboo',[rib(t,u)+Z*.02 for t in arc(-.014,pi+.014,23)],.034,6)
        for u in [a+.147,a+.579]:
            m.pipe('Cord',[rib(t,u)+Z*.014 for t in arc(-.014,pi+.014,23)],.016,6)
    bundle(m,1.35,.012,.29,.773)
    m.rod('Bamboo',(-2.57,.53,.749),(2.594,.36,.607),.031)
    return m


def paving_space():
    room=Mason()
    # Stay inside the real shore contour, including the pinched island.
    for (x,u,r,s,v),(X,U,R,S,V) in each(f.SOUNDINGS):
        for low,high,L,H in ((u,r,U,R),(s,v,S,V)):
            room.mark([(x,low),(X,L),(X,H),(x,high)])
    for a,b in edge_runs():room.mark(crown_cut(a,b))
    for a,b,c,d in f.GALLERY:room.mark([(a,c),(b,c),(b,d),(a,d)])
    for x,y,yaw,_ in f.HOMES:
        room.mark([f.local(x,y,yaw,u,v,0.) for u,v in [(-3.35,-3.63),(3.35,-3.63),(3.35,3.63),(-3.35,3.63)]])
    return room

def pavers():
    mason=paving_space()
    m=FittedKit('PuntWalk')
    # Mitred bend sections allow the joints to fan with the surveyed path.
    for n,(w,pts) in enumerate(f.PAVING):
        pp=[V((*p,.022)) for p in pts]
        normals=[Z.cross(b-a).normalized() for a,b in each(pp)]
        axis=[normals[0]]
        for a,b in each(normals):axis.append((a+b)/max(.8,1.+a.dot(b)))
        axis.append(normals[-1])
        for j,(a,b) in enumerate(each(pp)):
            c,d=axis[j],axis[j+1]
            N=max(2,round((b-a).length/.47))
            def p(i,u):
                return a.lerp(b,i/N)+w*(u-.5)*c.lerp(d,i/N)
            for i in range(N):
                breaks=[0.,.071,.33 if i%2 else .202,.733 if i%2 else .573,.929,1.]
                for k,(u,v) in enumerate(each(breaks)):
                    ends=k in (0,4)
                    t=.0016 if ends else m.rng.uniform(0.,.006)
                    if n==7 and 92.<p(i,.5).x<116.5:continue
                    v-=.003
                    u+=.003
                    tape=[p(i+.013,u),p(i+1-.009,u),p(i+1-.009,v),p(i+.013,v)]
                    key='Grey' if ends else m.rng.choice(['Stone']*4+['Grey'])
                    parts=mason.pieces(tape)
                    for part in parts:
                        m.face(key,m.ids([(x,y,.022+t) for x,y in part]))
                    if not ends and i%9==k and len(parts)==1 and len(parts[0])==4:
                        o=V((*parts[0][2],.022));r=o.lerp(V((*parts[0][1],.022)),.462)
                        if (r-o).length>.026:
                            m.beam('Moss',r+Z*(t+.003),o+Z*(t+.003),.014,.004)
            # Cover the joints of the main street too. A spur ends flush
            # at its outside kerb instead of filling the kerb's joints.
            mason.mark([p(0,0.),p(N,0.),p(N,1.),p(0,1.)])
    return m

def author():
    yield edges()
    yield links()
    yield walk_roof()
    yield boat()
    yield pavers()
