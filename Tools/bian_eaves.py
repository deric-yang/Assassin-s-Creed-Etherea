"""Paper Street's small-scale ecology. Dimensions are in metres, at the same pivot as the stair."""
from bian_mesh import *
from bian_paving import pivot,ORIGIN,scatter
from bian_drapery import curtain,hang_chain
from bian_goods import lamp,weave,pitcher,crate
import paper_walk as street

# Rank leaves have two drooped side lobes. All other groups share a central fold.
# First pair is the midrib distance and half width, third component sweeps the rim
# back at the petiole. Small lines have real thickness only on the climbing stems.
SHAPES=[
 [(0,.067,-.12),(.096,.281,-.243),(.193,.246,-.093),(.313,.489,-.167),(.462,.40,-.071),
  (.498,.281,0),(.557,.191,.057),(.68,.22,.047),(.86,.131,.031),(1.,.012,.0)],
 [(0,.027,.016),(.092,.09,.012),(.36,.19,.019),(.55,.205,.012),(.843,.109,-.01),(1.,.009,.0)],
 [(0,.018,.006),(.282,.067,-.016),(.77,.082,-.012),(1.,.007,.0)],
 [(0,.028,0),(.107,.192,-.145),(.231,.38,-.06),(.561,.302,.117),(.88,.091,.014),(1,.008,0)]]
def leaf(m,o,along,side,key='Ivy',typ=0):
    u=m.rng.uniform
    length=along.length
    d=along.normalized()
    side=side-side.dot(d)*d
    side.normalize()
    n=d.cross(side)
    s=u(.79,1.16);dip=u(.08,.21);kite=u(-.18,.21)
    groups=[]
    for a,b,r in SHAPES[typ]:
        p=o+along*a+length*n*(sin(pi*a)*dip-kite*a*a)
        skew=length*side*b*s
        fold=length*n*b*(.262+.5*a)
        ids=m.ids([p+along*r-skew-fold*u(.68,1.1),p,p+along*r+skew-fold*u(.69,1.064)])
        groups.append((a,ids))
    for (a,i),(b,j) in each(groups):
        for k in [0,1]:
            m.face(key,[i[k],j[k],j[k+1],i[k+1]],
                   [(.5*k,a),(.5*k,b),(.5*k+.5,b),(.5*k+.5,a)],True)

def sprig(m,anchor,facing,length,reach,seed,leaf_scale):
    # The outer stem hangs away from the wall. Secondary tendrils curl inwards.
    tangent=Z.cross(facing)
    u=m.rng.uniform
    a=V(anchor)
    def p(t):
        return (a+facing*(.041+min(t*4.,1.)*.137+.057*sin(7.6*t+seed))+
            tangent*(t*reach+.031*sin(9.*t+seed))-Z*t*length)
    stem=[p(t) for t in arc(0,1,max(4,int(10*length)))]
    m.pipe('Bark',[a-.067*facing]+stem,[.013]+[.01-.007*i/len(stem) for i in range(len(stem))],5)
    n=round(length*10)+2
    for j,t in enumerate(arc(.033,.983,n)):
        sign=[-1,1][j%2]
        origin=p(t)
        vein=(tangent*sign*u(.18,1.14)+facing*u(-.33,.91)-Z*u(.39,1.42)).normalized()
        fold=tangent+Z*sign*u(.18,1.)+facing*u(-.66,.66)
        base=origin+vein*u(.026,.069)+Z*.061
        m.rod('Verdure',origin,base,.0043,5,.0026)
        leaf(m,base,vein*leaf_scale*u(.57,1.15)*(1.06-.31*t),fold,'Ivy',m.rng.choice((0,0,3,0)))
        if j%5==0:
            peak=origin+tangent*sign*u(.12,.24)+facing*.059
            m.rod('Bark',origin,peak,.0052,5,.003)
            curl=[peak+Z*(.076*sin(t))+(tangent*sign-facing*.082)*(.076*(1.-cos(t))) for t in arc(0,4.6,10)]
            m.pipe('Verdure',curl,.0028,4)
            leaf(m,peak,(-Z+.23*facing)*leaf_scale*.74,tangent*sign,'Ivy',3)
def run(m,facing,pos,separation,n,size=1.,reach=1.44):
    u=m.rng.uniform
    width=Z.cross(facing)
    across=[V(pos)+width*(-.5+j/n)*separation+Z*u(-.036,.054)+facing*u(.013,.086) for j in range(n+1)]
    m.pipe('Bark',across,.016,6)
    for j,o in enumerate(across):
        sprig(m,o,facing,u(.315,reach),u(-.42,.43),u(0,6.28),u(.112,.227)*size)
