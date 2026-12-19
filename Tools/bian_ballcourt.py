"""Single high goal, panelled balls and wet field. No painted modern pitch markings."""
from bian_peony import *
from bian_rigging import lash,coil

def ball(small=False):
    # Project the 12 faces of a dodecahedron. Each has a shallow lip and
    # recessed individually sewn edge. Normals face out, including both poles.
    m=Kit('PaintedBall' if small else 'StitchedBall')
    m.part='Leather'
    r=.094 if small else .122
    phi=(1.+sqrt(5.))/2.
    pts=[V((x,y,z)).normalized() for x in [-1,1] for y in [-1,1] for z in [-1,1]]
    for i in [-1,1]:
        for j in [-1,1]:
            x,y=i*phi,j/phi
            pts.extend([V(k).normalized() for k in [(0,y,x),(x,0,y),(y,x,0)]])
    centre=[]
    for i in [-1,1]:
        for j in [-1,1]:
            a,b=i*phi,j
            centre.extend([V(k).normalized() for k in [(0,a,b),(b,0,a),(a,b,0)]])
    edge=set()
    for i,n in enumerate(centre):
        norm,t,u=frame(V(),n)
        vs=sorted(range(20),key=lambda k:-pts[k].dot(n))[:5]
        assert max(pts[j].dot(n) for j in vs)-min(pts[j].dot(n) for j in vs)<.001
        vs.sort(key=lambda k:atan2(pts[k].dot(u),pts[k].dot(t)))
        key=('RedHide' if small else 'BallHide')
        if i in (1,4,7,10):key='Burnished' if small else 'DyedHide'
        if i in (0,3,9):key='RedHide'
        for a,b in each(vs,True):
            va,vb=pts[a],pts[b]
            def pos(f,q):
                l=r-.0028*smooth(max(0,(q-.847)/.153))
                return n.lerp(va.lerp(vb,f),q).normalized()*l
            fs=arc(0,1,6)
            m.patch(key,[[pos(f,q) for f in fs] for q in (.002,.246,.508,.793,.897,.947,.982,.9998)],True,True)
            face=m.ids([pos(0,.002),pos(1,.002),n*r])
            m.face(key,face)
            if (b,a) not in edge:
                edge.add((a,b))
                m.pipe('Cord',[pos(f,1.) for f in fs],.00148,5,n)
            for f in (.084,.263,.454,.65,.842):
                m.pipe('Hemp',[pos(f,.932),pos(f+.051,.985).normalized()*(r-.0006),pos(f+.07,1.)],.00098,4,n)
        if not small or i%3==0:
            m.ring('Ochre',n*(r-.00038),r*.098,.00134,12,n)
    assert len(edge)==30
    return m
def smooth(u):return (3.-2.*u)*u*u

def high_goal():
    m=Kit('SilkEye')
    m.part='Goal'
    h=EYE-PITCH
    c=Z*h
    for s in (-1,1):
        y=s*1.745
        m.lathe('Stone',(0,y,0),[(0,.274),(.087,.298),(.157,.264),(.25,.242),(.361,.194)],18)
        m.post('Bamboo',0,y,.17,6.561,.121,18,.076)
        for j in range(14):
            z=.41+j*.466
            r=.127-.00308*j
            m.post('ReedOil',0,y,z,.044,r,14)
            m.post('Hemp',0,y,z+.04,.009,r+.002,14)
        for z in (.592,1.19,3.081,5.641,6.018,6.34):
            lash(m,(0,y,z),Z,(.133 if z<3.11 else .098),5,.012,key='Cord')
        m.lathe('Burnished',(0,y,6.577),[(0,.122),(.14,.15),(.181,.123),(.196,.084),(.28,.06),(.46,.009)],16)
        m.rod('Vermilion',(0,y-.032*s,5.93),(0,y+s*1.485,6.28),.053,10,.04)
        # Twin swallowtail ribbons and the pennons of each side.
        for j in range(3):
            x=.026*(j-1)
            def at(u,v):
                return V((x+.097*sin(5*v+j*.61+u)+.123*sin(5*v),y+s*(.095+.444*j+u*.337+.142*sin(3*v)),
                          5.934+(.444*j+.337*u+.095)*.224-(1.53+.082*j)*v+.226*sin(pi*u)*v**4))
            us=arc(0,1,6);vs=arc(0,1,20)
            m.patch('Madder' if s<0 else 'Woad',[[at(u,t) for u in us] for t in vs],True)
            m.pipe('Ochre',[at(.094,t) for t in vs],.009,4,Y)
            m.pipe('Hemp',[at(.883,t) for t in vs],.011,4,Y)
        tassel(m,V((0,y+s*1.456,6.123)),.088,.663)
    for z in (.541,6.021):
        m.rod('Bamboo',(0,-1.923,z),(0,1.923,z),.064,12)
        for t in (-1,1):lash(m,(0,1.548*t,z),Y,.073,5,.009)
    m.part='Eye'
    # A rhombus mesh clipped strand by strand against the circular opening.
    lo=.634;hi=5.951;w=1.632
    def rope(y,z):
        sag=.121*(1.-(y/w)**2)*sin(pi*(z-lo)/(hi-lo))*smooth(knot((hypot(z-h,y)-RING)/.54))
        return V((sag,y,z))
    for inc in (-1,1):
        for j in range(-11,39):
            a=j*.214
            left=max(-w,(lo-a) if inc>0 else (a-hi))
            right=min(w,(hi-a) if inc>0 else (a-lo))
            spans=[(left,right)]
            delta=2*RING**2-(a-h)**2
            if delta>=0:
                mid=.5*(h-a)*inc
                spans=[(left,min(right,mid-.5*sqrt(delta))),(max(left,mid+.5*sqrt(delta)),right)]
            for x,y in spans:
                if y-x<.051:continue
                m.pipe('Hemp',[rope(v,a+v*inc) for v in arc(x,y,ceil((y-x)/.264))],.0091,5,X)
    for s in (-1,1):
        m.rod('Bamboo',(0,s*w,lo),(0,s*w,hi),.022,9)
        for z in arc(lo,hi,19):
            m.rod('Cord',(0,s*(w-.014),z),(0,s*1.728,z+.052),.009,6)
    m.ring('Sealed',c,RING,.081,76,X)
    for k in range(24):
        t=k*tau/24.
        n=Y*cos(t)+Z*sin(t)
        m.ring('Hemp',c+n*RING,.077,.009,12,n.cross(X))
    for j in (-1,1):m.ring('Burnished',c+X*.073*j,RING,.018,58,X)
    return m

def field():
    m=Kit('CujuGround')
    rng=m.rng
    m.part='Loam'
    a,b=12.14,6.47
    def skin(x,y):
        rim=max(smooth(knot((abs(x)-10.31)/1.68)),smooth(knot((abs(y)-5.14)/1.26)))
        z=.0033*sin(1.423*x+1.2*y)*cos(2.99*y)+.0021*sin(6.7*x-.8*y)*sin(.74*x+3.57*y)
        return V((x,y,z+rim*(.011*sin(x+1.172*y-.62)*cos(2.45*y)+.007*cos(3.62*x-2.08*y)-.019)))
    # Slightly sunken peripheral drainage. The small crown on the centreline
    # preserves the continuous footing defined by the traversal greybox.
    xs,ys=arc(-a+.086,a-.086,104),arc(-b+.086,b-.086,54)
    m.patch('ClayField',[[skin(x,y) for x in xs] for y in ys],True)
    for s in (-1,1):
        for i,k in enumerate((X,Y)):
            u,v,d,e,N=(X,Y,a,b,14) if i==0 else (Y,X,b,a-.136,7)
            m.part='Curb'
            for lo,hi in each(arc(-d,d,N)):
                c=v*s*(e-.078)
                f=rng.uniform(-.014,-.003)
                start=c+u*(lo+.004)+Z*(f-.037)
                end=c+u*(hi-.004)+Z*(f-.037)
                m.beam(rng.choice(['Deck','Oak','Elm','ReedOil']),start,end,.146,.09)
                for t in (.06,.94):
                    p=start.lerp(end,t)+Z*.045
                    m.rod('Iron',p-Z*.007,p+Z*.005,.021,7,.013)
                p=start.lerp(end,.5)+Z*.045+v*s*.022
                m.rod('Brass',p-Z*.007,p+Z*.005,.027,10,.023)
            m.pipe('Hemp',[u*t+v*(e-.14)*s+Z*(.004+.003*cos(t*7.3)) for t in arc(-d+.07,d-.07,66)],.0128,6)
    # Four stone rosettes set into the timber at foot level.
    for ix in (-1,1):
        for iy in (-1,1):
            c=V((ix*(a-.22),iy*(b-.22),-.008))
            m.rod('Gritstone',c-Z*.054,c,.277,8,.246,False,pi/8)
            ornament(m,c+Z*.004,.201,'Brass','Sealed',8,X,Z)
    return m