def vines():
    m=Kit('PaperVines')
    m.part='Woven through the covered walk'
    run(m,X,(-38.792,-31.206,7.074),1.632,6,1.,1.31)
    run(m,X,(-38.837,-35.641,6.928),.79,4,.87,.971)
    run(m,-X,(-41.39,-34.682,7.076),2.365,8,1.03,1.116)
    m.part='Between the balusters'
    run(m,-Y,(-32.024,-30.656,5.762),1.411,4,.91,1.248)
    run(m,-Y,(-37.524,-30.676,5.729),1.64,6,.88,1.237)
    run(m,Y,(-37.902,-35.821,5.962),1.184,4,.74,1.05)
    run(m,Y,(-32.347,-35.826,5.964),1.311,5,1.,1.638)
    run(m,-Y,(-47.38,-30.893,8.973),1.816,4,.91,1.551)
    run(m,X,(-56.642,-35.924,8.804),1.565,4,.771,.831)
    run(m,-X,(-53.505,-41.639,9.003),1.622,5,1.11,2.1)
    m.part='Below the tiled wall'
    run(m,-Y,(-28.963,-30.168,3.433),2.463,9,.88,1.161)
    run(m,Y,(-27.983,-36.33,3.423),2.633,7,1.,1.633)
    return pivot(m,ORIGIN)


def strew(m,c,long,cross,extent,width,count):
    """Litter gathers in seams. The clear centre line leaves the scuffed treads visible."""
    u=m.rng.uniform
    for i in range(count):
        a=u(0,tau)
        p=V(c)+long*u(-extent,extent)+cross*(u(-1,1)**3*width)+Z*u(.0031,.013)
        dir=X*cos(a)+Y*sin(a);w=Z.cross(dir)
        t=u(0,1)
        if t<.277:
            # Small irregular spalls of brick and wet grit.
            d=u(.011,.041)
            mat=m.rng.choice(('Moss','Stone','Charred','Brick'))
            n=m.rng.choice((4,5))
            corners=[p+dir*(d*cos(t)*u(.74,1.59))+w*(d*sin(t)*u(.54,.912)) for t in arc(0,tau,n)[:-1]]
            ids=m.ids([v-Z*.021 for v in corners])
            rim=m.ids([p.lerp(v,u(.619,.963))+Z*u(.003,.011) for v in corners])
            for j in range(n):m.face(mat,[ids[j-1],ids[j],rim[j],rim[j-1]])
            m.face(mat,rim)
        elif t<.366:
            b=p+dir*u(.047,.213)+Z*u(.006,.016)
            m.rod('Bark',p,b,.0041,4,.0023)
            m.rod('Timber',(p+b)*.5,b+w*.052,.0026,4,.0016)
        else:
            m1=m.rng.choice(('Loquat','Verdure','Loquat'))
            # Keep both surfaces visible on the two-sided foliage material.
            leaf(m,p,dir*u(.048,.174)+Z*u(.003,.021),w,m1,m.rng.choice((1,1,1,2,3)))

def crown(m,p,h,num):
    u=m.rng.uniform
    for j in range(num):
        t=.012+j/num
        a=tau*2.736*j+u(0,.373)
        v=cos(a)*X+sin(a)*Y;w=Z.cross(v)
        rise=(.41+t*t)*h
        dir=v*u(.47*h,.96*h)*(1.-.73*t*t)+Z*rise
        leaf(m,p,dir,w+Z*.22,'Verdure',1 if j%3 else 2)
def patch(m,c,d,span,n):
    u=m.rng.uniform
    for j in range(n):
        base=c+d*u(-span,span)+Z*u(-.01,.007)
        for k in range(m.rng.randint(2,5)):
            a=u(0,tau);r=u(.017,.054)
            p=base+V((cos(a),sin(a),0))*r
            m.melon('Moss',p,1.477*r,r,.393*r,6,3)
        if j%2==0:crown(m,base,u(.059,.138),m.rng.randrange(5,12))
        if j%3==0:scatter(m,*base,u(0,tau),m.rng.randint(6,14))

def deposits():
    m=Kit('PaperYard')
    u=m.rng.uniform
    for k,j,x,y,z,w,d in street.treads():
        if k in ('Dais','Rack','Bobbin'):continue
        main=d>w
        m.part=k+' weathering'
        step=X if main else Y
        long=Y if main else X
        centre=V((x,y,z))
        for side in (-1,1):
            ledge=max(w,d)*.5-.428
            o=centre+long*side*(ledge-u(.02,.26)**1.3)
            strew(m,o,step,long,min(w,d)*.321,.297,m.rng.randint(5,19))
            if u(0,1)>.12:patch(m,centre+long*side*(ledge+u(-.024,.11)),step,.122,m.rng.randrange(1,5))
            if u(0,1)<.237:
                # A few tufts survive away from the gutters on a riser.
                o=centre+long*side*u(.54,ledge-.412)+step*(.159 if main else -.159)
                scatter(m,*o,u(0,tau),m.rng.randint(4,9))
                strew(m,o-step*.063,long,step,.321,.017,5)
        if j%4==0:strew(m,centre,long,step,min(1.82,max(w,d)*.3),.123,5)
    # Wind piles on the level landings, especially by the courtyard riser.
    for k,x1,x2,y1,y2,z,timber in street.LANDINGS:
        if timber:continue
        m.part=k+' fallen leaves'
        for j in range(round((x2-x1+y2-y1)*.737)):
            if k in ('Yard','Salt'):p=V((m.rng.choice([x1+.15,x2-.15]),u(y1+.34,y2-.34),z));d=Y
            else:p=V((u(x1+.36,x2-.36),m.rng.choice([y1+.147,y2-.147]),z));d=X
            patch(m,p,d,.327,4)
            strew(m,p,d,Z.cross(d),.375,.526,21)
    for p,a,b,z,n in [((-55.723,-34.38),2.33,.181,5.43,27),((-47.614,-31.216),2.07,.167,5.43,51),
                        ((-39.938,-30.351),1.446,.331,3.45,53),
                        ((-32.851,-31.422),1.231,.341,1.53,37),((-27.24,-30.32),3.423,.376,.009,68),
                        ((-26.51,-36.054),3.231,.464,.009,84)]:
        strew(m,(*p,z),X,Y,a,b,n)
    return pivot(m,ORIGIN)


def cloth():
    m=Kit('PaperLean')
    u=m.rng.uniform
    # Pegged outriggers hold short swags at different heights, mirroring the
    # workshop on the opposite bank. Leave the vertical route entirely clear.
    for x0,x1,y,z,sg,mat,h,sag,grad,banner in [
        (-30.73,-28.07,-36.331,3.098,1,'Madder',.553,.228,-.15,.486),
        (-30.23,-27.47,-30.13,2.96,-1,'Hemp',.222,.285,.09,.582),
        (-38.24,-35.08,-36.46,8.346,1,'Woad',1.179,.658,.06,1.468),
        (-35.50,-32.84,-36.46,5.431,1,'Madder',.744,.441,-.553,1.128),
        (-38.63,-35.28,-30.04,5.333,-1,'Madder',.672,.618,.22,1.453),
        (-34.756,-31.60,-30.04,7.127,-1,'Hemp',.822,.477,.46,1.416),
        (-44.972,-41.65,-30.044,7.54,-1,'Woad',.611,.281,.06,1.552),
        (-51.299,-47.57,-38.98,8.965,1,'Madder',.568,.363,.105,1.342)]:
        m.part=mat+' awning'
        l=V((x0,y+sg*banner,z+.5*grad*sg))
        r=V((x1,y+sg*banner,z-.5*grad*sg))
        for p in (l,r):
            pin=p-Y*(sg*(banner+.169))
            m.rod('Bamboo',pin,p+Y*(sg*.247),.042,10,.034)
            m.cord('Cord',pin+Z*.416,p+Y*(sg*.024),.047,.009,9)
            for j in range(4):
                m.ring('Cord',p+Y*(sg*.012*j),.049,.008,10,Y)
            if p==l:
                h0=u(.231,.582)
                m.cord('Cord',p,p+Y*(sg*.095)-Z*h0,.017,.0061,6)
                m.rod('Brass',p+Y*(sg*.095)-Z*h0,p+Y*(sg*.095)-Z*(h0+.126),.019,7)
        m.cord('Cord',l,r,sag,.015,21)
        curtain(m,mat,((x0+x1)*.5,y+sg*banner,z+.012),x1-x0-.019,h,sag,.064,sg*pi/2,True,32,.143,grad)
    # Stacks deliberately lean towards timber. The exposed laths describe the
    # depth of the corner against the dark plaster and catch a thin edge light.
    for x,y,z,s,shift,n in [(-27.442,-36.281,0.,1,.526,8),(-29.67,-30.202,.71,-1,.441,6),
                             (-37.61,-36.42,2.872,1,.421,8),(-39.211,-30.041,3.45,-1,.405,7),
                             (-46.95,-30.07,5.43,-1,.413,6)]:
        m.part='Drying laths'
        for j in range(n):
            base=V((x+u(-.21,.21),y+s*(shift+u(-.1,.101)),z-.094))
            top=V((x+u(-.37,.41),y+s*.056,z+u(1.286,2.187)))
            r=u(.019,.039)
            m.rod('Bamboo' if j%4 else 'Charred',base,top,r,7,r*.731)
            normal=(top-base).normalized()
            for t in [.333,.64,.853]:m.ring('Oak',base.lerp(top,t),r*.89,.0059,7,normal)
    m.part='Rain jars and baskets'
    for x,y,z,t in [(-27.027,-35.917,.002,.85),(-26.424,-35.944,.002,1.23),
                    (-39.824,-30.521,3.45,.94),(-40.451,-30.53,3.45,1.21),
                    (-41.137,-30.422,3.45,.73),(-38.983,-36.081,3.45,1.24),(-39.807,-36.094,3.45,1.69)]:
        pitcher(m,x,y,z,t,'Hare' if t>1 else 'Jade',2 if t>=.9 else 1)
    weave(m,-40.435,-35.912,3.45,.956)
    crate(m,-41.083,-35.932,3.45,.65,.721,.69)
    weave(m,-41.088,-35.937,4.14,.671)
    return pivot(m,ORIGIN)
def author():
    yield vines()
    yield deposits()
    yield cloth()