def pennon(red=False):
    m=Kit('RosePennon' if red else 'ReedPennon')
    m.part='Signal'
    m.lathe('Stone',(0,0,0),[(0,.231),(.084,.235),(.167,.192),(.244,.179),(.317,.141)],12)
    m.post('Vermilion',0,0,.171,3.708,.087,12,.051)
    for z in (.32,1.07,2.146,3.478):
        m.post('Brass',0,0,z,.05,.097-.009*z,12)
        lash(m,Z*(z+.084),Z,.087-.009*z,4,.0072,key='Hemp')
    m.lathe('Burnished',(0,0,3.78),[(0,.056),(.16,.133),(.21,.111),(.256,.046),(.377,.009)],12)
    m.rod('Bamboo',(-.175,0,3.48),(1.052,0,3.48),.031,9)
    tassel(m,V((1.023,0,3.436)),.049,.433)
    # Bronze seal stitched over two silk tails, wrinkled hems, brass ties.
    def at(u,t):
        return V((.111+.824*u+.418*t*t+.158*sin(3*t+u*.82)*t,
                  (.038+.085*t)*sin(u*7.64+t*3.1)+.153*t*sin(t*5.677+1.+u*2.1),
                  3.455-1.996*t+.555*t**6*(1.-abs(1-2*u))-.053*sin(u*pi)))
    us,ts=arc(0,1,16),arc(0,1,20)
    m.patch('Madder' if red else 'Reserve',[[at(u,t) for u in us] for t in ts],True)
    for u in (.035,.966):
        m.pipe('Hemp',[at(u,t) for t in ts],.011,5)
    for t in (.09,.132,.949):
        m.pipe('Ochre',[at(u,t) for u in us],.011,5)
    for u in (.038,.344,.673,.945):
        m.ring('Brass',V((at(u,0).x,0,3.449)),.073,.011,10,X)
    for side in (-1,1):
        for r in (.94,1.,.547):
            def motif(q):
                x=.484+.317*r*cos(q)
                y=.411+.121*r*sin(q)
                return at(x,y)+Y*.008*side
            m.pipe('Burnished',[motif(q) for q in arc(0,tau,44)],.0097,5,Y)
        for q in arc(0,tau,10)[:-1]:
            path=[at(.484+.298*cos(q)*cos(t)+.064*sin(q)*sin(t),.411+.112*sin(q)*cos(t)-.024*cos(q)*sin(t))+Y*.009*side for t in arc(-pi/2,pi/2,12)]
            m.pipe('Ochre',path,.009,5,Y)
    return m

def tally_silk():
    """The attachment pin is at the origin. The silk opens downward."""
    m=Kit('TallySilk')
    m.part='Knot'
    m.ring('GoldCord',V((0,0,.006)),.081,.014,16,X)
    m.rod('Hemp',V((0,.059,-.053)),V((0,0,-.138)),.012,6)
    m.rod('Hemp',V((0,-.059,-.053)),V((0,0,-.138)),.012,6)
    for side in (-1,1):
        def bow(t):
            return V((side*(.04+.021*sin(t*3))+.021*sin(t),.058*cos(t)-.043,-.119+.113*sin(t)))
        m.pipe('RoseBrocade',[bow(t) for t in arc(0,tau,24)],.055,10)
        for i in (-1,1):
            m.pipe('Ochre',[bow(t)+Y*(.053*i) for t in arc(0,tau,24)],.006,4)
        def at(u,t):
            return V((side*(.02+t*.079+t*t*.18+.043*sin(5.*t))+.176*u*(.61+t*.39),
                      -.027+side*.04+.043*sin(6*u+7*t)*(.5+t*.5)-.082*t*t,
                      -.122-(1.+.116*side)*t+.136*t**6*(1-2*abs(u))))
        us,ts=arc(-.5,.5,10),arc(0,1,18)
        m.patch('RoseBrocade',[[at(u,t) for u in us] for t in ts],True)
        for u in (-.427,.427):m.pipe('GoldCord',[at(u,t) for t in ts],.0068,4)
        for t in (.148,.887,.966):m.pipe('Madder' if t==.148 else 'Ochre',[at(u,t) for u in us],.0068,4)
    ornament(m,V((0,.073,-.135)),.083,'GoldCord','Sealed',8,X,Y)
    return m

def rack():
    m=Kit('TallyBower')
    m.part='Frame'
    for s in (-1,1):
        x=s*1.957
        m.lathe('Stone',(x,0,0),[(0,.17),(.12,.19),(.19,.113),(.284,.118)],12)
        m.post('Sealed',x,0,.201,2.94,.066,14,.054)
        for z in (.41,.82,1.293,1.813,2.276,2.825):
            m.post('Brass',x,0,z,.018,.077,14)
        m.rod('Elm',(x,0,2.112),(x-s*.461,0,2.73),.048,9)
        lash(m,(x,0,2.78),Z,.087,6,.013,key='Cord')
        tassel(m,V((x+s*.244,0,2.72)),.073,.425)
    m.beam('Sealed',V((-2.327,0,2.82)),V((2.327,0,2.82)),.112,.12)
    m.rod('Bamboo',(-2.3,.095,2.745),(2.3,.095,2.745),.047,12)
    for j in range(-1,2):
        for s in (-1,1):lash(m,(j*1.044+s*.083,.095,2.745),X,.053,4,.009,key='Hemp')
    return m

def author():
    return [ball(),ball(True),high_goal(),field(),pennon(),pennon(True),tally_silk(),rack()]
